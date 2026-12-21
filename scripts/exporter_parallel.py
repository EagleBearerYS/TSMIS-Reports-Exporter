"""EXPERIMENTAL parallel export engine -- "fast mode".

Runs several headless browsers at once, each logged in with the SAME saved
session, pulling routes off a shared work queue until it is empty. This is
purely a speed optimization layered on top of the proven sequential engine
(`exporter.run_export`), which is left completely untouched. The per-route
mechanics -- arm the form, click Generate, wait, save, retry-once on a
transient error, screenshot a hard failure, record the outcome -- are REUSED
from `exporter.py` (`_process_route`, `_record`, `_capture_failure`). Only the
concurrency/coordination is new, so a per-report bug fix in the sequential
engine automatically benefits fast mode too.

Why a shared queue instead of static route shards? A few routes (5, 99, 101...)
take minutes while most take seconds. A queue is self-balancing: a worker that
draws fast routes immediately pulls another, so no single worker gets stuck with
all the slow ones and finishes long after the rest.

How many workers can we realistically use?
  Operator testing shows the shared TSMIS / Caltrans backend handles high
  concurrency fine, so the practical limit is now YOUR PC, not the server: each
  worker is one Chromium process (~300-500 MB under load) plus a Playwright
  driver, so RAM and CPU are what cap useful concurrency.
    * 3 browsers    -- safe default, ~2.5-3x faster (DEFAULT_WORKERS)
    * 8-12 browsers -- big speedup on a healthy multi-core PC with RAM to spare
    * 30 browsers   -- hard cap (MAX_WORKERS); ~9-15 GB RAM for browsers alone,
                       so only on a well-resourced machine
  Pick by the machine running it: budget ~0.5 GB RAM per worker and leave
  headroom. Requested counts are clamped to [1, MAX_WORKERS].

Threading model: Playwright's sync API is thread-affine, so each worker owns its
OWN sync_playwright() instance, browser, context and page, and never shares a
Playwright object across threads. Workers report through the same Events sink as
the sequential engine. The only shared mutable state is the work queue, a couple
of threading.Events, and per-worker RunResults that are merged at the very end
(no locking on the hot path).
"""
import logging
import os
import queue
import threading
import time

from playwright.sync_api import sync_playwright

from common import (
    ROUTES,
    AuthError,
    RunCancelled,
    fast_report_timeout_ms,
    get_site,
    get_url,
    retry_report_timeout_ms,
    has_valid_auth,
    navigate_with_auth,
    new_authed_browser,
    preflight,
    require_signed_in,
    require_site_params,
    select_report,
)
from events import Events, RunResult
# Reuse the proven per-route mechanics and the serial retry pass from the
# sequential engine, so a per-report fix benefits both.
from exporter import (
    _can_resume,
    run_export,
    run_export_combined,
    _combined_output_dirs,
    _confirm_initial_signin,
    _process_route,
    _process_route_combined,
    _record,
    _require_safe_destination,
    _retry_failed_combined,
    _retry_failed_routes,
    _save_rebuilds_page,
    _tally_all,
    _wait_while_paused,
)
from pathlib import Path
from paths import output_run_dir, resolve_route_file
from run_report import auto_report_path, report_site_tag, write_run_report
from site_target import host_kind

log = logging.getLogger("tsmis.export.parallel")

# Number of concurrent browsers. The TSMIS backend handles high concurrency fine
# (operator-tested), so the real limit is client RAM/CPU -- budget ~0.5 GB per
# worker. 3 is a safe default; the cap is generous for well-resourced PCs.
DEFAULT_WORKERS = 3
MAX_WORKERS = 30


def default_worker_count():
    """The default fast-mode worker count: the Settings-tab value when one is
    saved, else DEFAULT_WORKERS. Read at call time so a settings change
    applies to the next run."""
    try:
        import settings
        return max(1, min(settings.get("fast_workers"), MAX_WORKERS))
    except Exception:
        return DEFAULT_WORKERS


def resolve_worker_count(requested=None):
    """Clamp a requested worker count into [1, MAX_WORKERS].

    requested=None falls back to the TSMIS_FAST_WORKERS environment variable,
    then the saved Settings default. Garbage in (None, "", non-numeric) ->
    the default. Always returns a sane int >= 1.
    """
    if requested is None:
        env = os.environ.get("TSMIS_FAST_WORKERS", "").strip()
        requested = int(env) if env.isdigit() else default_worker_count()
    try:
        requested = int(requested)
    except (TypeError, ValueError):
        requested = default_worker_count()
    return max(1, min(requested, MAX_WORKERS))


def _worker_events(real, stop, worker_no):
    """A per-worker Events sink.

    Forwards on_log / on_route / is_cancelled to the shared sink, but makes
    should_skip a no-op: with several routes in flight, "skip the route being
    waited on" is ambiguous, so per-route Skip is intentionally disabled in fast
    mode (use Cancel to stop the whole run). is_cancelled also reflects the
    shared stop flag so a fatal error in one worker quiets the others.
    `worker_no` (1-based) tags this worker's status line / screenshot requests
    so the GUI's per-browser rows stay distinguishable.
    """
    wrapped = Events(
        on_log=real.on_log,
        on_route=real.on_route,
        should_skip=lambda: False,
        is_cancelled=lambda: stop.is_set() or real.is_cancelled(),
        on_status=real.on_status,
        screenshot_wanted=real.screenshot_wanted,
        on_screenshot=real.on_screenshot,
        is_paused=real.is_paused,
        worker_no=worker_no,
    )
    # Preserve Export Everything's stage-bound target guard in each worker;
    # direct fast-mode callers have no such attribute and remain unchanged.
    if hasattr(real, "destination_guard"):
        wrapped.destination_guard = real.destination_guard
    return wrapped


def _preflight_once(spec, events):
    """Validate auth + the report form a single time, before launching N
    browsers, so a bad session or a changed site fails fast with one clear
    error instead of N. Raises AuthError / PreflightError like the sequential
    engine. Uses the PARALLEL browser channel (Chrome / Built-in Chromium —
    never managed Edge unless nothing else runs), so the session is validated
    in the same browser the workers will use."""
    with sync_playwright() as p:
        browser, _ctx, page = new_authed_browser(p, parallel=True, saved_only=True)
        try:
            # Poll the cancel signal during sign-in so a Stop aborts within ~1s
            # instead of waiting out the full budget; bail clean (no AuthError) on
            # a cancel mid-sign-in — the caller checks is_cancelled() right after.
            navigate_with_auth(page, should_cancel=events.is_cancelled)
            if events.is_cancelled():
                log.info("parallel preflight cancelled during sign-in")
                return
            _confirm_initial_signin(page, browser is _ctx, events)
            events.on_log("Logged in. Checking the report form...")
            preflight(page, spec.label, spec.data_value)
        finally:
            browser.close()


def _reconcile_unaccounted(routes, result, out_dir, spec, events, *,
                           cancelled, worker_crashed):
    """Account for routes a crashed/stopped worker left with NO recorded outcome
    (the one it had in flight, plus any it never reached) so they can't be
    silently dropped from an otherwise-"successful" run. Marks each such route
    `failed` (so it appears in the run report and the serial retry pass / a later
    resume re-pulls it). Returns the list of routes newly marked failed.

    Two corrected behaviors (see the Phase-3 audit findings):
      * Skip on a clean cancel (those routes are simply not-done -- resume later)
        BUT still reconcile when a worker CRASHED, even on cancel, so the crash's
        orphaned route(s) don't vanish from the run report.
      * Use the lock-tolerant _can_resume, NOT the read-strict _file_looks_complete:
        a file the worker saved before crashing but that the user has open in
        Excel (sharing-deny lock) is TRUSTED as present, not re-marked failed and
        needlessly re-downloaded -- matching the rest of the engine.
    """
    if cancelled and not worker_crashed:
        return []
    accounted = {r for r, _ in result.per_route}
    missing = [r for r in routes
               if r not in accounted
               and not _can_resume(resolve_route_file(out_dir, spec.filename(r)))]
    if missing:
        log.warning("parallel: %d route(s) had no recorded outcome "
                    "(worker_crashed=%s, cancelled=%s); marking failed: %s",
                    len(missing), worker_crashed, cancelled, missing)
        if worker_crashed:
            events.on_log(f"{len(missing)} route(s) weren't completed because a "
                          "browser stopped unexpectedly -- marking them failed so "
                          "they're retried / picked up on the next run.")
        for r in missing:
            result.failed.append(r)
            _record(result, events, r, "failed")
    return missing


def _retry_failed_sequential(spec, events, result, out_dir, timeout_ms):
    """Retry the run's failed routes in a SINGLE fresh browser, one at a time.

    Fast mode's failures are usually big reports that ran out of time while N
    browsers hammered the server. Retrying them serially (no concurrent load,
    generous timeout) is the most likely way to finally land them, and matches
    the user's expectation that "failed reports run one at a time." Delegates the
    per-route work to the sequential engine's shared retry helper.
    """
    with sync_playwright() as p:
        # Same parallel channel as the workers (already validated by the
        # preflight) — not managed Edge.
        browser, _ctx, page = new_authed_browser(p, parallel=True, saved_only=True)
        try:
            _retry_failed_routes(page, spec, events, result, out_dir, timeout_ms)
        finally:
            browser.close()


def run_export_parallel(spec, events=None, *, workers=None, routes=ROUTES,
                        timeout_ms=None, retry_timeout_ms=None, out_dir=None):
    """Export `spec` for every route using several concurrent browsers.

    A drop-in alternative to exporter.run_export with the same contract: returns
    a merged RunResult, raises AuthError / PreflightError the same way, honors
    events.is_cancelled() (checked between routes), and skips routes whose output
    file already exists -- so it resumes a previous run just like the sequential
    engine. Per-route SKIP is disabled in fast mode (see _worker_events).

    Each worker uses a more generous per-route ceiling (FAST_REPORT_TIMEOUT_MS by
    default) because the concurrent load slows the server. After all workers
    finish, any routes that still failed get one serial retry in a single browser
    (retry_timeout_ms), so a big report isn't competing with N others.
    """
    events = events or Events()
    n = resolve_worker_count(workers)
    # No saved session is no longer fatal: new_authed_browser falls back to
    # DEVICE SIGN-IN mode (the persistent Edge sign-in profile, signed in live
    # by Windows on managed Caltrans PCs). That profile can only be open in ONE
    # browser at a time, so device mode caps fast mode to a single worker.
    if not has_valid_auth():
        # Device sign-in has one profile. A single serial pass avoids a
        # separate preflight browser and a second sign-in for the worker.
        events.on_log("Fast mode needs a saved sign-in. Using one Edge browser.")
        return run_export(spec, events, routes=routes, out_dir=out_dir,
                                timeout_ms=timeout_ms or fast_report_timeout_ms(),
                                retry_timeout_ms=retry_timeout_ms)
    timeout_ms = timeout_ms or fast_report_timeout_ms()
    retry_timeout_ms = retry_timeout_ms or retry_report_timeout_ms()

    src, env = get_site()
    site_url = get_url()         # captured once: folder host tag + run report agree
    out_dir = (Path(out_dir) if out_dir      # default: the env- and site-labeled run folder
               else output_run_dir(src, env, host=host_kind(site_url)) / spec.subdir)
    _require_safe_destination(events, out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    _require_safe_destination(events, out_dir)
    total = len(routes)
    n = min(n, total) or 1
    run_t0 = time.monotonic()
    log.info("parallel export start: %s (%d routes, %d workers) -> %s",
             spec.label, total, n, out_dir)
    log.info("parallel export config: site=%s auth_file=%s timeout=%ds retry_timeout=%ds",
             site_url, has_valid_auth(), timeout_ms // 1000, retry_timeout_ms // 1000)
    events.on_log(f"Fast mode (experimental): {n} browsers in parallel, {total} routes.")
    if has_valid_auth():
        # Field failure: managed Edge timed out N concurrent saved-session
        # workers. Parallel browsers prefer an unmanaged Chromium; Edge keeps
        # the one-click sign-in and is only a (warned) last resort here.
        events.on_log("Fast mode runs its browsers in the Built-in Chromium / "
                      "Google Chrome (Microsoft Edge only if neither is "
                      "available; it keeps the one-click sign-in).")

    _preflight_once(spec, events)
    if events.is_cancelled():
        # Stop hit during sign-in — don't launch N browsers just to no-op.
        events.on_log("Cancelled by user.")
        return RunResult(output_dir=str(out_dir))
    events.on_log("Ready. Starting export.")

    work = queue.Queue()
    for r in routes:
        work.put(r)

    stop = threading.Event()            # set on cancel, auth loss, or an unrecoverable per-route stop
    auth_failed = threading.Event()     # distinguishes auth loss -> re-raise AuthError
    worker_crashed = threading.Event()  # a worker died with an unexpected error
    worker_results = [None] * n

    def worker(idx):
        wr = RunResult(output_dir=str(out_dir))
        worker_results[idx] = wr
        wevents = _worker_events(events, stop, idx + 1)
        tag = f"[browser {idx + 1}]"
        log.info("%s starting", tag)
        try:
            wevents.on_status(wevents.worker_no, "Starting browser…")
            with sync_playwright() as p:
                browser, _ctx, page = new_authed_browser(p, parallel=True, saved_only=True)
                try:
                    wevents.on_status(wevents.worker_no, "Opening TSMIS + signing in…")
                    navigate_with_auth(page, should_cancel=wevents.is_cancelled)
                    if wevents.is_cancelled():
                        raise RunCancelled()      # Stop mid-sign-in: clean wind-down
                    require_signed_in(
                        page,
                        "Sign-in didn't complete - the session may have "
                        "expired. Please log in.",
                    )
                    require_site_params(page)
                    select_report(page, spec.label, spec.data_value)  # arm this worker's form
                    while not stop.is_set():
                        _wait_while_paused(events)       # B1: hold between routes
                        if events.is_cancelled():
                            stop.set()
                            break
                        try:
                            route = work.get_nowait()
                        except queue.Empty:
                            break                            # no work left -> done
                        prefix = f"{tag} Route {route}:"
                        out_path = resolve_route_file(out_dir, spec.filename(route))
                        _require_safe_destination(wevents, out_path)
                        if _can_resume(out_path):
                            wevents.on_log(f"{prefix} already exists, skip")
                            wr.exists.append(route)
                            _record(wr, wevents, route, "exists")
                            continue
                        # Reuse the proven per-route loop (retry/recover/record).
                        if not _process_route(page, spec, route, prefix, out_path,
                                              wevents, wr, timeout_ms):
                            stop.set()                       # unrecoverable -> wind down
                            break
                finally:
                    browser.close()
            wevents.on_status(wevents.worker_no, "Done")
            log.info("%s done: %d route(s) handled", tag, len(wr.per_route))
        except AuthError as e:
            log.warning("%s lost the session: %s", tag, e)
            auth_failed.set()
            stop.set()
        except RunCancelled:
            log.info("%s cancelled mid-route", tag)
            stop.set()                  # user cancelled mid-route: wind down, not a crash
        except Exception:
            log.exception("%s crashed", tag)
            events.on_log(f"{tag} stopped unexpectedly; the other browsers keep going "
                          "(details in the log).")
            worker_crashed.set()
            # Deliberately do NOT stop the other workers -- they keep draining the
            # queue so one dead browser doesn't abort the whole run. Any route this
            # worker had in flight is reconciled as failed after the join (below)
            # and gets the serial retry pass.

    threads = [
        threading.Thread(target=worker, args=(i,), daemon=True, name=f"export-w{i + 1}")
        for i in range(n)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    if auth_failed.is_set():
        # Mirror the sequential engine: surface as AuthError so the driver can
        # clear the stale file and prompt a re-login. Files already saved stay on
        # disk, so a re-run resumes where this one stopped.
        raise AuthError("The saved session expired or became invalid during the run.")

    # Merge the per-worker results into one (order interleaved; fine for the CSV).
    result = RunResult(output_dir=str(out_dir))
    for wr in worker_results:
        if not wr:
            continue
        result.saved += wr.saved
        result.empty.extend(wr.empty)
        result.user_skipped.extend(wr.user_skipped)
        result.failed.extend(wr.failed)
        result.exists.extend(wr.exists)
        result.per_route.extend(wr.per_route)

    _reconcile_unaccounted(routes, result, out_dir, spec, events,
                           cancelled=events.is_cancelled(),
                           worker_crashed=worker_crashed.is_set())

    log.info("parallel export done in %ds: saved=%d empty=%d skipped=%d failed=%d exists=%d%s",
             int(time.monotonic() - run_t0), result.saved, len(result.empty),
             len(result.user_skipped), len(result.failed), len(result.exists),
             f" failed_routes={result.failed}" if result.failed else "")

    # One serial, single-browser retry of whatever failed under concurrent load.
    # Done before the run report so the CSV reflects the final outcomes.
    if result.failed and not events.is_cancelled():
        try:
            _retry_failed_sequential(spec, events, result, out_dir, retry_timeout_ms)
        except AuthError:
            raise
        except Exception:
            log.exception("parallel retry pass failed")
            events.on_log("Retry pass stopped unexpectedly (details in the log).")

    if result.per_route:
        try:
            report_path = write_run_report(
                result, spec.label,
                auto_report_path(spec.subdir, report_site_tag(src, env, site_url)),
                site_url=site_url)
            result.report_path = str(report_path)
            events.on_log(f"Run report saved: {report_path}")
            log.info("run report saved: %s", report_path)
        except Exception as e:
            log.warning("could not write run report: %s", e)

    return result


# --------------------------------------------------------------------------- #
# combined (dual-edition) fast mode — v0.32.0, owner item 1/19
# --------------------------------------------------------------------------- #
def _reconcile_unaccounted_combined(routes, ordered_results, targets_for, events, *,
                                    cancelled, worker_crashed):
    """The combined-run twin of _reconcile_unaccounted: a route a crashed/stopped
    worker left with NO recorded outcome — and whose editions are not all already
    on disk — is marked failed in EVERY edition (one shared unit, _tally_all), so
    the serial retry / a later resume re-pulls it. Same cancel/crash gating and
    the same lock-tolerant _can_resume as the single-edition reconcile."""
    if cancelled and not worker_crashed:
        return []
    accounted = {r for r, _ in ordered_results[0].per_route}
    missing = [r for r in routes
               if r not in accounted
               and not all(_can_resume(p) for _s, p in targets_for(r))]
    if missing:
        log.warning("parallel combined: %d route(s) had no recorded outcome "
                    "(worker_crashed=%s, cancelled=%s); marking failed: %s",
                    len(missing), worker_crashed, cancelled, missing)
        if worker_crashed:
            events.on_log(f"{len(missing)} route(s) weren't completed because a "
                          "browser stopped unexpectedly -- marking them failed so "
                          "they're retried / picked up on the next run.")
        for r in missing:
            _tally_all(ordered_results, events, r, "failed")
    return missing


def _retry_failed_combined_sequential(base, targets_for, ordered_results, events,
                                      timeout_ms):
    """Serial second-chance pass for a combined fast run: ONE fresh browser, armed
    once, then the shared combined retry helper re-runs each failed route (generate
    once, save every edition) with the generous timeout. Mirrors
    _retry_failed_sequential; the fresh page must be armed here because the
    combined retry helper assumes an already-armed form."""
    with sync_playwright() as p:
        browser, _ctx, page = new_authed_browser(p, parallel=True, saved_only=True)
        try:
            navigate_with_auth(page, should_cancel=events.is_cancelled)
            if events.is_cancelled():
                return
            require_signed_in(
                page,
                "Sign-in didn't complete - the session may have expired. "
                "Please log in.",
            )
            require_site_params(page)
            select_report(page, base.label, base.data_value)
            _retry_failed_combined(page, base, targets_for, ordered_results,
                                   events, timeout_ms)
        finally:
            browser.close()


def run_export_parallel_combined(specs, events=None, *, workers=None, routes=ROUTES,
                                 timeout_ms=None, retry_timeout_ms=None,
                                 out_dirs=None):
    """Fast mode for a COALESCED dual-edition pair: N concurrent browsers pull
    routes off one shared queue, and each route is GENERATED ONCE with every
    edition saved off that single render (exporter._process_route_combined — the
    page-rebuilding PDF save last), instead of running each edition as its own
    full parallel pass. The single-edition fast engine above is untouched.

    Contract mirrors run_export_combined: all `specs` share one on-site report
    (data_value), `out_dirs` optionally overrides each spec's dated run folder
    (parallel to `specs`; a None entry keeps the dated folder), results return in
    `specs` order, and AuthError / PreflightError raise the same way. Concurrency
    mirrors run_export_parallel: device sign-in caps to one browser, a shared
    stop flag winds workers down, a crashed worker's in-flight route is
    reconciled as failed, and failures get one serial single-browser retry."""
    events = events or Events()
    if len(specs) < 2:
        raise ValueError("run_export_parallel_combined needs 2+ editions; "
                         "use run_export_parallel for one report")
    base = specs[0]
    if any(s.data_value != base.data_value for s in specs):
        raise ValueError("run_export_parallel_combined: all editions must share the "
                         f"same on-site report (data_value); got "
                         f"{[s.data_value for s in specs]}")
    n = resolve_worker_count(workers)
    if not has_valid_auth():
        # Device sign-in has one profile. A single serial pass avoids a
        # separate preflight browser and a second sign-in for the worker.
        events.on_log("Fast mode needs a saved sign-in. Using one Edge browser.")
        return run_export_combined(specs, events, routes=routes, out_dirs=out_dirs,
                                timeout_ms=timeout_ms or fast_report_timeout_ms(),
                                retry_timeout_ms=retry_timeout_ms)
    timeout_ms = timeout_ms or fast_report_timeout_ms()
    retry_timeout_ms = retry_timeout_ms or retry_report_timeout_ms()
    src, env = get_site()
    site_url = get_url()         # captured once: folder host tag + run reports agree
    save_order = sorted(range(len(specs)), key=lambda i: _save_rebuilds_page(specs[i]))
    dirs, results = [], []
    for d in _combined_output_dirs(specs, out_dirs, src, env, host_kind(site_url)):
        _require_safe_destination(events, d)
        d.mkdir(parents=True, exist_ok=True)
        _require_safe_destination(events, d)
        dirs.append(d)
        results.append(RunResult(output_dir=str(d)))
    total = len(routes)
    n = min(n, total) or 1
    run_t0 = time.monotonic()
    subdirs = ", ".join(specs[i].subdir for i in save_order)
    log.info("parallel combined export start: %s [%s] (%d routes, %d workers)",
             base.label, subdirs, total, n)
    log.info("parallel combined export config: site=%s auth_file=%s timeout=%ds "
             "retry_timeout=%ds", site_url, has_valid_auth(),
             timeout_ms // 1000, retry_timeout_ms // 1000)
    events.on_log(f"Fast mode (experimental): {n} browsers in parallel, "
                  f"{total} routes — {len(specs)} editions saved per route.")
    if has_valid_auth():
        events.on_log("Fast mode runs its browsers in the Built-in Chromium / "
                      "Google Chrome (Microsoft Edge only if neither is "
                      "available; it keeps the one-click sign-in).")

    def targets_for(route):
        """Ordered (spec, out_path) per edition — page-rebuilding saves last;
        dated names with the legacy-resume fallback (resolve_route_file)."""
        return [(specs[i], resolve_route_file(dirs[i], specs[i].filename(route)))
                for i in save_order]

    ordered_results = [results[i] for i in save_order]

    _preflight_once(base, events)
    if events.is_cancelled():
        events.on_log("Cancelled by user.")
        return results
    events.on_log(f"Ready. Exporting {len(specs)} editions together "
                  f"({subdirs}) — each route is generated once.")

    work = queue.Queue()
    for r in routes:
        work.put(r)

    stop = threading.Event()
    auth_failed = threading.Event()
    worker_crashed = threading.Event()
    # Each worker records into its OWN per-edition results (specs order), merged
    # after the join — same no-locking-on-the-hot-path model as the single engine.
    worker_results = [None] * n

    def worker(idx):
        wrs = [RunResult(output_dir=str(d)) for d in dirs]
        worker_results[idx] = wrs
        wordered = [wrs[i] for i in save_order]
        wevents = _worker_events(events, stop, idx + 1)
        tag = f"[browser {idx + 1}]"
        log.info("%s starting (combined)", tag)
        try:
            wevents.on_status(wevents.worker_no, "Starting browser…")
            with sync_playwright() as p:
                browser, _ctx, page = new_authed_browser(p, parallel=True, saved_only=True)
                try:
                    wevents.on_status(wevents.worker_no, "Opening TSMIS + signing in…")
                    navigate_with_auth(page, should_cancel=wevents.is_cancelled)
                    if wevents.is_cancelled():
                        raise RunCancelled()
                    require_signed_in(
                        page,
                        "Sign-in didn't complete - the session may have "
                        "expired. Please log in.",
                    )
                    require_site_params(page)
                    select_report(page, base.label, base.data_value)
                    while not stop.is_set():
                        _wait_while_paused(events)
                        if events.is_cancelled():
                            stop.set()
                            break
                        try:
                            route = work.get_nowait()
                        except queue.Empty:  # silent-ok: an empty queue IS "no work left"
                            break
                        prefix = f"{tag} Route {route}:"
                        targets = targets_for(route)
                        for _s, target in targets:
                            _require_safe_destination(wevents, target)
                        # Route-level resume: skip only when EVERY edition is
                        # already on disk (matches run_export_combined).
                        if all(_can_resume(p) for _s, p in targets):
                            wevents.on_log(f"{prefix} all editions exist, skip")
                            _tally_all(wordered, wevents, route, "exists")
                            continue
                        if not _process_route_combined(page, base, route, prefix,
                                                       targets, wevents, wordered,
                                                       timeout_ms):
                            stop.set()
                            break
                finally:
                    browser.close()
            wevents.on_status(wevents.worker_no, "Done")
            log.info("%s done: %d route(s) handled", tag, len(wrs[0].per_route))
        except AuthError as e:
            log.warning("%s lost the session: %s", tag, e)
            auth_failed.set()
            stop.set()
        except RunCancelled:
            log.info("%s cancelled mid-route", tag)
            stop.set()
        except Exception:
            log.exception("%s crashed", tag)
            events.on_log(f"{tag} stopped unexpectedly; the other browsers keep going "
                          "(details in the log).")
            worker_crashed.set()

    threads = [
        threading.Thread(target=worker, args=(i,), daemon=True,
                         name=f"export-cw{i + 1}")
        for i in range(n)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    if auth_failed.is_set():
        raise AuthError("The saved session expired or became invalid during the run.")

    for wrs in worker_results:
        if not wrs:
            continue
        for merged, wr in zip(results, wrs):
            merged.saved += wr.saved
            merged.empty.extend(wr.empty)
            merged.user_skipped.extend(wr.user_skipped)
            merged.failed.extend(wr.failed)
            merged.exists.extend(wr.exists)
            merged.per_route.extend(wr.per_route)

    _reconcile_unaccounted_combined(routes, ordered_results, targets_for, events,
                                    cancelled=events.is_cancelled(),
                                    worker_crashed=worker_crashed.is_set())

    log.info("parallel combined export done in %ds: saved=%d empty=%d skipped=%d "
             "failed=%d exists=%d%s", int(time.monotonic() - run_t0),
             results[0].saved, len(results[0].empty), len(results[0].user_skipped),
             len(results[0].failed), len(results[0].exists),
             f" failed_routes={results[0].failed}" if results[0].failed else "")

    if results[0].failed and not events.is_cancelled():
        try:
            _retry_failed_combined_sequential(base, targets_for, ordered_results,
                                              events, retry_timeout_ms)
        except AuthError:
            raise
        except Exception:
            log.exception("parallel combined retry pass failed")
            events.on_log("Retry pass stopped unexpectedly (details in the log).")

    for spec, result in zip(specs, results):
        if result.per_route:
            try:
                report_path = write_run_report(
                    result, spec.label,
                    auto_report_path(spec.subdir, report_site_tag(src, env, site_url)),
                    site_url=site_url)
                result.report_path = str(report_path)
            except Exception as e:
                log.warning("could not write run report for %s: %s", spec.subdir, e)

    return results
