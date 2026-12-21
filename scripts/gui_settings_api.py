"""GuiSettingsMixin — extracted verbatim from gui_api.GuiApi (S1 / ARC-02, v0.19.0):
settings get/set + maintenance (reset, validate, debug logging, evidence)
and the built-in Chromium download/delete flow.
Composition only — every `self._*` it touches lives on GuiApi.
"""
import logging
import secrets
import time
from pathlib import Path

import webview

import settings
import updater
from common import (BROWSER_CHANNELS, CHANNEL_LABELS, DATA_SOURCES,
                    DATA_SOURCE_LABELS, ENVIRONMENTS, ENVIRONMENT_LABELS,
                    clear_auth, default_site_url, dev_site_url, get_site,
                    has_valid_auth)
from exporter_parallel import MAX_WORKERS
from gui_endpoint import _api_method, _task_endpoint, pick_path
from gui_worker import (ChromiumWorker, ConsolidateWorker, ResetWorker,
                        ValidationWorker, measure_targets, reset_targets)
from logging_setup import active_log_file, set_debug_logging
from paths import (ARCGIS_LAYERS_ROOT, BUNDLED_BROWSERS_DIR, DATA_ROOT,
                   DOWNLOADED_BROWSERS_DIR, FAILURES_DIR, OUTPUT_ROOT,
                   TSN_LIBRARY_ROOT, is_frozen, list_output_days)
from version import __version__

log = logging.getLogger("tsmis.gui")
ui_log = logging.getLogger("tsmis.ui")


class GuiSettingsMixin:
    # ---- settings & maintenance -----------------------------------------------

    def _site_url_rows(self):
        """All six (src, env) combos with their effective / default URLs —
        the Settings tab's editable "site addresses" list."""
        overrides = settings.all_site_urls()
        rows = []
        for src in DATA_SOURCES:
            for env in ENVIRONMENTS:
                key = f"{src}-{env}"
                default = default_site_url(src, env)
                custom = overrides.get(key)
                rows.append({
                    "key": key, "source": src, "environment": env,
                    "label": f"{DATA_SOURCE_LABELS[src]} · {ENVIRONMENT_LABELS[env]}",
                    "default": default,
                    "url": custom or default,
                    "custom": bool(custom),
                })
        return rows

    _chromium_size_cache = None      # (downloaded, size_mb) — PRF-02; a full
                                     # rglob over ~10k browser files costs ~0.5 s,
                                     # and the answer only changes on download/
                                     # delete (ChromiumWorker invalidates it).

    def _chromium_state(self):
        """What the Settings tab's Built-in Chromium section shows."""
        bundled = bool(BUNDLED_BROWSERS_DIR and BUNDLED_BROWSERS_DIR.is_dir())
        downloaded = False
        size_mb = 0
        try:
            if DOWNLOADED_BROWSERS_DIR.is_dir():
                downloaded = any(DOWNLOADED_BROWSERS_DIR.glob("chromium-*"))
                if downloaded:
                    cached = type(self)._chromium_size_cache
                    if cached is not None and cached[0] == downloaded:
                        size_mb = cached[1]
                    else:
                        size_mb = round(sum(
                            f.stat().st_size
                            for f in DOWNLOADED_BROWSERS_DIR.rglob("*") if f.is_file()
                        ) / 1e6)
                        type(self)._chromium_size_cache = (downloaded, size_mb)
        except OSError as e:
            # best-effort sizing — the Settings panel still renders (downloaded may
            # read False / 0 MB); log so a recurring read failure is diagnosable (P7a).
            log.info("settings: couldn't inspect the downloaded Chromium (%s: %s)",
                     type(e).__name__, e)
        return {
            "bundled": bundled,
            "downloaded": downloaded,
            "downloaded_mb": size_mb,
            # whether THIS process can already use a Built-in Chromium
            # (channels are probed at startup; changes need a restart)
            "active": "chromium" in BROWSER_CHANNELS,
            "dir": str(DOWNLOADED_BROWSERS_DIR),
        }

    def _arcgis_layers_status(self):
        """What the Settings tab's paths list shows for the ArcGIS layer library:
        its folder and how many workbooks it holds (the library itself is managed
        on ArcGIS ▸ Layers). Best-effort — the line is informational, so a probe
        failure degrades to an empty listing rather than breaking the payload."""
        try:
            import arcgis_layers                # lazy: keeps get_settings cheap
            return arcgis_layers.status()
        except Exception as e:                  # noqa: BLE001
            log.info("settings: couldn't inspect the ArcGIS layer folder (%s: %s)",
                     type(e).__name__, e)
            return {"root": str(ARCGIS_LAYERS_ROOT), "count": 0, "files": []}

    @_api_method
    def get_settings(self):
        """Everything the Settings tab shows: the saved knobs plus read-only
        build/paths facts (so problems are diagnosable from the screen)."""
        auth_state = "saved login" if has_valid_auth() else (
            "automatic sign-in" if self._device_ok else "none")
        return {
            "values": settings.all_settings(),
            "defaults": dict(settings.DEFAULTS),
            "site_urls": self._site_url_rows(),
            "chromium": self._chromium_state(),
            # Which Chromium-class browser does exports/fast/login-capture. The
            # Settings control only matters when BOTH exist (else it's just info);
            # Edge is the implicit one-click path, never listed here.
            "export_browser": {
                "value": settings.get_export_browser() or "auto",
                "chrome_ok": self._checks.get("browser_chrome", {}).get("status") == "ok",
                "chromium_present": "chromium" in BROWSER_CHANNELS,
                "labels": {c: CHANNEL_LABELS[c] for c in ("chromium", "chrome")},
            },
            "tsn_library": self._tsn_library_status(),
            "tsn_library_root": str(TSN_LIBRARY_ROOT),   # the on-disk TSN home
            # The manually-stocked ArcGIS layer drop-zone (root + what's staged).
            # Nothing consumes these yet; Settings shows the path so the owner
            # can find where to put them. Never fails the payload.
            "arcgis_layers": self._arcgis_layers_status(),

            "meta": {
                "version": __version__,
                "build": "portable app" if is_frozen() else "development run",
                "variant": ("with built-in browser"
                            if "chromium" in BROWSER_CHANNELS else "system browser"),
                "data_root": str(DATA_ROOT),
                "output_root": str(OUTPUT_ROOT),
                "log_file": str(active_log_file()),
                "failures_dir": str(FAILURES_DIR),
                "auth_state": auth_state,
                "max_workers": MAX_WORKERS,
                # "ok" = writable packaged install (can self-update/revert);
                # "link" = read-only; "off" = dev run. Gates the Revert control.
                "update_support": updater.update_support()[0],
            },
        }

    @_api_method
    def set_site_url(self, source, environment, url):
        """Save (or clear, with an empty value) one environment's TSMIS
        address. Applies to the very next sign-in / export / verify — the
        stopgap for "the site moved before an app update shipped"."""
        if source not in DATA_SOURCES or environment not in ENVIRONMENTS:
            return {"error": "Choose a listed data source and environment."}
        url = (url or "").strip()
        if url == default_site_url(source, environment):
            url = ""
        with self._lock:
            if self._task:
                return {"error": "Finish the current task before changing addresses.",
                        "site_urls": self._site_url_rows()}
            try:
                settings.set_site_url(source, environment, url)
            except ValueError as e:
                return {"error": str(e), "site_urls": self._site_url_rows()}
            except OSError:
                return {"error": "Could not save the address. Check data folder permissions.",
                        "site_urls": self._site_url_rows()}
            self._env_access.pop(f"{source}-{environment}", None)
            current = (source, environment) == self._selected_site
            if current:
                self._site_changed()
            else:
                self._interrupt_check()
        label = f"{DATA_SOURCE_LABELS.get(source, source)} / " \
                f"{ENVIRONMENT_LABELS.get(environment, environment)}"
        if url:
            self._emit_log(f"Site address for {label} updated.")
        else:
            self._emit_log(f"Site address for {label} reset to the default.")
        self._push_state()
        if current:
            self._maybe_active_env_check("site_switch")
        return {"ok": True, "site_urls": self._site_url_rows()}

    @_api_method
    def apply_site_preset(self, preset):
        """Point ALL six site addresses at a preset in one click: 'dev' (the
        development host tsmis-dev.dot.ca.gov — where Intersection reports are
        available) or 'prod' (clear every override → the built-in production
        addresses). Returns the refreshed site-URL rows for the Settings list."""
        if preset not in ("dev", "prod"):
            return {"error": "Unknown site preset."}
        changes = {(src, env): dev_site_url(src, env) if preset == "dev" else ""
                   for src in DATA_SOURCES for env in ENVIRONMENTS}
        with self._lock:
            if self._task:
                return {"error": "Finish the current task before changing addresses.",
                        "site_urls": self._site_url_rows()}
            try:
                settings.set_site_urls(changes)
            except (ValueError, OSError) as exc:
                log.warning("site preset: could not save settings (%s)", type(exc).__name__)
                return {"error": "Addresses unchanged. Check data folder permissions.",
                        "site_urls": self._site_url_rows()}
            self._env_access.clear()
            self._site_changed()
        self._emit_log("All site addresses set to the "
                       + ("development site (tsmis-dev.dot.ca.gov), where reports "
                          "are released before they are approved for the main site."
                          if preset == "dev"
                          else "built-in main site (tsmis.dot.ca.gov)."))
        self._push_state()
        self._maybe_active_env_check("site_switch")
        return {"ok": True, "site_urls": self._site_url_rows()}

    # ---- Built-in Chromium download / delete -----------------------------------

    def _start_chromium(self, action, start_log):
        with self._lock:
            if self._task:
                return {"error": "A task is already running."}
            self._interrupt_check()
            self._coord.claim_direct("chromium")   # claim + bump epoch (gate already checked)
        self.cancel_event.clear()
        self._emit_log(start_log)
        self._set_dot("busy", "Working on the Built-in Chromium…")
        self._emit({"t": "run_started", "mode": "consolidate",
                    "label": ("Downloading the Built-in Chromium…"
                              if action == "download" else
                              "Removing the Built-in Chromium…")})
        self._push_state()
        self._start_browser_worker(ChromiumWorker(self._gated_queue(), action, self.cancel_event),
                                   exclusive=True)
        return {"ok": True}

    @_api_method
    def download_chromium(self):
        """Download the Built-in Chromium into the app's data folder (the
        same browser the with-browser variant ships; ~170 MB). Restart to
        select it — browsers are probed at startup."""
        if self._chromium_state()["downloaded"]:
            return {"error": "A downloaded Built-in Chromium is already here. "
                             "Remove it first to download it again."}
        ui_log.info("chromium: user started download")
        return self._start_chromium(
            "download", "Downloading the Built-in Chromium (~170 MB)…")

    @_api_method
    def delete_chromium(self):
        """Remove the DOWNLOADED Built-in Chromium (the with-browser bundle's
        own copy is part of the app and is never touched)."""
        if not self._chromium_state()["downloaded"]:
            return {"error": "There is no downloaded Built-in Chromium to remove."}
        ui_log.info("chromium: user started delete")
        return self._start_chromium(
            "delete", "Removing the downloaded Built-in Chromium…")

    def _on_chromium_done(self, payload):
        # PRF-02: a download/delete changed the browser tree — drop the size cache.
        type(self)._chromium_size_cache = None
        if payload.get("cancelled"):
            self._emit_log("Built-in Chromium download cancelled.")
        elif not payload.get("ok"):
            msg = payload.get("error") or "Something went wrong (see the log)."
            self._emit_log(f"ERROR: {msg}")
            self._emit_modal("error", "Built-in Chromium", msg)
        elif payload.get("action") == "download":
            self._emit_log("Built-in Chromium downloaded. Restart the app, then "
                           "pick it under Settings ▸ Export browser (browsers "
                           "are probed at startup).")
            self._emit_modal("info", "Built-in Chromium downloaded",
                             "The browser is in place. Restart the app, then "
                             "choose it under Settings ▸ Export browser.")
        else:
            self._emit_log("Downloaded Built-in Chromium removed."
                           + (" Restart the app to finish switching back to "
                              "Edge/Chrome." if self._chromium_state()["active"]
                              else ""))
        self._set_dot("ok" if self._authed else "bad", "Done")
        # Refresh the Settings tab's section (JS swaps in the new state).
        self._emit({"t": "settings", "s": self.get_settings()})
        self._end_task()

    @_api_method
    def set_setting(self, key, value):
        """Persist one setting and apply any live side effect. Timeouts and
        the worker default are read at run start, so they apply to the next
        run; verbose logging switches immediately; DevTools applies on the
        next launch.

        An unrecognised key is REFUSED, not quietly dropped. `settings.update`
        ignores keys outside DEFAULTS (correct for a config file that may hold
        older/newer entries), but returning `ok` for one here made a miswired
        control look like it saved: the counts-only toggle rode this endpoint
        for a key that is stored only when on and lives outside DEFAULTS, so it
        clicked, reported success, persisted nothing, and snapped back. Toggles
        of that family have their own endpoints; anything else is a wiring bug
        and should say so the first time it is clicked."""
        if key not in settings.DEFAULTS:
            ui_log.warning("settings: refused unknown key %r", key)
            return {"error": f"'{key}' isn't one of the saved settings."}
        new = settings.update({key: value})
        if key == "debug_logging":
            set_debug_logging(new["debug_logging"])
        if key == "fast_workers":
            # The matrix corner spinner reads this back from the snapshot
            # (matrix_fast.workers); push so an unrelated state event can't revert it.
            self._push_state()
        ui_log.info("settings: %s = %r", key, new.get(key))
        return {"ok": True, "values": new}

    @_api_method
    def reset_preview(self, include_input=False):
        """What "Delete all reports" would remove right now — shown in the
        confirm dialog so the user approves a concrete list, not a vibe. Also
        issues the single-use confirm token start_reset requires (server-side
        gate: the delete can't run unless a preview was shown for the same
        include_input). The token also retains the exact identity-bound target
        set, so execution cannot silently expand beyond the displayed preview."""
        include_input = bool(include_input)
        warns = []
        targets = reset_targets(include_input, warnings=warns)
        files, size = measure_targets(targets)
        token = secrets.token_urlsafe(16)
        with self._lock:
            self._reset_token = (token, include_input, tuple(targets))
        # Enumeration warnings ride the LABEL list only (no path -> the dialog
        # renders them as plain lines); the delete path never sees them.
        return {"targets": [label for label, _p in targets]
                           + [f"⚠ {w}" for w in warns],
                # The concrete paths too, so the confirm dialog shows EXACTLY
                # what will be deleted (the labels alone hid the real location of
                # the user-chosen Export Everything store).
                "paths": [str(p) for _label, p in targets],
                "files": files, "mb": round(size / 1e6, 1), "token": token}

    @_api_method
    def start_reset(self, include_input=False, confirm_token=None):
        """Delete all generated reports. Server-side confirmation: requires the
        single-use token reset_preview issued for the SAME include_input, so a
        direct bridge call can't skip the preview the user approved. Logs, the
        saved login and the settings always survive. The worker receives the
        exact target identities captured by the matching preview."""
        include_input = bool(include_input)
        with self._lock:
            expected = self._reset_token
            self._reset_token = None        # single-use: consume it either way
        if not expected or confirm_token != expected[0] or expected[1] != include_input:
            ui_log.warning("reset: refused — no matching confirmation (a preview "
                           "must be shown first)")
            return {"error": "Please confirm the delete from the dialog "
                             "(open 'Delete all reports' again)."}
        preview_targets = expected[2]
        err = self._claim_task_error("reset")
        if err:
            return err
        ui_log.info("reset: user confirmed delete-all-reports (input=%s)",
                    include_input)
        self.cancel_event.clear()
        self._emit_log("Deleting all reports…")
        self._set_dot("busy", "Deleting reports…")
        self._emit({"t": "run_started", "mode": "consolidate",
                    "label": "Deleting reports…"})
        self._push_state()
        self._start_browser_worker(ResetWorker(
            self._gated_queue(), include_input=include_input,
            cancel_event=self.cancel_event, targets=preview_targets), exclusive=True)
        return {"ok": True}

    def _on_reset_done(self, payload):
        if payload.get("errors"):
            self._emit_log(f"Deleted {payload['files']} file(s) "
                           f"({payload['mb']} MB), but some items couldn't be "
                           "removed:")
            for line in payload["errors"]:
                self._emit_log(f"  {line}")
            self._emit_modal("warning", "Some files couldn't be deleted",
                             "Review the activity details. Close any report files "
                             "still open in Excel, then open 'Delete all reports' "
                             "again to preview what remains.")
        elif payload.get("cancelled"):
            self._emit_log(f"Cancelled — deleted {payload['files']} file(s) "
                           f"({payload['mb']} MB) before stopping. Logs, your "
                           "login and settings were kept.")
        else:
            self._emit_log(f"Done — deleted {payload['files']} file(s), "
                           f"freed {payload['mb']} MB. Logs, your login and "
                           "settings were kept.")
        self._set_dot("ok" if self._authed else "bad", "Done")
        self._end_task()

    @_task_endpoint("validate")
    def run_validation(self):
        """W1: one-click validation — process every on-disk sample through the
        REAL comparison pipeline, then package the outcomes into the
        credential-safe evidence bundle. The automated replacement for the manual
        work-PC ride-along (no command line, no ad-hoc exports). Cancellable."""
        self.cancel_event.clear()
        self._emit_log("Validating: processing the samples on this PC…")
        self._set_dot("busy", "Validating…")
        self._emit({"t": "run_started", "mode": "consolidate",
                    "label": "Validating the samples…"})
        self._push_state()
        ValidationWorker(self._gated_queue(),
                         cancel_event=self.cancel_event).start()
        return {"ok": True}

    def _on_validate_done(self, payload):
        if payload.get("ok"):
            ran = payload.get("comparisons_run", 0)
            ok = payload.get("comparisons_ok", 0)
            partial = payload.get("comparisons_partial", 0)
            untrusted = payload.get("comparisons_untrusted", 0)
            failed = payload.get("comparisons_failed", 0)
            blocked = payload.get("comparisons_blocked", 0)
            cancelled_cells = payload.get("comparisons_cancelled", 0)
            tail = " (cancelled early)" if payload.get("cancelled") else ""
            buckets = []
            if partial:
                buckets.append(f"{partial} partial")
            if untrusted:
                buckets.append(f"{untrusted} untrusted")
            if failed:
                buckets.append(f"{failed} failed")
            if blocked:
                buckets.append(f"{blocked} blocked")
            if cancelled_cells:
                buckets.append(f"{cancelled_cells} cancelled")
            ptail = f"; {', '.join(buckets)}" if buckets else ""
            self._emit_log(f"Validation complete{tail}: {ok} of {ran} sample "
                           f"comparisons fully OK{ptail}. Evidence bundle saved:")
            self._emit_log(f"  {payload.get('path')}")
            self._emit_modal("info", "Validation complete",
                             f"Processed {ran} sample comparison(s); {ok} fully "
                             f"succeeded{ptail}{tail}.\n\nThe evidence bundle "
                             "(everything a maintainer needs) was saved to:\n"
                             f"{payload.get('path')}")
        else:
            self._emit_log("Validation could not complete: "
                           f"{payload.get('message', 'unknown error')}")
            self._emit_modal("warning", "Validation didn't finish",
                             payload.get("message", "See the log for details."))
        self._set_dot("ok" if self._authed else "bad", "Done")
        self._end_task()

    @_api_method
    def capture_site_source(self):
        """Capture the ACTIVE site's report-page source into a dated folder
        under output/site-capture/ — the rendered DOM, the raw page HTML, and
        every same-origin script/stylesheet (the maintainer's manual
        devtools ▸ Sources walk, one click). Signs in with the saved session
        (or device sign-in) and runs on the shared single-task slot so
        progress shows in the activity log like any other run."""
        # Runs under the consolidate slot but drives a browser, so — unlike a
        # real consolidation — it takes priority over an automatic check.
        err = self._claim_task_error("consolidate", needs_browser=True)
        if err:
            return err
        self.cancel_event.clear()
        src, env = get_site()
        self._emit_log(f"Capturing the website source ({src.upper()}-{env.upper()})…")
        self._set_dot("busy", "Capturing site source…")
        self._emit({"t": "run_started", "mode": "consolidate",
                    "label": "Capturing site source…"})
        self._push_state()

        def _run(events=None, confirm_overwrite=None, day=None):   # noqa: ARG001
            import site_capture                    # lazy: pulls playwright
            return site_capture.capture(events=events)

        self._start_browser_worker(ConsolidateWorker(
            _run, self._gated_queue(), self.cancel_event, lambda _p: True))
        return {"ok": True}

    @_api_method
    def open_site_captures_folder(self):
        """Open the site-capture output root (created on first use)."""
        import site_capture                        # lazy (light, but keep parity)
        root = site_capture.capture_root()
        try:
            root.mkdir(parents=True, exist_ok=True)
        except OSError:  # silent-ok: creation is a courtesy; the open below falls back to output/
            pass
        self._open_folder(root if root.is_dir() else OUTPUT_ROOT)
        return {"ok": True}

    @_api_method
    def save_support_bundle(self):
        """Settings-tab action: save the diagnostics bundle to a user-chosen location.

        This picks the destination and hands the SESSION facts the engine cannot know
        (which site/browser this run is talking to, how it signed in) to
        `evidence.collect` — the one bundle writer. It used to build its own zip, which
        meant the button a user actually reaches for got neither the credential
        redaction and final zip scan nor, later, the environment/inventory/state
        members: the weakest bundle behind the most-used control, on a work PC where
        the `--collect-evidence` command line is effectively unavailable.

        `run_self_test=False` is REQUIRED here: this runs on the GUI thread, and the
        self-test opens a second WebView2 window while the live GUI owns the
        main-thread loop."""
        import evidence

        default = f"tsmis_support_{time.strftime('%Y%m%d_%H%M%S')}.zip"
        picked = pick_path(self._window,
            webview.SAVE_DIALOG, save_filename=default,
            file_types=("Zip archive (*.zip)",))
        if not picked:
            return {"cancelled": True}

        src, env = get_site()
        session = {
            "site": f"src={src} env={env}",
            "browsers": f"{list(BROWSER_CHANNELS)} (picked: {self._channel})",
            "sign-in": ("saved file" if has_valid_auth() else "none")
                       + (" + device sign-in" if self._device_ok else ""),
            "run folders": list_output_days() or "(none)",
        }
        res = evidence.collect(out_path=Path(picked), emit=self._emit_log,
                               run_self_test=False, session=session)
        if not res.get("ok"):
            msg = res.get("message") or "the support bundle could not be written"
            ui_log.warning("support bundle failed: %s", msg)
            return {"error": msg}
        ui_log.info("support bundle saved: %s (%d files)", res.get("path"),
                    res.get("files", 0))
        self._emit_log("  Send it to the TSMIS maintainer — it carries this PC's name "
                       "in paths and selected diagnostic settings, never your login.")
        return {"saved": str(res.get("path"))}

    @_api_method
    def clear_saved_login(self):
        """Settings-tab action: forget the saved session (the file is deleted;
        automatic device sign-in, when available, is unaffected)."""
        with self._lock:
            if self._task:
                return {"error": "Finish the current task before removing your saved sign-in."}
            self._interrupt_check()
            removed = clear_auth()
            self._signin_results.pop("file", None)
            self._env_access.clear()
        self._refresh_auth()
        if not removed and self._saved_state != "missing":
            return {"error": "The sign-in file could not be removed. Check folder permissions."}
        self._emit_log("Saved sign-in removed." if removed else "There was no saved sign-in.")
        self._push_state()
        return {"ok": True, "removed": removed}

    @_api_method
    def open_failures_folder(self):
        self._open_folder(FAILURES_DIR)
        return {"ok": True}
