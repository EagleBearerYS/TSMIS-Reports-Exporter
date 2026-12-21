"""Golden check for the P7b GUI mechanical extraction: the pywebview façade surface
stays IDENTICAL, the Win32/ctypes helpers moved to gui_win32, and the two compare
endpoints share one claim->dialog->launch tail.

Two halves:
  * SURFACE IDENTITY (RM08) — GuiApi's public method set (the methods pywebview exposes
    to JS) equals a FROZEN list of names (U3 deleted the dead set_batch_dest;
    v0.21.0 added the two evidence-toggle endpoints; v0.23.0 the two on-demand
    per-cell evidence endpoints; v0.29.0 the five ArcGIS endpoints; v0.30.0 the
    two open-evidence-workbook endpoints + the two day-column-order endpoints).
    A moved/renamed/dropped/added endpoint fails
    here; this is the invariant the mechanical move must preserve. The two touched
    endpoints (start_compare / start_compare_env) additionally have their exact source
    `def` signature asserted (the @_api_method wrapper hides arity from inspect, so the
    arity is locked at the source).
  * EXTRACTION + DELEGATION (the RED-before-refactor half) — gui_win32 exposes the four
    pure Win32 helpers; gui_api delegates to them and no longer open-codes the Win32 calls
    (no `import ctypes`, no `windll`/`EnumWindows`/`FlashWindowEx`/`MessageBoxW`/`LoadImageW`);
    `_begin_compare` exists and both compare endpoints route through it.

Class-level introspection only (constructing GuiApi would start threads + write the TSN
skeleton). Offline, CI-safe. Run from the repo root:
    build\\.venv\\Scripts\\python.exe build\\check_gui_api_surface.py
"""
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]

import gui_api                                 # noqa: E402
import gui_win32                               # noqa: E402

_fail = []
_SCRIPTS = ROOT / "scripts"


def check(name, cond):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}")
    if not cond:
        _fail.append(name)


def _src(mod):
    return (_SCRIPTS / f"{mod}.py").read_text(encoding="utf-8")


# The frozen pywebview façade: every PUBLIC method GuiApi exposes to JS (plus `attach`,
# the one public non-endpoint). Captured at the P7b baseline (8eb9cc8). A mechanical
# extraction must NOT change this set — adding/removing/renaming an endpoint fails here.
#
# A DELIBERATE new endpoint is allowed to move this baseline, but only with a line
# here saying which one and why, so the diff shows intent rather than drift:
#   * get_compare_days (v0.38.2) — roadmap item 15, the Compare tab's file-kind day
#     dropdown. It needs its own endpoint because it answers a question no existing
#     one does (which export days have BOTH of a recipe's consolidated sides on
#     disk); folding it into get_compare_folders would have overloaded a
#     folder-kind endpoint with an unrelated file-kind return shape.
#   * the ArcGIS "Reports vs layers" MATRIX (2026-09-02) — the single-report
#     card's three endpoints (arcgis_report_status / start_arcgis_report_build /
#     start_arcgis_report_compare) were REPLACED by the by-day matrix surface
#     below (the pve_* shape, plus the two library endpoints build_arcgis_report
#     / open_arcgis_report): the card compared one report against one day; the
#     matrix compares every registry report against every exported day off ONE
#     layer build per report.
#   * the ArcGIS ▸ Layers tab (v0.46.0, gui_arcgis_layers_api) — five endpoints
#     for the in-app layer refresh that replaced the manual export: the tab's
#     payload, the refresh and ArcGIS Pro check jobs, and choosing / clearing
#     ArcGIS Pro's python.exe. No existing endpoint answers any of them.
#   * the ArcGIS ▸ ArcGIS reports tab (v0.47.0) — two endpoints: the tab's
#     payload (every report's ArcGIS build, which the matrix snapshot only
#     carries buried in its library and only while that sub-tab renders) and the
#     ONE-job refresh of several reports (build_arcgis_report queues one; it now
#     delegates here).
#   * the ArcGIS ▸ Three-way matrix (v0.51.0, gui_three_way_api) — the pve_*
#     matrix shape minus the formulas toggle (the three-way workbook is values
#     only): its snapshot, source / days / rows / orders, one cell, a scoped
#     rebuild, and opening a cell or the store. It compares each export against
#     TSN AND the report's ArcGIS build at once, a third side no existing
#     matrix endpoint carries.
#   * the Compare ▸ Three Days matrix (v0.52.0, gui_three_day_api) — the same
#     matrix shape with SETS of three days for columns: its snapshot, source /
#     rows / row order, adding and removing a set, one cell, a scoped rebuild,
#     and opening a cell or the store. A column of every other by-day matrix is
#     one day, so none of their endpoints can name three.
#   * set_matrix_reports_all (2026-11-13) — Add all / Remove all for the report
#     rows of any of the seven matrices, named by its first argument. The seven
#     per-row endpoints take one row each, and until this change each refused to
#     hide the last row, so "show only these three" cost one click and one
#     re-render per report taken off. ONE endpoint with a matrix name rather
#     than seven more: the operation is identical everywhere.
#   * set_matrix_lite (v0.55.0) — the lite-copy option of the five comparison
#     matrices, named by its first argument like set_matrix_reports_all. Each
#     matrix keeps its own setting; ONE endpoint because the operation is the
#     same toggle on every one of them.
FROZEN_API = {
    "set_matrix_reports_all", "set_matrix_lite",
    "three_day_matrix_info", "set_three_day_matrix_source",
    "add_three_day_matrix_set", "remove_three_day_matrix_set",
    "set_three_day_matrix_report", "set_three_day_matrix_row_order",
    "build_three_day_matrix_cell", "rebuild_three_day_matrix",
    "open_three_day_cell_comparison", "open_three_day_comparisons_folder",
    "set_three_day_matrix_formulas",
    "three_way_matrix_info", "set_three_way_matrix_source", "add_three_way_matrix_day",
    "remove_three_way_matrix_day", "set_three_way_matrix_report",
    "set_three_way_matrix_row_order", "set_three_way_matrix_day_order",
    "build_three_way_matrix_cell", "rebuild_three_way_matrix",
    "open_three_way_cell_comparison", "open_three_way_comparisons_folder",
    "arcgis_layers_info", "refresh_arcgis_layers", "check_arcgis_pro",
    "choose_arcgis_python", "clear_arcgis_python",
    "arcgis_reports_info", "refresh_arcgis_reports",
    "open_arcgis_reports_folder",
    "arcgis_matrix_info", "set_arcgis_matrix_source", "add_arcgis_matrix_day",
    "remove_arcgis_matrix_day", "set_arcgis_matrix_report",
    "set_arcgis_matrix_row_order", "set_arcgis_matrix_day_order",
    "set_arcgis_matrix_formulas", "build_arcgis_matrix_cell",
    "rebuild_arcgis_matrix", "open_arcgis_cell_comparison",
    "open_arcgis_comparisons_folder", "build_arcgis_report", "open_arcgis_report",
    "add_baseline_matrix_day", "baseline_matrix_evidence_cell",
    "baseline_matrix_info", "build_baseline_matrix_cell",
    "open_baseline_cell_comparison", "open_baseline_cell_evidence",
    "open_baseline_comparisons_folder",
    "rebuild_baseline_matrix", "remove_baseline_matrix_day",
    "set_baseline_matrix_baseline", "set_baseline_matrix_formulas",
    "set_baseline_matrix_report", "set_baseline_matrix_row_order",
    "set_baseline_matrix_day_order", "set_baseline_matrix_source",
    "add_day_matrix_day", "apply_site_preset", "attach", "build_day_cell", "cancel_login",
    "cancel_run", "capture_site_source", "check_environments", "check_saved_signin", "check_updates",
    "clear_saved_login", "open_site_captures_folder",
    "confirm_compare_overwrite", "consolidate_info", "consolidate_matrix_tsn",
    "day_matrix_info", "decline_overwrite",
    "delete_chromium", "discard_batch", "download_chromium", "export_day_cell",
    "export_day_column", "export_day_row", "finish_login", "get_compare_days",
    "get_compare_folders",
    "day_matrix_evidence_cell",
    "get_initial_state", "get_settings", "import_tsn_raw", "log_js_error", "matrix_evidence_cell",
    "matrix_info",
    "matrix_queue_clear", "matrix_queue_move", "matrix_queue_remove", "matrix_stop_all",
    "open_cell_comparison", "open_cell_evidence", "open_comparisons_folder",
    "open_consolidate_input", "open_day_cell_evidence",
    "open_consolidated_folder", "open_day_cell_comparison", "open_day_comparisons_folder",
    "open_failures_folder", "open_logs_folder", "open_output_folder", "open_release_page",
    "open_run_folder", "open_tsn_library_folder", "parse_routes_preview", "pause_or_resume",
    "pick_batch_dest", "pick_compare_file", "pick_compare_folder", "pick_matrix_tsn_file",
    "rebuild_day_matrix", "rebuild_stale_tsn_libraries", "rebuild_tsn_library",
    "recompute_matrix", "refresh_cell_comparison",
    "refresh_cell_export", "refresh_column_export", "refresh_row_export", "remove_day_matrix_day",
    "report_library_info", "request_preview", "reset_preview", "resume_batch",
    "retry_edge_signin", "retry_failed",
    "revert_to_previous", "run_validation", "save_run_report", "save_support_bundle", "set_all_matrix_modes",
    "set_day_matrix_formulas", "set_day_matrix_report",
    "set_day_matrix_row_order", "set_day_matrix_day_order",
    "set_day_matrix_source", "set_evidence_examples",
    "set_evidence_images", "set_evidence_layout", "set_export_browser",
    "set_matrix_baseline", "set_matrix_env", "set_matrix_env_order", "set_matrix_fast",
    "set_matrix_formulas", "set_matrix_preview_only",
    "set_matrix_report", "set_matrix_row_mode", "set_matrix_row_order",
    "set_matrix_tsn_file", "set_setting", "set_site", "set_site_url", "skip_route",
    "start_batch_export", "start_checks", "start_compare", "start_compare_env",
    "start_consolidate", "start_export", "start_login", "start_reset", "tsn_library_status",
    "ui_event", "ui_ready", "update_apply", "update_start", "verify_environment",
    # v0.29.0 — the ArcGIS clean-road tab (gui_arcgis_api).
    "arcgis_status", "open_arcgis_layers_folder", "open_arcgis_output_folder",
    "start_arcgis_build", "start_arcgis_compare",
    # v0.31.0 (M2-B) — the PDF-vs-Excel by-day matrix (gui_matrix).
    "pve_matrix_info", "set_pve_matrix_source", "add_pve_matrix_day",
    "remove_pve_matrix_day", "set_pve_matrix_report", "set_pve_matrix_row_order",
    "set_pve_matrix_day_order", "set_pve_matrix_formulas", "build_pve_cell",
    "rebuild_pve_matrix", "open_pve_cell_comparison", "open_pve_comparisons_folder",
}


def _public_methods():
    return {n for n, _f in inspect.getmembers(gui_api.GuiApi, inspect.isfunction)
            if not n.startswith("_")}


# --------------------------------------------------------------------------- #
# SURFACE IDENTITY (RM08)
# --------------------------------------------------------------------------- #
def test_surface_identity():
    print("pywebview façade surface identity (RM08):")
    cur = _public_methods()
    check(f"exactly {len(FROZEN_API)} public methods exposed (got {len(cur)})", len(cur) == len(FROZEN_API))
    missing = FROZEN_API - cur
    extra = cur - FROZEN_API
    check("no façade endpoint dropped/renamed", not missing)
    if missing:
        print(f"      MISSING: {sorted(missing)}")
    check("no unexpected new public method (group via private helpers, not new endpoints)", not extra)
    if extra:
        print(f"      EXTRA: {sorted(extra)}")


def test_touched_endpoint_signatures():
    print("the touched comparison endpoints keep their exact source signatures (arity lock):")
    s = _src("gui_compare_api")          # S1: the compare endpoints' home
    check("confirm_compare_overwrite(self, confirm_token=None, accepted=False)",
          "def confirm_compare_overwrite(self, confirm_token=None, accepted=False):" in s)
    check("start_compare(self, report_key, tsmis_path, tsn_path, want_formulas=True, want_values=False)",
          "def start_compare(self, report_key, tsmis_path, tsn_path,\n"
          "                      want_formulas=True, want_values=False):" in s)
    check("start_compare_env(self, report_key, dir_a, dir_b, want_formulas=True, want_values=False)",
          "def start_compare_env(self, report_key, dir_a, dir_b,\n"
          "                          want_formulas=True, want_values=False):" in s)


# --------------------------------------------------------------------------- #
# EXTRACTION + DELEGATION  (RED before the refactor)
# --------------------------------------------------------------------------- #
def test_gui_win32_module():
    print("gui_win32 exposes the four pure Win32 helpers:")
    for fn in ("find_own_window", "set_window_icon", "flash_taskbar", "message_box"):
        check(f"gui_win32.{fn} is callable", callable(getattr(gui_win32, fn, None)))


def test_gui_api_delegates():
    print("gui_api delegates the Win32 calls to gui_win32 (no inline ctypes left):")
    s = _src("gui_api")
    check("gui_api imports gui_win32", "import gui_win32" in s)
    for call in ("gui_win32.find_own_window", "gui_win32.set_window_icon",
                 "gui_win32.flash_taskbar", "gui_win32.message_box"):
        check(f"gui_api calls {call}", call in s)
    # The inline Win32 CODE moved out: no `import ctypes`, and none of the raw API
    # call markers remain (docstrings may still say the word "ctypes" — that's fine).
    check("gui_api no longer `import ctypes`", "\nimport ctypes\n" not in s)
    for marker in ("ctypes.windll", "windll.user32", "EnumWindows", "FlashWindowEx",
                   "MessageBoxW", "LoadImageW"):
        check(f"gui_api no longer open-codes {marker}", marker not in s)
    # ...and gui_win32 is where they now live.
    w = _src("gui_win32")
    check("gui_win32 owns the raw Win32 calls (EnumWindows/FlashWindowEx/MessageBoxW/LoadImageW)",
          all(m in w for m in ("EnumWindows", "FlashWindowEx", "MessageBoxW", "LoadImageW")))


def test_begin_compare_unify():
    print("_begin_compare unifies start_compare / start_compare_env:")
    s = _src("gui_compare_api")          # S1: the compare endpoints' home
    check("the compare mixin defines _begin_compare", "def _begin_compare(self," in s)
    check("start_compare/start_compare_env route through _begin_compare (2 call sites)",
          s.count("self._begin_compare(") == 2)
    # The duplicated claim→dialog→launch tails are gone from the two endpoints (the gate
    # claim + the dialog-cancel release now live once in _begin_compare).
    check("the duplicated 'A task is already running.' claim tail collapsed to one helper",
          s.count('self._claim_task_error("compare")') == 1)
    # P7b-A01: the default name is a LAZY callable evaluated INSIDE the claim (preserving
    # the pre-P7b claim-before-suggest_name ordering), so a suggest-name error releases the
    # gate just like the baseline rather than running before any claim.
    check("_begin_compare takes a lazy `suggest` and calls suggest() inside the claim",
          "def _begin_compare(self, label, mode, save_dir, suggest, build, source_paths=()):" in s
          and "self._save_dialog_for_compare(save_dir, suggest())" in s)
    check("both endpoints pass the suggest-name as a lazy callable",
          "lambda: mod.suggest_name(tsmis_path)" in s
          and "lambda: adapter.suggest_name(pa, pb)" in s)
    check("both endpoints bind their selected sources through worker-entry preflight",
          "source_paths=(tsmis_path, tsn_path)" in s
          and "source_paths=(pa, pb)" in s
          and "comparison_output_paths(out, mode), source_paths," in s
          and "require_sources_current=True" in s)
    check("derived-values consent is operation-bound and single-use",
          'self._compare_overwrite_token = pending' in s
          and 'self._compare_overwrite_token = None       # matching token: single-use' in s
          and 'pending["build"]' in s
          and 'pending["source_paths"]' in s
          and 'pending["mode"]' in s
          and 'pending["out"]' in s)
    check("single comparator transaction receives the selected final + authorizer",
          "confirm_overwrite=confirm_destination" in s
          and "result = run_fn(out, events=events" in s
          and "def _comparison_overwrite_authorizer(" in s)


def test_matrix_grouping():
    print("the Matrix cluster lives in gui_matrix.GuiMatrixMixin (P7c):")
    import gui_matrix
    check("GuiApi inherits GuiMatrixMixin", gui_matrix.GuiMatrixMixin in gui_api.GuiApi.__mro__)
    mixin = vars(gui_matrix.GuiMatrixMixin)
    ga = vars(gui_api.GuiApi)
    # A representative cross-section of the moved cluster: public endpoints (matrix,
    # by-day, TSN-library), the dispatch/queue machinery, and the matrix _on_* handlers.
    MOVED = ["matrix_info", "set_matrix_baseline", "recompute_matrix", "refresh_cell_export",
             "refresh_cell_comparison", "open_cell_comparison", "consolidate_matrix_tsn",
             "tsn_library_status", "import_tsn_raw", "rebuild_tsn_library", "matrix_queue_clear",
             "matrix_stop_all", "set_matrix_fast", "day_matrix_info", "build_day_cell",
             "export_day_column", "rebuild_day_matrix", "open_tsn_library_folder",
             "_dispatch_matrix_job", "_try_start_next_matrix_job", "_make_job",
             "_resolve_export_steps", "_resolve_day_export_steps",
             "_on_matrix_cell", "_on_matrix_done", "_on_matrix_export_done"]
    for m in MOVED:
        check(f"{m}: defined in GuiMatrixMixin", m in mixin)
        check(f"{m}: NO LONGER defined on GuiApi (truly moved)", m not in ga)
        check(f"{m}: still resolves on GuiApi via the mixin (façade intact)",
              hasattr(gui_api.GuiApi, m))
    # the moved PUBLIC endpoints are still in the frozen 98-name façade (no rename/drop)
    moved_public = {m for m in MOVED if not m.startswith("_")}
    check("every moved public matrix endpoint stays in the frozen façade",
          moved_public <= FROZEN_API)


def main():
    test_surface_identity()
    test_touched_endpoint_signatures()
    test_gui_win32_module()
    test_gui_api_delegates()
    test_begin_compare_unify()
    test_matrix_grouping()
    print()
    if _fail:
        print(f"FAILED: {len(_fail)} check(s): {_fail}")
        return 1
    print("ALL GUI-API-SURFACE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
