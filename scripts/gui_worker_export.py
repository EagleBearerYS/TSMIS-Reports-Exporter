"""The export-side GUI workers (S2 / ARC-02, split from gui_worker.py).

ExportWorker (one or more bulk exports, engine Events -> GUI messages),
BatchWorker (Export Everything with the resumable manifest + the journaled
store swap), ConsolidateWorker (one consolidation run). Verbatim moves;
gui_worker re-exports these so every existing import keeps working.
"""
import base64
import dataclasses
import hashlib
import logging
import os
import shutil
import threading
from functools import partial
from pathlib import Path

import artifact_store
import batch_manifest
import outcome
import consolidation_meta
import owned_dir
from common import (ROUTES, AuthError, BrowserNotFoundError, PreflightError,
                    ReportUnavailableError, SiteUnreachableError,
                    DATA_SOURCE_LABELS,
                    ENVIRONMENT_LABELS, get_site, set_site)
from errors import AccessDeniedError, SavedSignInError, WrongSiteError
from auth_nav import has_valid_auth, reject_saved_signin
from events import Events
from exporter import run_export, run_export_combined, _wait_while_paused
from paths import env_tagged_filename, output_run_dir
from site_target import HOST_MAIN, combo_url, host_kind_for

log = logging.getLogger("tsmis.gui")


def _dev_site_hint(exc, src=None, env=None):
    """One more sentence for a report the MAIN site greys out: reports wait on
    the development site until they are approved, so that is where this one
    most likely is. Window guidance (it names a Settings button), which is why
    it is added here and not in the engine's own UI-neutral message. Empty for
    anything else, and when the run was already on another site."""
    if not isinstance(exc, ReportUnavailableError):
        return ""
    try:
        if src is None or env is None:
            src, env = get_site()
        if host_kind_for(src, env) != HOST_MAIN:
            return ""
    except Exception:  # silent-ok: a hint must never replace the real message
        return ""
    return (" Reports that are not approved for the main site yet exist only on "
            "the development site: Settings ▸ Use development site.")

def _swap_store_dir(live, staged, guard=None):
    """Replace `live` with the freshly-exported `staged` store folder, JOURNALED (P2/F2).

    The Export-Everything store used to rmtree the live folder BEFORE re-export, so a
    failed/crashed refresh destroyed the last-good copy. v0.18.0 delegates to
    `artifact_store.promote_store`: a journaled rename (live -> backup -> staging -> live)
    so a crash BETWEEN the renames is recovered on the next launch from the retained
    backup — there is never a window with zero copies, and a locked `live` keeps the
    last-good (the refresh is discarded), never a half-merged folder. Caller already
    gated on a COMPLETE producer outcome (F1) before promoting."""
    return artifact_store.promote_store(live, staged, guard=guard)


def _coalesce_groups(specs):
    """Group selected specs so both EDITIONS of one on-site report run together.

    Two selected reports coalesce when they share a `data_value` (the stable
    #customReport id) — i.e. they are the same on-site report saved two ways (the
    Excel export + the print-layout PDF: Highway Log, Intersection Detail, Highway
    Detail). Preserves first-occurrence order; a report with only one edition
    selected stays a group of one. Returns a list of spec-lists."""
    groups, index = [], {}
    for spec in specs:
        dv = getattr(spec, "data_value", None)
        if dv is not None and dv in index:
            index[dv].append(spec)
        else:
            g = [spec]
            groups.append(g)
            if dv is not None:
                index[dv] = g
    return groups


def _group_label(group):
    """Progress/log label for a coalesced group: the base report name, noting that
    both editions run together when a pair is coalesced (their spec.label is the
    shared dropdown text, e.g. 'Highway Log')."""
    if len(group) == 1:
        return group[0].label
    return f"{group[0].label} (Excel + PDF)"


class ExportWorker(threading.Thread):
    """Runs one OR MORE bulk exports, translating engine Events into GUI messages.

    `specs` may be a single ReportSpec or a list. Multiple report types run one
    after another (each reuses the proven engine), so in fast mode only `workers`
    browsers are ever open at once. Posts ('export_done', [(spec, RunResult), ...])
    when all selected reports finish (the list is partial if cancelled)."""

    def __init__(self, specs, queue, cancel_event, skip_event, workers=1, routes=None,
                 pause_event=None, auto_consolidate=False, out_base=None, day=None):
        super().__init__(daemon=True, name="export")
        # Accept a single spec or a list, so callers can't trip on the shape.
        self.specs = list(specs) if isinstance(specs, (list, tuple)) else [specs]
        self.q = queue
        self.cancel = cancel_event
        self.skip = skip_event
        self.pause = pause_event or threading.Event()    # B1: between-route hold
        self.auto_consolidate = bool(auto_consolidate)   # B2: combine after each
        self.out_base = Path(out_base) if out_base else None   # B3: always-current dest base
        self._batch_checkpoint = None        # only Export Everything may skip a disabled report
        # CMP-AUD-091: the by-day matrix captures its RUN DATE at dispatch and passes
        # it here, so every step (and any coalesced editions) writes into THAT day's
        # dated run folder rather than each independently re-resolving "today" — a
        # midnight crossing can no longer split the export or mismatch the chained
        # comparison. None = the normal "name the folder for today" behavior.
        self.day = day or None
        self._owned_root_lease = None
        # Absolute stage spelling -> stable directory identity.  A predictable
        # `.staging` pathname is never authority by itself.
        self._stage_ids = {}
        self.workers = workers              # >1 -> experimental parallel "fast mode"
        # None means "all routes"; otherwise the chosen subset. Stored as a
        # concrete list so the engine and the progress total agree.
        self.routes = list(routes) if routes is not None else list(ROUTES)
        self._total = len(self.routes)
        # route -> latest status, so the end-of-run retry pass (which re-reports a
        # route, e.g. failed -> saved) updates counts in place rather than
        # double-counting. Counts are derived from this map on each update. Reset
        # per report type so each report's progress starts clean.
        self._route_status = {}
        self._tally_lock = threading.Lock()  # fast mode: several threads call _on_route
        self._ownership_loss_lock = threading.Lock()
        self._ownership_loss_reported = False
        self._cur_label = ""               # report currently running (shown in progress)
        self._report_i = 0                 # 1-based index of the current report
        self._report_n = len(self.specs)   # how many reports this run will do
        # Live-preview requests: worker numbers whose browser should be
        # screenshotted at its next safe poll point. Set from the GUI thread
        # (request_screenshot), drained by the engine threads — hence the lock.
        self._shot_lock = threading.Lock()
        self._shot_requests = set()
        self._preview_count = min(self.workers or 1, self._total)

    def request_screenshot(self, worker_no):
        """GUI thread: ask browser `worker_no` (1-based) for a live screenshot.
        Answered via a ('preview_shot', ...) message at the worker's next safe
        poll point (≤ ~5 s during a report wait)."""
        with self._shot_lock:
            if type(worker_no) is not int or not 1 <= worker_no <= self._preview_count:
                return False
            self._shot_requests.add(worker_no)
            return True

    def _set_preview_count(self, count):
        """End any screenshots that can no longer arrive after a handoff."""
        with self._shot_lock:
            self._preview_count = count
            lost = {n for n in self._shot_requests if n > count}
            self._shot_requests.difference_update(lost)
        for n in lost:
            self.q.put(("preview_shot", (n, "", "That browser has finished.", "")))

    def _shot_wanted(self, worker_no):
        """Engine threads: one request = one screenshot."""
        with self._shot_lock:
            if worker_no in self._shot_requests:
                self._shot_requests.discard(worker_no)
                return True
            return False

    def _on_screenshot(self, worker_no, image, note, url=""):
        b64 = base64.b64encode(image).decode("ascii") if image else None
        self.q.put(("preview_shot", (worker_no, b64, note, url)))

    def _auto_consolidate(self, spec, result, events):
        """B2: build `spec`'s combined workbook right after its export, reusing
        the same Events sink so progress flows into the log. Runs inline on this
        worker thread (the single-task gate already holds the 'export' slot, so a
        separate ConsolidateWorker would deadlock). Skipped for export-only
        reports (no consolidator) and when nothing was saved. A consolidation
        failure is logged, never fatal — the export itself already succeeded."""
        from pathlib import Path
        from reports import consolidator_for_spec
        commit_guard = None
        if self.out_base is not None:
            self._require_store_lease("auto-consolidation write")
        mod = consolidator_for_spec(spec)
        if mod is None:
            self.q.put(("log", f"  Auto-consolidate: {spec.label} has no "
                               "consolidator — skipped."))
            return
        if not (result.saved or result.exists):
            self.q.put(("log", f"  Auto-consolidate: nothing to combine for "
                               f"{spec.label} — skipped."))
            return
        if self.out_base is not None:
            # The per-route files in input_dir carry an "<src-env> " name prefix
            # (env_tagged_filename) — fine for the consolidators, which discover
            # inputs by '*.xlsx'/'*.pdf' glob and pull the route from the END of
            # the name (or, for Ramp Summary, from the PDF text). The combined
            # workbook gets the same prefix so it self-labels in the store too.
            day, input_dir = None, self.out_base / spec.subdir
            out_path = (self.out_base / "consolidated"
                        / env_tagged_filename(mod.FILENAME, self.out_base.name))
            input_identity = owned_dir.directory_identity(input_dir)
            self._owned_root_lease.require_safe_descendant(
                input_dir, "auto-consolidation input read",
                directory_identity=input_identity)

            def commit_guard(path):
                # Keep both the promoted input store and each destination
                # spelling under the same still-current lease for the whole
                # long consolidation.
                return (self._owned_root_lease.is_safe_descendant(
                            input_dir, directory_identity=input_identity)
                        and self._owned_root_lease.is_safe_descendant(path))
        else:
            day = Path(result.output_dir).parent.name if result.output_dir else None
            input_dir = out_path = None
        self.q.put(("log", ""))
        self.q.put(("log", f"Auto-consolidating {spec.label}…"))
        try:
            res = mod.consolidate(events=events, confirm_overwrite=lambda _p: True,
                                  day=day, input_dir=input_dir, out_path=out_path,
                                  commit_guard=commit_guard)
            # P1-R01: persist the producer completion beside the workbook this writer
            # produced (the same reusable consolidated the matrix later reuses), through
            # the shared boundary — so an auto-consolidate partial can't be reused green.
            # A False return = the partial flag couldn't be recorded (the incomplete
            # combined file was discarded); surface it in the log (non-fatal — the export
            # itself already succeeded).
            if self.out_base is not None:
                self._require_store_lease("consolidation outcome write")
            if not consolidation_meta.write_outcome(
                    res.output_path or out_path, res,
                    extra=getattr(res, "producer_extra", None),
                    commit_guard=commit_guard):
                self.q.put(("log", "  Auto-consolidate: the outcome could not be recorded; "
                                   "the incomplete combined file was discarded (it will rebuild)."))
            lines = res.summary_lines or ([res.message] if res.message else [])
            for line in lines:
                self.q.put(("log", f"  {line}"))
        except Exception as e:
            log.exception("auto-consolidate failed for %s", spec.label)
            self.q.put(("log", f"  Auto-consolidate failed: {type(e).__name__} "
                               "(details in the log)."))

    def _on_route(self, route, status):
        with self._tally_lock:              # in fast mode this fires from many threads
            self._route_status[route] = status      # latest status wins (retry re-reports)
            counts = {"saved": 0, "empty": 0, "skipped": 0, "failed": 0, "exists": 0}
            for st in self._route_status.values():
                if st in counts:
                    counts[st] += 1
            msg = {"done": len(self._route_status), **counts}
        msg["total"] = self._total
        msg["route"] = route
        msg["report"] = self._cur_label
        msg["report_i"] = self._report_i
        msg["report_n"] = self._report_n
        self.q.put(("progress", msg))

    def _should_skip(self):
        if self.skip.is_set():
            self.skip.clear()               # one press skips one route
            return True
        return False

    def _is_cancelled(self):
        """Treat loss of the exact store lease like cancellation inside engines.

        The exporter polls this immediately before each report save (as well as
        between routes). That is the narrowest portable check before a save
        strategy opens its output path; final staging promotion is guarded at
        every filesystem mutation separately.
        """
        if self.cancel.is_set():
            return True
        lease = self._owned_root_lease
        stages_current = (lease is None or all(
            lease.is_safe_descendant(stage, directory_identity=identity)
            for stage, identity in list(self._stage_ids.values())))
        if lease is None or (lease.is_current() and stages_current):
            return False
        with self._ownership_loss_lock:
            if not self._ownership_loss_reported:
                self._ownership_loss_reported = True
                msg = ("The Export Everything destination changed while the export "
                       "was running. No further report files will be written or promoted.")
                log.error(msg)
                self.q.put(("log", msg))
        return True

    def _build_events(self):
        """The Events sink for this worker — shared by run() (one export) and by
        BatchWorker, which reuses _run_specs once per environment (B3)."""
        events = Events(
            on_log=lambda t: self.q.put(("log", t)),
            on_route=self._on_route,
            should_skip=self._should_skip,
            is_cancelled=self._is_cancelled,
            on_status=lambda w, t: self.q.put(("worker_status", (w, t))),
            screenshot_wanted=self._shot_wanted,
            on_screenshot=self._on_screenshot,
            is_paused=self.pause.is_set,
        )
        # Export engines consult this immediately before every route save. It
        # remains additive so direct/non-store Events users keep their old API.
        events.destination_guard = self._destination_guard
        return events

    def _run_specs(self, events, results):
        """Run every selected report once against the CURRENT site, appending
        (spec, RunResult) to `results`. Posts log/progress/worker_status and the
        B2 auto-consolidate; does NOT post export_done/error — the caller owns the
        run lifecycle (run() for one export; BatchWorker once per environment for
        B3). Appends as it goes so a mid-run exception still leaves partials.

        When BOTH editions of one on-site report are selected (same data_value,
        e.g. Highway Log Excel + Highway Log PDF), the run COALESCES them — the
        report is generated once per route and both files are saved off that
        single render — on BOTH paths: sequentially via run_export_combined
        (v0.19.2) and in fast mode via run_export_parallel_combined (v0.32.0,
        owner item 1/19 — N browsers over routes exactly as before, each route
        generated once with every edition saved off the same page)."""
        fast = bool(self.workers and self.workers > 1)
        groups = _coalesce_groups(self.specs)
        # Ownership is deletion authority, so claim the store only when this
        # invocation has real work and only through create-and-mark semantics.
        # A pre-existing untrusted folder blocks before staging/report writes.
        if (self.out_base is not None and groups
                and not self.cancel.is_set()):
            self._owned_root_lease = owned_dir.require_owned_dir_lease(
                self.out_base, kind="store")
        self._report_n = len(groups)
        for gi, group in enumerate(groups, 1):
            if self.cancel.is_set():
                break
            self._report_i = gi
            self._cur_label = _group_label(group)
            with self._tally_lock:
                self._route_status = {}         # fresh counts for this report
            if self._report_n > 1:
                self.q.put(("log", ""))
                self.q.put(("log", f"===== Report {gi} of {self._report_n}: {self._cur_label} ====="))
            # Reset the progress bar/counts for this report so the GUI doesn't
            # show the previous report's tally while this one spins up.
            self.q.put(("progress", {
                "done": 0, "total": self._total, "route": "—",
                "saved": 0, "empty": 0, "skipped": 0, "failed": 0, "exists": 0,
                "report": self._cur_label, "report_i": gi, "report_n": self._report_n,
            }))
            # B3 stage-and-swap: prep each edition's live dir + fresh `.staging`
            # sibling + env-tagged run_spec (see _prep_edition).
            preps = []
            try:
                for spec in group:
                    preps.append(self._prep_edition(spec))
            except Exception:
                for _o, created_stage, _rs, _rd in preps:
                    if created_stage is not None:
                        try:
                            self._discard_stage(
                                created_stage, "failed-preparation staging cleanup")
                        except owned_dir.OwnershipError as e:
                            log.warning("store staging cleanup skipped: %s", e)
                raise
            try:
                if self.out_base is not None:
                    self._require_store_lease("export write")
                try:
                    edition_results = self._export_group(group, preps, events, fast)
                except SavedSignInError:
                    # All fast browsers are still unopened at this boundary.
                    # Retry this group once in the same stage, before any route
                    # writes, with the ordinary one-browser device sign-in.
                    if events.is_cancelled():
                        raise
                    reject_saved_signin()
                    self._set_preview_count(1)
                    self.q.put(("signin_status", (get_site(), "device", "trying", 1)))
                    events.on_log("The saved sign-in did not work. Trying Microsoft "
                                  "Edge with this PC’s work account in one browser…")
                    fast = False
                    edition_results = self._export_group(group, preps, events, fast)
                if self._batch_checkpoint and len(edition_results) != len(group):
                    raise PreflightError("The export returned an incomplete set of report editions. "
                                         "Previous files were kept.")
            except Exception as exc:
                # A crash must NOT cost the last-good copy: drop every staging dir,
                # leave the live folders as they were, let the caller handle it.
                for _o, stage_dir, _rs, _rd in preps:
                    if stage_dir is not None:
                        try:
                            self._discard_stage(
                                stage_dir, "crashed-export staging cleanup")
                        except owned_dir.OwnershipError as e:
                            log.warning("store staging cleanup skipped: %s", e)
                if self._batch_checkpoint and isinstance(exc, ReportUnavailableError):
                    # Only a positively identified disabled site option. An
                    # ambiguous/missing menu item is still a preflight failure.
                    self._batch_checkpoint(group, unavailable=exc)
                    continue
                raise
            checkpoints = []
            for spec, (out_dir, stage_dir, _rs, _rd), result in zip(group, preps, edition_results):
                binding = self._stage_binding(stage_dir) if self._batch_checkpoint and stage_dir else None
                self._finish_edition(spec, result, out_dir, stage_dir, events, results)
                if self._batch_checkpoint:
                    checkpoints.append((spec, result, binding[1] if binding else None))
            # A failed manifest write must not strand the second edition in
            # staging. Finish both swaps/cleanups before persisting either.
            for spec, result, identity in checkpoints:
                self._batch_checkpoint([spec], result, identity)
        return results

    def _export_group(self, group, preps, events, fast):
        # Keep the activity strip and the two sign-in indicators in sync
        # when a fast batch falls back to one Edge browser for this target.
        def report(method, status="ok"):
            workers = min(self.workers, self._total) if fast and method == "file" else 1
            self._set_preview_count(workers)
            self.q.put(("signin_status", (get_site(), method, status, workers)))

        events.on_signin = report
        try:
            return self._dispatch_export(group, preps, events, fast)
        except (SiteUnreachableError, AccessDeniedError, WrongSiteError, AuthError) as exc:
            if not events.is_cancelled():
                method = "file" if has_valid_auth() else "device"
                if isinstance(exc, SavedSignInError):
                    method = "file"
                status = ("unreachable" if isinstance(exc, SiteUnreachableError)
                          else "denied" if isinstance(exc, AccessDeniedError)
                          else "wrong_site" if isinstance(exc, WrongSiteError)
                          else "no_signin")
                report(method, status)
            raise

    def _dispatch_export(self, group, preps, events, fast):
        if len(group) == 1 and fast:
            from exporter_parallel import run_export_parallel  # lazy
            _o, _s, run_spec, run_dir = preps[0]
            return [run_export_parallel(
                run_spec, events, workers=self.workers, routes=self.routes, out_dir=run_dir)]
        if len(group) == 1:
            _o, _s, run_spec, run_dir = preps[0]
            return [run_export(
                run_spec, events, routes=self.routes, out_dir=run_dir)]
        elif fast:
            # Coalesced fast mode (v0.32.0): N browsers, each route
            # generated once with every edition saved off that render.
            from exporter_parallel import run_export_parallel_combined  # lazy
            return run_export_parallel_combined(
                [p[2] for p in preps], events, workers=self.workers,
                routes=self.routes, out_dirs=[p[3] for p in preps])
        else:
            # Coalesced: generate each route once, save every edition.
            return run_export_combined(
                [p[2] for p in preps], events, routes=self.routes,
                out_dirs=[p[3] for p in preps])

    def _prep_edition(self, spec):
        """Prep ONE report edition's output: the live `<dest>/<src-env>/<subdir>`
        dir, a fresh `.staging` sibling (store refreshes stage-and-swap so a
        failed/cancelled refresh never destroys last-good), and an env-tagged
        run_spec (every output file carries the <src-env> tag so a lifted file still
        says which environment it came from). Returns (out_dir, stage_dir, run_spec,
        run_dir). Factored out so a coalesced group preps every edition the same way
        the single path did."""
        if self.out_base is not None:
            out_dir = self.out_base / spec.subdir
        elif self.day:
            # CMP-AUD-091: the captured run date names the dated folder for every
            # step (via get_site() — set once for this run), so the export can't
            # drift onto a different day than the one the auto-compare targets.
            out_dir = output_run_dir(*get_site(), self.day) / spec.subdir
        else:
            out_dir = None                     # normal export: run_export names today
        # Stage-and-swap is a STORE feature (out_base); a dated run folder — today's
        # or CMP-AUD-091's captured day — writes directly, so gate on out_base, not
        # on out_dir (which is now also set for the dated captured-day case).
        stage_dir = None
        if self.out_base is not None:
            self._require_store_lease("staging directory creation")
            stage_dir = out_dir.with_name(out_dir.name + ".staging")
            self._owned_root_lease.require_safe_descendant(
                stage_dir, "staging directory creation")
            try:
                # Exclusive creation: a stale, foreign, symlink, or junction
                # stage is a hard stop and is never recursively cleared.
                stage_dir.mkdir(exist_ok=False)
            except FileExistsError as e:
                raise owned_dir.OwnershipError(
                    f"The staging folder '{stage_dir.name}' already exists. It was "
                    "left untouched; retry after resolving the interrupted export.") from e
            except OSError as e:
                raise owned_dir.OwnershipError(
                    f"The staging folder '{stage_dir.name}' could not be created "
                    f"safely ({type(e).__name__}).") from e
            stage_identity = owned_dir.directory_identity(stage_dir)
            self._owned_root_lease.require_safe_descendant(
                stage_dir, "export staging write",
                directory_identity=stage_identity)
            self._stage_ids[self._stage_key(stage_dir)] = (
                stage_dir, stage_identity)
        run_spec = spec
        if self.out_base is not None:
            tag = self.out_base.name
            run_spec = dataclasses.replace(
                spec,
                filename=lambda r, _f=spec.filename, _t=tag: env_tagged_filename(_f(r), _t))
        run_dir = stage_dir if stage_dir is not None else out_dir
        return out_dir, stage_dir, run_spec, run_dir

    def _require_store_lease(self, action):
        if self.out_base is None:
            return None
        if self._owned_root_lease is None:
            raise owned_dir.OwnershipError(
                "The Export Everything destination has no active ownership lease.")
        return self._owned_root_lease.require_current(action=action)

    @staticmethod
    def _stage_key(stage_dir):
        return os.path.normcase(os.path.abspath(stage_dir))

    def _stage_binding(self, stage_dir):
        return self._stage_ids.get(self._stage_key(stage_dir))

    def _forget_stage(self, stage_dir):
        self._stage_ids.pop(self._stage_key(stage_dir), None)

    def _destination_guard(self, path):
        """Target-aware route/consolidation guard used at mutation boundaries."""
        if self.out_base is None:
            return True
        lease = self._owned_root_lease
        if lease is None:
            return False
        candidate = Path(os.path.abspath(path))
        for stage, identity in list(self._stage_ids.values()):
            try:
                candidate.relative_to(Path(os.path.abspath(stage)))
            except ValueError:  # silent-ok: this candidate belongs to another active stage
                continue
            return lease.is_safe_descendant(
                candidate, anchor_path=stage, anchor_identity=identity)
        return lease.is_safe_descendant(candidate)

    def _promotion_guard(self, out_dir, stage_dir, stage_identity):
        """Composite guard valid before and after staging is renamed live."""
        lease = self._owned_root_lease
        if lease is None or not lease.is_current():
            return False
        stage_at = None
        for candidate in (stage_dir, out_dir):
            if owned_dir.directory_identity(candidate) == stage_identity:
                stage_at = candidate
                break
        if stage_at is None:
            return False
        if not lease.is_safe_descendant(
                stage_at, directory_identity=stage_identity):
            return False
        if not owned_dir.is_plain_directory_tree(stage_at, stage_identity):
            return False
        # A prior live target is another mutation operand; reject it when it is
        # itself a link/reparse. After commit it is the bound stage object above.
        if out_dir.exists() and out_dir != stage_at:
            return lease.is_safe_descendant(out_dir)
        return True

    def _discard_stage(self, stage_dir, action):
        """Delete only the exact plain staging object this worker created."""
        binding = self._stage_binding(stage_dir)
        if binding is None:
            raise owned_dir.OwnershipError(
                "The staging folder is not bound to this export run.")
        _stage, identity = binding
        self._owned_root_lease.require_safe_descendant(
            stage_dir, action, directory_identity=identity)
        if not owned_dir.is_plain_directory_tree(stage_dir, identity):
            raise owned_dir.OwnershipError(
                "The staging folder changed or contains a linked entry; it was retained.")
        shutil.rmtree(stage_dir)
        self._forget_stage(stage_dir)

    def _batch_routes_present(self, spec, result, stage_dir):
        """A recovery pass that stopped early may have saved files but no
        remaining failed routes. Require every requested route to be accounted
        for, and every reported save to be in this stage, before promotion."""
        recorded = dict(result.per_route)
        if (set(recorded) != set(self.routes) or len(recorded) != len(result.per_route)
                or set(recorded.values()) - {"saved", "empty"}):
            return False
        expected = {env_tagged_filename(spec.filename(route), self.out_base.name)
                    for route, status in recorded.items() if status == "saved"}
        present = set()
        try:
            with os.scandir(stage_dir) as entries:
                for entry in entries:
                    if not artifact_store.is_report_data_file(entry.name):
                        continue
                    # Do not filter a broken file out of the comparison. Even
                    # a zero-byte file for an "empty" route would replace the
                    # last good store along with the successfully saved routes.
                    if (entry.name not in expected or not entry.is_file(follow_symlinks=False)
                            or not entry.stat(follow_symlinks=False).st_size):
                        return False
                    present.add(entry.name)
        except OSError as e:
            log.warning("batch: could not verify staging for %s: %s", spec.subdir, e)
            return False
        return len(expected) == result.saved and present == expected

    def _finish_edition(self, spec, result, out_dir, stage_dir, events, results):
        """Post-process one finished edition: decide completion, promote or discard
        the staging (store refresh), set the artifact, append (spec, result), and B2
        auto-consolidate. The same logic the single path ran, per edition — so each
        edition of a coalesced pair still stages/swaps and consolidates on its own."""
        cancelled = self.cancel.is_set()
        in_store = stage_dir is not None
        # F1: ONLY a complete refresh may replace the last-good store copy.
        if in_store and result.exists:
            # §C.1: a FRESH staging dir must never report "already had" files. If it
            # does, the staging is untrustworthy — REJECT the promotion so it can't
            # replace last-good, and log the anomaly.
            log.warning("store refresh for %s saw %d 'exists' route(s) in a FRESH "
                        "staging dir (anomaly) — rejecting promotion, keeping last-good",
                        spec.subdir, len(result.exists))
            result.completion = outcome.FAILED
        else:
            result.completion = outcome.run_completion(result, cancelled=cancelled)
        if (in_store and self._batch_checkpoint and result.completion == outcome.COMPLETE
                and not self._batch_routes_present(spec, result, stage_dir)):
            result.completion = outcome.PARTIAL
            events.on_log(f"  {spec.label} did not account for all routes or files. "
                          "Previous files were kept. Resume to retry.")
        promoted = False
        # P2-A04: a prior store counts only if it's a USABLE store (holds an artifact).
        if in_store:
            self._owned_root_lease.require_safe_descendant(
                out_dir, "store inspection")
        had_prior = bool(in_store and artifact_store.is_usable_store(out_dir))
        if in_store:
            if outcome.promotable(result.completion):
                self._require_store_lease("store promotion")
                binding = self._stage_binding(stage_dir)
                if binding is None:
                    raise owned_dir.OwnershipError(
                        "The export staging identity is unavailable for promotion.")
                _stage, stage_identity = binding
                promoted = _swap_store_dir(
                    out_dir, stage_dir,
                    guard=lambda: self._promotion_guard(
                        out_dir, stage_dir, stage_identity))
                if not promoted:
                    # P2-B01: a COMPLETE export whose journaled swap failed did NOT
                    # promote — the previous live copy is intact; must read as
                    # previous_preserved (or none on a first run).
                    log.warning("store refresh for %s: promotion FAILED — kept last-good, "
                                "NOT promoted", spec.subdir)
            else:
                self._discard_stage(stage_dir, "incomplete-export staging cleanup")
                log.info("store refresh for %s was %s — kept last-good, discarded staging",
                         spec.subdir, result.completion)
        if in_store:
            # Promotion consumed it or the promotion layer retained it under a
            # journal. Either way this worker must never write to the spelling again.
            self._forget_stage(stage_dir)
        # Artifact reflects the ACTUAL store outcome (P2-B06: never falsely claim a
        # prior was preserved).
        if in_store and not promoted:
            result.artifact = outcome.PREVIOUS_PRESERVED if had_prior else outcome.NONE
        else:
            result.artifact = outcome.artifact_after_store(result.completion, in_store)
        results.append((spec, result))
        # B2 auto-consolidate: for a STORE refresh only a run that actually PROMOTED
        # may consolidate (a partial/failed/cancelled refresh kept last-good, so
        # consolidating now would rebuild from the OLD store — P1-B03). A non-store
        # dated run consolidates whatever it got.
        store_ok = (not in_store) or result.artifact == outcome.PROMOTED
        if self.auto_consolidate and not self.cancel.is_set() and store_ok:
            self._auto_consolidate(spec, result, events)

    def run(self):
        events = self._build_events()
        results = []
        try:
            self._run_specs(events, results)
            self.q.put(("export_done", results))
            return
        except AuthError as e:
            log.warning("export worker stopped: AuthError: %s", e)
            err = ("auth", str(e))
        except (PreflightError, BrowserNotFoundError) as e:
            log.warning("export worker stopped: %s: %s", type(e).__name__, e)
            # message is already user-safe
            err = ("general", str(e) + _dev_site_hint(e))
        except Exception as e:
            # The full traceback MUST land in the log -- the GUI can only show
            # one line, and "TypeError: ..." with no context is undebuggable.
            log.exception("export worker crashed")
            err = ("general", f"{type(e).__name__}: {e}")
        # An error aborted a multi-report run partway. Hand the GUI whatever
        # reports DID finish so "Save run report…" still covers them (each is also
        # auto-saved under output/run_reports/), then surface the error.
        if results:
            self.q.put(("export_partial", results))
        self.q.put(("error", err))


class BatchWorker(threading.Thread):
    """B3 "Export Everything": run selected report types across selected
    environments, sequentially, into the user's always-current store.
    Reuse ExportWorker._run_specs so staging, promotion, fast mode, pause
    and auto-consolidation follow the same rules as other store refreshes.

    Per-env targeting uses the PROCESS-GLOBAL common.set_site (NOT
    set_thread_site): the batch is a single sequential orchestrator and the
    single-task gate guarantees no other export runs, so mutating the global is
    safe — and the user's original selection is restored when the batch ends.
    (set_thread_site is only for the parallel env-scanner, where several browsers
    target different environments at once.) Progress is persisted by report
    edition so a resume retries only missing or unverified promotions.

    Posts ("batch_progress", dict) before each environment and ("batch_done",
    dict) at the end; the per-report log/progress/worker_status come from the
    reused ExportWorker. A fatal sign-in/browser problem ends the batch with an
    ("error", …) and KEEPS the manifest so the cause can be fixed and resumed.
    """

    def __init__(self, manifest, queue, cancel_event, skip_event, pause_event):
        super().__init__(daemon=True, name="batch")
        self.manifest = manifest
        self.on_worker = None
        self.q = queue
        self.cancel = cancel_event
        self.skip = skip_event
        self.pause = pause_event

    def _specs(self):
        # Resolve the manifest's export-op KEYS to specs (P3 / §C.5). The seam the
        # lifecycle tests stub; the real impl never silently narrows — validity is
        # the `_invalid_keys` set, and run() aborts all-or-nothing on any invalid key
        # (F7). A v1 manifest was migrated to keys by batch_manifest.load.
        from reports import resolve_export_keys
        return resolve_export_keys(self.manifest.get("reports", []))[0]

    def _invalid_keys(self):
        """The saved keys that DON'T resolve — unknown, app-wide-disabled, or
        duplicate. A non-empty result means the saved selection can't be honored;
        run() aborts all-or-nothing rather than running a narrower batch (§C.5)."""
        from reports import resolve_export_keys
        return resolve_export_keys(self.manifest.get("reports", []))[1]

    def _step_views(self, cur_src, cur_env):
        """Ordered per-environment view for the progress stepper: each step's
        friendly label + whether it's `done` / `running` now / still `pending`.
        Read from the manifest (the source of truth across a resume), so the
        already-finished envs read `done` and the (cur_src, cur_env) about to
        export reads `running`."""
        views = []
        for s in self.manifest.get("steps", []):
            ssrc, senv = s.get("src"), s.get("env")
            if s.get("status") == "done":
                state = "done"
            elif ssrc == cur_src and senv == cur_env:
                state = "running"
            else:
                state = "pending"
            views.append({
                "key": f"{ssrc}-{senv}",
                "label": f"{DATA_SOURCE_LABELS.get(ssrc, ssrc)} / "
                         f"{ENVIRONMENT_LABELS.get(senv, senv)}",
                "state": state,
            })
        return views

    @staticmethod
    def _proof(base, key, target, identity=None, expected_count=None):
        """Bind an actual promotion to the same edition, site address, owned
        directory and file contents. A removed, replaced or unreadable report
        has no proof. Verification runs on this worker, never at GUI startup."""
        if not base:
            return None
        folder = base / key
        try:
            lease = owned_dir.require_existing_owned_dir_lease(base, kind="store")
            identity = identity or owned_dir.directory_identity(folder)
            if (not identity or not lease.is_safe_descendant(folder, directory_identity=identity)
                    or not owned_dir.is_plain_directory_tree(folder, identity)
                    or not artifact_store.is_usable_store(folder)):
                return None
            if expected_count is not None:
                with os.scandir(folder) as files:
                    count = sum(1 for f in files if artifact_store.is_report_data_file(f.name)
                                and f.is_file(follow_symlinks=False))
                if count != expected_count:
                    return None
            fingerprint = artifact_store.fingerprint(folder)
            if (fingerprint == artifact_store._UNREADABLE
                    or not lease.is_safe_descendant(folder, directory_identity=identity)):
                return None
        except (OSError, owned_dir.OwnershipError) as e:
            log.info("batch: cannot verify %s (%s)", folder, e)
            return None
        # Save no URL or credentials from a custom address in the manifest.
        record = (target, os.path.normcase(os.path.abspath(folder)),
                  lease.identity, identity, fingerprint)
        return hashlib.sha256(repr(record).encode("utf-8")).hexdigest()

    def _recheck(self, step, specs, base):
        # An old v1/v2 "done" environment has no per-report checkpoints. It
        # keeps its original meaning. An old pending one retries every report.
        if "promoted" not in step:
            return
        src, env = step["src"], step["env"]
        target = combo_url(src, env)
        saved = step["promoted"]
        current = {}
        for spec in specs:
            if self.cancel.is_set():
                return
            key = spec.subdir
            if saved.get(key) and saved[key] == self._proof(base, key, target):
                current[key] = saved[key]
        if current != saved or (step["status"] == "done" and len(current) != len(specs)):
            self.q.put(("log", f"  {src}-{env}: some saved exports or the site changed. "
                               "Those reports will be refreshed."))
            step["status"] = "pending"
            batch_manifest.record_progress(self.manifest, step, current, step.get("unavailable", []))

    def _checkpoint(self, step, base, target, group, result=None, identity=None, unavailable=None):
        src, env = step["src"], step["env"]
        promoted = dict(step.get("promoted", {}))
        missing = set(step.get("unavailable", []))
        if unavailable is not None:
            missing.update(s.subdir for s in group)
            self.q.put(("log", f"  {src}-{env} · {_group_label(group)} skipped. "
                               f"{unavailable}{_dev_site_hint(unavailable, src, env)} "
                               "Previous files are unchanged. Resume retries this report."))
        else:
            key = group[0].subdir
            missing.discard(key)
            if result.completion == outcome.COMPLETE and result.artifact == outcome.PROMOTED:
                proof = self._proof(base, key, target, identity, result.saved) if identity else None
                if proof and combo_url(src, env) == target:
                    promoted[key] = proof
                else:
                    self.q.put(("log", f"  {src}-{env} · {group[0].label}: saved files could "
                                       "not be verified. Resume will retry this report."))
        if promoted != step.get("promoted", {}) or missing != set(step.get("unavailable", [])):
            batch_manifest.record_progress(self.manifest, step, promoted, missing)

    def run(self):
        # The pump may immediately dispatch the next queued job on receipt
        # of a terminal. Restore the user's target *before* publishing it.
        try:
            original = get_site()
            try:
                terminal = self._run_batch()
            finally:
                set_site(*original)
        except (AuthError, BrowserNotFoundError, SiteUnreachableError) as e:
            log.warning("batch stopped: %s: %s", type(e).__name__, e)
            terminal = ("error", ("auth" if isinstance(e, AuthError) else "general", str(e)))
        except OSError as e:
            log.exception("batch progress could not be saved")
            terminal = ("error", ("general", f"Could not save Export Everything progress "
                                   f"({type(e).__name__}). Check the destination and free space."))
        except Exception as e:
            log.exception("batch worker crashed")
            terminal = ("error", ("general", f"Export Everything stopped ({type(e).__name__})."))
        self.q.put(terminal)

    def _run_batch(self):
        specs = self._specs()
        steps = self.manifest.get("steps", [])
        workers = self.manifest.get("workers", 1) if self.manifest.get("fast") else 1
        auto = self.manifest.get("auto_consolidate", False)
        dest = self.manifest.get("dest")
        pause_sink = Events(is_paused=self.pause.is_set,
                            is_cancelled=self.cancel.is_set)
        total = len(steps)
        # Validate the entire saved selection BEFORE consulting any progress.
        # A disabled application key is not a greyed option on the live site.
        if self._invalid_keys() or not specs:
            return ("error", ("general",
                    "This Export Everything batch can't run — one or more of its "
                    "saved report types are no longer available. Discard it and "
                    "start a fresh Export Everything."))
        pairs = [(s.get("src"), s.get("env")) for s in steps]
        if (not pairs or len(set(pairs)) != total or
                any(src not in DATA_SOURCE_LABELS or env not in ENVIRONMENT_LABELS
                    for src, env in pairs)):
            return ("error", ("general", "This batch contains an invalid environment. "
                              "Discard it and start a fresh Export Everything."))
        if not batch_manifest.valid_destination(dest):
            return ("error", ("general", "The saved batch has an invalid destination. "
                              "Choose a local folder and start a new Export Everything."))
        bases = [Path(dest) / f"{src}-{env}" for src, env in pairs]
        for step, base in zip(steps, bases):
            self._recheck(step, specs, base)
        done = sum(1 for s in steps if s.get("status") == "done")
        for index, (step, base) in enumerate(zip(steps, bases), 1):
            if step.get("status") == "done":
                continue
            _wait_while_paused(pause_sink)
            if self.cancel.is_set():
                break
            src, env = step["src"], step["env"]
            pending = [s for s in specs if s.subdir not in step.get("promoted", {})]
            set_site(src, env)
            self.q.put(("batch_progress", {
                "src": src, "env": env,
                "label": f"{DATA_SOURCE_LABELS[src]} / {ENVIRONMENT_LABELS[env]}",
                "done": done, "position": index, "total": total, "steps": self._step_views(src, env)}))
            self.q.put(("log", f"========== {src.upper()}-{env.upper()}  "
                               f"({index} of {total}) =========="))
            if len(pending) < len(specs):
                self.q.put(("log", f"  Verified {len(specs) - len(pending)} saved report(s). "
                                   f"{len(pending)} left to export."))
            ew = ExportWorker(pending, self.q, self.cancel, self.skip,
                              workers=workers, routes=None, pause_event=self.pause,
                              auto_consolidate=auto, out_base=base)
            ew._batch_checkpoint = partial(self._checkpoint, step, base, combo_url(src, env))
            results = []
            try:
                if pending:
                    if self.on_worker:
                        self.on_worker(ew)
                    try:
                        ew._run_specs(ew._build_events(), results)
                    finally:
                        if self.on_worker:
                            self.on_worker(None)
                            ew._set_preview_count(0)
            except (AuthError, BrowserNotFoundError, SiteUnreachableError, OSError):
                raise  # the same problem would affect later environments
            except (PreflightError, owned_dir.OwnershipError) as e:
                log.warning("batch: %s-%s stopped: %s: %s", src, env, type(e).__name__, e)
                self.q.put(("log", f"  {src}-{env} stopped: {e} "
                                   "Unfinished reports remain pending."))
                continue
            except Exception as e:
                log.exception("batch: %s-%s crashed", src, env)
                self.q.put(("log", f"  {src}-{env} stopped unexpectedly "
                                   f"({type(e).__name__}). Unfinished reports remain pending."))
                continue
            if self.cancel.is_set():
                break
            # Only a verified store promotion can complete a batch report.
            completed = set(step.get("promoted", {}))
            missing = [s.label for s in specs if s.subdir not in completed]
            if not missing:
                batch_manifest.mark_done(self.manifest, src, env)
                done += 1
            else:
                self.q.put(("log", f"  {src}-{env}: {len(missing)} report(s) pending "
                                   f"({', '.join(missing)}). Resume to retry."))
        complete = batch_manifest.is_complete(self.manifest)
        cancelled = self.cancel.is_set()
        completion = (outcome.CANCELLED if cancelled
                      else outcome.COMPLETE if complete else outcome.PARTIAL)
        return ("batch_done", {"done": done, "total": total, "cancelled": cancelled,
                               "complete": complete, "completion": completion})


class ConsolidateWorker(threading.Thread):
    """Runs one consolidator. Overwrite is resolved by the GUI before start,
    so the injected confirm callback just returns the pre-decided answer.
    `day` is the dated export folder to read (YYYY-MM-DD), or None for the
    legacy flat layout."""

    def __init__(self, consolidate_fn, queue, cancel_event, confirm, day=None):
        super().__init__(daemon=True, name="consolidate")
        self.consolidate_fn = consolidate_fn
        self.q = queue
        self.cancel = cancel_event
        self.confirm = confirm
        self.day = day

    def run(self):
        events = Events(
            on_log=lambda t: self.q.put(("log", t)),
            is_cancelled=self.cancel.is_set,
        )
        log.info("consolidate start: %s (day=%s)",
                 getattr(self.consolidate_fn, "__module__", self.consolidate_fn),
                 self.day or "legacy/newest")
        try:
            result = self.consolidate_fn(events=events, confirm_overwrite=self.confirm,
                                         day=self.day)
            log.info("consolidate done: status=%s output=%s message=%s",
                     result.status, result.output_path or "-", result.message or "-")
            # Ordinary consolidations still publish their one reusable workbook through
            # the legacy single-path sidecar boundary. Comparisons are different: their
            # central publication owns every member (values/formulas/generation metadata)
            # as one transaction. A second generic write here would overwrite that richer
            # record beside only the legacy primary path, so typed comparison/generation
            # results deliberately bypass it.
            # A producer that already published its own authoritative sidecar is
            # equally off-limits: the TSN library build binds
            # tsn_normalization_version + the raw manifest + the normalized-workbook
            # identity + the artifact identity token, none of which this generic
            # write can reconstruct. Overwriting it dropped all four, so status()
            # read the library stale forever and every rebuild "succeeded" without
            # ever clearing it.
            centrally_published = (
                getattr(result, "comparison_outcome", None) is not None
                or getattr(result, "artifact_generation", None) is not None
                or getattr(result, "sidecar_published", False))
            if (not centrally_published
                    and not consolidation_meta.write_outcome(
                        result.output_path, result,
                        extra=getattr(result, "producer_extra", None))):
                self.q.put(("error", ("general",
                            "Consolidation finished but its outcome could not be recorded; "
                            "the incomplete output was discarded. Close any open copy and "
                            "run it again.")))
                return
            self.q.put(("consolidate_done", result))
        except Exception as e:
            log.exception("consolidate worker crashed")
            self.q.put(("error", ("general", f"{type(e).__name__}: {e}")))
