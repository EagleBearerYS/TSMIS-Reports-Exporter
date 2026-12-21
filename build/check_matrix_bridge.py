"""Golden check for the matrix GUI bridge (gui_api matrix_* methods) with the
matrix workers stubbed — no browser, no real compare. Pure Python.

Covers: matrix_info shape + the "matrix" snapshot key; set_matrix_baseline
validation + persistence + recompute_pending; bad-key and baseline-vs-baseline
rejection; recompute over an empty store ('nothing') vs a store with stale cells;
the HIGH-RISK integration — a cell export must NOT clobber a paused
Export-Everything batch's manifest; and (v0.16.0) the matrix JOB QUEUE — a 2nd
action queues instead of being rejected, jobs auto-advance from _end_task,
reorder/remove/clear/stop-all edit the pending queue, row/column re-export
resolves steps, a no-work job is dropped on drain, an auth error clears the
queue, and the fast-mode toggle persists into the snapshot.

Run with the build venv:
    build\\.venv\\Scripts\\python.exe build\\check_matrix_bridge.py
"""
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]

import batch_manifest
import gui_api
import gui_settings_api
import gui_matrix
import matrix
import paths
import reports
import settings
from openpyxl import Workbook

_fail = []


def check(name, cond):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}")
    if not cond:
        _fail.append(name)


class _FakeWorker:
    last = None

    def __init__(self, *args, **kwargs):
        _FakeWorker.last = (args, kwargs)

    def start(self):
        self.started = True


def _touch(p):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"PK")


def main():
    dest = Path(tempfile.mkdtemp(prefix="tsmis_mxb_"))
    cfgdir = Path(tempfile.mkdtemp(prefix="tsmis_mxbcfg_"))
    # The matrix workers now live in gui_matrix (P7c) — patch them there, where the
    # mixin dispatch resolves them; clear_auth stays in gui_api.
    saved = (gui_matrix.MatrixCompareWorker, gui_matrix.MatrixBatchExportWorker,
             gui_matrix.MatrixTsnConsolidateWorker, gui_settings_api.clear_auth,
             settings.get_batch_dest, settings.CONFIG_FILE, paths.TSN_LIBRARY_ROOT)
    gui_matrix.MatrixCompareWorker = _FakeWorker
    gui_matrix.MatrixBatchExportWorker = _FakeWorker
    gui_matrix.MatrixTsnConsolidateWorker = _FakeWorker
    gui_settings_api.clear_auth = lambda: None     # no auth-file side effects in the test
    settings.get_batch_dest = lambda: str(dest)
    settings.CONFIG_FILE = cfgdir / "config.json"
    # CMP-AUD-010: consolidate_matrix_tsn now RESOLVES the source origin, so the
    # library must be sandboxed (empty here) — otherwise the dev machine's real TSN
    # library would decide the routing non-deterministically.
    paths.TSN_LIBRARY_ROOT = dest / "_lib"
    settings._cache = settings._cache_mtime = None
    mpath = cfgdir / "batch_job.json"     # explicit test manifest — never the real one
    try:
        a = gui_api.GuiApi()

        print("matrix_info + snapshot key:")
        info = a.matrix_info()
        check("rows are all twenty-two comparable editions (both formats of every "
              "report, cross-env; Highway Summary v0.37.0, the nine second editions "
              "v0.48.0)",
              info["rows"] == ["ramp_summary", "ramp_detail", "highway_sequence",
                               "highway_log", "intersection_summary",
                               "intersection_detail", "highway_log_pdf",
                               "intersection_detail_pdf", "highway_detail",
                               "highway_detail_pdf", "highway_sequence_pdf",
                               "ramp_detail_pdf", "highway_summary",
                               # v0.48.0: the nine second editions, appended.
                               "ramp_summary_excel", "intersection_summary_pdf",
                               "highway_summary_pdf", "clean_highway",
                               "clean_highway_pdf", "clean_intersection",
                               "clean_intersection_pdf", "clean_ramp",
                               "clean_ramp_pdf"])
        check("baseline defaults to ssor-prod", info["baseline"] == "ssor-prod")

        print("set_matrix_report (show/hide rows):")
        check("unknown row rejected", bool(a.set_matrix_report("nope", False).get("error")))
        hide = a.set_matrix_report("highway_log", False)
        check("hide ok + recorded", hide.get("ok") and "highway_log" in hide.get("hidden", []))
        check("hidden row gone from matrix_info", "highway_log" not in a.matrix_info()["rows"])
        check("show puts it back",
              a.set_matrix_report("highway_log", True).get("ok")
              and "highway_log" in a.matrix_info()["rows"])
        # Every row may come off, one chip at a time: the grid then says so and
        # the options corner still lists them (the old "keep at least one" rule
        # made Remove all impossible to offer).
        _all = [k for k in a.matrix_info()["rows"]]
        for k in _all[:-1]:
            a.set_matrix_report(k, False)
        last = a.set_matrix_report(_all[-1], False)
        emptied = a.matrix_info()
        check("the last remaining row can be hidden too",
              last.get("ok") and emptied["rows"] == [])
        check("an emptied matrix still lists every report to add back",
              [r["key"] for r in emptied["all_rows"]] == _all
              and sorted(emptied["hidden"]) == sorted(_all))
        check("nothing to rebuild on an emptied matrix (no crash, no job)",
              a.recompute_matrix("all").get("nothing") is True
              and a._coord.current_job is None)
        for k in _all:
            a.set_matrix_report(k, True)

        print("Open comparisons folder before the first comparison:")
        # It used to mkdir a PLAIN <dest>/comparisons, which the matrix worker
        # then refused to write into ("could not be proven app-created") — one
        # early click blocked every later comparison until the folder was
        # deleted by hand. It must create the folder as the app's own, or not
        # create it at all.
        import os as _os
        import owned_dir
        _opened, _startfile = [], getattr(_os, "startfile", None)
        _os.startfile = lambda p: _opened.append(str(p))
        try:
            _cmp_root = dest / matrix.COMPARISONS_DIRNAME
            check("no comparisons folder exists yet", not _cmp_root.exists())
            check("the endpoint answers ok and opens a folder",
                  a.open_comparisons_folder().get("ok") and len(_opened) == 1)
            _lease_error = ""
            try:
                owned_dir.require_owned_dir_lease(_cmp_root, kind="comparisons")
            except Exception as e:      # noqa: BLE001 - the failure under test
                _lease_error = f"{type(e).__name__}: {e}"
            check("a comparison can still be written there afterwards"
                  + (f" ({_lease_error[:90]})" if _lease_error else ""), not _lease_error)
            # A plain folder that is already there is simply opened — never
            # marked as the app's own after the fact.
            _plain_dest = Path(tempfile.mkdtemp(prefix="tsmis_mxb_plain_"))
            (_plain_dest / matrix.COMPARISONS_DIRNAME).mkdir()
            settings.get_batch_dest = lambda: str(_plain_dest)
            _opened.clear()
            a.open_comparisons_folder()
            check("a pre-existing plain comparisons folder is opened, not adopted",
                  _opened == [str(_plain_dest / matrix.COMPARISONS_DIRNAME)]
                  and not owned_dir.is_owned(_plain_dest / matrix.COMPARISONS_DIRNAME,
                                             kind="comparisons"))
            settings.get_batch_dest = lambda: str(dest)
            shutil.rmtree(_plain_dest, ignore_errors=True)
        finally:
            if _startfile is not None:
                _os.startfile = _startfile

        print("set_matrix_reports_all (Add all / Remove all, every matrix):")
        check("unknown matrix rejected",
              bool(a.set_matrix_reports_all("nope", False).get("error")))
        gone = a.set_matrix_reports_all("everything", False)
        check("Remove all empties the Everything matrix",
              gone.get("ok") and a.matrix_info()["rows"] == []
              and set(gone["hidden"]) >= set(_all))
        back = a.set_matrix_reports_all("everything", True)
        check("Add all puts every report back, in order",
              back.get("ok") and a.matrix_info()["rows"] == _all
              and not (set(back["hidden"]) & set(_all)))
        # A stale key from an older version stays put: only this matrix's own
        # rows are added or removed.
        settings.set_matrix_hidden_reports(["retired_report"])
        a.set_matrix_reports_all("everything", False)
        a.set_matrix_reports_all("everything", True)
        check("a key that is not a row of the matrix is left alone",
              settings.get_matrix_hidden_reports() == ["retired_report"])
        settings.set_matrix_hidden_reports([])
        import arcgis_matrix
        import baseline_matrix
        import day_matrix
        import pdf_excel_matrix
        import three_day_matrix
        import three_way_matrix
        for which, keys, getter in (
                ("day", day_matrix.row_keys(), settings.get_day_matrix_hidden),
                ("baseline", baseline_matrix.row_keys(), settings.get_baseline_matrix_hidden),
                ("pve", pdf_excel_matrix.row_keys(), settings.get_pve_matrix_hidden),
                ("arcgis", arcgis_matrix.row_keys(), settings.get_arcgis_matrix_hidden),
                ("three_way", three_way_matrix.row_keys(), settings.get_three_way_matrix_hidden),
                ("three_day", three_day_matrix.row_keys(), settings.get_three_day_matrix_hidden)):
            off = a.set_matrix_reports_all(which, False)
            hidden_all = set(getter()) >= set(keys) and bool(keys)
            on = a.set_matrix_reports_all(which, True)
            check(f"{which}: Remove all hides every row, Add all shows every row",
                  off.get("ok") and hidden_all and on.get("ok")
                  and not (set(getter()) & set(keys)))
        check("one matrix's Remove all never touches another's rows",
              a.set_matrix_reports_all("day", False).get("ok")
              and a.matrix_info()["rows"] == _all
              and a.set_matrix_reports_all("day", True).get("ok"))
        snap0 = a._state_snapshot()
        check("snapshot carries the 'matrix' key (None idle)",
              "matrix" in snap0 and snap0["matrix"] is None)
        check("snapshot carries the queue keys (empty/idle)",
              snap0.get("matrix_queue") == [] and snap0.get("matrix_current") is None)
        check("snapshot carries matrix_fast (off by default)",
              isinstance(snap0.get("matrix_fast"), dict)
              and snap0["matrix_fast"].get("on") is False
              and isinstance(snap0["matrix_fast"].get("workers"), int))
        check("snapshot carries both formulas flags (off by default)",
              snap0.get("matrix_formulas") is False
              and snap0.get("day_matrix_formulas") is False)

        print("set_matrix_baseline:")
        check("unknown baseline rejected",
              bool(a.set_matrix_baseline("nope-x").get("error")))
        res = a.set_matrix_baseline("ars-prod")
        check("valid baseline persists",
              res.get("baseline") == "ars-prod"
              and settings.get_matrix_baseline() == "ars-prod")
        check("recompute_pending present", "recompute_pending" in res)
        a.set_matrix_baseline("ssor-prod")            # back to default for the rest

        print("CMP-AUD-096: an invalid recompute scope is rejected, not widened to all:")
        check("recompute_matrix rejects a supplied-but-invalid row",
              bool(a.recompute_matrix("all", row="nope").get("error")))
        check("recompute_matrix rejects a supplied-but-invalid env",
              bool(a.recompute_matrix("all", env="nope-env").get("error")))
        check("recompute_matrix stays idle after a rejected scope", a._task is None)

        print("CMP-AUD-099: a baseline switch sizes/recomputes only the STALE (env) cells:")
        _seen099 = {}
        _orig_ctr = matrix.cells_to_rebuild

        def _capture099(snap, scope="stale", **kw):
            _seen099["scope"] = scope
            return _orig_ctr(snap, scope=scope, **kw)

        matrix.cells_to_rebuild = _capture099
        try:
            a.set_matrix_baseline("ars-prod")
            check("set_matrix_baseline sizes the recompute with 'stale' scope, not 'all'",
                  _seen099.get("scope") == "stale")
        finally:
            matrix.cells_to_rebuild = _orig_ctr
            a.set_matrix_baseline("ssor-prod")        # back to default for the rest

        print("recompute_matrix over an EMPTY store -> nothing to do:")
        check("empty store -> nothing to do",
              a.recompute_matrix("all").get("nothing") is True)
        check("no task claimed when nothing to do", a._task is None)

        # CMP-AUD-103: plant BOTH sides so the explicit cell compares below are
        # BUILDABLE — a missing-input cell is now refused up front (tested next),
        # so a launch primitive needs real inputs. (ssor-prod is the baseline.)
        for _env in ("ssor-prod", "ars-prod", "ars-dev", "ars-test"):
            _touch(dest / _env / "ramp_detail" / "r1.xlsx")

        print("refresh_cell_comparison enqueue + validation:")
        check("unknown row rejected",
              bool(a.refresh_cell_comparison("nope", "ars-prod").get("error")))
        check("baseline column rejected",
              bool(a.refresh_cell_comparison("ramp_detail", "ssor-prod").get("error")))
        ok = a.refresh_cell_comparison("ramp_detail", "ars-prod")
        check("valid cell compare launched (becomes current)", ok.get("ok") is True)
        check("...without a lite copy while the option is off",
              _FakeWorker.last[1].get("also_lite") is False)
        check("task claimed as 'matrix'", a._task == "matrix")
        cur = a._state_snapshot().get("matrix_current")
        check("current job mirrored in the snapshot",
              cur and cur.get("kind") == "compare" and cur.get("status") == "running")
        # A SECOND action now QUEUES (it isn't rejected).
        q2 = a.refresh_cell_comparison("ramp_detail", "ars-dev")
        check("second action queues (not rejected)", q2.get("ok") is True)
        check("the queue now holds one pending job",
              len(a._state_snapshot().get("matrix_queue", [])) == 1)
        # Draining the running job auto-advances the queued one into 'current'.
        a._end_task()
        check("auto-advanced: queued job is now running",
              a._task == "matrix" and not a._state_snapshot().get("matrix_queue"))
        a._end_task()
        check("queue fully drained -> idle", a._task is None)

        print("CMP-AUD-103: an explicit cell Build refuses a known-missing input side:")
        # highway_log (env mode) has NO store exports on either side -> missing_side.
        # The bulk selector already skips it; the explicit endpoint must too, with a
        # role-named message, instead of claiming the queue (the finding's defect).
        mr = a.refresh_cell_comparison("highway_log", "ars-prod")
        check("explicit cell compare with a missing side is rejected", bool(mr.get("error")))
        check("...and no task was claimed", a._task is None)
        # A queued cell whose side is missing resolves to no work (queue accounting).
        cmp_hl = (a._matrix_snapshot("ssor-prod")["cells"]
                  .get("highway_log", {}).get("ars-prod", {}).get("cmp"))
        check("the shared predicate calls that cell unbuildable",
              matrix.cell_buildable(cmp_hl) is False
              and bool(matrix.cell_unbuildable_reason(cmp_hl)))

        print("recompute_matrix scope (both ramp_detail sides present):")
        rc = a.recompute_matrix("all")
        check("stale cells -> launched", rc.get("ok") and a._task == "matrix")
        check("matrix progress state set",
              a._matrix is not None and a._matrix.get("total") >= 1)
        a._end_task()

        print("refresh_cell_export does NOT clobber a paused real batch:")
        real = batch_manifest.build(["ramp_summary", "ramp_detail"],
                                    [("ssor", "prod"), ("ars", "prod")],
                                    fast=False, workers=1, auto_consolidate=False, dest=str(dest))
        batch_manifest.save(real, mpath)
        before = batch_manifest.load(mpath)
        check("a real batch is pending", bool(batch_manifest.pending(before)))
        ex = a.refresh_cell_export("ramp_detail", "ars-prod")
        check("cell export launched", ex.get("ok") is True)
        after = batch_manifest.load(mpath)
        check("the paused batch manifest is intact",
              after == before and bool(batch_manifest.pending(after)))
        a._end_task()
        check("bad row for export rejected",
              bool(a.refresh_cell_export("nope", "ars-prod").get("error")))

        print("open_cell_comparison / open_comparisons_folder:")
        opened = []
        a._open_file = lambda p: opened.append(Path(p))
        a._open_folder = lambda p: opened.append(Path(p))
        check("open rejects unknown row",
              bool(a.open_cell_comparison("nope", "ars-prod").get("error")))
        check("open rejects the baseline column",
              bool(a.open_cell_comparison("ramp_detail", "ssor-prod").get("error")))
        check("open errors when no comparison file exists yet",
              bool(a.open_cell_comparison("ramp_detail", "ars-prod").get("error")))
        check("nothing was opened for the missing file", not opened)
        # Plant a comparison workbook where the matrix expects it, then open it.
        cpath = matrix.comparison_path(str(dest), "ssor-prod", "ramp_detail", "ars-prod")
        _touch(cpath)
        r = a.open_cell_comparison("ramp_detail", "ars-prod")
        check("open succeeds once the workbook exists", r.get("ok") is True)
        check("the correct workbook path was opened",
              opened and opened[-1] == cpath)
        fr = a.open_comparisons_folder()
        check("open comparisons folder ok", fr.get("ok") is True)
        # CMP-AUD-101: the COMMON comparisons root (parent of both the <baseline>/
        # cross-env tree and the tsn/ self/TSN tree), so a non-env-mode row's
        # artifact is reachable — not the per-baseline root that hid it.
        check("the common comparisons root was opened (reaches tsn/ too)",
              opened[-1] == matrix.comparisons_common_root(str(dest)))
        check("the common root is the parent of the per-baseline root",
              matrix.comparisons_root(str(dest), "ssor-prod").parent
              == matrix.comparisons_common_root(str(dest)))

        print("env-column toggle + per-row modes + global set-all:")
        eh = a.set_matrix_env("ars-dev", False)
        check("hide env ok", eh.get("ok") and "ars-dev" in eh.get("hidden_envs", []))
        check("hidden env gone from envs, kept in all_envs",
              "ars-dev" not in a.matrix_info()["envs"]
              and "ars-dev" in a.matrix_info()["all_envs"])
        a.set_matrix_env("ars-dev", True)
        check("unknown env rejected", bool(a.set_matrix_env("zz-zz", False).get("error")))
        check("unknown row mode-set rejected",
              bool(a.set_matrix_row_mode("nope", "tsn").get("error")))
        check("highway_sequence vs TSN mode now accepted (v0.17.0 FLAT)",
              a.set_matrix_row_mode("highway_sequence", "tsn").get("ok")
              and a.matrix_info()["modes"]["highway_sequence"] == "tsn")
        check("HL-PDF cross-env mode now accepted (v0.17.0 — env coded)",
              a.set_matrix_row_mode("highway_log_pdf", "env").get("ok")
              and a.matrix_info()["modes"].get("highway_log_pdf", "env") == "env")
        check("supported mode set (HL Excel vs TSN)",
              a.set_matrix_row_mode("highway_log", "tsn").get("ok")
              and a.matrix_info()["modes"]["highway_log"] == "tsn")
        check("HL PDF vs_excel mode set",
              a.set_matrix_row_mode("highway_log_pdf", "vs_excel").get("ok"))
        a.set_matrix_row_mode("highway_log", "env")
        a.set_matrix_row_mode("highway_log_pdf", "env")
        check("set-all bad mode rejected", bool(a.set_all_matrix_modes("nope").get("error")))
        a.set_all_matrix_modes("tsn")
        info = a.matrix_info()
        m = info["modes"]
        # Must apply to EVERY tsn-capable row — not just the two Highway Log rows
        # (the original assumption). v0.17.0 makes every report vs-TSN capable.
        tsn_rows = [r["key"] for r in info["all_rows"]
                    if r.get("tsn_capable") and r["key"] in m]
        check("set-all tsn applies to EVERY tsn-capable row (not just Highway Log)",
              len(tsn_rows) > 2 and all(m[rk] == "tsn" for rk in tsn_rows))
        a.set_all_matrix_modes("env")
        check("set-all env clears every row to cross-env",
              all(v == "env" for v in a.matrix_info()["modes"].values()))

        print("CMP-AUD-102: 'set all' spans the AUTHORITATIVE catalog, not the visible subset:")
        # Hide a tsn-capable row, THEN bulk-set every row to vs TSN. The hidden row
        # must still receive the mode (pre-fix it was skipped because the snapshot
        # had already dropped it), so unhiding it reveals 'tsn', not a stale 'env'.
        a.set_all_matrix_modes("env")
        a.set_matrix_report("intersection_detail", False)      # hide a tsn-capable row
        a.set_all_matrix_modes("tsn")
        a.set_matrix_report("intersection_detail", True)       # unhide it
        check("a row hidden during 'set all tsn' still got the mode (no latent disagreement)",
              a.matrix_info()["modes"].get("intersection_detail") == "tsn")
        check("all_row_modes covers every matrix row, hidden or not",
              set(matrix.all_row_modes().keys())
              == {r[0] for r in reports.matrix_rows()})
        a.set_all_matrix_modes("env")

        print("drag-to-reorder bridge (rows + env columns; v0.17.0 Phase 4b):")
        natural = a.matrix_info()["rows"]
        r = a.set_matrix_row_order([natural[-1], "zz-bogus"])   # unknown dropped
        check("set_matrix_row_order persists + drops unknown keys",
              r.get("ok") and r["order"] == [natural[-1]]
              and settings.get_matrix_row_order() == [natural[-1]])
        check("matrix_info applies the row order (chosen row first)",
              a.matrix_info()["rows"][0] == natural[-1])
        envs0 = a.matrix_info()["envs"]
        e = a.set_matrix_env_order([envs0[-1]])
        check("set_matrix_env_order persists + applies",
              e.get("ok") and a.matrix_info()["envs"][0] == envs0[-1])
        a.set_matrix_row_order([]); a.set_matrix_env_order([])   # reset
        check("clearing the order restores natural order",
              a.matrix_info()["rows"] == natural)
        dr = a.set_day_matrix_row_order(["highway_log", "zz"])
        check("set_day_matrix_row_order persists + drops unknown",
              dr.get("ok") and dr["order"] == ["highway_log"]
              and settings.get_day_matrix_row_order() == ["highway_log"])
        a.set_day_matrix_row_order([])
        # The PDF vs Excel and Reports vs ArcGIS orders were stored SORTED, so a
        # drag snapped back to alphabetical order.
        for label, setter, getter, keys in (
                ("PDF vs Excel", settings.set_pve_matrix_row_order,
                 settings.get_pve_matrix_row_order, ["ramp_detail", "highway_log"]),
                ("Reports vs ArcGIS", settings.set_arcgis_matrix_row_order,
                 settings.get_arcgis_matrix_row_order,
                 ["intersection_detail", "highway_detail"]),
                ("Three-way", settings.set_three_way_matrix_row_order,
                 settings.get_three_way_matrix_row_order, ["clean_ramp", "clean_highway"])):
            setter(keys)
            check(f"{label}: a dragged row order is kept as dragged, not sorted",
                  getter() == keys)
            setter([])

        print("TSN file pick + scoped refresh + TSN-PDF consolidate gate:")
        check("tsn file bad subdir rejected",
              bool(a.set_matrix_tsn_file("nope", "/x.xlsx").get("error")))
        picked_tsn = dest / "picked-tsn.xlsx"
        wb = Workbook(); wb.active["A1"] = "TSN"; wb.save(picked_tsn); wb.close()
        check("tsn file set ok",
              a.set_matrix_tsn_file("highway_log", str(picked_tsn)).get("ok"))
        a.set_matrix_tsn_file("highway_log", "")
        _touch(dest / "ssor-prod" / "ramp_detail" / "r1.xlsx")
        _touch(dest / "ars-prod" / "ramp_detail" / "r1.xlsx")
        rrow = a.recompute_matrix("all", row="ramp_detail")
        check("per-row refresh launched", rrow.get("ok") and a._task == "matrix")
        a._end_task()
        rcol = a.recompute_matrix("all", env="ars-prod")
        check("per-column refresh launched", rcol.get("ok") and a._task == "matrix")
        a._end_task()
        # CMP-AUD-010: routes by SOURCE ORIGIN. With an empty library + no drop, a
        # report has no raw PDFs to build -> rejected (never a legacy-only gate).
        check("consolidate TSN rejects a report with no unconsolidated PDFs",
              bool(a.consolidate_matrix_tsn("ramp_detail").get("error")))
        # A LEGACY <dest>/_tsn_input/highway_log/ drop -> the back-compat HL path.
        _touch(dest / "_tsn_input" / "highway_log" / "d01.pdf")
        ct = a.consolidate_matrix_tsn("highway_log")
        check("legacy HL drop consolidate launched + task claimed",
              ct.get("ok") is True and a._task == "matrix")
        check("the legacy source routes the worker with origin='legacy'",
              _FakeWorker.last[1].get("origin") == "legacy")
        a._end_task()
        # A CANONICAL library source (raw PDFs imported into the library) -> the
        # registered builder, for a PDF-backed family the legacy gate used to reject.
        (paths.TSN_LIBRARY_ROOT / "highway_sequence" / "raw").mkdir(parents=True, exist_ok=True)
        _touch(paths.TSN_LIBRARY_ROOT / "highway_sequence" / "raw" / "d01.pdf")
        cc = a.consolidate_matrix_tsn("highway_sequence")
        check("canonical PDF-backed family (Highway Sequence) now consolidates",
              cc.get("ok") is True and a._task == "matrix")
        check("the canonical source routes the worker with origin='canonical'",
              _FakeWorker.last[1].get("origin") == "canonical")
        a._end_task()
        # tsn_meta advertises the REAL raw folder + origin for a canonical source
        # (the Everything matrix builds tsn_meta only for a row in vs-TSN mode).
        a.set_matrix_row_mode("highway_sequence", "tsn")
        info_hs = a.matrix_info()
        tm_hs = info_hs.get("tsn_meta", {}).get("highway_sequence", {})
        check("tsn_meta points Consolidate at the library raw/ folder, not _tsn_input",
              tm_hs.get("source_legacy") is False
              and "_tsn_input" not in (tm_hs.get("input_dir") or "")
              and "highway_sequence" in (tm_hs.get("input_dir") or ""))

        print("matrix job queue — fast toggle, row/column export, edit, drain:")
        check("fast mode off by default", settings.get_matrix_fast() is False)
        a.set_matrix_fast(True)
        check("fast toggle persists + snapshot reflects it",
              settings.get_matrix_fast() is True
              and a._state_snapshot()["matrix_fast"]["on"] is True)
        queued = a._make_job("export", "column", "Today", fast=True)
        before = a._authed, a._current_job, a._fast_run
        try:
            a._authed = False
            check("a queued job without a saved session shows one browser",
                  not a._job_view(queued)["fast"] and queued["fast"])
            a._authed = True
            check("a saved session enables the queued fast preference",
                  a._job_view(queued)["fast"])
            a._current_job = queued
            a._fast_run = False
            check("the running job reflects an Edge fallback",
                  not a._job_view(queued)["fast"])
        finally:
            a._authed, a._current_job, a._fast_run = before
        a.set_matrix_fast(False)
        check("formulas toggle off by default", settings.get_matrix_formulas() is False)
        a.set_matrix_formulas(True)
        check("formulas toggle persists + snapshot reflects it",
              settings.get_matrix_formulas() is True
              and a._state_snapshot().get("matrix_formulas") is True)
        # The by-day matrix has its OWN formulas toggle — independent of the above.
        check("day formulas off by default", settings.get_day_matrix_formulas() is False)
        a.set_day_matrix_formulas(True)
        check("day formulas persists + snapshot reflects it",
              settings.get_day_matrix_formulas() is True
              and a._state_snapshot().get("day_matrix_formulas") is True)
        check("toggling day formulas OFF leaves the Everything one ON (independent)",
              a.set_day_matrix_formulas(False).get("on") is False
              and settings.get_matrix_formulas() is True
              and settings.get_day_matrix_formulas() is False)
        a.set_matrix_formulas(False)
        # The PDF vs Excel matrix has its own too, and the state has to CARRY it:
        # the page ticks the box from the state, so a flag the state never carried
        # un-ticked the box the moment it was ticked.
        check("PDF vs Excel formulas off by default, and in the snapshot",
              settings.get_pve_matrix_formulas() is False
              and a._state_snapshot().get("pve_matrix_formulas") is False)
        check("PDF vs Excel formulas persists + snapshot reflects it",
              a.set_pve_matrix_formulas(True).get("on") is True
              and settings.get_pve_matrix_formulas() is True
              and a._state_snapshot().get("pve_matrix_formulas") is True)
        a.set_pve_matrix_formulas(False)
        # v0.55.0: each comparison matrix has its own lite-copy option, set
        # through ONE endpoint named by the matrix, and the state carries each
        # (the page ticks its box from the state).
        lite_keys = {"everything": "matrix_lite", "day": "day_matrix_lite",
                     "baseline": "baseline_matrix_lite", "pve": "pve_matrix_lite",
                     "arcgis": "arcgis_matrix_lite"}
        snap = a._state_snapshot()
        check("every lite-copy option is off by default and in the snapshot",
              all(snap.get(k) is False for k in lite_keys.values()))
        for which, key in lite_keys.items():
            on = a.set_matrix_lite(which, True)
            snap = a._state_snapshot()
            check(f"the {which} lite copy persists + the snapshot reflects it, "
                  "nothing else moves",
                  on.get("on") is True and snap.get(key) is True
                  and all(snap.get(k) is False for k in lite_keys.values() if k != key)
                  and snap.get("matrix_formulas") is False)
            a.set_matrix_lite(which, False)
        check("a matrix without the option is refused",
              bool(a.set_matrix_lite("three_day", True).get("error")))
        a.set_matrix_lite("everything", True)
        launched = a.refresh_cell_comparison("ramp_detail", "ars-prod")
        check("a cell build hands the matrix's lite option to its worker",
              launched.get("ok") is True
              and _FakeWorker.last[1].get("also_lite") is True)
        a._end_task()
        a.set_matrix_lite("everything", False)
        # Two real exportable sides so row/column export resolves >=1 step.
        _touch(dest / "ssor-prod" / "ramp_detail" / "r1.xlsx")
        rr = a.refresh_row_export("ramp_detail")
        check("row re-export launched", rr.get("ok") is True and a._task == "matrix")
        steps = _FakeWorker.last[0][0]      # MatrixBatchExportWorker(steps, ...)
        check("row export resolved one step per visible env",
              isinstance(steps, list) and len(steps) == len(a.matrix_info()["envs"]))
        a._end_task()
        rc = a.refresh_column_export("ars-prod")
        check("column re-export launched", rc.get("ok") is True and a._task == "matrix")
        csteps = _FakeWorker.last[0][0]
        check("column export resolved one step per exportable row (HL PDF has no export)",
              isinstance(csteps, list) and 1 <= len(csteps) <= len(a.matrix_info()["rows"]))
        check("bad row for row-export rejected",
              bool(a.refresh_row_export("nope").get("error")))
        check("bad env for column-export rejected",
              bool(a.refresh_column_export("zz-zz").get("error")))
        # Build a pending queue behind the running column export, then edit it.
        j1 = a.refresh_cell_comparison("ramp_detail", "ars-dev")["job_id"]
        j2 = a.refresh_cell_comparison("ramp_detail", "ars-test")["job_id"]
        ids = lambda: [j["id"] for j in a._state_snapshot()["matrix_queue"]]
        check("two jobs pending behind the running one", ids() == [j1, j2])
        a.matrix_queue_move(j2, "up")
        check("move up reorders the pending queue", ids() == [j2, j1])
        a.matrix_queue_remove(j1)
        check("remove drops one pending job", ids() == [j2])
        a.matrix_queue_clear()
        check("clear empties the pending queue (running keeps going)",
              ids() == [] and a._task == "matrix")
        a._end_task()
        check("idle after the running export ends", a._task is None)

        print("no-work job is dropped on drain; auth error clears the queue:")
        # A running cell export, with a Highway-Log row rebuild queued behind it.
        # HL has no store exports, so every HL cell has a missing side and the
        # rebuild resolves to ZERO cells — the queued job is a no-op and must be
        # DROPPED (not left stuck) when the gate frees.
        a.refresh_cell_export("ramp_detail", "ars-prod")        # running
        a.recompute_matrix("all", row="highway_log")            # enqueues (not idle)
        check("a no-work rebuild is queued behind the export",
              len(a._state_snapshot()["matrix_queue"]) == 1)
        a._end_task()                          # drains -> no-work job dropped
        check("no-work job dropped, queue idle",
              a._task is None and not a._state_snapshot()["matrix_queue"])
        # Auth error mid-queue clears everything pending.
        a.refresh_cell_export("ramp_detail", "ssor-prod")   # running
        a.refresh_cell_export("ramp_detail", "ars-prod")    # queued
        check("one job queued behind the running export",
              len(a._state_snapshot()["matrix_queue"]) == 1)
        a._on_error(("auth", "session expired"))
        check("auth error clears the pending queue + frees the gate",
              a._task is None and not a._state_snapshot()["matrix_queue"])
        check("stop-all on an empty/idle queue is a no-op",
              a.matrix_stop_all().get("cleared") == 0)

        print("CMP-AUD-088: an auth/browser failure keeps LOCAL matrix jobs:")
        # The matrix queue is SHARED: only export jobs need auth/browser; compare /
        # evidence / tsn_consolidate run offline. drop_matching removes ONLY the
        # auth-dependent ones (fail-safe: an unclassifiable job is kept).
        a._coord.task = None; a._coord.current_job = None
        a._coord.queue.clear()
        a._coord.queue.extend([
            {"id": 91, "kind": "export"}, {"id": 92, "kind": "compare"},
            {"id": 93, "kind": "evidence"}, {"id": 94, "kind": "tsn_consolidate"},
            {"id": 95, "kind": "export"}])
        removed, retained = a._coord.drop_matching(a._matrix_job_needs_auth)
        check("drop_matching removes exactly the two export jobs",
              removed == 2 and retained == 3)
        check("...and keeps compare/evidence/tsn_consolidate in FIFO order",
              [j["id"] for j in a._coord.queue] == [92, 93, 94])
        check("_matrix_job_needs_auth: only export needs the prerequisite",
              a._matrix_job_needs_auth({"kind": "export"}) is True
              and not any(a._matrix_job_needs_auth({"kind": k})
                          for k in ("compare", "evidence", "tsn_consolidate")))

        # _on_error end-to-end on a MIXED queue: a running export fails auth; a queued
        # local compare survives and the queued export is dropped. Stub the auto-advance
        # so the queue reflects only the auth handler's selective drop (RED: the pre-fix
        # _queue.clear() would empty it, dropping the local job — the finding's defect).
        saved_advance = a._try_start_next_matrix_job
        a._try_start_next_matrix_job = lambda: None
        try:
            a._coord.task = "matrix"
            a._coord.current_job = a._make_job(
                "export", "cell", "re-export", row="ramp_detail", env="ssor-prod")
            a._coord.queue.clear()
            a._coord.queue.append(a._make_job(
                "compare", "cell", "vs TSN", row="ramp_detail", env="ars-prod"))
            a._coord.queue.append(a._make_job(
                "export", "cell", "re-export 2", row="ramp_detail", env="ars-prod"))
            a._on_error(("auth", "session expired"))
            check("a mixed-queue auth failure keeps the local compare, drops the export",
                  [j["kind"] for j in a._coord.queue] == ["compare"])
            check("...and frees the gate so the retained job can run",
                  a._task is None)
        finally:
            a._try_start_next_matrix_job = saved_advance
        # Leave a clean coordinator for the tests below (this block seeded the queue).
        a._coord.task = None; a._coord.current_job = None; a._coord.queue.clear()

        print("no-work drop pushes fresh state (queue-phantom regression, v0.18.1):")
        # The phantom: a job popped then DROPPED (no-work / dispatch error) mutated
        # the queue but didn't push, so the frontend kept rendering the drained
        # job's chip. The TRUE state is correct (checked above) — the gap is the
        # missing NOTIFICATION. Spy the pushes and assert the LAST frontend-facing
        # snapshot has no stale job. (The last push before the fix is _end_task's,
        # taken BEFORE the no-work job is popped+dropped, so it still shows it.)
        pushes = []
        _orig_push = a._push_state
        a._push_state = lambda: (pushes.append(a._state_snapshot()), _orig_push())[1]
        try:
            a.refresh_cell_export("ramp_detail", "ssor-prod")    # running
            a.recompute_matrix("all", row="highway_log")         # no-work job queued
            pushes.clear()                                       # only watch the drain
            a._end_task()                                        # drains -> drop no-work job
        finally:
            a._push_state = _orig_push
        check("a state push followed the no-work drop", len(pushes) >= 1)
        check("the last pushed snapshot shows the queue cleared (no phantom chip)",
              bool(pushes) and not pushes[-1]["matrix_queue"]
              and pushes[-1]["matrix_current"] is None)
        a._end_task() if a._task else None
    finally:
        (gui_matrix.MatrixCompareWorker, gui_matrix.MatrixBatchExportWorker,
         gui_matrix.MatrixTsnConsolidateWorker, gui_settings_api.clear_auth,
         settings.get_batch_dest, settings.CONFIG_FILE, paths.TSN_LIBRARY_ROOT) = saved
        settings._cache = settings._cache_mtime = None
        shutil.rmtree(dest, ignore_errors=True)
        shutil.rmtree(cfgdir, ignore_errors=True)

    print()
    if _fail:
        print(f"FAILED: {len(_fail)} check(s): {_fail}")
        return 1
    print("ALL MATRIX-BRIDGE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
