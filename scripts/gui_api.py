"""Python side of the TSMIS Exporter GUI (pywebview / Edge WebView2).

The window is a WebView rendering scripts/ui/ (plain HTML/CSS/JS); this module
is everything behind it:

  * GuiApi -- the js_api bridge. Every public method here is callable from
    JS as `window.pywebview.api.<name>(...)`. Methods validate, mutate the
    small GUI state, and start the SAME worker threads the Tk GUI used
    (gui_worker.py is unchanged) -- the engines stay console-free behind the
    Events seam.
  * the worker-queue pump -- translates gui_worker's (kind, payload) messages
    into JSON events pushed to JS via evaluate_js, mirroring the old
    gui_app._handle() state machine.
  * run() -- creates the window and starts the webview loop (called by
    gui_main.main()).

Threading: js_api calls arrive on pywebview bridge threads, workers post to
self._q from their own threads, and a sender thread serializes EVERYTHING
going to JS through one ordered queue -- so log lines, progress and state
snapshots can never interleave out of order. State mutations take self._lock.

The tsmis.ui logging contract from the Tk GUI carries over: every line shown
in the log pane is mirrored to the `tsmis.ui` logger, every user decision and
every swallowed exception is logged with its reason.
"""
import json
import logging
import os
import sys
import threading
import time
from pathlib import Path
from queue import Empty, Queue

import webview

import run_report
import settings
import updater
from auth_nav import saved_login_status
from gui_worker import ActiveEnvCheckWorker, CheckWorker, UpdateWorker
from exporter_parallel import MAX_WORKERS, default_worker_count

from paths import LOG_DIR, OUTPUT_ROOT, WEBVIEW_PROFILE_DIR, list_output_days
from version import APP_NAME, __version__
from common import (
    BROWSER_CHANNELS, CHANNEL_LABELS, DATA_SOURCES, DATA_SOURCE_LABELS,
    ENVIRONMENTS, ENVIRONMENT_LABELS, ROUTES,
    _auth_file_age_hours, get_site,
    has_valid_auth, init_preferred_channel_from_settings,
    set_preferred_channel, set_site,
)
from paths import EDGE_LOGIN_PROFILE_DIR
from site_target import host_kind_for, restore_gui_site
from reports import (COMPARE_DISPLAY, COMPARE_GROUPS, COMPARE_KEYS, COMPARE_REPORTS,
                     CONSOLIDATE_DISPLAY, CONSOLIDATE_KEYS,
                     CONSOLIDATE_REPORTS, EXPORT_DISPLAY, EXPORT_ONLY_KEYS,
                     EXPORT_REPORTS, PICKER_ORDER,
                     compare_input_shapes, consolidate_index_for_key,
                     export_reports_status, matrix_rows)
import outcome
import consolidation_meta
import job_host
from gui_endpoint import _api_method, pick_path   # the shared js_api decorator + dialog unwrap
import contract
import gui_win32
from gui_page_server import PageServer, PageServerError
from task_coordinator import TaskCoordinator
from gui_matrix import GuiMatrixMixin
from gui_update import GuiUpdateMixin
from gui_export_api import GuiExportMixin
from gui_auth_api import GuiAuthMixin
from gui_compare_api import GuiCompareMixin
from gui_settings_api import GuiSettingsMixin
from gui_arcgis_api import GuiArcgisMixin
from gui_arcgis_layers_api import GuiArcgisLayersMixin
from gui_three_way_api import GuiThreeWayMixin
from gui_three_day_api import GuiThreeDayMixin

log = logging.getLogger("tsmis.gui")
# Everything shown in the GUI's log pane is mirrored here, so tsmis.log
# carries the user's view of a run alongside the engine's own diagnostics.
ui_log = logging.getLogger("tsmis.ui")

_CHANNEL_SHORT = {"chromium": "Chromium", "msedge": "Edge", "chrome": "Chrome"}
_SHUTDOWN = object()

# The data folder's own path length above which a start-up note is shown.
# Windows stops at 260 characters for a full path and Excel at 218 for a
# workbook; the app's longest names (a by-day comparison's files, a three-day
# workbook, a per-route export inside its run folder) add about 130-145 to the
# folder they live in. A copy unzipped onto a OneDrive-redirected Desktop
# ("C:\Users\First.Last\OneDrive - <organisation>\Desktop\<zip name>\TSMIS
# Exporter") is already near this, and nothing said so until a save failed.
LONG_DATA_ROOT = 100


def install_location_notes(data_root=None, exe_dir=None, frozen=None):
    """Activity-log lines about WHERE this copy lives, shown once at start-up
    and only when there is something to act on: a path long enough to break
    saving, or a read-only app folder (data then lives under %LOCALAPPDATA%,
    which the footer shows but nothing ever explained). Arguments are for the
    check; the app passes none."""
    from paths import DATA_ROOT, is_frozen
    data_root = Path(DATA_ROOT if data_root is None else data_root)
    frozen = is_frozen() if frozen is None else frozen
    notes = []
    if frozen:
        if exe_dir is None:
            import sys
            exe_dir = Path(sys.executable).resolve().parent
        if Path(exe_dir) != data_root:
            notes.append(
                "Note: this app's folder can't be written to, so everything is "
                f"saved under {data_root} instead, and the app can't update "
                "itself from here. Move the app folder somewhere you can write "
                "to (Desktop or Documents, for example) to keep it all together.")
    if len(str(data_root)) > LONG_DATA_ROOT:
        notes.append(
            f"Note: this app's folder has a long path ({len(str(data_root))} "
            "characters). Windows and Excel limit how long a file's full path "
            "can be, so exports and comparisons can fail to save or open from "
            "here. If that happens, move the whole app folder somewhere short, "
            "such as C:\\TSMIS.")
    return notes


class _StampedQueue:
    """Wraps the worker->GUI message queue to tag each TERMINAL message with the claim
    EPOCH it was produced under (P7a exactly-once / P7a-B01). A terminal becomes a
    3-tuple `(kind, payload, epoch)`; every non-terminal message passes through
    unchanged as its `(kind, payload)` 2-tuple. The pump reads the epoch back and the
    dispatch drops a terminal whose epoch is no longer the live claim's, so a straggler
    can't clobber a successor that already took the gate — even a same-kind one, or a
    wildcard `error`/`cancelled`, which a kind-only guard could not distinguish.

    A worker is handed one of these (via `GuiApi._gated_queue`) when it is started under
    a held gate, so all of its messages carry that claim's identity. Workers only ever
    `.put()`; `__getattr__` forwards anything else to the real queue for safety."""

    def __init__(self, q, epoch):
        self._q = q
        self._epoch = epoch

    def put(self, item):
        if item[0] in contract.TERMINAL:
            self._q.put((item[0], item[1], self._epoch))
        else:
            self._q.put(item)

    def __getattr__(self, name):
        return getattr(self._q, name)


def _app_icon_path():
    """Path to the bundled app icon (.ico), or None. Frozen: bundled into
    _internal via sys._MEIPASS; in dev it's build/app.ico. Best-effort -- a
    missing icon must never stop the GUI from launching."""
    base = getattr(sys, "_MEIPASS", None)
    candidates = []
    if base:
        candidates.append(Path(base) / "app.ico")
    candidates.append(Path(__file__).resolve().parent.parent / "build" / "app.ico")
    return next((c for c in candidates if c.exists()), None)


def _ui_index_path():
    """Path to the UI entry html. Frozen: bundled as _internal/ui/; dev:
    scripts/ui/."""
    base = getattr(sys, "_MEIPASS", None)
    if base and (Path(base) / "ui" / "index.html").exists():
        return Path(base) / "ui" / "index.html"
    return Path(__file__).resolve().parent / "ui" / "index.html"



def _export_report_rows():
    """Export-picker rows in PICKER_ORDER (flat reports first, then family groups);
    `group`/`short` drive the grouped picker, `key` is the stable op key, `idx` is
    display position only. `export_only` (PCOA-FINAL-018) marks an edition the app
    can export but has no way to CHECK — the picker says so instead of leaving the
    gap silent."""
    ordered = sorted(export_reports_status(),
                     key=lambda t: PICKER_ORDER.index(t[3].subdir))
    out = []
    for pos, (_i, label, fmt, spec, disabled) in enumerate(ordered):
        group, short = EXPORT_DISPLAY.get(spec.subdir, (None, None))
        out.append({"key": spec.subdir, "idx": pos, "label": label, "fmt": fmt,
                    "disabled": disabled, "group": group, "short": short,
                    "export_only": spec.subdir in EXPORT_ONLY_KEYS})
    return out


def _cons_report_rows():
    """Consolidate rows in CONSOLIDATE_DISPLAY order/grouping (W2 — same families
    as the Export picker). The INPUT format badge: a module's own INPUT_FMT wins,
    else the matching export report's format, else Excel."""
    export_fmt = {label: fmt for label, fmt, _spec in EXPORT_REPORTS}
    by_key = dict(zip(CONSOLIDATE_KEYS, CONSOLIDATE_REPORTS))
    _order, meta = CONSOLIDATE_DISPLAY
    out = []
    for key in _order:
        label, mod = by_key[key]
        group, short = meta[key]
        out.append({"key": key, "label": label, "group": group, "short": short,
                    "fmt": getattr(mod, "INPUT_FMT", None) or export_fmt.get(label, "Excel")})
    return out


def _compare_report_rows():
    """Compare rows in COMPARE_DISPLAY order (W2 — family-ordered within each
    comparison-type sub-tab). `group` is the SUB-TAB id; `family_group` is the
    Export-picker family header; the two file labels avoid mislabeling PDF-vs-Excel."""
    by_key = dict(zip(COMPARE_KEYS, COMPARE_REPORTS))
    _order, meta = COMPARE_DISPLAY
    out = []
    for key in _order:
        label, mod, kind, group = by_key[key]
        # CMP-AUD-074: the per-side input SHAPE the file pickers advertise. Only
        # "files" recipes use the pickers; a "folders" (cross-env) row gets None on
        # both sides (its hint isn't rendered).
        shape_a, shape_b = compare_input_shapes(key)
        out.append({"key": key, "label": label, "kind": kind, "group": group,
                    "family_group": meta[key], "subdir": getattr(mod, "subdir", None),
                    "file_a_label": getattr(mod, "file_a_label", "TSMIS"),
                    "file_b_label": getattr(mod, "file_b_label", "TSN"),
                    "file_a_shape": shape_a, "file_b_shape": shape_b})
    return out


def _report_list_payload():
    """The report-list metadata the GUI bridge sends the frontend (the Export /
    Consolidate / Compare tab lists). PURE — derived from the report registry, with
    no `self`, no I/O, and no GuiApi construction — so it is BOTH the payload
    `get_initial_state` ships AND a safe, read-only oracle for the catalog parity
    check. (Constructing GuiApi would write the TSN library skeleton via
    `ensure_layout` and start the worker threads — P4-R05.)"""
    return {
        "reports": _export_report_rows(),
        "cons_reports": _cons_report_rows(),
        "compare_groups": [{"id": gid, "label": glabel} for gid, glabel in COMPARE_GROUPS],
        "compare_reports": _compare_report_rows(),
    }


class GuiApi(GuiExportMixin, GuiAuthMixin, GuiCompareMixin,
             GuiArcgisMixin, GuiArcgisLayersMixin, GuiThreeWayMixin, GuiThreeDayMixin,
             GuiSettingsMixin, GuiUpdateMixin, GuiMatrixMixin):
    """State + bridge behind the WebView UI. Public methods = the JS api."""

    def __init__(self):
        self._window = None
        self._lock = threading.RLock()
        self._q = Queue()            # worker -> GUI messages (gui_worker protocol)
        self._out = Queue()          # GUI -> JS events (ordered)
        self._ready = threading.Event()      # JS finished its first render
        self._started = False        # first get_initial_state happened

        # Task state — the single-flight gate (`_task`), the running matrix job, the
        # matrix queue, and the job-id counter — is OWNED by the TaskCoordinator
        # (P7a). `_task` / `_current_job` / `_queue` / `_job_seq` below are thin
        # property proxies to it, so the rest of gui_api reads them unchanged.
        self._coord = TaskCoordinator(self._lock, self._QUEUE_LIMIT)
        # Worker message kind -> handler (P7a: the _handle dispatch table, replacing
        # the old if/elif chain). Built once; _handle drops a terminal whose claim
        # epoch is no longer the live one (exactly-once) before dispatching, and
        # log.warnings an unknown kind (no silent drop).
        self._dispatch = {
            contract.Msg.LOG: self._emit_log,
            contract.Msg.PROGRESS: self._on_progress,
            contract.Msg.WORKER_STATUS: self._on_worker_status,
            contract.Msg.PREVIEW_SHOT: self._on_preview_shot,
            contract.Msg.ENV_SHOT: self._on_env_shot,
            contract.Msg.ENV_ACCESS: self._on_env_access,
            contract.Msg.SIGNIN_STATUS: self._on_signin_status,
            contract.Msg.ENV_ACCESS_DONE: self._on_env_scan_done,
            contract.Msg.ACTIVE_ENV_DONE: self._on_active_env_done,
            contract.Msg.RESET_DONE: self._on_reset_done,
            contract.Msg.VALIDATE_DONE: self._on_validate_done,
            contract.Msg.CHROMIUM_DONE: self._on_chromium_done,
            contract.Msg.EXPORT_DONE: self._finish_export,
            contract.Msg.EXPORT_PARTIAL: self._on_export_partial,
            contract.Msg.CONSOLIDATE_DONE: self._finish_consolidate,
            contract.Msg.LOGIN_OPEN: self._on_login_open,
            contract.Msg.LOGIN_SAVED: self._on_login_saved,
            contract.Msg.LOGIN_DEVICE_OK: self._on_login_device_ok,
            contract.Msg.LOGIN_FAILED: self._on_login_failed,
            contract.Msg.CHECK: self._on_check,
            contract.Msg.CHECKS_DONE: self._on_checks_done,
            contract.Msg.CANCELLED: self._on_cancelled,
            contract.Msg.BATCH_PROGRESS: self._on_batch_progress,
            contract.Msg.BATCH_DONE: self._on_batch_done,
            contract.Msg.MATRIX_CELL: self._on_matrix_cell,
            contract.Msg.MATRIX_DONE: self._on_matrix_done,
            contract.Msg.MATRIX_EXPORT_DONE: self._on_matrix_export_done,
            contract.Msg.UPDATE_STATUS: self._on_update_status,
            contract.Msg.ERROR: self._on_error,
        }
        # The quiet background active-env check runs OUTSIDE the single-task gate
        # (it must never block the Log in / Export buttons), so it has its own
        # lightweight flag + a supersede token for a newer env switch.
        self._active_check = False
        self._active_check_seq = 0
        self._active_check_supersede = threading.Event()
        self._active_worker = None
        self._selected_checked = False
        self._pending_check = None
        self._selected_site = get_site()   # batch jobs temporarily change get_site()
        self._signin_results = {}          # advisory, for this selection only
        self._saved_state = "missing"
        self._closing = False
        self._fast_run = False       # running export is fast mode (Skip is off)
        self._authed = False
        self._device_ok = False      # silent device sign-in proven to work
        self._login_phase = None     # None|starting|open|saving|cancelling
        self._auth_dot = "unknown"
        self._auth_text = "Checking session…"
        # The persisted EXPORT-browser pick ('' → the Chrome-first default);
        # seed common's preferred channel from it so the first sign-in/export
        # honors it. Edge is the implicit one-click path, never an export pick.
        self._channel = settings.get_export_browser() or BROWSER_CHANNELS[0]
        init_preferred_channel_from_settings()
        # Seed the canonical TSN library's on-disk skeleton (per-report folders
        # + hint files) so a fresh install is self-documenting: the user can find
        # where each report's TSN files go without first importing one. Cheap,
        # offline, idempotent; never block startup on it.
        try:
            import tsn_library
            tsn_library.ensure_layout()
        except Exception as e:                                  # noqa: BLE001
            log.info("tsn_library.ensure_layout skipped: %s: %s",
                     type(e).__name__, (str(e).splitlines() or [""])[0])
        # Same for the ArcGIS layer library (root + README).
        try:
            import arcgis_layers
            arcgis_layers.ensure_layout()
        except Exception as e:                                  # noqa: BLE001
            log.info("arcgis_layers.ensure_layout skipped: %s: %s",
                     type(e).__name__, (str(e).splitlines() or [""])[0])
        self._checks_running = False
        self._checks = {}
        for ch in BROWSER_CHANNELS:
            self._checks[f"browser_{ch}"] = {"status": "busy",
                                             "text": f"{CHANNEL_LABELS[ch]}: checking…"}
        self._checks["output"] = {"status": "busy", "text": "Output folder: checking…"}
        self._checks["tools"] = {"status": "busy", "text": "Report tools: checking…"}

        # Per-environment access verdicts from the Settings "Check all
        # environments" scan, keyed "src-env". Session-only on purpose (access
        # is server-side state that changes under us): every launch starts at
        # "not checked". Mirrored into each snapshot for the Settings rows +
        # the title-bar access chip.
        self._env_access = {}

        # One-click update state, mirrored into every snapshot for the title-bar
        # pill. phase: idle|checking|none|available|downloading|staged|applying|
        # failed; can_apply False = read-only install (pill opens the release
        # page instead). The UpdateInfo itself stays Python-side.
        self._update = {"phase": "idle"}
        self._update_info = None

        self._last_export_target = None
        self._last_results = []      # [(spec, RunResult), ...] of the last export
        self._last_summary = None    # JSON-safe completion summary (persistent card)
        self._last_batch_outcome = None   # {completion, artifact} of the last batch (run_ended)
        self._last_run_folder = None # dated run-folder root of the last export
        self._batch = None           # B3: live Export-Everything progress {label,done,total}
        self._batch_resume = None    # B3: a resumable manifest summary, or None
        self._matrix = None          # matrix recompute progress {phase,row,cell,done,total} | None
        # Matrix-scoped job queue (v0.16.0): matrix actions ENQUEUE instead of
        # racing the single-task gate. A second click queues; jobs run one at a
        # time and auto-advance. The global gate (self._task) still serializes
        # everything — the queue just feeds matrix work into it in order.
        # (_queue / _current_job / _job_seq now live on self._coord — see proxies.)
        self._export_worker = None   # live ExportWorker (screenshot requests)
        # Server-side confirmation for the one destructive op (delete all
        # reports): reset_preview issues a single-use token bound to the
        # include_input flag; start_reset requires it back, so the delete can't
        # run without a preview having been shown first. The tuple also retains
        # the exact identity-bound targets shown in that preview.
        # (token, include_input, targets).
        self._reset_token = None
        # Classic comparison mode="both" derives a second, values-only workbook
        # without showing a second native Save dialog.  When that exact sibling
        # already exists, _begin_compare parks the claimed operation here until
        # the UI returns the single-use, operation-bound confirmation token.
        self._compare_overwrite_token = None
        self.cancel_event = threading.Event()
        self.skip_event = threading.Event()
        self.pause_event = threading.Event()     # B1: between-route hold
        self.login_done = threading.Event()
        self.login_cancel = threading.Event()

        threading.Thread(target=self._worker_pump, daemon=True, name="gui-pump").start()
        threading.Thread(target=self._sender, daemon=True, name="gui-send").start()

    # ---- plumbing: Python -> JS ---------------------------------------------

    def attach(self, window):
        self._window = window
        # NOTE: no 'shown' handler on purpose. pywebview fires window events on
        # the WinForms STA thread while WebView2 is still initializing on it;
        # a Python callback there (the original icon-setting handler loaded a
        # .NET assembly) can starve the message pump mid-init and deadlock the
        # window ("Not responding" before the page ever loads). The icon is
        # applied from a plain worker thread instead, and 'closed' only fires
        # at teardown, after the message loop is done.
        window.events.closed += self._on_closed
        threading.Thread(target=self._set_window_icon_late, daemon=True,
                         name="gui-icon").start()

    def _emit(self, event):
        self._out.put(event)

    def _emit_log(self, text):
        if text.strip():                     # skip the pane's blank spacer lines
            ui_log.info("%s", text)
        self._emit({"t": "log", "text": text})

    def _emit_modal(self, kind, title, message):
        ui_log.info("dialog (%s) %s: %s", kind, title, message)
        self._emit({"t": "modal", "kind": kind, "title": title, "message": message})

    def _evidence_view(self):
        """The visual-evidence block for the UI: the persisted toggle+count
        plus whether the TSN prints are in place, AND the matrix rows that
        have NO evidence support (named per row — evidence exists only for
        the PDF-edition report families, the 2026-08-05 ruling) — so both
        matrix pages can spell out exactly which reports the toggle will and
        won't generate images for. The probe can never break a state push
        (it only greys the toggle)."""
        try:
            import visual_evidence           # lazy: first call pays the import
            avail = visual_evidence.availability()
            unsupported, env_only = [], []
            for _rk, label, sub, _i, _a in matrix_rows():
                # Evidence exists only for the PDF-edition report families
                # (the 2026-08-05 ruling) — every other row is named here, one
                # entry per ROW, so the hint states exactly which rows the
                # toggle will never generate images for (an Excel row is
                # listed even when its PDF sibling is supported). A row with
                # images on the TSMIS-vs-TSMIS lane only (Clean Road Highway:
                # its TSN side is an Excel extract, no print) is named apart,
                # so the vs-TSN page can list it as having none there.
                tsn_lane = visual_evidence.capable(sub)
                env_lane = visual_evidence.env_capable(sub)
                if not (tsn_lane or env_lane):
                    unsupported.append(label)
                elif not tsn_lane:
                    env_only.append(label)
            avail["unsupported"] = unsupported
            avail["env_only"] = env_only
        except Exception:                    # noqa: BLE001 — probe-only
            log.warning("evidence availability probe failed", exc_info=True)
            avail = {"rows": [], "tsn_pdfs": 0, "ready": False, "dir": "",
                     "reports": [], "deps_ok": False, "unsupported": [],
                     "env_only": []}
        return {"on": settings.get_evidence_images(),
                "examples": settings.get_evidence_examples(),
                "layout": settings.get_evidence_layout(), **avail}

    def _state_snapshot(self):
        # PRF-02 (v0.19.0): every filesystem read (the output-days listing, the
        # settings json) happens OUTSIDE the lock — a slow/AV-scanned disk must
        # not stall every thread touching the task gate while a snapshot builds.
        days = list_output_days()
        matrix_fast = {"on": settings.get_matrix_fast(),
                       "workers": settings.get("fast_workers")}
        matrix_formulas = settings.get_matrix_formulas()
        matrix_preview_only = settings.get_matrix_preview_only()
        day_matrix_formulas = settings.get_day_matrix_formulas()
        baseline_matrix_formulas = settings.get_baseline_matrix_formulas()
        pve_matrix_formulas = settings.get_pve_matrix_formulas()
        three_day_matrix_formulas = settings.get_three_day_matrix_formulas()
        arcgis_matrix_formulas = settings.get_arcgis_matrix_formulas()
        lite = {"matrix_lite": settings.get_matrix_lite(),
                "day_matrix_lite": settings.get_day_matrix_lite(),
                "baseline_matrix_lite": settings.get_baseline_matrix_lite(),
                "pve_matrix_lite": settings.get_pve_matrix_lite(),
                "arcgis_matrix_lite": settings.get_arcgis_matrix_lite()}
        evidence = self._evidence_view()
        # '<src>-<env>' -> which TSMIS site its next export comes from ('main' /
        # 'dev' / 'other'): the tag today's run folder will carry, so the Export
        # tab's "Saves to" line can name the real folder. Settings can re-point
        # any pair, hence part of every snapshot rather than the initial state.
        site_hosts = {f"{s}-{e}": host_kind_for(s, e)
                      for s in DATA_SOURCES for e in ENVIRONMENTS}
        with self._lock:
            return {
                "site_hosts": site_hosts,
                "task": self._task,
                "fast_run": self._fast_run,
                "paused": self.pause_event.is_set(),
                "authed": self._authed,
                "device_ok": self._device_ok,
                "export_browser": self._export_browser_view(),
                "auth_dot": self._auth_dot,
                "auth_text": self._auth_text,
                "login_phase": self._login_phase,
                "login_label": "Sign in again" if self._authed else "Sign in",
                "checks": {k: dict(v) for k, v in self._checks.items()},
                "checks_running": self._checks_running,
                "days": days,
                "can_save_report": bool(self._last_results),
                "last_summary": self._last_summary,
                "batch": self._batch,
                "batch_resume": self._batch_resume,
                "matrix": self._matrix,
                "matrix_queue": [self._job_view(j) for j in self._queue],
                "matrix_current": (self._job_view(self._current_job)
                                   if self._current_job else None),
                "matrix_fast": matrix_fast,
                "matrix_formulas": matrix_formulas,
                "matrix_preview_only": matrix_preview_only,
                "day_matrix_formulas": day_matrix_formulas,
                "baseline_matrix_formulas": baseline_matrix_formulas,
                "pve_matrix_formulas": pve_matrix_formulas,
                "three_day_matrix_formulas": three_day_matrix_formulas,
                "arcgis_matrix_formulas": arcgis_matrix_formulas,
                **lite,
                "evidence": evidence,
                "update": dict(self._update),
                "env_access": {k: dict(v) for k, v in self._env_access.items()},
                "logins": self._login_states(),
            }

    def _push_state(self):
        self._emit({"t": "state", "s": self._state_snapshot()})

    def _login_states(self):
        """The TWO sign-in paths, separately, for the title-bar indicators:
        the SAVED LOGIN file (captured via Chrome / Built-in Chromium; what
        exports restore and fast mode requires) and the EDGE ONE-CLICK
        (the persistent Edge sign-in profile — `primed` means the profile
        exists from a past headed Edge sign-in, `ok` means a silent sign-in
        actually worked this session). Cheap stat calls only."""
        age = _auth_file_age_hours()
        live = self._active_check and not self._active_check_supersede.is_set()
        checking = ("device" if getattr(self._active_worker, "device", False)
                    else "file") if live else None
        return {"file": {"valid": self._authed, "status": self._saved_state,
                         "age_h": round(max(age, 0), 1) if age is not None else None,
                         **self._signin_results.get("file", {})},
                "device": {"ok": self._device_ok, "primed": self._edge_primed(),
                           **self._signin_results.get("device", {})},
                "checking": None if self._selected_checked else checking,
                "scan_all": bool(live and getattr(self._active_worker, "scan_all", False))}

    @staticmethod
    def _edge_primed():
        try:
            return EDGE_LOGIN_PROFILE_DIR.is_dir() and any(EDGE_LOGIN_PROFILE_DIR.iterdir())
        except OSError as exc:
            log.info("Edge profile check failed (%s: %s)", type(exc).__name__, exc)
            return False

    def _site_changed(self):
        """Forget any proof tied to the old target. Caller holds the lock."""
        self._interrupt_check()
        self._selected_site = get_site()
        self._signin_results.clear()
        self._device_ok = False
        self._refresh_auth()

    def _record_signin(self, method, outcome):
        # Keep only the typed verdict and check time. Neither raw exceptions
        # nor page content belong in the window's sign-in status.
        self._signin_results[method] = {"result": outcome, "checked_at": time.strftime("%H:%M")}
        if method == "device":
            self._device_ok = outcome in ("ok", "listed", "reports_off", "no_reports", "unverified")

    def _clear_stale_access(self, method, status):
        """A failed browser launch or sign-in may have no report-list result.
        Retire contradictory evidence for this path, preserving proof for an
        independent method. A full scan can supply a new detailed verdict."""
        key = "-".join(self._selected_site)
        last = self._env_access.get(key)
        if not last:
            return
        previous_method = last.get("method", "file" if self._authed else "device")
        if previous_method != method:
            return
        failures = {"denied", "wrong_site", "unreachable", "no_signin", "error"}
        if status in failures or last.get("status") in failures:
            self._env_access.pop(key, None)

    def _on_signin_status(self, payload):
        site, method, status, workers = payload
        with self._lock:
            # Actual browser count can change between batch environments.
            self._fast_run = workers > 1
            show_workers = self._task in ("export", "batch") or self._matrix_export_running()
            if tuple(site) == self._selected_site:
                if status != "trying":
                    self._clear_stale_access(method, status)
                    self._record_signin(method, status)
                self._refresh_auth()
        if show_workers:
            self._emit({"t": "worker_count", "workers": workers})
        self._push_state()

    def _export_browser_view(self):
        """What will actually do the exporting right now, for the title-bar
        indicator (cheap stat only — never launches a browser or opens the Edge
        profile). Normal: a saved login → the chosen Chromium-class browser;
        else device/primed Edge → one-click; else a prompt to sign in. Fast: the
        chosen Chromium-class browser × workers. (The Settings picker between
        Built-in Chromium and Chrome rides in get_settings, not here.) Called
        under self._lock (from _state_snapshot)."""
        pick = settings.get_export_browser()        # '' | 'chrome' | 'chromium'
        chromium_present = "chromium" in BROWSER_CHANNELS
        cls = pick if pick in ("chrome", "chromium") else (
            "chromium" if chromium_present else "chrome")
        # The readiness checks know which browsers actually open on this PC.
        # Once they have answered, name the one an export will really use: on
        # an Edge-only PC (most work PCs have Edge, not all have Chrome) the
        # indicator used to read "Google Chrome". Same order as the engine's own
        # fallback and as _on_checks_done's note.
        def _probe(ch):
            return (self._checks.get(f"browser_{ch}") or {}).get("status")
        if _probe(cls) not in ("ok", "busy", None):
            cls = next((ch for ch in BROWSER_CHANNELS if _probe(ch) == "ok"), cls)
        cls_label = CHANNEL_LABELS.get(cls, cls)
        if self._authed:
            normal, dot = f"{cls_label} · saved sign-in", self._auth_dot
        elif self._device_ok:
            normal, dot = "Microsoft Edge · one-click", "ok"
        else:
            normal, dot = "Microsoft Edge · automatic sign-in", "unknown"
        try:
            workers = settings.get("fast_workers")
        except Exception:
            workers = default_worker_count()
        return {"normal": normal, "fast": f"{cls_label} ×{workers}",
                "dot": dot, "cls_label": cls_label}

    def _sender(self):
        """Single ordered path to JS: batch whatever is queued and dispatch."""
        self._ready.wait()
        while True:
            ev = self._out.get()
            if ev is _SHUTDOWN:
                return
            batch = [ev]
            try:
                while len(batch) < 200:
                    nxt = self._out.get_nowait()
                    if nxt is _SHUTDOWN:
                        return
                    batch.append(nxt)
            except Empty:
                pass
            try:
                # default=str: a future non-JSON payload (e.g. a Path) must
                # degrade to a string, not silently kill the whole batch.
                self._window.evaluate_js(
                    "window.__tsmis && window.__tsmis.dispatch(%s)"
                    % json.dumps(batch, default=str))
            except Exception as e:
                # Window torn down mid-run is the normal cause; the file log
                # still has everything, so just note it and keep draining.
                log.info("sender: evaluate_js failed (%s: %s)", type(e).__name__, e)

    # ---- window lifecycle ----------------------------------------------------

    def _find_own_window(self, title):
        """The top-level window owned by THIS process with `title`, or None
        (gui_win32.find_own_window — PID-matched so we never WM_SETICON another
        process's same-titled window)."""
        return gui_win32.find_own_window(title)

    def _set_window_icon_late(self):
        """Give the window the app icon (the packaged exe icon does not
        transfer to the runtime window by itself). Pure ctypes/Win32 from a
        worker thread -- no CLR, nothing runs on the GUI thread; SendMessage
        marshals WM_SETICON safely. Best-effort: a missing icon must never
        affect the app."""
        try:
            ico = _app_icon_path()
            if not ico:
                return
            hwnd = None
            deadline = time.monotonic() + 20            # window appears ~1-2s in
            while time.monotonic() < deadline and not hwnd:
                hwnd = self._find_own_window(APP_NAME)
                if not hwnd:
                    time.sleep(0.5)
            if not hwnd:
                log.info("window icon not set (this process's %r window not found)",
                         APP_NAME)
                return
            gui_win32.set_window_icon(hwnd, ico)
        except Exception as e:
            log.info("window icon not set (%s: %s)", type(e).__name__, e)

    def _on_closed(self):
        # Unblock any worker so it can exit cleanly (same as the Tk _on_close).
        ui_log.info("window closed by user%s",
                    f" (task {self._task!r} still running)" if self._task else "")
        with self._lock:
            self._closing = True
            self._interrupt_check()
        self.cancel_event.set()
        self.login_cancel.set()
        self.login_done.set()
        self._out.put(_SHUTDOWN)
        self._ready.set()                    # never leave the sender parked
        consolidation_meta.flush_persistent_caches(force=True)

    # ---- auth status ----------------------------------------------------------

    def _refresh_auth(self):
        with self._lock:
            self._saved_state = saved_login_status(self._selected_site)
            self._authed = self._saved_state == "saved"
            # Actual verification is carried separately in logins. A
            # readable storage file alone cannot prove access to the site.
            if self._authed:
                self._auth_dot, self._auth_text = "unknown", "Saved sign-in"
            elif self._device_ok:
                self._auth_dot, self._auth_text = "ok", "Edge verified"
            else:
                self._auth_dot, self._auth_text = "unknown", "No saved sign-in"

    def _set_dot(self, state, text):
        with self._lock:
            self._auth_dot, self._auth_text = state, text

    # ---- task-state proxies to the TaskCoordinator (P7a) ----------------------
    # Plain forwards (no lock here — the coordinator guards every COMPOUND mutation
    # under the shared RLock; these single-attr reads/writes are protected by the
    # caller's own `with self._lock` where they already mutate state). Keeping the
    # `_task` / `_current_job` / `_queue` / `_job_seq` names lets the rest of gui_api
    # stay untouched while the coordinator is the single owner.
    @property
    def _task(self):
        return self._coord.task

    @_task.setter
    def _task(self, value):
        self._coord.task = value

    @property
    def _current_job(self):
        return self._coord.current_job

    @_current_job.setter
    def _current_job(self, value):
        self._coord.current_job = value

    @property
    def _queue(self):
        return self._coord.queue

    @_queue.setter
    def _queue(self, value):
        # the reorder/remove endpoints rebuild the deque wholesale; forward it to the
        # coordinator (these run under self._lock, which the coordinator shares).
        self._coord.queue = value

    @property
    def _job_seq(self):
        return self._coord._job_seq

    @_job_seq.setter
    def _job_seq(self, value):
        self._coord._job_seq = value

    # ---- worker-queue pump (the old gui_app._handle state machine) ------------

    def _worker_pump(self):
        while True:
            msg = self._q.get()
            # Gated workers post a 3-tuple (kind, payload, epoch); everything else is a
            # 2-tuple (kind, payload). An untagged terminal (a non-gated worker can only
            # post non-terminals) carries epoch None — treated as the live claim's.
            kind, payload = msg[0], msg[1]
            epoch = msg[2] if len(msg) > 2 else None
            try:
                self._handle(kind, payload, epoch)
            except Exception:
                logging.getLogger("tsmis.crash").critical(
                    "uncaught exception handling worker message %r", kind, exc_info=True)

    def _handle(self, kind, payload, epoch=None):
        # Exactly-once gate (R1-R06/R1-R14/P7a-B01): a TERMINAL is acted on only if its
        # claim EPOCH is still the live one. A terminal tagged with a prior claim's epoch
        # is a straggler — its task ended and a successor may now hold the gate (even one
        # of the SAME kind, or a wildcard error/cancelled, which a kind-only guard could
        # not tell apart) — so it is dropped instead of clobbering the successor's
        # gate/job. Workers post exactly one terminal (check_worker_lifecycle), so this
        # is the defensive net that turns a duplicate/late terminal into a safe no-op.
        if kind in contract.TERMINAL and not self._coord.is_live(epoch):
            log.info("lifecycle: dropped a late %r terminal (epoch %r; live gate %r/%r)",
                     kind, epoch, self._coord.task, self._coord.current_epoch())
            return
        handler = self._dispatch.get(kind)
        if handler is None:
            # No silent drop: a worker posted an event kind this sink has no handler
            # for — the worker/bridge protocol drifted (a kind added on one side
            # only). Log it so "one log upload answers it" rather than the event
            # vanishing without a trace.
            log.warning("unhandled worker event kind %r (payload dropped)", kind)
            return
        handler(payload)

    # ---- per-kind handlers (the dispatch table targets) -----------------------
    def _on_progress(self, payload):
        self._emit({"t": "progress", "p": payload})

    def _on_worker_status(self, payload):
        worker, text = payload
        self._emit({"t": "wstatus", "w": worker, "text": text})

    def _on_preview_shot(self, payload):
        worker, b64, note, url = payload
        self._emit({"t": "preview", "w": worker, "img": b64, "note": note, "url": url})

    def _on_export_partial(self, payload):
        # A multi-report run errored partway; keep the completed reports so
        # "Save run report…" still covers them. The "error" message that follows
        # resets the run state. aborted=True: the run did NOT finish every selected
        # report, so it can't read as complete even if the reports that DID finish
        # were each complete (P1-B04).
        summary = (self._build_export_summary(payload, self.cancel_event.is_set(),
                                              aborted=True)
                   if payload else None)
        with self._lock:
            self._last_results = payload
            self._last_summary = summary
            self._last_run_folder = (summary or {}).get("run_folder")

    def _on_login_open(self, payload):
        with self._lock:
            if self.login_cancel.is_set():
                return
            self._login_phase = "open"
        self._set_dot("busy", "Waiting — finish sign-in in the browser")
        self._emit_log("Browser opened. Complete sign-in (SSO + MFA), then click "
                       "‘I've signed in’.")
        self._push_state()

    def _on_login_saved(self, payload):
        self._emit_log("Sign-in saved. Fast mode is available.")
        with self._lock:
            self._signin_results.pop("file", None)
            self._env_access.clear()
        self._end_task()
        self._maybe_autoscan("login")

    def _on_login_device_ok(self, payload):
        # A headed session proves interactive access, not silent reuse.
        # The subsequent check can establish whether Edge works on its own.
        with self._lock:
            self._record_signin("device", "manual")
            self._env_access.clear()
        self._emit_log("You signed in with Edge. This session could not be saved for fast "
                       "mode. Use Check Edge sign-in to test automatic access.")
        self._refresh_auth()
        self._end_task()
        self._maybe_autoscan("login")

    def _on_login_failed(self, payload):
        if payload:
            self._emit_log(payload)
            self._emit_modal("info", "Session could not be saved", payload)
            self._end_task()
            return
        self._emit_log("Sign-in wasn't completed — no new session was saved.")
        self._emit_modal(
            "info", "Sign-in not completed",
            "It doesn't look like you finished signing in, so no session was saved.\n\n"
            "Choose ‘Sign in’ and complete sign-in until the TSMIS report page loads — "
            "then click “I've signed in” in this window.")
        self._refresh_auth()
        self._end_task()

    def _on_check(self, payload):
        key, status, text = payload
        with self._lock:
            if key in self._checks:
                self._checks[key] = {"status": status, "text": text}
        self._push_state()

    def _on_cancelled(self, payload):
        self._emit_log("Cancelled.")
        self._set_dot("ok" if self._authed else "bad", "Idle")
        self._end_task()

    def _end_task(self):
        # Browser/auth failures and a cancel before launch also leave a saved
        # batch. Offer Resume immediately, while we still own the task gate.
        resume = self._pending_batch() if self._task == "batch" else None
        with self._lock:
            ended = self._task            # capture the kind before clearing it
            if ended == "batch":
                self._batch_resume = resume
            elif ended == "envscan":
                # Also covers cancellation or launch failure during handoff,
                # before EnvScanWorker could send its own terminal message.
                self._env_access = {k: v for k, v in self._env_access.items()
                                    if v.get("status") != "checking"}
            self._fast_run = False
            self._login_phase = None
            self._export_worker = None
            self._batch = None
            self._matrix = None
            self.pause_event.clear()      # never leak a paused state across runs
            self._coord.release()         # free the gate + drop the running job (RLock: nested-safe)
        self._refresh_auth()
        # R1-B07: run_ended carries the just-finished run's outcome additively
        # (completion + artifact), so a frontend handler has the result immediately.
        # Export -> the per-run card summary; batch -> the aggregate batch outcome
        # (P1-B02). Other tasks carry nothing (absent fields default to 'complete'
        # on the JS side).
        payload = {"t": "run_ended"}
        if ended == "export" and self._last_summary:
            payload["completion"] = self._last_summary.get("completion")
            payload["artifact"] = self._last_summary.get("artifact")
        elif ended == "batch":
            # P1-B02: start/resume CLEAR _last_batch_outcome, and _on_batch_done sets
            # the current run's outcome. So a None here means this batch ended via the
            # ERROR path (an auth/browser failure emits 'error', not 'batch_done', and
            # _on_error reaches here) before any environment outcome was recorded —
            # report it as FAILED, never the previous (successful) run's outcome.
            bo = self._last_batch_outcome or {"completion": outcome.FAILED,
                                              "artifact": outcome.PREVIOUS_PRESERVED}
            payload["completion"] = bo.get("completion")
            payload["artifact"] = bo.get("artifact")
        self._emit(payload)
        self._push_state()
        # Whatever just ended (matrix or not) frees the gate — pull the next
        # queued matrix job in. No-op when the queue is empty or another task
        # grabs the gate first (re-checked under the lock inside).
        self._try_start_next_matrix_job()

    # ---- single-flight task gate + input validation (bridge hardening) --------

    def _try_claim_task(self, name):
        """Atomically claim the single task slot: returns True if claimed, False
        if another task is already running. Use this instead of a separate
        'check' then later 'set' -- those two race, so two quick clicks (or a
        save dialog between them) could both pass the gate and start two
        workers."""
        return self._coord.try_claim(name)

    # Task kinds that never start a browser: they read and write workbooks only,
    # so the background sign-in check (which holds the Edge profile, not the
    # task gate) has nothing to collide with.
    _LOCAL_TASKS = frozenset({"consolidate", "compare", "validate"})

    def _interrupt_check(self):
        """Supersede only background work. Never touch the user's Stop event."""
        self._pending_check = None
        if self._active_check:
            self._active_check_supersede.set()

    def _claim_task_error(self, name, needs_browser=None):
        """Only a real user task can hold the gate. A check yields on the
        first click, and local jobs can run alongside it unchanged."""
        if needs_browser is None:
            needs_browser = name not in self._LOCAL_TASKS
        with self._lock:
            if not self._try_claim_task(name):
                return {"error": "A task is already running."}
            if needs_browser:
                self._interrupt_check()
        return None

    def _start_browser_worker(self, worker, *, exclusive=False):
        """Accept the user's job immediately. Saved-session probes have their
        own browser. Only a persistent Edge profile (or a maintenance operation
        on browser files) needs a handoff, always off the bridge/pump thread."""
        with self._lock:
            self._interrupt_check()
            probe = self._active_worker
            epoch = self._coord.current_epoch()
        q = self._gated_queue()
        cancel = (self.login_cancel if self._task == "login" else
                  self.cancel_event if self._task in contract.CANCELLABLE else None)

        def start():
            try:
                if not self._closing and self._coord.is_live(epoch):
                    if cancel and cancel.is_set():
                        q.put(("cancelled", None))
                    else:
                        worker.start()
            except Exception:
                log.exception("could not start browser worker")
                q.put(("error", ("general", "The browser could not start. Please try again.")))

        if probe is None or (not exclusive and not probe.device) or not probe.is_alive():
            start()
            return

        def handoff():
            deadline = time.monotonic() + 45
            while probe.is_alive():
                if self._closing or not self._coord.is_live(epoch):
                    return
                if cancel and cancel.is_set():
                    q.put(("cancelled", None))
                    return
                if time.monotonic() >= deadline:
                    q.put(("error", ("general", "The previous browser did not close. "
                                     "Restart the app before trying again.")))
                    return
                probe.join(0.1)  # close on the owning Playwright thread
            start()

        try:
            threading.Thread(target=handoff, name="browser-handoff", daemon=True).start()
        except RuntimeError:
            log.exception("could not schedule browser handoff")
            q.put(("error", ("general", "Could not start the browser.")))

    def _release_task(self):
        """Drop a slot claimed by _try_claim_task before a worker actually
        started (e.g. the user cancelled the save dialog), so the next action
        isn't blocked by a phantom task."""
        self._coord.release()

    def _gated_queue(self):
        """The worker->GUI queue a JUST-CLAIMED worker must post to: a thin proxy that
        tags each terminal with the current claim's epoch (P7a-B01). The gate is held by
        the caller, so `current_epoch()` is this claim's identity; a later/duplicate
        terminal tagged with it is then dropped once a successor has taken the gate. Every
        gate-owning worker is started with this (never the raw `self._q`) so no terminal
        is left untagged."""
        return _StampedQueue(self._q, self._coord.current_epoch())

    @staticmethod
    def _pick_report(registry, idx):
        """Bounds-checked registry row for a UI-supplied index, or None for a
        bad (out-of-range / non-numeric) index -- a malformed bridge call can't
        IndexError its way to an unhandled state or leave a task slot stuck."""
        try:
            i = int(idx)
        except (TypeError, ValueError):
            return None
        return registry[i] if 0 <= i < len(registry) else None

    @staticmethod
    def _safe_day(day):
        """Validate a consolidate/compare 'day' (run-folder name) from the
        bridge: None/empty (newest) or an EXISTING run folder. Anything else --
        a traversal like '..\\..\\Windows' or a stale name -- is rejected, so a
        crafted day can never resolve a path outside the output area. Returns
        the validated day (or None); raises ValueError otherwise."""
        day = (day or "").strip()
        if not day:
            return None
        if day in list_output_days():
            return day
        raise ValueError("That export folder isn't available — pick one from "
                         "the list.")

    @staticmethod
    def _resolve_under_output(name):
        """Resolve a run-folder NAME (from a dropdown, not Browse…) to an
        absolute path, rejecting any traversal that escapes OUTPUT_ROOT. Browse…
        hands in absolute paths and is handled separately by the caller."""
        root = OUTPUT_ROOT.resolve()
        p = (OUTPUT_ROOT / name).resolve()
        if p != root and root not in p.parents:
            raise ValueError("That folder is outside the output area.")
        return p

    def _finish_export(self, results):
        # results is [(spec, RunResult), ...] -- one entry per report type run
        # (partial if cancelled before the later reports started).
        cancelled = self.cancel_event.is_set()
        summary = self._build_export_summary(results, cancelled) if results else None
        with self._lock:
            self._last_results = results
            self._last_summary = summary
            self._last_run_folder = (summary or {}).get("run_folder")
        self._emit_log("")
        if not results:
            self._emit_log("No reports completed.")
            self._end_task()
            return
        total_saved = total_failed = 0
        for spec, result in results:
            handled = (result.saved + len(result.exists) + len(result.empty)
                       + len(result.user_skipped) + len(result.failed))
            total_saved += result.saved
            total_failed += len(result.failed)
            prefix = f"{spec.label}: " if len(results) > 1 else "Done. "
            self._emit_log(f"{prefix}{handled} routes handled — saved {result.saved}, "
                           f"already had {len(result.exists)}, empty {len(result.empty)}, "
                           f"skipped {len(result.user_skipped)}, failed {len(result.failed)}.")
            if result.failed:
                self._emit_log(f"  Failed routes: {result.failed}")
            if result.report_path:
                self._emit_log(f"  Run report auto-saved: {result.report_path}")
        if len(results) > 1:
            self._emit_log(f"All reports done — total saved {total_saved}, "
                           f"total failed {total_failed}.")
        self._flash_taskbar()
        self._end_task()

    def _build_export_summary(self, results, cancelled, aborted=False):
        """JSON-safe per-report outcome of an export, kept in state so the GUI
        can show a persistent completion card (counts, Open folder, Retry
        failed) after the run instead of relaxing straight to idle.

        Carries the producer/store-owned outcome (P1): each report's `completion`
        + `artifact` (set by the store-swap layer; falls back to the count-derived
        completion for a non-store run), and a RUN-level `completion`/`artifact` the
        card and the run_ended event key on. `aborted` = a multi-report run that did
        NOT finish every selected report (an exception after an earlier one), so its
        completion can't be derived solely from the reports that DID finish."""
        reports = []
        totals = {"saved": 0, "exists": 0, "empty": 0, "skipped": 0, "failed": 0}
        run_folder = None
        completions = []
        for spec, result in results:
            counts = {"saved": result.saved, "exists": len(result.exists),
                      "empty": len(result.empty), "skipped": len(result.user_skipped),
                      "failed": len(result.failed)}
            for k, v in counts.items():
                totals[k] += v
            if result.output_dir and run_folder is None:
                run_folder = str(Path(result.output_dir).parent)
            rcompletion = result.completion or outcome.run_completion(result, cancelled=cancelled)
            completions.append(rcompletion)
            reports.append({"label": spec.label, **counts,
                            "completion": rcompletion,
                            "artifact": result.artifact or outcome.NONE,
                            "failed_routes": list(result.failed),
                            "output_dir": result.output_dir,
                            "report_path": result.report_path})
        # Run-level completion = a REDUCER over the per-report completions, NEVER
        # re-derived from summed counts (where one complete report would mask
        # another's no_data — P1-B04). Run-level artifact = the most telling
        # per-report outcome (a preserved last-good wins over a promotion).
        completion = outcome.reduce_completion(completions, cancelled=bool(cancelled),
                                               aborted=bool(aborted))
        arts = [r["artifact"] for r in reports]
        run_artifact = next((a for a in (outcome.PREVIOUS_PRESERVED, outcome.PROMOTED,
                                         outcome.NEW_UNPROMOTED) if a in arts), outcome.NONE)
        return {"reports": reports, "totals": totals,
                "failed_total": totals["failed"], "cancelled": bool(cancelled),
                "aborted": bool(aborted),
                "completion": completion, "artifact": run_artifact,
                "run_folder": run_folder}

    def _flash_taskbar(self):
        """Flash the taskbar button when a run finishes and the window isn't in
        front, so someone who switched away gets nudged back. Pure ctypes/Win32
        from the gui-pump worker thread -- the same safe, off-STA pattern as the
        icon setter (never the WinForms STA thread). Honors notify_on_finish;
        best-effort, never affects the app."""
        try:
            if not settings.get("notify_on_finish"):
                return
            hwnd = self._find_own_window(APP_NAME)
            if not hwnd:
                return
            gui_win32.flash_taskbar(hwnd)
        except Exception as e:
            log.info("taskbar flash skipped (%s: %s)", type(e).__name__, e)

    def _finish_consolidate(self, result):
        is_comparison = (
            getattr(result, "operation_kind", None) == "comparison"
            or getattr(result, "comparison_outcome", None) is not None)
        if result.status == "ok":
            for line in result.summary_lines:
                self._emit_log(line)
            if is_comparison:
                head = (result.summary_lines[0] if result.summary_lines
                        else "Comparison finished.")
                try:
                    published = consolidation_meta.require_published_comparison(
                        result.output_path, result)
                except ValueError as e:
                    self._set_dot("bad", "Result untrusted")
                    self._emit_log(f"ERROR: comparison result is untrusted: {e}")
                    self._emit_modal(
                        "error", "Comparison result untrusted",
                        "The workbook's published outcome could not be verified. "
                        "Do not rely on it; close any open copy and run the "
                        f"comparison again.\n\n{e}")
                else:
                    typed = published.comparison_outcome
                    self._set_dot("ok" if self._authed else "bad", "Done")
                    if typed.completion == outcome.PARTIAL:
                        partial_reasons = []
                        if typed.pairing_quality == "capped":
                            partial_reasons.append(
                                "At least one duplicate group exceeded the exact-"
                                "pairing limit, so its displayed counts use "
                                "deterministic positional fallback. Re-scope and "
                                "run again to certify row identity.")
                        if (typed.coverage_diagnostics or typed.warnings
                                or typed.failures):
                            partial_reasons.append(
                                "Some input coverage was incomplete.")
                        if not partial_reasons:
                            partial_reasons.append(
                                "The typed outcome is partial for a recorded "
                                "non-certifying condition.")
                        self._emit_modal(
                            "warning", "Comparison incomplete",
                            head + "\n\n" + " ".join(partial_reasons)
                            + " The workbook contains observed differences, but "
                            "this is not a complete match/difference certification.")
                    elif typed.verdict == "match":
                        self._emit_modal("info", "Everything matches",
                                         head + "\n\n"
                                         "The saved workbook has the full "
                                         "breakdown and self-checks.")
                    else:
                        self._emit_modal(
                            "warning", "Differences found",
                            head + "\n\nOpen the saved workbook for the "
                            "cell-by-cell breakdown (Summary → Comparison → "
                            "Only-in sheets).")
            else:
                self._set_dot("ok" if self._authed else "bad", "Done")
        elif result.status == "cancelled":
            self._emit_log(result.message or "Cancelled.")
        else:
            self._emit_log(f"ERROR: {result.message}")
            self._emit_modal(
                "error", "Comparison failed" if is_comparison else "Consolidation failed",
                result.message)
        self._flash_taskbar()
        self._end_task()

    def _on_checks_done(self, results):
        with self._lock:
            self._checks_running = False
        # If the *selected* browser isn't usable, tell the user what will happen.
        usable = [c for c in BROWSER_CHANNELS if results.get(c) == "ok"]
        sel = self._channel
        if sel and results.get(sel) != "ok":
            if usable:
                # Only a browser the user PICKED "can't be used right now". With
                # no pick, `sel` is just the first in the default order, and on
                # an Edge-only PC that line read like a fault at every launch.
                picked = settings.get_export_browser() in ("chrome", "chromium")
                self._emit_log(
                    (f"Note: {CHANNEL_LABELS[sel]} can't be used right now — "
                     if picked else
                     f"{CHANNEL_LABELS[sel]} isn't available on this PC — ")
                    + f"exports will use {CHANNEL_LABELS[usable[0]]} instead.")
            else:
                self._emit_log("Warning: no usable web browser was found. Install Microsoft "
                               "Edge (or Google Chrome) before running an export.")
        self._push_state()
        # Browsers are probed and the saved login (if any) is known: the right
        # moment for the automatic environment check.
        if not self._maybe_autoscan("startup"):
            self._maybe_active_env_check("startup")

    def _maybe_autoscan(self, reason):
        """The optional six-site pass uses the same advisory worker as a
        selected-site check. Only the explicit Settings button owns a task."""
        key = "env_check_after_start" if reason == "startup" else "env_check_after_signin"
        if not settings.get(key):
            return False
        return self._maybe_active_env_check(reason, scan_all=True)

    def _maybe_active_env_check(self, reason, *, scan_all=False):
        with self._lock:
            if self._closing or self._task:
                return False
            device = reason == "retry" or (reason != "saved" and not has_valid_auth())
            if device and reason != "retry" and not (self._device_ok or self._edge_primed()):
                return False
            if self._active_check:
                if reason != "startup":
                    # Rapid switches coalesce to the newest selection. Never
                    # clear a cancellation event still owned by a prior check.
                    self._active_check_supersede.set()
                    self._pending_check = (reason, scan_all)
                return True
            src, env = self._selected_site
            self._active_check_seq += 1
            self._active_check_supersede = threading.Event()
            self._active_worker = ActiveEnvCheckWorker(
                self._q, src, env, self._active_check_seq,
                supersede=self._active_check_supersede, device=device, scan_all=scan_all)
            self._active_check = True
            self._selected_checked = False
            log.info("automatic check: %s (%s-%s, device=%s, all=%s)", reason, src, env,
                     device, scan_all)
            try:
                self._active_worker.start()
            except Exception:
                self._active_check = False
                self._active_worker = None
                log.exception("background sign-in check could not start")
                return False
        self._push_state()
        return True

    @_api_method
    def check_saved_signin(self):
        """Recheck the saved method without taking the task slot."""
        with self._lock:
            if not has_valid_auth():
                self._refresh_auth()
                return {"error": "No usable saved sign-in. Choose Sign in to save one."}
        if not self._maybe_active_env_check("saved"):
            return {"error": "Finish the current task before checking the saved sign-in."}
        return {"ok": True}

    @_api_method
    def retry_edge_signin(self):
        """Always try the persistent Edge profile, even with a saved file."""
        if not self._maybe_active_env_check("retry"):
            return {"error": "Finish the current task before checking Edge."}
        return {"ok": True}

    @staticmethod
    def _active_env_outcome(payload):
        """The ONE line the background sign-in check ends on.

        Four outcomes, from the fields the check already posts. `via_device`
        means it signed in with NO saved file, which is what actually proves
        Edge one-click; `signed_in` with a saved file means the stored session
        is still good. A check that yielded the Edge profile to a user task
        reports NEITHER signed in nor a reason, so it must not be read as a
        failed sign-in — it never finished. UI-neutral by the console-free
        rule: no window, file or menu names.
        """
        if payload.get("signed_in"):
            if payload.get("via_device"):
                return ("Sign-in check finished: signed in with Edge device "
                        "sign-in — no saved login needed.")
            return ("Sign-in check finished: the saved sign-in still works.")
        reason = (payload.get("reason") or "").strip()
        if reason:
            return f"Sign-in check finished: NOT signed in — {reason}"
        return ("Sign-in check stopped early to free the browser for another "
                "task — the saved sign-in was not re-checked.")

    def _on_active_env_done(self, payload):
        with self._lock:
            if not self._active_check or payload.get("seq") != self._active_check_seq:
                return
            yielded = self._active_check_supersede.is_set()
            self._active_check = False
            self._active_worker = None
            pending, self._pending_check = self._pending_check, None
            if not yielded:
                path = "file" if payload.get("had_file") else "device"
                status = payload.get("status", "error")
                if not self._selected_checked:
                    self._clear_stale_access(path, status)
                self._record_signin(path, status)
                self._refresh_auth()
        if pending and self._maybe_active_env_check(pending[0], scan_all=pending[1]):
            return
        if not yielded:
            self._emit_log(self._active_env_outcome(payload))
            self._emit({"t": "matrix_refresh"})
        self._push_state()

    def _on_update_status(self, payload):
        """UpdateWorker's whole-state posts. `manual` (user clicked) decides
        whether quiet outcomes (up to date / a failed launch check) reach the
        log pane; tsmis.log always has the full story from updater.py."""
        manual = payload.pop("manual", False)
        info = payload.pop("_info", None)
        with self._lock:
            if info is not None:
                self._update_info = info
            self._update = payload
        phase = payload.get("phase")
        ver = payload.get("version")
        revert = payload.get("revert", False)
        if phase == "available":
            if payload.get("can_apply"):
                size = f" ({payload['size_mb']} MB)" if payload.get("size_mb") else ""
                self._emit_log(f"Update available: v{ver}{size} — click "
                               f"‘Update to v{ver}’ in the title bar to install it.")
                # An update being offered WHILE the helper log ends in a
                # failure means the last attempt rolled back — say so instead
                # of looking like nothing ever happened.
                fail = updater.last_swap_failure()
                if fail:
                    log.warning("update: previous swap rolled back: %s", fail)
                    self._emit_log("Heads-up: the previous update attempt could "
                                   "not be applied and the old version was "
                                   "restored. Trying again usually works — "
                                   "close any window showing the app's folder "
                                   "first. (Details: update_helper.log in the "
                                   "logs folder.)")
            else:
                self._emit_log(f"Update available: v{ver}. This app folder isn't "
                               "writable, so the title-bar button opens the download "
                               "page instead — extract the new zip into a folder you "
                               "can write to.")
        elif phase == "none" and manual:
            if revert:
                self._emit_log("Revert: no earlier version was found to go back to.")
            else:
                self._emit_log(f"You're on the latest version (v{__version__}).")
        elif phase == "staged":
            if revert:
                self._emit_log(f"Previous version v{ver} is downloaded and ready — "
                               f"click ‘Restart to revert’ when you're done working "
                               f"(the app closes, reinstalls v{ver}, and reopens).")
            else:
                self._emit_log(f"Update v{ver} is downloaded and ready — click "
                               "‘Restart to update’ when you're done working "
                               "(the app closes, updates itself, and reopens).")
        elif phase == "failed" and manual:
            self._emit_log(f"Update problem: {payload.get('note')} "
                           "(details are in the log file)")
        self._push_state()

    def _start_update_check(self, manual=False):
        mode, why = updater.update_support()
        if mode == "off":
            log.info("update check skipped: %s", why)
            if manual:
                self._emit_log("Update check: not available in a development run.")
            return
        if mode == "link":
            log.info("update: link-only mode (%s)", why)
        with self._lock:
            self._update = {"phase": "checking"}
        if manual:
            self._emit_log("Checking for updates…")
        self._push_state()
        UpdateWorker(self._q, "check", manual=manual).start()

    def _on_error(self, payload):
        kind, message = payload
        self._emit_log(f"ERROR: {message}")
        # An error that ENDS A MATRIX JOB (only auth / browser-not-found reach here
        # from the matrix workers — both unrecoverable this session) would hit every
        # queued EXPORT the same way. CMP-AUD-088: the matrix queue is SHARED, though —
        # compare / evidence / tsn_consolidate jobs are LOCAL workbook/PDF operations
        # that never authenticate, so they must survive an auth/browser failure. Drop
        # ONLY the auth-dependent exports (so they can't cascade into a modal storm);
        # _end_task then continues the retained local jobs. The user fixes the cause +
        # re-queues the exports.
        with self._lock:
            was_matrix = self._current_job is not None
            cleared = retained = 0
            if was_matrix:
                cleared, retained = self._coord.drop_matching(
                    self._matrix_job_needs_auth)
        if cleared:
            self._emit_log(f"Cleared {cleared} queued re-export job(s) that need sign-in "
                           "— fix the problem above, then re-queue them.")
        if retained:
            self._emit_log(f"Kept {retained} queued local comparison/evidence job(s) — "
                           "they don't need sign-in and will continue.")
        if kind == "auth":
            self._emit_modal("warning", "Sign in to continue",
                             f"{message}\n\nChoose Sign in, then start the export again. "
                             "Existing route files are checked before downloading. "
                             "Local comparisons need no sign-in.")
        else:
            self._set_dot("bad", "Error")
            self._emit_modal("error", "Error",
                             f"{message}\n\nMore details are in the log file.")
        # P1-B02 (narrowed): a batch that FAILS mid-run (auth/browser) still finished
        # some environments before the fatal error (BatchWorker marked them done + kept
        # their stores). Preserve that progress so the terminal reads PARTIAL when ≥1 env
        # completed, reserving FAILED for a batch that completed zero. _last_batch_outcome
        # is None here (start/resume cleared it; the fatal path emits 'error', not
        # 'batch_done'); _batch carries the live done-count from the last batch_progress.
        if self._task == "batch" and self._last_batch_outcome is None:
            done = (self._batch or {}).get("done", 0)
            self._last_batch_outcome = {
                "completion": outcome.PARTIAL if done else outcome.FAILED,
                "artifact": outcome.PREVIOUS_PRESERVED}
        self._flash_taskbar()        # a task ended (with an error) — nudge if away
        self._end_task()
        if was_matrix:               # the failed cell stays as-is; refresh both grids
            self._emit({"t": "matrix_refresh"})

    # ======================= JS-callable api methods ==========================

    @_api_method
    def get_initial_state(self):
        if not self._started:
            self._started = True
            restore_gui_site()
            self._selected_site = get_site()
            self._refresh_auth()
            self._start_checks_locked()
            self._start_update_check()       # quiet unless an update exists
            self._batch_resume = self._pending_batch()   # offer to resume an interrupted batch
            for note in install_location_notes():
                self._emit_log(note)
        return {
            "app_name": APP_NAME,
            "version": __version__,
            "output_root": str(OUTPUT_ROOT),
            "log_dir": str(LOG_DIR),
            # Bridge enum SSOT (P7a): the canonical task / terminal-kind / env-access
            # vocabulary, so ui/contract.js (P9) is checked against the backend, not
            # re-hardcoded. See scripts/contract.py.
            "contract": contract.initial_state_enums(),
            # The report-list metadata (Export / Consolidate / Compare tab lists) is
            # built by the PURE module-level `_report_list_payload()` so it is also a
            # safe read-only oracle for the catalog parity check (P4-R05).
            **_report_list_payload(),
            "routes": list(ROUTES),
            "channels": [{"id": c, "label": CHANNEL_LABELS[c],
                          "short": _CHANNEL_SHORT.get(c, CHANNEL_LABELS[c])}
                         for c in BROWSER_CHANNELS],
            "channel": self._channel,
            "sources": [{"id": s, "label": DATA_SOURCE_LABELS[s]} for s in DATA_SOURCES],
            "envs": [{"id": e, "label": ENVIRONMENT_LABELS[e]} for e in ENVIRONMENTS],
            "site": dict(zip(("source", "environment"), get_site())),
            "fast": {"default": default_worker_count(), "max": MAX_WORKERS},
            "settings": self.get_settings(),
            "batch_resume": self._batch_resume,
            "batch_dest": settings.get_batch_dest(),
            "state": self._state_snapshot(),
        }

    @_api_method
    def ui_ready(self):
        self._ready.set()
        log.info("ui ready (first render done)")
        return True

    @_api_method
    def ui_event(self, name):
        ui_log.info("ui: %s", name)
        return True

    @_api_method
    def log_js_error(self, message):
        logging.getLogger("tsmis.crash").error("uncaught JS error: %s", message)
        return True

    # ---- header controls -----------------------------------------------------

    @_api_method
    def set_export_browser(self, channel):
        """Pick which Chromium-class browser does normal exports / fast mode /
        the login capture. Only 'chrome' or 'chromium' (Edge stays the implicit
        one-click sign-in path + ultimate fallback, not a user-pickable export
        browser). Persisted across sessions."""
        if channel in ("", "auto"):
            channel = ""                     # clear → auto (Chrome-first default)
        elif channel not in ("chromium", "chrome"):
            return {"error": f"not a selectable export browser: {channel}"}
        settings.set_export_browser(channel)
        with self._lock:
            self._channel = channel or BROWSER_CHANNELS[0]
        set_preferred_channel(channel or None)   # None → default; Edge stays a fallback
        self._emit_log("Export browser set to "
                       + (CHANNEL_LABELS[channel] if channel else "automatic (Chrome-first)")
                       + " (Microsoft Edge is still used for one-click sign-in "
                       "and as a fallback).")
        self._push_state()
        return {"ok": True}

    @_api_method
    def set_site(self, source, environment):
        with self._lock:
            if self._task:
                return {"error": "The export selection is in use. Wait for the current task to finish."}
            if source not in DATA_SOURCES or environment not in ENVIRONMENTS:
                return {"error": "Choose a listed data source and environment."}
            # Persist only an explicit choice. Batch and matrix workers use
            # set_site directly to retarget a single step and then restore it.
            try:
                settings.set_site_selection(source, environment)
            except OSError as exc:
                log.warning("site: could not save selection (%s: %s)", type(exc).__name__, exc)
                return {"error": "Could not save this selection. Check that the data folder is writable."}
            set_site(source, environment)
            self._site_changed()
        self._emit_log(f"Export selection saved: {DATA_SOURCE_LABELS[source]} / "
                       f"{ENVIRONMENT_LABELS[environment]}.")
        self._push_state()
        self._maybe_active_env_check("site_switch")
        return {"ok": True}

    def _start_checks_locked(self):
        with self._lock:
            self._checks_running = True
            for key, item in self._checks.items():
                self._checks[key] = {"status": "busy",
                                     "text": item["text"].split(":")[0] + ": checking…"}
        CheckWorker(self._q).start()

    @_api_method
    def start_checks(self):
        if self._task:                       # never probe mid export/login
            return {"error": "busy"}
        self._start_checks_locked()
        self._push_state()
        return {"ok": True}

    # ---- run report / folders -----------------------------------------------------

    @_api_method
    def save_run_report(self):
        """Save a copy of the last run's per-route report to a chosen location.
        For a multi-report run this is one combined CSV. Every run is also
        auto-saved per report under output/run_reports/."""
        with self._lock:
            results = list(self._last_results)
        if not results:
            return {"error": "No completed run to save yet."}
        if len(results) == 1:
            spec, _result = results[0]
            default = f"run_report_{spec.subdir}_{time.strftime('%Y%m%d_%H%M%S')}.csv"
        else:
            default = f"run_report_multi_{time.strftime('%Y%m%d_%H%M%S')}.csv"
        picked = pick_path(self._window, 
            webview.SAVE_DIALOG, save_filename=default,
            file_types=("CSV file (*.csv)",))
        if not picked:
            return {"cancelled": True}
        path = Path(picked)
        if len(results) == 1:
            spec, result = results[0]
            run_report.write_run_report(result, spec.label, path)
        else:
            run_report.write_run_report_multi(
                [(spec.label, result) for spec, result in results], path)
        self._emit_log(f"Run report saved: {path}")
        return {"saved": str(path)}

    def _open_folder(self, folder):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            os.startfile(str(folder))        # Windows
            ui_log.info("opened folder: %s", folder)
        except Exception as e:
            log.warning("could not open folder %s (%s: %s)", folder, type(e).__name__, e)
            self._emit_modal("error", "Could not open folder", str(e))

    def _open_file(self, path):
        """Open a FILE with its default app (Excel for .xlsx). Unlike
        _open_folder it never creates anything — the caller has already checked
        the file exists."""
        try:
            os.startfile(str(path))          # Windows; launches the associated app
            ui_log.info("opened file: %s", path)
        except Exception as e:
            log.warning("could not open file %s (%s: %s)", path, type(e).__name__, e)
            self._emit_modal("error", "Could not open file", str(e))

    @_api_method
    def open_output_folder(self):
        self._open_folder(OUTPUT_ROOT)
        return {"ok": True}

    @_api_method
    def open_logs_folder(self):
        self._open_folder(LOG_DIR)
        return {"ok": True}

    @_api_method
    def open_consolidated_folder(self, report_key, day):
        # Same WS5 guards as its siblings: resolve the report KEY and validate
        # the day (no traversal into a folder outside OUTPUT_ROOT -- this method
        # mkdir+opens the resolved path via _open_folder).
        row = self._pick_report(CONSOLIDATE_REPORTS, consolidate_index_for_key(report_key))
        if row is None:
            return {"error": "That report isn't available — please reopen the tab."}
        try:
            day = self._safe_day(day)
        except ValueError as e:
            return {"error": str(e)}
        _label, mod = row
        self._open_folder(mod.out_path_for(day).parent)
        return {"ok": True}


# ============================== window bootstrap ==============================

def _fatal_box(text):
    """Last-resort error surface for a windowed .exe (no console, no window)."""
    try:
        gui_win32.message_box(text, APP_NAME)        # MB_ICONERROR
    except Exception:
        pass


def _load_persistent_caches():
    """Read last session's digest + headline memos (off the startup path: the
    first snapshot simply misses whatever has not loaded yet)."""
    try:
        from paths import CACHE_DIR
        consolidation_meta.enable_persistent_caches(CACHE_DIR)
    except Exception as e:                                  # noqa: BLE001
        log.info("persistent caches unavailable (%s: %s)", type(e).__name__,
                 (str(e).splitlines() or [""])[0])


def run():
    """Create the window and run the GUI (blocks until the window closes)."""
    api = GuiApi()
    threading.Thread(target=_load_persistent_caches, daemon=True,
                     name="gui-caches").start()
    # Comparison / build jobs run in a worker process from here on, so they stop
    # competing with this window for the interpreter (see job_host). Only the
    # real app turns this on; the check suite and the console flow keep threads.
    job_host.enable(job_host._child_context)
    index = _ui_index_path()
    if not index.exists():
        log.critical("UI assets missing: %s", index)
        _fatal_box("The app's interface files are missing, so the window can't "
                   "open. Re-extract the app folder, or reinstall.\n\n"
                   f"(Expected at: {index})")
        raise SystemExit(1)

    # Open at a size that fits the screen (small laptops included); the layout
    # scrolls below ~980px wide, so nothing is ever cut off at the minimum.
    try:
        screen = webview.screens[0]
        width = min(1180, int(screen.width * 0.92))
        height = min(780, int(screen.height * 0.90))
    except Exception:
        width, height = 1080, 720
    window = webview.create_window(
        APP_NAME, str(index), js_api=api,
        width=width, height=height, min_size=(560, 480),
        text_select=True)              # users copy log lines / paths
    api.attach(window)
    # Persistent app-owned WebView2 profile: pywebview's default private mode
    # writes a fresh Chromium profile into %TEMP% on EVERY launch (tens of MB,
    # leaked if the process is killed) and cold-starts the browser each time.
    # One stable folder under the app's data dir avoids both; the UI stores
    # nothing sensitive in it.
    debug = os.environ.get("TSMIS_UI_DEBUG", "").strip().lower() in ("1", "true", "yes")
    if not debug:
        try:
            debug = bool(settings.get("ui_devtools"))   # Settings-tab toggle
        except Exception as e:
            log.info("devtools toggle unreadable (%s: %s); staying off",
                     type(e).__name__, str(e).splitlines()[0] if str(e) else "")
    log.info("starting webview (window %dx%d, ui=%s, profile=%s%s)",
             width, height, index, WEBVIEW_PROFILE_DIR, ", debug" if debug else "")
    try:
        webview.start(gui="edgechromium", debug=debug, server=PageServer,
                      private_mode=False, storage_path=str(WEBVIEW_PROFILE_DIR))
    except PageServerError as e:
        log.critical("local window server failed to start", exc_info=True)
        _fatal_box("The app could not open a local connection for its window. "
                   "Please try again. If this continues, ask IT to check whether "
                   "the app can listen on 127.0.0.1 on this PC.\n\n"
                   f"Details: {e}\nLog file: {LOG_DIR}")
        raise SystemExit(1)
    except Exception as e:
        # Most likely causes: the WebView2 runtime is missing (ships with
        # Windows 10/11 and Edge), or the app folder came from a downloaded
        # zip that wasn't unblocked AND sits somewhere read-only, so the
        # startup self-unblock couldn't strip the Mark-of-the-Web either.
        log.critical("webview failed to start", exc_info=True)
        _fatal_box("The app window could not be created.\n\n"
                   "This tool displays its interface with Microsoft Edge "
                   "WebView2, which is part of Windows 10/11. Installing or "
                   "updating Microsoft Edge restores it.\n\n"
                   "If this folder was extracted from a downloaded zip, the "
                   "zip's 'blocked' flag can also cause this: right-click "
                   "the zip → Properties → tick Unblock → extract again "
                   "(into a folder you can write to, e.g. Desktop).\n\n"
                   f"Details: {type(e).__name__}: {e}\n"
                   f"Log file: {LOG_DIR}")
        raise SystemExit(1)
