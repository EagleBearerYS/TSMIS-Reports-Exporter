# Auth & Sign-in

The desktop app shows saved and Edge sign-in separately. Start with the
[quick start](../README.md#usage) for the controls or [§9](#9-reading-the-sign-in-status)
for the exact states. The [state machine](internals/auth-state-machine.md)
describes browser ownership and the sign-in loop. `auth_nav.py` owns session
validation and navigation, `edge_device.py` owns the app's Edge profile and
`session.py` chooses a browser. `gui_worker_env.py` handles the GUI workers.

## 1. The session model (why this is hard)

The TSMIS report page is a single-page app. **It never shows a signed-out page.** With no token, `initAuth()` immediately self-redirects into the portal OAuth flow (same tab, `response_type=token`). The access token comes back **in the URL hash** and lives **only in page memory** (~120 min TTL).

Consequences that drive the whole design:

- **A `storage_state` never carries the app session.** Playwright's `storage_state` captures cookies + localStorage, but the app token is in-memory only. Every fresh navigation must re-run the silent OAuth round-trip. The saved auth file (`scripts/tsmis_auth.json`) carries the *Azure/SSO* cookies that let that silent round-trip complete without typing — not the app token itself.
- **`_recover()` re-mints expired tokens mid-run** the same way (a fresh `navigate_with_auth`). Session expiry mid-run otherwise raises `AuthError` and stops cleanly.
- **The portal keeps NO session cookie.** Each round-trip needs a full SAML IdP hop. So recovery is never cheap.
- **Reloading the page destroys the in-memory token.** This is why the wrong-env/src check runs *inside* the sign-in loop (see §3), never after success.
- **The token rides in the URL fragment** for the sub-second between the OAuth redirect committing and the SPA's `history.replaceState` stripping it. It must never reach the screen or a log line — see §8.

The auth file at rest is plaintext JSON (cookies and origin storage), protected only by NTFS permissions in the user's own app folder. It is git-ignored and **never** added to the support bundle. Windows DPAPI at-rest encryption is a candidate future hardening (noted in `save_auth_state`; see [it-and-security.md](it-and-security.md)).

---

## 2. Signed-in detection (`is_logged_in`, `_SIGNED_IN_JS`)

The page ships its **whole form** (`#customReport` included) in static HTML even when signed out, so form presence proves nothing. The only trustworthy signal is the app's **post-auth UI**:

- Signed in ⟺ ANY of these is visible: `#modeSelector`, `#controlsGrid`, `#generateRow`, `#appForm`, `#versionCtrl`.
  - `setAuthUI(true)` shows `#modeSelector` — immediately for **ARS**; for **SSOR** only after the `TSMIS_HI` group check passes. The later stages show `#controlsGrid`/`#generateRow`/`#appForm`/`#versionCtrl`.
- Definitively **not** signed in ⟺ `#accessDenied` (authenticated but not in the TSMIS group) or `#loginPrompt` is visible.

`is_logged_in(page)` also first checks `_page_host(page) == expected_host()` — wrong host ⇒ not logged in.

**Visibility uses `Element.checkVisibility()`** when the browser has it, falling back to a manual `getComputedStyle(...).display === 'none'` parent walk. The old `offsetParent` trick is **wrong** for fixed-position ancestors — do not regress to it.

`expected_host()` parses the *effective* URL's hostname (honoring a Settings-tab custom URL override), NOT the built-in `TSMIS_HOST`. `_page_host(page)` parses `page.url`'s hostname — **substring checks against `page.url` are wrong**, because the portal's authorize URL carries the app host inside its `redirect_uri` parameter.

Diagnostics: `_AUTH_DIAG_JS` snapshots every signal ("visible/<display>" | "hidden/<display>" | "absent") plus `document.title` and `[CONFIG.env, CONFIG.src]`. `require_signed_in(page, message)` raises `AuthError(message)` after `dump_auth_failure` writes a screenshot + HTML to `FAILURES_DIR` (stem `auth_fail`) and logs the signal snapshot — so a failed gate is diagnosable from one run.

---

## 3. `navigate_with_auth` — the sign-in loop

`navigate_with_auth(page, *, budget_s=60)` opens the page and sees the sign-in through. Default 60-second budget — the quiet background active-env check (§4a) passes a shorter `budget_s` (~20s) so a managed PC's silent SSO still completes but an unreachable machine fails fast instead of hanging. Every state change is breadcrumbed to the log (`auth: +Ns <msg>`, change-only via the `note()` helper).

Flow:

1. `page.goto(get_url())`. A failure to open at all raises **`SiteUnreachableError`** ("check the network / VPN connection") — a `PreflightError` subclass.
2. Loop until the deadline:
   - **If `is_logged_in(page)`:** if `_site_params_ok(page)` OR we already reloaded for params → `note("signed in")`, break. Otherwise (signed in on the *wrong* data source / env) → set `reloaded_for_params=True`, `page.goto(url)` again, continue. The reload destroys the in-memory token, so the loop must sign in again — the app re-stores our env/src via its own `sessionStorage` handoff (`login()` stashes env/src before the redirect; config.js lets URL params win on reload).
   - Click the app's own (currently unused) signed-out button `Sign In with ArcGIS` if visible.
   - On the **portal sign-in page**: drive the SAML authorize URL *directly* — `page.goto(f"{idp_url}?oauth_state={quote(state_val, safe='')}")` (the state value is URL-encoded via `urllib.parse.quote`) using the `Caltrans Azure AD` button's `data-url` (`idp_url`) and the page's `#oauth_state` input value — with a plain `.click()` as fallback. Capped at 3 IdP drives (`idp_drives < 3`).
   - Breadcrumb when parked off-site (host != `expected_host()`).
   - `page.wait_for_timeout(1000)` per iteration.
3. After the loop: one final `is_logged_in` + a structured log line (`signed_in`, `idp_drives`, `reloaded_for_params`, `elapsed`, redacted `url`). If not signed in, log the signal snapshot.

### The CONFIG lexical-global trap (`_CONFIG_JS`, `_site_params_ok`)

`CONFIG` is a **top-level `const`** in the app's `config.js` — a lexical global, **NOT** a `window` property. It must be read by **bare identifier inside a try/catch**:

```js
() => { try { return [CONFIG.env || null, CONFIG.src || null]; } catch (e) { return null; } }
```

Reading `window.CONFIG` always yields `undefined`. Acting on that once caused **every successful sign-in to be reloaded away** (`_site_params_ok` thought the env was wrong on every page).

`_site_params_ok(page)` returns **True on "unknown"** (CONFIG unreadable, or `got` falsy) — callers must NEVER reload on unknown, because a reload destroys the memory-only token and forces a whole new sign-in. It returns False only when CONFIG reports a concrete env/src that differs from `get_site()`'s `[want_env, want_src]`.

The wrong-env/src reload is allowed **at most once** (`reloaded_for_params`), and only inside the loop — never as a post-success recheck.

---

## 4. The layered sign-in strategy

**v0.17.0 split the two jobs apart.** Silent **Edge one-click** is no longer part of
the **Sign in** button — it's proven quietly by the **background active-env check**
(§4a). The button (`gui_worker_env.LoginWorker.run`) now does one thing: open a HEADED
window so the user completes SSO+MFA and a **portable** session is saved (what fast
mode needs, what normal exports restore). It opens the **chosen Chromium-class**
browser — the **Settings ▸ Export browser** pick (`get_preferred_channel()` /
`TSMIS_BROWSER_CHANNEL`), **Chrome-first by default**; Edge is the implicit one-click
path + ultimate fallback, never a user-pickable export browser. See
[build-and-release.md](build-and-release.md) for channel resolution.

| Order | Path (the button) | Code | Notes |
|---|---|---|---|
| 1 | **Chosen Chromium-class, headed** (Chrome first by default, else Built-in Chromium) | the `for ch in order` loop in `LoginWorker.run` | Captures the portable saved login via `_run_login_in_browser`. |
| 2 | **Persistent-profile Edge recapture** (Edge-only PCs) | `_try_edge_persistent_login` → `launch_edge_login_context` + CDP/profile recapture | The managed-Edge fix (§5); the capture is portability-validated, else **device mode** (`login_device_ok`, no file saved). |

The **console flow** (`login.py` `_run_login`) mirrors that headed order but — having
**no background worker** — still tries **silent device sign-in first**
(`try_device_sso_login`) when no explicit pick is set, before the headed window.

### 4a. Automatic checks and foreground work

On launch or a change of source, environment or address, the app checks the
selected pair when it has a usable file or a previously used Edge profile.
The optional six-environment checks after sign-in and startup use the same
background worker. One browser visits the selected pair first. It can continue
through the other five in that order of priority. A sign-in challenge stops the
scan to avoid repeating prompts. Disabled report types do not count as missing.
An automatic check reads the report list and can return `listed`. It never
enters the slower form selection, county-data wait or diagnostic dump. The
manual scan tests the form as well. Both distinguish unconfirmed targets.

- `ActiveEnvCheckWorker` owns a thread-local target and a private cancellation
  event. It never takes or releases a foreground task. A newer selection
  supersedes earlier checks. Messages must match the current sequence.
- A comparison or consolidation can continue alongside the check. An export,
  sign-in or other browser job starts on the first request and interrupts it.
  A check restoring a file has an independent browser. If Edge's persistent
  profile is in use, a background thread waits for it to close before launching
  the accepted job. Stop still works during this handoff. Failure to close
  within 45 seconds ends the job with guidance. No bridge thread waits.
- Short checks use a 20-second sign-in loop, a shorter navigation wait and
  cancellation polling. A timeout is inconclusive. Keep the saved file.
- **Check saved sign-in** and **Check Edge sign-in** test the named method
  independently. A saved-file check cannot silently open the shared profile.
  The explicit **Check all environments** action in Settings is still a
  cancellable foreground job. It can use up to three isolated saved sessions
  or one Edge profile.

### Silent device sign-in (`try_device_sso_login` / `open_edge_device_context`)

Reopens the app-owned **persistent Edge sign-in profile** (`EDGE_LOGIN_PROFILE_DIR`) headless and clicks "Caltrans Azure AD" (inside `navigate_with_auth`). **The one-click Windows sign-in lives in that profile** — a fresh cookie-free Edge context does NOT get it, and Chrome never does (manual credentials).

- A headed Edge sign-in can prime the profile. Use **Check Edge sign-in** to test whether this PC can sign in silently.
- Each known profile dir is tried in turn (`_known_edge_profile_names` — `Default` + any `Profile N`; managed Edge may have moved the session into a work profile).
- The profile can be open in **ONE browser at a time** — the classic failure here is "profile already in use." Callers must not hold two of these concurrently.
- `open_edge_device_context` returns `(ctx, page)` with the context left **OPEN**; `ctx.close()` shuts the whole persistent browser down. It raises `AuthError` (listing the profiles tried) when nothing signs in.

### Edge recapture + CDP (`launch_edge_login_context`, `capture_edge_login_state_over_cdp`, `capture_edge_login_state_from_profiles`)

When the silent path doesn't yield a portable session and the user signs in headed via Edge, the session is captured **three ways in order** (managed Edge may abandon Playwright's profile when it switches into a work profile mid-login):

1. **From the live context** — `capture_storage_state_if_logged_in(ctx)` if a still-open page is signed in.
2. **Optional CDP re-attach** — the normal GUI launch leaves CDP off. Without a local endpoint the helper returns immediately.
3. **Reopen the profile tree headless** — `capture_edge_login_state_from_profiles` relaunches each known persistent profile headless and reads the session off disk.

Full managed-Edge field story (the relaunch-into-work-profile `TargetClosedError`, what did NOT help) → [lessons.md](lessons.md).

### Portability validation — PRT/wia rejection (`storage_state_is_portable`)

**Every capture must pass the same eligibility checks as a saved session.**
An empty or expired capture cannot overwrite a usable file. Cancellation during
the Windows permission step also keeps the prior file.
**Edge captures have a further portability check.** The state is restored into a *fresh headless context* and must actually log in — exactly as the engine will use it.

Managed Edge work profiles can sign in via the **Windows device broker (PRT)**: `amr: ["wia"]`, an `ESTSAUTH` stub with no payload. Such cookies *look* captured but can't log in anywhere else. A capture that fails the round-trip is **rejected** with a clear message, and the flow falls back to another browser instead of saving a dud auth file. The check errs conservatively: any exception ⇒ "NOT portable."

### Chrome fallback & save-only-on-real-login

The auth file is written **only after a real login is detected** (`is_logged_in` on any open page — SSO can land the signed-in page in a popup/new tab, so all pages are checked). On any non-save outcome no file is written, so a prior valid session is preserved.

---

## 5. The managed-Caltrans-Edge resolution (v0.5.0)

Managed Edge relaunches itself into the work profile mid-Azure-AD-login, killing the Playwright window (`TargetClosedError` on `storage_state`). This is Edge's org-managed behavior, zero interaction from us. **Resolved two ways:**

1. **Persistent-profile Edge recapture** (`login.py` / `LoginWorker`) — the three-step capture chain above.
2. **Built-in Chromium** (preferred when present) — unmanaged, so org policy can't touch the sign-in window at all. Ships in the `-with-browser` release variant and is downloaded by the `.bat` setup.

Historical dead-ends (do not re-try without reason): removing mid-login polling, `--edge-skip-compat-layer-relaunch`, and InPrivate did NOT help; v0.4.2's "default sign-in to Chrome" regressed Chrome too and was rolled back. Full narrative → [lessons.md](lessons.md).

---

## 6. Export sign-in and recovery

The GUI tries a usable saved file first. Otherwise `new_authed_browser`
uses the app's persistent Edge profile with the Windows work account. Edge
runs one browser. Fast mode uses isolated contexts restored from a saved
file. A device-only interactive sign-in does not prove silent reuse. The next
successful automatic check or export supplies that proof.

If the initial saved sign-in fails **before route work**, `ExportWorker`
remembers the rejected file revision and exact site address in this process,
keeps the file and retries the same report group once with Edge. This includes
paired Excel/PDF runs and fast mode. Live source and environment checks apply to
the initial page, fast workers and recovery. An explicit access denial, a wrong
target, an unreachable site or an error during route work does not trigger that
retry. Existing mid-run recovery remains with the export engine.

If neither method works, choose **Sign in**, complete any prompts and click
**I've signed in** on reaching the report page. Re-run the same selection.
**Forget saved sign-in** in Settings removes only the portable file. A GUI check
never deletes it. The legacy console entry points have their own sign-in flow.

## 7. Local Network Access pre-grant (`_LNA_ARGS`, `_new_app_context`)

The TSMIS page pulls report data from an **intranet host**. Chromium's Local Network Access checks would block that behind an "allow this site to access devices on your local network?" prompt **no one can answer headless** — and while it sits unanswered the signed-in UI never appears, so a completed login is never detected.

- Every automated context launches with `_LNA_ARGS` (`--disable-features=LocalNetworkAccessChecksWarnings`, `--enable-features=LocalNetworkAccessChecks`) and `_new_app_context` pre-grants `permissions=["local-network-access"]` (falling back without the kwarg for browsers that don't know the name). This covers engine contexts, device sign-in, and the portability probe.
- **The headed sign-in windows need it too** — `LOGIN_BROWSER_ARGS` (= `_LNA_ARGS`) + `new_login_context`, used by `login.py` and `gui_worker.LoginWorker`. Without the grant, Chrome re-prompts on **every** sign-in and the unanswered prompt blocks the signed-in UI, so the login is never detected and no session is saved (field bug, fixed v0.8.0; managed Edge avoided it via enterprise policy, which is why only Chrome showed it). The persistent-profile Edge flow has carried it since v0.5.

---

## 8. Token-in-log redaction (`page_url_for_display`)

The OAuth access token rides in the URL **fragment**. `page_url_for_display(page)` strips the fragment (`urlsplit(page.url)._replace(fragment="").geturl()`) so the token can never reach the screen, a log line, or a failure dump.

- `auth_state(page)` — the diagnostics snapshot feeding both `navigate_with_auth`'s logs and `dump_auth_failure` — takes its `url` through `page_url_for_display`. The Verify-env and Preview modals (`maybe_screenshot`) likewise display the redacted URL.
- **Origin of the fix:** the v0.10.4 audit flagged `AUTH-TOKEN-IN-LOG-BUNDLE` as a candidate P0 — `auth_state()` logged the raw `page.url` and the support bundle zips `tsmis.log*`. Source verification (2026-06-15) downgraded it to ~P2/P3: the SPA `history.replaceState`s the hash away synchronously on load (in the TSMIS site's own `shared.js`, ~line 544 at audit time — **off-repo**, not in this codebase), so success-path logs are clean and only a sub-second failure-dump race could ever leak. The fix is to route every `auth_state`/URL log through `page_url_for_display`, which the current code does. (`AUTH-WRONG-ENV-SILENT-SUCCESS` was likewise downgraded P1→P3: reload reliably lands on the right env because URL params win in config.js and `login()` stashes env/src to sessionStorage before redirect.) Full audit context → [it-and-security.md](it-and-security.md).

---

## 9. Reading the sign-in status

The title bar opens the details for the current selection. The export summary
shows both methods side by side. **Setup ready** refers to installed browsers,
report tools and folder access. It does not indicate that TSMIS accepted a session.

| Status | Meaning and next step |
|---|---|
| None | No saved session. Export can try Edge with one browser. |
| Saved | A usable storage file exists. Its age describes when it was saved. Check it for live access. |
| Verified | A check or export reached the signed-in page for this selection. The time is the last success. Access can expire later. |
| Expired | All cookies have a known elapsed expiry and no other stored origin data can keep the session alive. Renew it with **Sign in**. |
| Unreadable | The file is damaged, empty or unusable. Save a new session. |
| Needs sign-in / Sign in again | A check did not complete or the site rejected the file. MFA or expiration is possible. |
| Not checked / Signed in manually | Silent Edge access has yet to be proved. Choose **Check Edge sign-in**. |
| Offline | Check connectivity or VPN. The file stays in place. |
| Access denied / Wrong site | Check account permissions or the selected site's address. |
| Checking | Start work immediately. A local comparison needs no TSMIS access. |

`_login_states()` supplies local eligibility, file age, the last outcome and
check time for each method. It never returns cookie values or page contents.
Switching targets clears live proof. The latest check is advisory and a new
export still verifies its own target. See `build/check_signin_readiness.py`.

## 10. Key symbols quick reference

| Symbol | File | Role |
|---|---|---|
| `navigate_with_auth` | auth_nav.py | open page + drive the OAuth/SAML sign-in loop |
| `_CONFIG_JS` / `_site_params_ok` | auth_nav.py | read CONFIG by bare identifier; wrong-env detection |
| `_SIGNED_IN_JS` / `is_logged_in` | auth_nav.py | post-auth UI signal detection (`checkVisibility`) |
| `try_device_sso_login` / `open_edge_device_context` | edge_device.py | silent device sign-in via persistent Edge profile |
| `launch_edge_login_context` / `capture_edge_login_state_over_cdp` / `capture_edge_login_state_from_profiles` | edge_device.py | headed Edge recapture (live → CDP → disk) |
| `storage_state_is_portable` | edge_device.py | PRT/wia device-bound capture rejection |
| `new_authed_browser` | session.py | engine browser: saved session OR device mode |
| `_LNA_ARGS` / `_new_app_context` / `LOGIN_BROWSER_ARGS` / `new_login_context` | browser_channels.py | Local Network Access pre-grant (automated + headed) |
| `page_url_for_display` / `auth_state` / `dump_auth_failure` | auth_nav.py | token redaction + failure diagnostics |
| `require_valid_auth` / `has_valid_auth` / `clear_auth` / `save_auth_state` | auth_nav.py | auth-file shape validation + lifecycle |
| `_run_login` / `_login_with_browser` | login.py | console headed login (keeps silent-first; no background worker) |
| `LoginWorker` (`_run_login_in_browser`, `_try_edge_persistent_login`, `_any_logged_in`) | gui_worker_env.py | GUI headed portable-capture (chosen Chromium first, Edge recapture fallback); "no open tabs" = window-closed signal |
| `ActiveEnvCheckWorker` / `EnvScanWorker.check_one` | gui_worker_env.py | the background selected-site or six-site check (§4a) — proves one-click + refreshes report flags |
| `_login_states` / `_device_ok` / `_maybe_active_env_check` / `_export_browser_view` | gui_api.py | the two title-bar chips, the background-check trigger/gating, the export-browser indicator |

**The "no open tabs" rule (`LoginWorker`):** the reliable "user closed the window" signal is that **no tabs remain open** in the context (the SSO flow always keeps ≥1 tab), with a long all-calls-failing streak (`blips >= 20`, ~6 s) as a backstop. It does NOT treat the original page closing, a connection blip, or a single transient `ctx.cookies()` error as "closed" — that caused a false "cancelled" that slammed the window shut the instant a password went through.
