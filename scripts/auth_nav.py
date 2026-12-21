"""Page sign-in detection + navigation + the auth-file lifecycle (P8b — L2).

Extracted verbatim from common.py: navigating an already-launched page to the
selected TSMIS site with the saved session, detecting the signed-in state, the
fail-closed site/param backstops, the auth-diagnostic dump, and the at-rest
session-file lifecycle (save/validate/clear, owner-only ACL). Given a page; it
does not launch a browser. `page_url_for_display` lives here with its sole caller
`auth_state` (the plan's §E left it unplaced; homing it here keeps report_nav a
one-way dependent of auth_nav, so the layering stays acyclic). common.py
re-exports the public names.

Console-free; the `"tsmis.auth"` logger name is preserved.
"""
import json
import logging
import os
import subprocess
import tempfile
import time
from urllib.parse import quote, urlsplit

from paths import AUTH, FAILURES_DIR
from errors import AccessDeniedError, AuthError, SiteUnreachableError, WrongSiteError
from site_target import combo_url, expected_host, get_site, get_url

log = logging.getLogger("tsmis.auth")


def clear_auth():
    """Delete the stale auth file. Returns True if a file was removed."""
    if AUTH.exists():
        try:
            AUTH.unlink()
            log.info("auth: stale session file deleted (%s)", AUTH)
            return True
        except OSError as e:
            log.warning("auth: could not delete stale session file %s: %s", AUTH, e)
            return False
    return False


# A failed saved sign-in must not destroy a file that may work on another
# site. Remember only the failed file revision and target for this process.
# Saving a new session replaces the file, so it is always tried afresh.
_rejected_logins = {}


def _revision():
    try:
        info = AUTH.stat()
        return (info.st_ino, info.st_mtime_ns, info.st_size)
    except OSError:  # silent-ok: a missing session file is the ordinary first run
        return None


def _target(site=None):
    selected = site or get_site()
    return (*selected, combo_url(*selected))


def reject_saved_signin():
    revision = _revision()
    if revision is not None:
        _rejected_logins[_target()] = revision


def _usable_cookie(c):
    """Validate storage-state fields before Playwright consumes the file."""
    return (isinstance(c, dict)
            and all(isinstance(c.get(k), str) for k in ("name", "value", "domain", "path"))
            and bool(c["domain"]) and bool(c["path"])
            and type(c.get("expires")) in (float, int)
            and (c["expires"] == -1 or 0 <= c["expires"] < float("inf"))
            and c.get("sameSite", "None") in ("Strict", "Lax", "None")
            and all(isinstance(c.get(k, False), bool) for k in ("httpOnly", "secure")))


def _usable_origin(origin):
    if not isinstance(origin, dict) or not isinstance(origin.get("origin"), str):
        return False
    storage = origin.get("localStorage")
    return (bool(origin["origin"]) and isinstance(storage, list)
            and isinstance(origin.get("indexedDB", []), list)
            and all(isinstance(item, dict) and isinstance(item.get("name"), str)
                    and isinstance(item.get("value"), str) for item in storage))


def saved_login_status(site=None):
    """Local eligibility only. Only an actual sign-in can prove live access."""
    revision = _revision()
    if revision is None:
        return "missing"
    if _rejected_logins and _rejected_logins.get(_target(site)) == revision:
        return "rejected"
    try:
        with open(AUTH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (ValueError, OSError, RecursionError) as exc:
        log.warning("saved sign-in could not be read (%s)", type(exc).__name__)
        return "unreadable"
    return _storage_status(data)


def _storage_status(data):
    """Use the same eligibility test before saving and restoring a capture."""
    if not isinstance(data, dict):
        return "unreadable"
    cookies, origins = data.get("cookies"), data.get("origins")
    if (not isinstance(cookies, list) or not all(map(_usable_cookie, cookies))
            or not isinstance(origins, list) or not all(map(_usable_origin, origins))):
        return "unreadable"
    # Session cookies have no fixed expiry (-1). An origin can carry its
    # own state. Never infer expiry from file age or one stale cookie.
    if not any(o["localStorage"] or o.get("indexedDB") for o in origins):
        if not cookies:
            return "unreadable"
        now = time.time()
        if all(0 <= c["expires"] <= now for c in cookies):
            return "expired"
    return "saved"


def require_valid_auth():
    """Raise AuthError if the saved session is missing, corrupt, or not shaped
    like a Playwright storage_state.

    Validating the SHAPE here (not just "is it JSON") matters: a valid-JSON file
    that isn't a real storage_state would otherwise blow up later inside
    `browser.new_context(storage_state=...)` as a raw, un-handled error (a
    traceback in the console flow). Catching it here turns it into a clean
    AuthError the drivers already know how to surface + guide a re-login for.
    """
    status = saved_login_status()
    if status != "saved":
        raise AuthError({
            "missing": "No saved session file found.",
            "unreadable": "The saved sign-in could not be read.",
            "expired": "The saved sign-in has expired.",
            "rejected": "The saved sign-in did not work on this site.",
        }[status])


def has_valid_auth():
    """True if a usable saved session file exists (require_valid_auth passes)."""
    try:
        require_valid_auth()
        return True
    except AuthError:
        return False


def _icacls_for_current_user():
    """Return the system icacls and process token SID without a name lookup."""
    import ctypes
    from ctypes import wintypes as w

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    advapi = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel.GetCurrentProcess.restype = w.HANDLE
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.GetSystemDirectoryW.argtypes = [w.LPWSTR, w.UINT]
    kernel.GetSystemDirectoryW.restype = w.UINT
    kernel.LocalFree.argtypes = [w.LPVOID]
    kernel.LocalFree.restype = w.LPVOID
    advapi.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
    advapi.GetTokenInformation.argtypes = [w.HANDLE, w.DWORD, w.LPVOID, w.DWORD, w.LPDWORD]
    advapi.ConvertSidToStringSidW.argtypes = [w.LPVOID, ctypes.POINTER(w.LPWSTR)]

    system = ctypes.create_unicode_buffer(w.MAX_PATH)
    if not 0 < kernel.GetSystemDirectoryW(system, len(system)) < len(system):
        raise ctypes.WinError(ctypes.get_last_error())
    token = w.HANDLE()
    TOKEN_QUERY = 0x0008
    if not advapi.OpenProcessToken(kernel.GetCurrentProcess(), TOKEN_QUERY, ctypes.byref(token)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        # TokenUser (1) returns TOKEN_USER, whose first field is the SID pointer.
        size = w.DWORD()
        advapi.GetTokenInformation(token, 1, None, 0, ctypes.byref(size))
        if not size.value:
            raise ctypes.WinError(ctypes.get_last_error())
        user = ctypes.create_string_buffer(size.value)
        if not advapi.GetTokenInformation(token, 1, user, len(user), ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        sid = w.LPWSTR()
        if not advapi.ConvertSidToStringSidW(w.LPVOID.from_buffer(user), ctypes.byref(sid)):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            return os.path.join(system.value, "icacls.exe"), sid.value
        finally:
            kernel.LocalFree(sid)
    finally:
        kernel.CloseHandle(token)


def _restrict_to_owner(path, *, directory=False):
    """Best-effort ACL for a newly created sign-in file or Edge profile.

    icacls accepts a numeric SID prefixed by '*'. Use the running account
    directly, including on Azure AD PCs where a bare username can resolve to
    the wrong account. Never use an environment variable as the principal.
    """
    if os.name != "nt":
        return
    try:
        exe, sid = _icacls_for_current_user()
        access = "(OI)(CI)F" if directory else "F"
        cp = subprocess.run(
            [exe, str(path), "/inheritance:r", "/grant:r", f"*{sid}:{access}"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=10, text=True, errors="replace", creationflags=subprocess.CREATE_NO_WINDOW,
            check=False)
    except (OSError, subprocess.SubprocessError, AttributeError, ValueError) as exc:
        # A process timeout includes the command and SID in its text.
        log.info("auth: ACL tighten skipped (%s, Windows error %s)",
                 type(exc).__name__, getattr(exc, "winerror", None))
        return
    if cp.returncode:
        first = next((ln.strip() for ln in (cp.stdout or "").splitlines() if ln.strip()), "")
        first = first.replace(sid, "<user>")
        log.info("auth: ACL tighten reported a non-zero icacls result (rc=%s)%s",
                 cp.returncode, f": {first}" if first else "")


def save_auth_state(state, *, should_cancel=None):
    """Atomically save a Playwright storage_state beside the current session.

    Try to restrict the empty temporary file before writing any cookies.
    A failed write or replace preserves the previous session. The file is
    plaintext JSON and excluded from diagnostics (docs/it-and-security.md).
    """
    if _storage_status(state) != "saved":
        raise AuthError("The browser did not provide a reusable session. Any previous sign-in "
                        "has been kept. Try automatic Edge sign-in or sign in again.")
    AUTH.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=AUTH.parent,
                                         suffix=".tmp", delete=False) as f:
            tmp = f.name
            _restrict_to_owner(tmp)
            if should_cancel and should_cancel():
                return False
            json.dump(state, f)
        if should_cancel and should_cancel():
            return False
        os.replace(tmp, AUTH)
        tmp = None
        _rejected_logins.clear()
    finally:
        if tmp is not None:
            try:
                os.unlink(tmp)
            except OSError as exc:
                log.warning("auth: could not clean up incomplete session file (%s)", exc)
    try:
        log.info("auth: session saved -> %s (%d cookies, %d origins)",
                 AUTH, len(state.get("cookies", [])), len(state.get("origins", [])))
    except Exception:
        log.info("auth: session saved -> %s", AUTH)
    return True


def _auth_file_age_hours():
    """Age of the saved session file in hours, or None when unavailable."""
    try:
        return (time.time() - AUTH.stat().st_mtime) / 3600
    except OSError:
        return None


def _page_host(page):
    """Hostname of the page's current URL ('' when unavailable). Substring
    checks against page.url are WRONG here: the portal's authorize URL carries
    the app host inside its redirect_uri parameter."""
    try:
        return urlsplit(page.url).hostname or ""
    except Exception:
        return ""


# CONFIG is a top-level `const` in the app's config.js -- a lexical global, NOT
# a window property -- so it must be read by bare identifier inside try/catch.
# (Reading window.CONFIG always yields undefined; acting on that once caused
# every successful sign-in to be reloaded away.)
_CONFIG_JS = "() => { try { return [CONFIG.env || null, CONFIG.src || null]; } catch (e) { return null; } }"


def _site_params_ok(page):
    """True when the app is running the selected data source / environment --
    or when that can't be determined. Callers must NEVER reload on 'unknown':
    the app's token lives only in page memory, so a reload destroys the session
    and forces a whole new sign-in round-trip."""
    try:
        got = page.evaluate(_CONFIG_JS)
    except Exception as e:
        log.info("auth: site-params check unavailable (%s); treating as OK",
                 type(e).__name__)
        return True
    if not got:
        return True
    want_src, want_env = get_site()
    if got != [want_env, want_src]:
        log.info("auth: app is running env=%s src=%s but env=%s src=%s was "
                 "selected", got[0], got[1], want_env, want_src)
        return False
    return True


def navigate_with_auth(page, *, budget_s=60, should_cancel=None):
    """Open the TSMIS page and see the sign-in through.

    `budget_s` caps the sign-in loop (default 60s). The quiet background
    active-env check passes a shorter budget so a managed PC's silent SSO still
    completes but an unreachable machine fails fast instead of hanging.

    `should_cancel` (optional) is polled once per ~1s pass; when it returns True
    the sign-in loop stops early so a user Stop/Cancel doesn't have to wait out
    the whole budget (the caller sees not-signed-in and handles the cancel). It
    defaults to None — existing callers are unchanged.

    The app NEVER shows a signed-out page: with no token it immediately
    redirects itself into the portal OAuth flow (same tab). The portal keeps
    NO session cookie, so each round-trip needs the IdP hop; we drive it
    directly off the sign-in page's own data (the SAML authorize URL on the
    IdP button + the page's oauth_state), with a plain click as fallback. With
    a live Azure session (saved cookies, Kerberos, or Windows device auth in
    the Edge profile) the rest completes silently and the app comes back
    signed in -- the token in the URL hash, kept only in page memory. Because
    a reload destroys that token, the wrong-site check runs INSIDE the loop
    (at most one corrective reload, then a fresh sign-in pass) and never after
    success. Every state change is breadcrumbed to the log.
    """
    url = get_url()
    log.info("auth: navigate start -> %s", url)
    # A short advisory probe should not hold the persistent profile waiting
    # for images or a third-party subresource to finish loading. The normal
    # sign-in loop below still waits for actual, signed-in application state.
    short = budget_s < 60 and should_cancel is not None
    options = {"wait_until": "commit", "timeout": 8000} if short else {}
    if should_cancel and should_cancel():
        return
    try:
        page.goto(url, **options)
    except Exception as e:
        if should_cancel and should_cancel():
            return
        reason = str(e).splitlines()[0] if str(e) else type(e).__name__
        log.warning("auth: could not open %s: %s", url, reason)
        raise SiteUnreachableError(
            f"The TSMIS site could not be reached ({reason}). Check the "
            "network / VPN connection, then try again."
        ) from e
    start = time.monotonic()
    deadline = start + budget_s
    idp_drives = 0
    reloaded_for_params = False
    last_note = None

    def note(msg):
        nonlocal last_note
        if msg != last_note:               # breadcrumb state CHANGES only
            log.info("auth: +%ds %s", int(time.monotonic() - start), msg)
            last_note = msg

    while time.monotonic() < deadline:
        if should_cancel is not None and should_cancel():
            note("cancel requested — stopping sign-in")
            return
        try:
            if is_logged_in(page):
                if _site_params_ok(page) or reloaded_for_params:
                    note("signed in")
                    break
                # Signed in, but on the wrong data source / environment:
                # reload with the right parameters ONCE. The reload destroys
                # the in-memory token, so keep looping to sign in again (the
                # app re-stores our env/src via its own sessionStorage handoff).
                reloaded_for_params = True
                note("signed in on wrong site params; reloading with target URL")
                page.goto(url, **options)
                continue
        except Exception as e:
            note(f"signed-in check error: {type(e).__name__}")
        # The app's own (currently unused) signed-out screen.
        try:
            btn = page.get_by_role("button", name="Sign In with ArcGIS")
            if btn.count() > 0 and btn.first.is_visible():
                note("clicking 'Sign In with ArcGIS'")
                btn.first.click(timeout=2000)
        except Exception as e:
            note(f"arcgis-click step error: {type(e).__name__}")
        # The portal sign-in page.
        try:
            idp = page.get_by_text("Caltrans Azure AD")
            if idp.count() > 0 and idp.first.is_visible():
                if idp_drives < 3:
                    idp_drives += 1
                    idp_url = idp.first.get_attribute("data-url")
                    state_loc = page.locator("#oauth_state")
                    state_val = (state_loc.input_value(timeout=1000)
                                 if state_loc.count() > 0 else None)
                    if idp_url and state_val:
                        note(f"portal sign-in page; driving SAML authorize "
                             f"(attempt {idp_drives})")
                        page.goto(f"{idp_url}?oauth_state={quote(state_val, safe='')}", **options)
                    else:
                        note(f"portal sign-in page; clicking IdP button "
                             f"(attempt {idp_drives})")
                        idp.first.click(timeout=2000)
                else:
                    note("portal sign-in page keeps returning; waiting")
        except Exception as e:
            note(f"idp step error: {type(e).__name__}")
        # Off-site breadcrumb (e.g. parked at an Azure interactive page).
        try:
            host = _page_host(page)
            if host and host != expected_host():
                note(f"waiting at {host} ({page.title()!r})")
        except Exception:  # silent-ok: a best-effort breadcrumb; the sign-in loop itself reports
            pass
        try:
            page.wait_for_timeout(250 if budget_s < 60 and should_cancel else 1000)
        except Exception as e:
            note(f"wait aborted: {type(e).__name__}")
            break
    if should_cancel is not None and should_cancel():
        return
    if not short:
        page.wait_for_timeout(1000)
    signed = is_logged_in(page)
    log.info("auth: navigate done signed_in=%s idp_drives=%d reloaded_for_params=%s "
             "elapsed=%ds url=%s", signed, idp_drives, reloaded_for_params,
             int(time.monotonic() - start), auth_state(page).get("url"))
    if not signed:
        log.info("auth: signals after navigate: %s", auth_state(page).get("signals"))
        log.info("auth: not signed in — %s", classify_signin_stall(page))


# Common Microsoft / Azure AD interactive sign-in hosts. When a headless silent
# navigate ends parked here, the saved device session has expired or Conditional
# Access / MFA is demanding interactive auth — NOT a site or network fault.
_IDP_HOSTS = ("login.microsoftonline.com", "login.microsoft.com",
              "login.windows.net", "adfs")


def classify_signin_stall(page):
    """A one-line, human diagnosis of WHY a not-signed-in navigate stalled, so one
    uploaded log distinguishes the common causes instead of leaving a raw signals
    dump to interpret (M1-E/G2). Also drives the Edge sign-in chip's message.
    Returns a short string; never raises."""
    try:
        host = (_page_host(page) or "").lower()
        title = (page.title() or "")
    except Exception:  # silent-ok: the classification is a best-effort diagnostic
        return "could not read the stalled page"
    if any(h in host for h in _IDP_HOSTS) or "sign in to your account" in title.lower():
        return ("stalled at the Microsoft sign-in page — the saved device session "
                "expired or Conditional Access/MFA is prompting for interactive "
                "sign-in; use “Retry Edge sign-in” to refresh it")
    if host and host != expected_host():
        return (f"stalled off-site at {host} — not the TSMIS host; "
                "check VPN / network reachability")
    return ("on the TSMIS host but not signed in — the signals snapshot above says "
            "which (accessDenied = not in the TSMIS group; all-absent = possible "
            "page change)")


# Signed-in detection for the report page. The page ships its whole form
# (#customReport included) in the static HTML even when signed out, and the
# unauthenticated state is "you get redirected away" rather than any visible
# prompt — so the trustworthy signals are the app's post-auth UI: setAuthUI(true)
# shows #modeSelector (immediately for ARS; for SSOR after the TSMIS_HI group
# check passes), and the later stages show #controlsGrid / #generateRow /
# #appForm / #versionCtrl. ANY of those visible counts as signed in, while
# #accessDenied (authenticated but not in the TSMIS group) and #loginPrompt are
# definitive "not usable". Visibility uses Element.checkVisibility() when the
# browser has it — the offsetParent trick is wrong for fixed-position ancestors.
_SIGNED_IN_JS = """(() => {
  const visible = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return false;
    if (el.checkVisibility) return el.checkVisibility();
    let n = el;
    while (n && n.nodeType === 1) {
      if (getComputedStyle(n).display === 'none') return false;
      n = n.parentElement;
    }
    return true;
  };
  if (visible('#accessDenied') || visible('#loginPrompt')) return false;
  return ['#modeSelector', '#controlsGrid', '#generateRow', '#appForm', '#versionCtrl']
      .some(visible);
})()"""


def is_logged_in(page):
    """Quick check: are we on the report page in a usable, signed-in state?"""
    try:
        if _page_host(page) != expected_host():
            return False
        return bool(page.evaluate(_SIGNED_IN_JS))
    except Exception as e:
        # M1-E/G1: a DOM-eval error (e.g. the site renamed the signed-in markers)
        # used to read IDENTICALLY to a clean "not signed in". Record the class so a
        # log reader can tell them apart; the navigate-level snapshot has the detail.
        log.debug("auth: is_logged_in check errored (%s: %s)", type(e).__name__, e)
        return False


# Diagnostic snapshot of every sign-in signal, logged whenever a sign-in gate
# fails so the rotating log shows WHAT the page looked like — not just that it
# "didn't complete". Each entry is "visible/<computed display>" or "absent".
_AUTH_DIAG_JS = """(() => {
  const st = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return 'absent';
    const cs = getComputedStyle(el);
    const vis = el.checkVisibility ? el.checkVisibility() : cs.display !== 'none';
    return (vis ? 'visible' : 'hidden') + '/' + cs.display;
  };
  return {
    title: document.title,
    config: (() => { try { return [CONFIG.env, CONFIG.src]; } catch (e) { return null; } })(),
    modeSelector: st('#modeSelector'), accessDenied: st('#accessDenied'),
    loginPrompt: st('#loginPrompt'), controlsGrid: st('#controlsGrid'),
    generateRow: st('#generateRow'), appForm: st('#appForm'),
    versionCtrl: st('#versionCtrl'), customReport: st('#customReport'),
  };
})()"""


def auth_state(page):
    """Best-effort snapshot of the page's sign-in signals for diagnostics.

    The URL is taken through page_url_for_display so the access token (which
    rides in the URL fragment for the sub-second between the OAuth redirect
    committing and the SPA's history.replaceState strip) can never reach a log
    line or a failure dump -- this snapshot feeds both."""
    info = {}
    try:
        info["url"] = page_url_for_display(page) or "<unavailable>"
    except Exception:
        info["url"] = "<unavailable>"
    try:
        info["signals"] = page.evaluate(_AUTH_DIAG_JS)
    except Exception as e:
        info["signals"] = f"<unavailable: {type(e).__name__}>"
    return info


def dump_auth_failure(page, note, *, stem="auth_fail"):
    """Write a screenshot + page HTML to FAILURES_DIR and log the page's
    sign-in signals, so a failed gate can be diagnosed from one run (no
    back-and-forth for "what did the page look like?"). Best-effort."""
    log.warning("page gate failed (%s): %s", note, auth_state(page))
    try:
        FAILURES_DIR.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        page.screenshot(path=str(FAILURES_DIR / f"{stem}_{stamp}.png"),
                        full_page=True)
        (FAILURES_DIR / f"{stem}_{stamp}.html").write_text(
            page.content(), encoding="utf-8")
        log.warning("failure page captured to %s (%s_%s.*)",
                    FAILURES_DIR, stem, stamp)
    except Exception as e:
        log.warning("could not capture failure page: %s", e)


def require_signed_in(page, message):
    """Raise AuthError(message) unless the page is signed in — capturing full
    diagnostics (signal snapshot + screenshot + HTML) first when it isn't."""
    if is_logged_in(page):
        return
    signals = auth_state(page).get("signals")
    dump_auth_failure(page, message)
    if (isinstance(signals, dict)
            and str(signals.get("accessDenied", "")).startswith("visible")):
        raise AccessDeniedError("TSMIS denied access to this environment. Check your "
                             "access with the site administrator.")
    raise AuthError(message)


def require_site_params(page):
    """Export-path backstop: after sign-in, confirm the app is actually running
    the SELECTED data source / environment, and raise PreflightError if not.

    navigate_with_auth issues at most ONE corrective reload and then accepts the
    next signed-in page unconditionally (the in-memory token can't survive a
    second reload), so a site that ignores the env/src query params after the
    OAuth handoff could leave the app on the WRONG env while still signed in.
    Without this check, run_export derives the output folder name from get_site()
    and would write wrong-env data into a folder LABELED with the selected env
    and report success — which the cross-environment comparison would then trust.
    This mirrors the env-scan's wrong_site verdict
    (gui_worker.EnvScanWorker._check_one).

    No-ops when the running env/src can't be determined (_site_params_ok returns
    True on 'unknown'), so it never blocks a run it cannot positively refute.
    """
    if _site_params_ok(page):
        return
    want_src, want_env = get_site()
    try:
        got = page.evaluate(_CONFIG_JS) or []
    except Exception:
        got = []
    got_env, got_src = (list(got) + [None, None])[:2]
    dump_auth_failure(page, "preflight: wrong site env/src after sign-in",
                      stem="preflight_wrong_env")
    raise WrongSiteError(
        f"The site loaded the {got_src}-{got_env} data source / environment, "
        f"but {want_src}-{want_env} was selected, and re-checking the sign-in "
        "didn't switch it. Stopping before export so reports aren't saved under "
        "the wrong label — verify the selected data source / environment, then "
        "try again."
    )


def page_url_for_display(page):
    """The page's current address, safe to show in the UI: the URL fragment is
    stripped (the app's sign-in returns the access token in the hash — it must
    never reach the screen). Best-effort: "" when the page can't say."""
    try:
        return urlsplit(page.url)._replace(fragment="").geturl()
    except Exception:
        return ""
