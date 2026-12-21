# PyInstaller spec for TSMIS Reports Exporter (portable onefolder).
#
# Driven by build\build.ps1, which sets these environment variables:
#   TSMIS_ENTRY     path to the entry-point .py to package
#   TSMIS_APP_NAME  output folder / exe name (e.g. "TSMIS Exporter")
#   TSMIS_CONSOLE   "1" to show a console window, "0" for a windowed GUI app
#
# Recipe:
#   * collect_all('playwright') + Playwright's own bundled PyInstaller hooks
#     make the Node driver importable when frozen. NOTE: no browser is bundled --
#     the app drives the machine's installed Edge/Chrome via channel="msedge"/
#     "chrome" (see scripts/common.launch_browser), so there is no ms-playwright
#     folder and nothing to point PLAYWRIGHT_BROWSERS_PATH at. The Node driver
#     (node.exe) is still required and comes in via collect_all('playwright').
#   * pdfminer ships CMap data files that must be collected or pdfplumber text
#     extraction breaks when frozen -> collect_data_files('pdfminer').
#   * The .exe carries a version-info resource (from version.py), an icon, and a
#     manifest (asInvoker). Those are trust signals that reduce Windows Defender /
#     corporate-IT (DLP/SmartScreen) false-positives on an unsigned build. Code
#     signing is still the only complete fix (see CLAUDE.md).
import os
import sys
from PyInstaller.utils.hooks import collect_all, collect_data_files

ENTRY    = os.environ.get("TSMIS_ENTRY", os.path.join(SPECPATH, "full_smoke.py"))
APP_NAME = os.environ.get("TSMIS_APP_NAME", "TSMIS Exporter")
CONSOLE  = os.environ.get("TSMIS_CONSOLE", "1") == "1"

# The app uses flat modules in scripts/ (imported by bare name) plus version.py
# at the repo root. Put both on pathex so PyInstaller resolves them, and list
# them as hidden imports because several are imported lazily (inside functions).
REPO_ROOT = os.path.dirname(SPECPATH)               # build/ -> repo root
SCRIPTS   = os.path.join(REPO_ROOT, "scripts")

# --- Windows .exe metadata: version resource + icon + manifest ---------------
# The single source of truth for the version is version.py.
sys.path.insert(0, REPO_ROOT)
from version import __version__ as APP_VERSION       # noqa: E402

_parts  = (APP_VERSION.split(".") + ["0", "0", "0", "0"])[:4]
_vtuple = tuple(int(p) if p.isdigit() else 0 for p in _parts)

from PyInstaller.utils.win32.versioninfo import (   # noqa: E402
    VSVersionInfo, FixedFileInfo, StringFileInfo, StringTable, StringStruct,
    VarFileInfo, VarStruct,
)
VERSION_INFO = VSVersionInfo(
    ffi=FixedFileInfo(filevers=_vtuple, prodvers=_vtuple, mask=0x3F, flags=0x0,
                      OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
    kids=[
        StringFileInfo([StringTable("040904B0", [
            StringStruct("CompanyName", "TSMIS Reports Exporter"),
            StringStruct("FileDescription", "TSMIS Reports Bulk Exporter"),
            StringStruct("FileVersion", APP_VERSION),
            StringStruct("InternalName", APP_NAME),
            StringStruct("LegalCopyright", "Internal tool. Provided as-is, no warranty."),
            StringStruct("OriginalFilename", APP_NAME + ".exe"),
            StringStruct("ProductName", "TSMIS Reports Exporter"),
            StringStruct("ProductVersion", APP_VERSION),
        ])]),
        VarFileInfo([VarStruct("Translation", [0x0409, 1200])]),  # US English, Unicode
    ],
)

ICON     = os.path.join(SPECPATH, "app.ico")        # built once with Pillow (see CLAUDE.md)
MANIFEST = os.path.join(SPECPATH, "app.manifest")
APP_MODULES = [
    "version", "paths", "common", "errors", "site_target", "timeouts", "routes",
    "browser_channels", "auth_nav", "report_nav", "edge_device", "session",
    "events", "outcome", "comparison_contract", "cache_envelope", "credential_safety",
    "consolidation_meta", "artifact_store", "contract", "task_coordinator",
    "content_token",                   # change tokens + the shared digest memo
    "xlsx_fast_rows", "xlsx_fast_read",  # direct row writes + cheap read-only loads
    "job_host",                        # comparison/build jobs in a worker process
    "output_state",                    # organized non-deliverable generation state
    "safe_delete", "owned_dir",          # P12 fs-safety: junction-safe reset + M03 ownership marker
    "exporter", "exporter_parallel",
    "run_report", "logging_setup", "settings", "cli", "login", "reports",
    "report_catalog", "updater", "batch_manifest",
    "export_ramp_summary", "export_ramp_detail", "export_highway_sequence",
    "export_highway_log", "export_highway_log_pdf", "export_intersection_summary",
    "export_intersection_detail", "export_intersection_detail_pdf",
    "export_highway_detail", "export_highway_summary",   # export enabled v0.19.1
    "export_highway_detail_pdf",                          # Highway Detail (PDF), v0.19.2
    "export_highway_sequence_pdf", "export_ramp_detail_pdf",   # PDF editions, v0.24.0
    "export_ramp_summary_excel", "export_intersection_summary_pdf",  # the last editions, v0.25.1
    "export_highway_summary_pdf",                        # the print edition, v0.38.0
    "export_route_history",              # reserved-DISABLED SSRS placeholder, v0.25.1
    "export_clean_road",                 # reserved-DISABLED Clean Road group, 2026-07-22
    "tsn_load_clean_road",               # the Clean Road TSN library slots (Highway live, v0.29.0)
    "arcgis_layers",                     # the manually-stocked ArcGIS layer drop-zone
    "clean_road_layers",                 # the per-layer library substrate (v0.29.0)
    "clean_highway_columns",             # the 74-col THY contract + provenance tiers
    "clean_road_sources",                # the vendor's Clean Road source list as data (2026-11-17)
    "city_codes",                        # the derived TASAS city-code table (v0.29.1)
    "consolidate_clean_highway",         # the ArcGIS CA HIGHWAYS overlay build
    "compare_clean_highway_tsn",         # the ArcGIS-vs-TSN clean-road comparison
    "arcgis_reports",                    # the "Reports vs layers" registry
    "arcgis_matrix",                     # the ArcGIS tab's by-day Reports-vs-layers matrix engine
    "arcgis_report_highway_detail",      # CA HIGHWAYS projected onto the HD report (v0.39.0)
    "compare_highway_detail_arcgis",     # the ArcGIS-vs-TSMIS Highway Detail comparison
    "arcgis_report_intersection_detail",  # the IM layers rendered as Intersection Detail
    "compare_intersection_detail_arcgis",  # the ArcGIS-vs-TSMIS Intersection Detail comparison
    "arcgis_clean_road_build",           # shared substrate of the Clean Road builds (v0.50.0)
    "arcgis_report_clean_intersection",  # the Clean Road Intersection build
    "arcgis_report_clean_intersection_mi",  # ...and its Master Intersection build
    "arcgis_report_clean_ramp",          # the Clean Road Ramp build
    "compare_clean_road_arcgis",         # the Clean Road build-vs-export comparison
    "compare_clean_highway_arcgis", "compare_clean_intersection_arcgis",
    "compare_clean_intersection_mi_arcgis",
    "compare_clean_ramp_arcgis",
    "three_way",                         # the TSMIS vs TSN vs ArcGIS engine (v0.51.0)
    "compare_clean_road_three_way",      # its Clean Road adapters
    "three_way_matrix",                  # the ArcGIS tab's Three-way by-day matrix
    "gui_arcgis_api",                    # the ArcGIS tab endpoints
    "gui_three_way_api",                 # the ArcGIS ▸ Three-way endpoints
    "three_day",                         # the three-export-days engine (v0.52.0)
    "three_day_workbook",                # its values workbook
    "three_day_formulas",                # its live-formulas copy (v0.52.1)
    "three_day_matrix",                  # the Compare tab's Three Days matrix
    "gui_three_day_api",                 # the Compare ▸ Three Days endpoints
    # v0.46.0 — the in-app layer refresh: ArcGIS Pro discovery + worker sessions,
    # the refresh/probe orchestration, its GUI workers, and the stand-in ArcPy
    # the frozen --self-test drives the shipped worker with.
    "arcgis_pro", "arcgis_refresh", "gui_worker_arcgis", "arcgis_selftest",
    "gui_arcgis_layers_api",             # the ArcGIS ▸ Layers tab endpoints
    "export_multi",
    "highway_log_columns", "intersection_detail_columns",   # the corrected/canonical column headers
    "highway_detail_columns",                                # Highway Detail labels + legend (v0.20.0)
    "highway_summary_columns",                               # Highway Summary layout SoT + reader (v0.37.0)
    "pdf_row_oracle",
    "pdf_table_lib",
    "published_comparison",                                  # the published-cell decoder (CMP-AUD-208)
    "evidence_ledger",                                       # the published-universe accounting (CMP-AUD-209)
    "evidence_manifest",                                     # the durable evidence generation record (CMP-AUD-106/109)
    "gui_update",
    "gui_export_api",
    "gui_auth_api",
    "gui_compare_api",
    "gui_settings_api",
    "gui_worker_export",
    "gui_worker_env",
    "gui_worker_maint",
    "gui_worker_matrix",
    "matrix_state",
    "matrix_build",   # P12: independent PDF expected-row oracle (P13 evidence kit)
    "consolidate_xlsx_base", "consolidate_ramp_summary", "consolidate_ramp_detail",
    "consolidate_highway_sequence", "consolidate_highway_log",
    "consolidate_tsn_highway_log", "consolidate_tsmis_highway_log_pdf",
    "consolidate_tsmis_intersection_detail_pdf",   # CR-002: Int-Detail-PDF parser (HL-PDF parallel)
    "consolidate_tsn_highway_sequence",
    "consolidate_tsmis_highway_sequence_pdf",   # v0.25.0: HSL-PDF parser (HD-PDF parallel)
    "consolidate_tsmis_ramp_detail_pdf",        # v0.26.0: RD-PDF parser (HSL-PDF parallel)
    "consolidate_intersection_detail", "consolidate_intersection_summary",
    # Highway Detail family (v0.20.0): the Excel + PDF-sourced consolidators,
    # the TSN-library loader, and the vs-TSN / PDF-flavor comparators.
    "consolidate_highway_detail", "consolidate_tsmis_highway_detail_pdf",
    "tsn_load_highway_detail",
    # Highway Summary — the consolidator (v0.37.0) plus its vs-TSN comparator and
    # TSN-print loader (v0.37.0, once the owner supplied the statewide print).
    "consolidate_highway_summary",
    "compare_highway_summary_tsn", "tsn_load_highway_summary",
    "tsn_district_contract", "tsn_library", "tsn_load_ramp_detail", "tsn_load_ramp_summary",
    "tsn_load_intersection_summary", "tsn_load_intersection_detail", "summary_layout",
    "compare_core", "compare_tsn_common", "compare_highway_log", "compare_highway_log_pdf", "compare_env",
    "compare_ramp_detail_tsn", "compare_ramp_detail_pdf", "compare_ramp_summary_tsn",
    "compare_intersection_summary_tsn",
    "compare_intersection_detail_tsn", "compare_intersection_detail_pdf",
    "compare_highway_sequence_tsn", "compare_highway_sequence_pdf",
    "compare_highway_detail_tsn", "compare_highway_detail_pdf",
    # v0.48.0 — the nine second editions: the Summary readers (Ramp Summary
    # Excel, Intersection / Highway Summary prints), the site Clean Road
    # contract + print reader + consolidators, and their comparisons.
    "consolidate_ramp_summary_excel", "consolidate_tsmis_intersection_summary_pdf",
    "consolidate_tsmis_highway_summary_pdf",
    "clean_road_columns", "clean_road_print", "clean_road_consolidate",
    "consolidate_clean_road_highway", "consolidate_clean_road_intersection",
    "consolidate_clean_road_ramp", "consolidate_tsmis_clean_highway_pdf",
    "consolidate_tsmis_clean_intersection_pdf", "consolidate_tsmis_clean_ramp_pdf",
    "compare_clean_road_tsn", "compare_summary_editions", "compare_env_editions",
    # v0.21.0 visual evidence: the report-agnostic engine + the per-report
    # adapters (lazy-imported by matrix_build/gui_api, so they MUST be declared).
    "visual_evidence", "evidence_highway_detail", "evidence_intersection_detail",
    "evidence_highway_log", "evidence_highway_sequence", "evidence_ramp_detail",
    "evidence_ramp_summary", "evidence_clean_highway",
    "gui_main", "gui_api", "gui_page_server", "gui_worker", "gui_win32", "gui_endpoint", "gui_matrix",
    # Matrix-tab modules (imported dynamically by gui_api/gui_worker) + the TSN
    # report library they read -- previously MISSING from this list (F6). They are
    # collected today via a transitive static import, but the "list every flat
    # module" packaging contract was broken; build/check_app_modules.py (offline)
    # and the frozen `--self-test` gate now enforce that every flat scripts/ module
    # is declared here.
    "matrix", "day_matrix", "baseline_matrix", "pdf_excel_matrix", "report_library",
    "lite_copy",                         # a comparison's deliverable lite copy (v0.55.0)
    # v0.30.0 (M1-B): best-effort per-comparison durations for the live ETA.
    "compare_timings",
    # W1 (v0.19.0): the one-click Settings validation — processes the on-disk
    # samples through the real pipeline; its manifest ships in the evidence zip.
    "validation",
    # v0.26.0: the Settings-tab website-source capture (lazy-imported by
    # gui_settings_api, so it MUST be declared).
    "site_capture",
    # Shared comprehensive self-test body, run by gui_main --self-test (the frozen
    # exact-artifact release gate) and build/full_smoke.py.
    "self_test",
    # P13 work-PC evidence collector (gui_main --collect-evidence) — credential-safe.
    "evidence",
]

datas, binaries, hiddenimports = [], [], list(APP_MODULES)

# Bundle the icon so the GUI can set the window/taskbar icon at runtime
# (resolved via sys._MEIPASS -> _internal/app.ico). Binary, so the DLP text scan
# in prune_bundle.ps1 skips it.
if os.path.exists(ICON):
    datas += [(ICON, ".")]

# The GUI's web assets (scripts/ui) ship as plain data files; gui_api resolves
# them at runtime via sys._MEIPASS/ui/. Ship ONLY real web assets -- the extension
# allowlist guards against a stray file (an editor backup, a .py, a __pycache__
# dir) silently riding into the bundle. Today the folder is exactly index.html +
# app.css + app.js + contract.js + mock.js (P9 split the #mock browser preview into
# mock.js + the bridge-enum mirror contract.js); the allowlist also covers fonts/
# images for any future asset.
UI_DIR = os.path.join(SCRIPTS, "ui")
_UI_ASSET_EXTS = {".html", ".htm", ".css", ".js", ".mjs", ".svg",
                  ".png", ".ico", ".gif", ".woff", ".woff2", ".json"}
datas += [(os.path.join(UI_DIR, f), "ui") for f in os.listdir(UI_DIR)
          if os.path.isfile(os.path.join(UI_DIR, f))
          and os.path.splitext(f)[1].lower() in _UI_ASSET_EXTS]

# v0.46.0: the layer export worker ships as a plain .py DATA file, never a
# compiled module — ArcGIS Pro's own Python runs it (arcgis_pro.worker_script).
datas += [(os.path.join(SCRIPTS, "arcgis_worker", "export_layers.py"), "arcgis_worker")]

# pywebview (Edge WebView2 GUI shell) + its Windows backend: pythonnet/clr need
# their package data (Python.Runtime.dll, the netstandard facade DLLs, the
# ClrLoader natives, webview/lib WebView2 assemblies) or the frozen window
# can't open. collect_all carries each package's data + binaries + imports.
for _pkg in ("webview", "pythonnet", "clr_loader"):
    _d, _b, _h = collect_all(_pkg)
    datas += _d; binaries += _b; hiddenimports += _h
hiddenimports += ["clr"]            # pythonnet's import name

# Playwright: Node driver + package data + hidden imports.
_d, _b, _h = collect_all("playwright")
datas += _d; binaries += _b; hiddenimports += _h

# PDF + Excel consolidators. pdfminer's CMap data is the known frozen-build trap.
datas += collect_data_files("pdfminer")
for _pkg in ("pdfplumber", "openpyxl"):
    _d, _b, _h = collect_all(_pkg)
    datas += _d; binaries += _b; hiddenimports += _h

# Pillow + pypdfium2 SHIP since v0.21.0 (~20 MB): the visual-evidence generator
# rasterizes PDF pages (pdfplumber.to_image -> pypdfium2), draws the highlight
# boxes (PIL) and embeds the images in the evidence workbook (openpyxl's image
# insert needs PIL). Both were EXCLUDED v0.14.x–v0.20.x as never-used weight —
# that premise is gone, and the frozen self-test now proves the render path
# WORKS instead of proving the imports are absent. collect_all because
# pdfplumber imports pypdfium2 lazily inside to_image (static analysis alone
# can miss it) and pdfium is a binary the hook must place.
for _pkg in ("PIL", "pypdfium2"):
    _d, _b, _h = collect_all(_pkg)
    datas += _d; binaries += _b; hiddenimports += _h
hiddenimports += ["pypdfium2_raw"]

# tkinter went with the old Tk GUI (the UI is a WebView now) -- excluding it
# also drops the Tcl/Tk runtime from the bundle.
EXCLUDES = ["tkinter", "_tkinter"]
_excl = set(EXCLUDES)
hiddenimports = [h for h in hiddenimports if h.split(".")[0] not in _excl]

# (No browser is bundled -- see the header. The app uses the machine's Edge/Chrome.)

a = Analysis(
    [ENTRY],
    pathex=[SCRIPTS, REPO_ROOT],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,                                       # UPX-packed exes are a classic AV false-positive trigger
    console=CONSOLE,
    disable_windowed_traceback=False,
    icon=(ICON if os.path.exists(ICON) else None),
    version=VERSION_INFO,
    manifest=(MANIFEST if os.path.exists(MANIFEST) else None),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=APP_NAME,
)
