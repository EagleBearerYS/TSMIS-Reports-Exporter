/* TSMIS Reports Exporter -- browser design-preview mock (#mock).
 *
 * Classic <script>, loaded by index.html ONLY when the URL carries #mock, and
 * ONLY after app.js (it reads app.js's top-level bindings -- `S`, `boot`). It is
 * never loaded by the real pywebview app, so the simulated checks / login /
 * exports / consolidation can never reach a user.
 *
 * mock.js OWNS the mock boot (RR2-C3): it defines makeMockApi, then boots the UI
 * against it -- app.js auto-boots only in production. The report lists + the bridge
 * enums it serves are locked to the backend SoT by build/check_ui_contract.py
 * (report_catalog / contract.py), so this preview can't drift into a 2nd backend.
 */

function makeMockApi() {
  const MOCK_TODAY = "2026-06-20";   // the by-day matrix's EXPORTABLE column in #mock
  const ROUTES = [];
  for (let i = 1; i <= 280; i++) {
    ROUTES.push(String(i).padStart(3, "0"));
    if (i === 5) ROUTES.push("005S");
    if (i === 14) ROUTES.push("014U");
    if (i === 101) ROUTES.push("101U");
  }
  // In PICKER display order (P-D), mirroring the real init.reports: flat top-level
  // reports first in the TSMIS site's order (Highway Log, its PDF, then Sequence),
  // then the TSAR family groups. group/short carry the family header + leaf label
  // (omitted for a flat report). Stable keys live in report_catalog, not here.
  // `export_only` (PCOA-FINAL-018) mirrors report_catalog: the app exports these
  // editions but has no consolidation or comparison for them, so the picker says so.
  const REPORTS = [
    { key: "highway_log", label: "Highway Log", fmt: "Excel" },
    { key: "highway_log_pdf", label: "Highway Log (PDF)", fmt: "PDF" },
    { key: "highway_sequence", label: "Highway Sequence Listing", fmt: "Excel" },
    // v0.24.0 PDF editions (ids 11/12), next to their Excel siblings in the picker.
    { key: "highway_sequence_pdf", label: "Highway Sequence Listing (PDF)", fmt: "PDF" },
    // v0.25.1: the dev site's embedded-SSRS Route History — reserved, app-DISABLED
    // (shown greyed); third among the site's flat options.
    { key: "route_history", label: "Route History Table", fmt: "SSRS", disabled: true },
    { key: "ramp_summary", label: "TSAR: Ramp Summary", fmt: "PDF", group: "Ramp", short: "Summary" },
    // v0.25.1: Ramp Summary's Excel sibling (the site's rs_exportToExcel, id 13).
    { key: "ramp_summary_excel", label: "TSAR: Ramp Summary (Excel)", fmt: "Excel", group: "Ramp", short: "Summary (Excel)" },
    { key: "ramp_detail", label: "TSAR: Ramp Detail", fmt: "Excel", group: "Ramp", short: "Detail" },
    { key: "ramp_detail_pdf", label: "TSAR: Ramp Detail (PDF)", fmt: "PDF", group: "Ramp", short: "Detail (PDF)" },
    { key: "intersection_summary", label: "Intersection Summary", fmt: "Excel", group: "Intersection", short: "Summary" },
    // v0.25.1: Intersection Summary's print edition (ints_printAll, id 14).
    { key: "intersection_summary_pdf", label: "Intersection Summary (PDF)", fmt: "PDF", group: "Intersection", short: "Summary (PDF)" },
    { key: "intersection_detail", label: "Intersection Detail", fmt: "Excel", group: "Intersection", short: "Detail" },
    { key: "intersection_detail_pdf", label: "Intersection Detail (PDF)", fmt: "PDF", group: "Intersection", short: "Detail (PDF)" },
    // The "Highway" TSAR group — export enabled v0.19.1 (Detail/Summary) + the Highway
    // Detail (PDF) edition v0.19.2 (next to its Excel sibling, like Intersection Detail).
    { key: "highway_detail", label: "Highway Detail", fmt: "Excel", group: "Highway", short: "Detail" },
    { key: "highway_detail_pdf", label: "Highway Detail (PDF)", fmt: "PDF", group: "Highway", short: "Detail (PDF)" },
    { key: "highway_summary", label: "Highway Summary", fmt: "Excel", group: "Highway", short: "Summary" },
    { key: "highway_summary_pdf", label: "Highway Summary (PDF)", fmt: "PDF", group: "Highway", short: "Summary (PDF)" },
    // 2026-07-22: the dev site 7.21 "Clean Road Files" group (ids 16/17/18) —
    // reserved + greyed until the dev site 9.1 capture un-greyed them; export
    // ENABLED 2026-09-02.
    // v0.45.2: each Clean Road print edition (clh_/cli_/clr_printAll, ids 20/21/22) sits next to its Excel sibling.
    { key: "clean_highway", label: "Clean Road: Highway", fmt: "Excel", group: "Clean Road", short: "Highway" },
    { key: "clean_highway_pdf", label: "Clean Road: Highway (PDF)", fmt: "PDF", group: "Clean Road", short: "Highway (PDF)" },
    { key: "clean_intersection", label: "Clean Road: Intersection", fmt: "Excel", group: "Clean Road", short: "Intersection" },
    { key: "clean_intersection_pdf", label: "Clean Road: Intersection (PDF)", fmt: "PDF", group: "Clean Road", short: "Intersection (PDF)" },
    { key: "clean_ramp", label: "Clean Road: Ramp", fmt: "Excel", group: "Clean Road", short: "Ramp" },
    { key: "clean_ramp_pdf", label: "Clean Road: Ramp (PDF)", fmt: "PDF", group: "Clean Road", short: "Ramp (PDF)" },
  ];
  // The Consolidate radios carry each row's stable `cons:*` key (P3) — this list
  // matches reports.CONSOLIDATE_REPORTS (9 rows as of CR-002: both Intersection
  // consolidators + the new Int-Detail-PDF), NOT the 8-row export REPORTS above.
  // consolidate_info/start_consolidate resolve by that key, so the preview mirrors
  // the real bridge.
  const CONS_REPORTS = [
    { key: "cons:ramp_summary", label: "TSAR: Ramp Summary" },
    { key: "cons:ramp_detail", label: "TSAR: Ramp Detail" },
    { key: "cons:ramp_detail_pdf", label: "TSMIS Ramp Detail (PDF)" },
    { key: "cons:highway_sequence", label: "Highway Sequence Listing" },
    { key: "cons:highway_sequence_pdf", label: "TSMIS Highway Sequence (PDF)" },
    { key: "cons:intersection_summary", label: "Intersection Summary" },
    { key: "cons:intersection_detail", label: "Intersection Detail" },
    { key: "cons:intersection_detail_pdf", label: "TSMIS Intersection Detail (PDF)" },
    { key: "cons:highway_log_excel", label: "TSMIS Highway Log (Excel)" },
    { key: "cons:highway_log_pdf", label: "TSMIS Highway Log (PDF)" },
    { key: "cons:tsn_highway_log", label: "TSN Highway Log (PDF)" },
    { key: "cons:highway_detail", label: "Highway Detail" },
    { key: "cons:highway_detail_pdf", label: "TSMIS Highway Detail (PDF)" },
    { key: "cons:highway_summary", label: "Highway Summary" },
    { key: "cons:ramp_summary_excel", label: "TSAR: Ramp Summary (Excel)" },
    { key: "cons:intersection_summary_pdf", label: "TSMIS Intersection Summary (PDF)" },
    { key: "cons:highway_summary_pdf", label: "TSMIS Highway Summary (PDF)" },
    { key: "cons:clean_highway", label: "Clean Road: Highway" },
    { key: "cons:clean_highway_pdf", label: "TSMIS Clean Road: Highway (PDF)" },
    { key: "cons:clean_intersection", label: "Clean Road: Intersection" },
    { key: "cons:clean_intersection_pdf", label: "TSMIS Clean Road: Intersection (PDF)" },
    { key: "cons:clean_ramp", label: "Clean Road: Ramp" },
    { key: "cons:clean_ramp_pdf", label: "TSMIS Clean Road: Ramp (PDF)" },
  ];
  // Mock selection travels by KEY too (P3), so the preview exercises the same
  // bridge contract as production. These map a key back to its mock row.
  const repByKey = (k) => REPORTS.find((r) => r.key === k) || {};
  const consByKey = (k) => CONS_REPORTS.find((r) => r.key === k) || {};
  const st = {
    task: null, fast_run: false,
    authed: false, device_ok: false,
    logins: { file: { valid: false, age_h: null },
              device: { ok: false, primed: true,
                        reason: "Edge couldn't sign in silently — the saved device session likely expired or Microsoft is prompting for interactive sign-in. Try “Check Edge sign-in”." } },
    export_browser: { normal: "sign in to export", fast: "Google Chrome ×3",
                      dot: "warn", cls_label: "Google Chrome" },
    auth_dot: "bad", auth_text: "No saved sign-in",
    login_phase: null, login_label: "Sign in",
    checks: {
      browser_msedge: { status: "busy", text: "Microsoft Edge: checking…" },
      browser_chrome: { status: "busy", text: "Google Chrome: checking…" },
      output: { status: "busy", text: "Output folder: checking…" },
      tools: { status: "busy", text: "Report tools: checking…" },
    },
    checks_running: true,
    days: ["2026-06-11 ssor-prod", "2026-06-11 ars-prod", "2026-06-08 ssor-dev", "2026-06-02"],
    can_save_report: false,
    update: { phase: "idle" },
    // Seeded as if a "Check all environments" scan had run, so the Export-tab and
    // matrix env-flag overlays are visible in #mock. Keys = registry labels (must
    // match EXPORT_REPORTS / the matrices' row_labels).
    env_access: {
      "ssor-prod": { key: "ssor-prod", source: "ssor", environment: "prod",
        label: "SSOR / Prod", status: "reports_off", checked_at: "09:14",
        detail: "Signed in, but some report types are greyed out on this site.",
        url: "https://tsmis.dot.ca.gov/",
        reports: { "TSAR: Ramp Summary": "ok", "TSAR: Ramp Detail": "ok",
          "Highway Sequence Listing": "ok", "Highway Log": "greyed",
          "Highway Log (PDF)": "greyed", "Intersection Summary": "ok",
          "Intersection Detail": "missing" } },
      "ars-test": { key: "ars-test", source: "ars", environment: "test",
        label: "ARS / Test", status: "denied", checked_at: "09:14",
        detail: "Authenticated but not in the TSMIS group.", url: "", reports: {} },
    },
    // '<src>-<env>' -> the TSMIS site its next export comes from: the tag the
    // Export tab's "Saves to" line puts on today's run folder.
    site_hosts: { "ssor-prod": "dev", "ssor-test": "dev", "ssor-dev": "dev",
                  "ars-prod": "dev", "ars-test": "dev", "ars-dev": "dev" },
    matrix: null,
    matrix_queue: [],            // v0.16.0 pending jobs
    matrix_current: null,        // v0.16.0 running job
    matrix_fast: { on: false, workers: 3 },
    matrix_formulas: false,
    matrix_preview_only: false,
    // v0.55.0 the lite-copy option, one per comparison matrix
    matrix_lite: false,
    day_matrix_lite: false,
    baseline_matrix_lite: false,
    pve_matrix_lite: false,
    arcgis_matrix_lite: false,
    matrix_baseline: "ssor-prod",
    matrix_hidden: [],
    matrix_hidden_envs: [],
    matrix_modes: {},            // row_key -> mode id
    matrix_tsn_files: {},        // subdir -> picked file path
    matrix_row_order: [],        // drag-to-reorder row preference (Everything)
    matrix_env_order: [],        // drag-to-reorder env-column preference
    mock_tsn_pdfs: false,        // TSN already consolidated → vs-TSN shows real
                                 // diffs (set true to demo the consolidate-first
                                 // state: every vs-TSN cell shows "consolidate")
    day_matrix_source: "ssor-prod dev-site",
    day_matrix_days: [],
    day_matrix_hidden: [],
    day_matrix_row_order: [],    // drag-to-reorder row preference (by-day)
    day_matrix_formulas: false,
    baseline_matrix_source: "ssor-prod dev-site",   // v0.26.0 "vs Baseline" matrix
    baseline_matrix_days: [],
    baseline_matrix_baseline: "",          // "" = unset, "store", "day:<date>"
    baseline_matrix_hidden: [],
    baseline_matrix_row_order: [],
    baseline_matrix_formulas: false,
    three_day_matrix_source: "ssor-prod dev-site",  // v0.52.0 "Three Days" matrix
    three_day_matrix_sets: ["2026-06-11_2026-06-17_2026-06-18"],
    three_day_matrix_hidden: [],
    three_day_matrix_row_order: [],
    three_day_matrix_formulas: false,
    evidence: {                  // v0.21.0 visual-evidence toggle (shared); v0.22.0 per-report;
      // v0.24.0 Highway Log (raw-sourced prints) + the named unsupported rows;
      // v0.25.0 Highway Sequence (raw-sourced like Highway Log);
      // v0.26.0 Ramp Detail (statewide print like Intersection Detail);
      // 2026-08-05 owner ruling: evidence is PRINT CROPS on the PDF-edition
      // report families ONLY — rows = the `_pdf` vs-TSN rows, env_rows = the
      // same `_pdf` print-pair placements (Ramp Summary removed), and every
      // other matrix row is named in `unsupported`. Highway Detail (PDF)
      // joined `rows` in v0.37.0 and `env_rows` in v0.38.3. Clean Road
      // Highway (PDF) is on `env_rows` only (its TSN side is an Excel extract),
      // named in `env_only`.
      on: false, examples: 2, layout: "pair", ready: true, deps_ok: true, tsn_pdfs: 27,
      rows: ["highway_detail_pdf", "highway_log_pdf", "highway_sequence_pdf",
             "intersection_detail_pdf", "ramp_detail_pdf"],
      env_rows: ["clean_highway_pdf", "highway_detail_pdf", "highway_log_pdf",
                 "highway_sequence_pdf", "intersection_detail_pdf", "ramp_detail_pdf"],
      row_labels: {
        clean_highway_pdf: "Clean Road: Highway",
        highway_detail_pdf: "Highway Detail",
        highway_log_pdf: "Highway Log",
        highway_sequence_pdf: "Highway Sequence",
        intersection_detail_pdf: "Intersection Detail",
        ramp_detail_pdf: "Ramp Detail",
      },
      env_only: ["Clean Road: Highway (PDF)"],
      dir: "C:\\demo\\tsn_library\\intersection_detail\\pdf",
      reports: [
        { key: "highway_detail", label: "Highway Detail", tsn_pdfs: 1,
          dir: "C:\demo\tsn_library\highway_detail\pdf", source: "pdf" },
        { key: "highway_log", label: "Highway Log", tsn_pdfs: 12,
          dir: "C:\\demo\\tsn_library\\highway_log\\raw", source: "raw" },
        { key: "highway_sequence", label: "Highway Sequence", tsn_pdfs: 12,
          dir: "C:\\demo\\tsn_library\\highway_sequence\\raw", source: "raw" },
        { key: "intersection_detail", label: "Intersection Detail", tsn_pdfs: 1,
          dir: "C:\\demo\\tsn_library\\intersection_detail\\pdf", source: "pdf" },
        { key: "ramp_detail", label: "Ramp Detail", tsn_pdfs: 1,
          dir: "C:\\demo\\tsn_library\\ramp_detail\\pdf", source: "pdf" },
      ],
      row_reports: {
        highway_detail_pdf: "highway_detail",
        highway_log_pdf: "highway_log",
        highway_sequence_pdf: "highway_sequence",
        intersection_detail_pdf: "intersection_detail",
        ramp_detail_pdf: "ramp_detail",
      },
      // Parity with gui_api._evidence_view: every matrix row without evidence support.
      unsupported: ["TSAR: Ramp Summary", "TSAR: Ramp Detail", "Highway Sequence Listing",
                    "Highway Log", "Intersection Summary", "Intersection Detail",
                    "Highway Detail", "Highway Summary", "TSAR: Ramp Summary (Excel)",
                    "Intersection Summary (PDF)", "Highway Summary (PDF)", "Clean Road: Highway",
                    "Clean Road: Intersection", "Clean Road: Intersection (PDF)",
                    "Clean Road: Ramp", "Clean Road: Ramp (PDF)"],
    },
  };
  const mockSettings = {
    report_timeout_min: 6, fast_timeout_min: 10, retry_timeout_min: 15,
    county_timeout_s: 60, fast_workers: 3, debug_logging: false, ui_devtools: false,
    env_check_after_signin: true, env_check_after_start: false, notify_on_finish: true,
  };
  const mockUrlOverrides = {};
  const mockChromium = { bundled: false, downloaded: false, downloaded_mb: 0,
                         active: false, dir: "C:\\Tools\\TSMIS Exporter\\data\\ms-playwright" };
  // Settings ▸ TSN reports panel — one row per registered report (mixed states so
  // the green/amber dots, the "Rebuild" disabled-until-raw, and the Import/Rebuild
  // buttons are all verifiable in #mock).
  // `cons` (consolidated workbook EXISTS) is independent of `current` (exists AND
  // not older than the raw) — exactly as the real bridge reports them — so every
  // panel state is reachable in #mock: current (cons+current), STALE (cons, not
  // current), raw-only/not-built (no cons), and no-raw.
  const mockTsnLib = {
    ramp_summary:        { label: "TSN Ramp Summary", raw_kind: "statewide_pdf", raw_count: 1, present: true, cons: true, current: true },
    ramp_detail:         { label: "TSN Ramp Detail", raw_kind: "statewide_xlsx", raw_count: 1, present: true, cons: true, current: true },
    intersection_summary:{ label: "TSN Intersection Summary", raw_kind: "statewide_pdf", raw_count: 1, present: true, cons: true, current: false },   // STALE
    intersection_detail: { label: "TSN Intersection Detail", raw_kind: "statewide_xlsx", raw_count: 1, present: true, cons: false, current: false }, // raw imported, not built
    highway_sequence:    { label: "TSN Highway Sequence", raw_kind: "district_pdfs", raw_count: 12, present: true, cons: true, current: false },      // STALE
    highway_log:         { label: "TSN Highway Log", raw_kind: "district_pdfs", raw_count: 0, present: false, cons: false, current: false },          // no raw
  };
  const MOCK_TSN_ROOT = "C:\\Tools\\TSMIS Exporter\\data\\tsn_library";
  // The ArcGIS layer library's Settings path line (managed on ArcGIS ▸ Layers).
  const MOCK_ARCGIS = {
    root: "C:\\Tools\\TSMIS Exporter\\data\\arcgis_layers",
    count: 41,
    files: [{ name: "00_INDEX.xlsx", size: 7420 },
            { name: "01_Traffic Volume Ramps.xlsx", size: 10574848 },
            { name: "02_SHS Route Break.xlsx", size: 117760 }],
  };
  // Evidence prints are the SECOND TSN asset (the images crop from them). Mixed
  // states again so every panel case is reachable in #mock: prints present, prints
  // MISSING, prints covered by the report's own raw, and no evidence support.
  const mockTsnEvidence = {
    ramp_detail:         { pdfs: 1, in_raw: false },
    intersection_detail: { pdfs: 0, in_raw: false },   // MISSING -> evidence can't render
    highway_sequence:    { pdfs: 12, in_raw: true },   // same district prints as raw
    highway_log:         { pdfs: 0, in_raw: true },    // no raw yet, so no prints either
  };
  function mockTsnLibraryRows() {
    return Object.entries(mockTsnLib).map(([report, m]) => {
      const ev = mockTsnEvidence[report];
      return {
        report, label: m.label, raw_kind: m.raw_kind,
        raw_present: m.present, raw_count: m.raw_count,
        consolidated_present: m.cons, current: m.current,
        raw_dir: `${MOCK_TSN_ROOT}\\${report}\\raw`,
        evidence_supported: !!ev,
        evidence_pdfs: ev ? ev.pdfs : 0,
        evidence_dir: ev
          ? `${MOCK_TSN_ROOT}\\${report}\\${ev.in_raw ? "raw" : "pdf"}` : "",
        evidence_in_raw: !!(ev && ev.in_raw),
        // Mirrors the bridge's first-failing-condition reason so the panel's
        // "why is it stale" line is verifiable in #mock.
        stale_reason: m.current ? ""
          : !m.present ? "no raw TSN files imported yet"
          : !m.cons ? "not built yet — rebuild it"
          : (m.stale_reason
             || "built by an older normalizer — rebuild it (expected once after an app update)"),
      };
    });
  }
  function mockSiteUrlRows() {
    const rows = [];
    for (const src of ["ssor", "ars"]) {
      for (const env of ["prod", "test", "dev"]) {
        const key = `${src}-${env}`;
        const dflt = `https://tsmis.dot.ca.gov/index.html?env=${env}&src=${src}`;
        rows.push({ key, source: src, environment: env,
                    label: `${src.toUpperCase()} · ${env[0].toUpperCase()}${env.slice(1)}`,
                    default: dflt, url: mockUrlOverrides[key] || dflt,
                    custom: !!mockUrlOverrides[key] });
      }
    }
    return rows;
  }
  function mockSettingsPayload() {
    return {
      values: { ...mockSettings }, defaults: { ...mockSettings },
      site_urls: mockSiteUrlRows(), chromium: { ...mockChromium },
      tsn_library: mockTsnLibraryRows(), tsn_library_root: MOCK_TSN_ROOT,
      arcgis_layers: { ...MOCK_ARCGIS },
      meta: {
        version: "0.58.3 (preview)", build: "portable app",
        variant: "system browser", update_support: "ok",
        data_root: "C:\\Tools\\TSMIS Exporter",
        output_root: "C:\\Tools\\TSMIS Exporter\\output",
        log_file: "C:\\Tools\\TSMIS Exporter\\data\\logs\\tsmis.log",
        failures_dir: "C:\\Tools\\TSMIS Exporter\\data\\failures",
        auth_state: "none", max_workers: 30,
      },
    };
  }
  let timer = null;
  let mockCompareOverwrite = null;
  const push = (...evs) => dispatch(evs);
  const pushState = () => push({ t: "state", s: JSON.parse(JSON.stringify(st)) });

  // A canned 5-row x 6-env snapshot exercising every cell + mode state so the grid,
  // colours, mode dropdowns and TSN pickers are all verifiable in #mock.
  function mockMatrixModes(rk) {
    if (rk === "highway_log") return [
      { id: "env", label: "Cross-environment", kind: "env", supported: true },
      { id: "tsn", label: "vs TSN", kind: "tsn", supported: true },
      { id: "vs_pdf", label: "vs TSMIS PDF", kind: "self", supported: true }];
    if (rk === "highway_log_pdf") return [
      { id: "env", label: "Cross-environment", kind: "env", supported: true },   // v0.17.0: PDF cross-env coded
      { id: "tsn", label: "vs TSN", kind: "tsn", supported: true },
      { id: "vs_excel", label: "vs TSMIS Excel", kind: "self", supported: true }];
    if (rk === "intersection_detail_pdf") return [   // CR-002: the exact HL-PDF parallel
      { id: "env", label: "Cross-environment", kind: "env", supported: true },
      { id: "tsn", label: "vs TSN", kind: "tsn", supported: true },
      { id: "vs_excel", label: "vs TSMIS Excel", kind: "self", supported: true }];
    if (rk === "highway_sequence_pdf") return [      // v0.25.0: the HD/HL-PDF parallel
      { id: "env", label: "Cross-environment", kind: "env", supported: true },
      { id: "tsn", label: "vs TSN", kind: "tsn", supported: true },
      { id: "vs_excel", label: "vs TSMIS Excel", kind: "self", supported: true }];
    if (rk === "ramp_detail_pdf") return [           // v0.26.0: the HSL-PDF parallel
      { id: "env", label: "Cross-environment", kind: "env", supported: true },
      { id: "tsn", label: "vs TSN", kind: "tsn", supported: true },
      { id: "vs_excel", label: "vs TSMIS Excel", kind: "self", supported: true }];
    // v0.48.0: the summary prints, the Clean Road prints and Ramp Summary's
    // native-PDF base row carry the self-check too (11 in all).
    if (["ramp_summary", "intersection_summary_pdf", "highway_summary_pdf",
         "clean_highway_pdf", "clean_intersection_pdf", "clean_ramp_pdf"].indexOf(rk) >= 0) return [
      { id: "env", label: "Cross-environment", kind: "env", supported: true },
      { id: "tsn", label: "vs TSN", kind: "tsn", supported: true },
      { id: "vs_excel", label: "vs TSMIS Excel", kind: "self", supported: true }];
    return [
      { id: "env", label: "Cross-environment", kind: "env", supported: true },
      { id: "tsn", label: "vs TSN", kind: "tsn", supported: true }];   // all reports vs-TSN as of v0.17.0
  }
  function mockCmp(s) {
    if (s === "needtsn") return { supported: true, built: false, stale: true,
      reason: "missing", missing_side: "tsn", verdict: null, diff_cells: null, one_sided: null };
    if (s === "missing") return { supported: true, built: false, stale: true,
      reason: "missing", missing_side: "cell", verdict: null, diff_cells: null, one_sided: null };
    if (s === "notbuilt") return { supported: true, built: false, stale: true,
      reason: "missing", missing_side: null, verdict: null, diff_cells: null, one_sided: null };
    if (s === "stale") return { supported: true, built: true, stale: true,
      reason: "cell_newer", missing_side: null, completion: "complete",
      verdict: "diff", diff_cells: 18, one_sided: 2 };
    // A counts-only PREVIEW on a cell with no workbook: real numbers, nothing
    // written, so it can never be green however few differences it counted.
    if (s === "preview") return { supported: true, built: false, stale: true,
      reason: "missing", missing_side: null, verdict: null, diff_cells: null, one_sided: null,
      preview: { verdict: "diff", diff_cells: 18, one_sided: 2,
                 completion: "complete", at: 0, confirms: false } };
    // …and a STALE cell whose counts-only run re-derived the workbook's OWN
    // published counts: the saved numbers still describe the current inputs, so
    // the cell says "counts confirmed" — still stale, still uncertified.
    if (s === "confirmed") return { supported: true, built: true, stale: true,
      reason: "cell_newer", missing_side: null, completion: "complete",
      verdict: "diff", diff_cells: 18, one_sided: 2,
      preview: { verdict: "diff", diff_cells: 18, one_sided: 2,
                 completion: "complete", at: 0, confirms: true } };
    // CMP-AUD-089: a cell whose LAST refresh failed — the previous result stands,
    // marked, so the preview exercises the attempt overlay too.
    if (s === "attempt") return { supported: true, built: true, stale: false,
      reason: "fresh", missing_side: null, completion: "complete", verdict: "match",
      diff_cells: 0, one_sided: 0,
      last_attempt: { status: "error", reason: "the rebuild could not finish", at: 0 } };
    return { supported: true, built: true, stale: false, reason: "fresh", missing_side: null,
             completion: "complete",
             verdict: (s[0] === 0 && s[1] === 0) ? "match" : "diff", diff_cells: s[0], one_sided: s[1] };
  }
  function mockApplyOrder(keys, order) {
    if (!order || !order.length) return keys.slice();
    const ks = new Set(keys);
    const front = order.filter((k) => ks.has(k));
    const fs = new Set(front);
    return front.concat(keys.filter((k) => !fs.has(k)));
  }
  function mockMatrixSnapshot(baseline) {
    const allEnvs = ["ssor-prod", "ssor-test", "ssor-dev", "ars-prod", "ars-test", "ars-dev"];
    const henv = st.matrix_hidden_envs || [];
    const envs = mockApplyOrder(allEnvs.filter((e) => henv.indexOf(e) < 0), st.matrix_env_order);
    const allRows = [
      { key: "ramp_summary", label: "TSAR: Ramp Summary", tsn_capable: true },
      { key: "ramp_detail", label: "TSAR: Ramp Detail", tsn_capable: true },
      { key: "highway_sequence", label: "Highway Sequence Listing", tsn_capable: true },
      { key: "highway_log", label: "Highway Log", tsn_capable: true },
      { key: "intersection_summary", label: "Intersection Summary", tsn_capable: true },
      { key: "intersection_detail", label: "Intersection Detail", tsn_capable: true },
      { key: "highway_log_pdf", label: "Highway Log (PDF)", tsn_capable: true },
      { key: "intersection_detail_pdf", label: "Intersection Detail (PDF)", tsn_capable: true },
      { key: "highway_sequence_pdf", label: "Highway Sequence Listing (PDF)", tsn_capable: true },
      { key: "ramp_detail_pdf", label: "TSAR: Ramp Detail (PDF)", tsn_capable: true },
    ];
    const rowLabels = {}; allRows.forEach((r) => { rowLabels[r.key] = r.label; });
    const hidden = st.matrix_hidden || [];
    const rows = mockApplyOrder(
      allRows.map((r) => r.key).filter((k) => hidden.indexOf(k) < 0), st.matrix_row_order);
    const envLabels = {};
    allEnvs.forEach((e) => { const [s, v] = e.split("-");
      envLabels[e] = `${s.toUpperCase()} / ${v[0].toUpperCase()}${v.slice(1)}`; });
    // env-mode samples (vs the baseline column).
    const envSample = {
      // CMP-AUD-089: ramp_summary/ars-prod carries a FAILED last refresh — the
      // previous match stands, marked, so the preview shows the overlay in the
      // default (cross-environment) mode too.
      ramp_summary: { "ssor-test": [42, 0], "ssor-dev": [42, 0], "ars-prod": "attempt", "ars-test": [48, 0], "ars-dev": "stale" },
      ramp_detail: { "ssor-test": [25, 10], "ssor-dev": [25, 10], "ars-prod": [0, 0], "ars-test": [31, 10], "ars-dev": "missing" },
      highway_sequence: { "ssor-test": [25, 12], "ssor-dev": [23, 12], "ars-prod": [2, 0], "ars-test": [560, 156], "ars-dev": [102, 44] },
      highway_log: { "ssor-test": [7, 1], "ssor-dev": [7, 1], "ars-prod": [0, 0], "ars-test": [88, 12], "ars-dev": "stale" },
      intersection_summary: { "ssor-test": [3, 0], "ssor-dev": [3, 0], "ars-prod": [0, 0], "ars-test": [40, 2], "ars-dev": "preview" },
      intersection_detail: { "ssor-test": [12, 3], "ssor-dev": [12, 3], "ars-prod": [0, 0], "ars-test": [210, 44], "ars-dev": "confirmed" },
      highway_log_pdf: { "ssor-test": [7, 1], "ssor-dev": [7, 1], "ars-prod": [0, 0], "ars-test": [88, 12], "ars-dev": "stale" },
      intersection_detail_pdf: { "ssor-test": [12, 3], "ssor-dev": [12, 3], "ars-prod": [0, 0], "ars-test": [210, 44], "ars-dev": "stale" },
      highway_sequence_pdf: { "ssor-test": [25, 12], "ssor-dev": [23, 12], "ars-prod": [2, 0], "ars-test": [560, 156], "ars-dev": [102, 44] },
      ramp_detail_pdf: { "ssor-test": [25, 10], "ssor-dev": [25, 10], "ars-prod": [0, 0], "ars-test": [31, 10], "ars-dev": "missing" },
    };
    const cells = {}, modes = {}, rowModes = {}, tsnMeta = {};
    rows.forEach((rk) => {
      const avail = mockMatrixModes(rk);
      let selId = (st.matrix_modes || {})[rk] || "env";
      if (!avail.some((m) => m.id === selId)) selId = "env";
      const mode = avail.find((m) => m.id === selId) || avail[0];
      modes[rk] = mode.id; rowModes[rk] = avail;
      // Per-row TSN dataset: each PDF report SHARES its Excel sibling's TSN dataset
      // (highway_log_pdf→highway_log, intersection_detail_pdf→intersection_detail,
      // highway_sequence_pdf→highway_sequence, ramp_detail_pdf→ramp_detail); every
      // other report has its OWN (mirrors the real matrix + the by-day mock).
      const tsnSub = (rk === "highway_log_pdf") ? "highway_log"
        : (rk === "intersection_detail_pdf") ? "intersection_detail"
        : (rk === "highway_sequence_pdf") ? "highway_sequence"
        : (rk === "ramp_detail_pdf") ? "ramp_detail" : rk;
      const isPdfs = (tsnSub === "highway_log" || tsnSub === "highway_sequence");
      const tsnFile = (st.matrix_tsn_files || {})[tsnSub];
      const srcKind = tsnFile ? "file" : (isPdfs && st.mock_tsn_pdfs) ? "pdfs" : "consolidated";
      if (mode.kind === "tsn") {
        tsnMeta[rk] = { supported: mode.supported,
          fmt: (rk === "highway_log_pdf" || rk === "intersection_detail_pdf"
                || rk === "highway_sequence_pdf" || rk === "ramp_detail_pdf")
            ? "pdf" : "excel",
          source_kind: srcKind, pdf_count: srcKind === "pdfs" ? 12 : undefined,
          source_path: tsnFile || (srcKind === "consolidated"
            ? `…\\_tsn_input\\${tsnSub}\\tsn_${tsnSub}_consolidated.xlsx` : undefined),
          tsn_subdir: tsnSub, file: tsnFile || null,
          input_dir: `C:\\Tools\\TSMIS Exporter\\output\\All Reports (current)\\_tsn_input\\${tsnSub}` };
      }
      cells[rk] = {};
      envs.forEach((env, i) => {
        const isB = mode.kind === "env" && env === baseline;
        let cmp;
        if (!mode.supported) cmp = { supported: false };
        else if (isB) cmp = null;
        else if (mode.kind === "env") {
          const s = (envSample[rk] || {})[env];
          cmp = mockCmp(s || "missing");
        } else if (mode.kind === "tsn") {
          cmp = (srcKind === "pdfs" || srcKind === "none") ? mockCmp("needtsn")
            : mockCmp(["ssor-prod", "ssor-test"].indexOf(env) >= 0 ? [4, 1]
                : env === "ars-prod" ? [0, 0] : env === "ars-dev" ? "stale"
                  : env === "ars-test" ? "attempt" : [73, 9]);
        } else {                               // self (PDF vs Excel) — per env
          cmp = mockCmp(env === baseline ? [11, 0] : i % 4 === 0 ? "notbuilt" : [11, 0]);
        }
        cells[rk][env] = { export: { present: true, mtime: 0,
                                     age_seconds: env.endsWith("dev") ? 5 * 86400 : 2 * 3600 },
                           is_baseline: isB, cmp,
                           comparison: mode.kind === "env" ? cmp : undefined };
      });
    });
    return { dest: st.batch_dest || "C:\\Tools\\TSMIS Exporter\\output\\All Reports (current)",
             baseline, rows, row_labels: rowLabels, all_rows: allRows, hidden,
             modes, row_modes: rowModes, tsn_meta: tsnMeta,
             envs, all_envs: allEnvs, hidden_envs: henv, env_labels: envLabels, cells };
  }
  const MOCK_DAY_AVAIL = {
    "ssor-prod": ["2026-06-18", "2026-06-17", "2026-06-11"],
    "ars-prod": ["2026-06-17", "2026-06-11"],
    "ssor-test": ["2026-06-16"], "ssor-dev": [], "ars-test": [], "ars-dev": [],
  };
  // v0.49.0: which TSMIS site each day's run folder records. The preview is
  // pointed at the dev site, so today and the newest pulls are dev-site exports;
  // the older days predate the app recording the site (null = "site not
  // recorded"), exactly what a real upgrade looks like. v0.49.1: a matrix source
  // names its site ("ssor-prod dev-site") and every source is offered on both
  // sites; a site's days are its own plus the unrecorded ones.
  const MOCK_SITE = "dev";
  const MOCK_ENVS = ["ssor-prod", "ssor-test", "ssor-dev", "ars-prod", "ars-test", "ars-dev"];
  const MOCK_SITE_LABELS = { main: "main site", dev: "dev site" };
  const mockEnv = (source) => String(source || "ssor-prod").split(" ")[0];
  const mockSiteOf = (source) => {
    const m = String(source || "").match(/ (main|dev)-site$/);
    return m ? m[1] : MOCK_SITE;
  };
  const mockDayHost = (d) => (d >= "2026-06-17" ? MOCK_SITE : null);
  function mockAvail(source) {
    const site = mockSiteOf(source);
    return (MOCK_DAY_AVAIL[mockEnv(source)] || []).filter((d) => {
      const h = mockDayHost(d);
      return h === null || h === site;
    });
  }
  function mockDayHosts(source, ...dayLists) {
    const site = mockSiteOf(source), out = {};
    [MOCK_TODAY, ...dayLists.flat()].forEach((d) => {
      out[d] = d === MOCK_TODAY ? site : (mockDayHost(d) === null ? null : site);
    });
    return out;
  }
  function mockSourceInfo(source) {
    const env = mockEnv(source), site = mockSiteOf(source);
    const [s, v] = env.split("-");
    return { source_env: env, exportable: site === MOCK_SITE,
             source_label: `${s.toUpperCase()} / ${v[0].toUpperCase()}${v.slice(1)} · ${MOCK_SITE_LABELS[site]}` };
  }
  function mockSourceOptions() {
    const out = [];
    MOCK_ENVS.forEach((k) => {
      const [s, v] = k.split("-");
      ["main", "dev"].forEach((site) => out.push({
        key: `${k} ${site}-site`, host: site,
        label: `${s.toUpperCase()} / ${v[0].toUpperCase()}${v.slice(1)} · ${MOCK_SITE_LABELS[site]}` }));
    });
    return out;
  }
  // Per day, WHICH reports are actually exported (the catalog's short codes, in
  // row order) — the add-day pickers' per-option tags. A partial day is the
  // realistic case (one report pulled that day), which is why the tags exist.
  const MOCK_DAY_REPORTS = {
    "ssor-prod": { "2026-06-18": ["RS", "RD", "HSL", "HL", "IS", "ID", "HL-PDF", "ID-PDF", "HD", "HD-PDF", "HSL-PDF", "RD-PDF", "HS"],
                   "2026-06-17": ["RS", "HL"], "2026-06-11": ["RD"] },
    "ars-prod": { "2026-06-17": ["HL"], "2026-06-11": ["RS", "RD"] },
    "ssor-test": { "2026-06-16": ["HSL"] },
  };
  // The PDF-vs-Excel picker's tags: a family with BOTH editions is its code; a
  // single edition says which (a cell that matrix cannot build).
  const MOCK_PVE_DAY_REPORTS = {
    "ssor-prod": { "2026-06-18": ["HL", "ID", "HD", "HSL", "RD"], "2026-06-17": ["HL:xlsx"],
                   "2026-06-11": ["RD:xlsx"] },
    "ars-prod": { "2026-06-17": ["HL:xlsx"], "2026-06-11": ["RD:xlsx"] },
    "ssor-test": { "2026-06-16": ["HSL:xlsx"] },
  };
  function mockDayReports(table, source, withToday) {
    const avail = new Set(mockAvail(source));
    const out = {};
    Object.entries(table[mockEnv(source)] || {}).forEach(([d, codes]) => {
      if (avail.has(d)) out[d] = codes;
    });
    if (withToday) out[MOCK_TODAY] = [];          // today: always offered, nothing pulled yet
    return out;
  }
  // The 22 matrix report rows (shared by the by-day and vs-Baseline mocks —
  // parity with reports.matrix_rows(): Highway Summary since v0.37.0, the last
  // nine editions since v0.48.0).
  const MOCK_DAY_ROWS = [
    { key: "highway_log", label: "Highway Log", supported: true },
    { key: "highway_log_pdf", label: "Highway Log (PDF)", supported: true },
    { key: "ramp_summary", label: "TSAR: Ramp Summary", supported: true },
    { key: "ramp_detail", label: "TSAR: Ramp Detail", supported: true },
    { key: "ramp_detail_pdf", label: "TSAR: Ramp Detail (PDF)", supported: true },
    { key: "highway_sequence", label: "Highway Sequence Listing", supported: true },
    { key: "highway_sequence_pdf", label: "Highway Sequence Listing (PDF)", supported: true },
    { key: "highway_detail", label: "Highway Detail", supported: true },
    { key: "highway_detail_pdf", label: "Highway Detail (PDF)", supported: true },
    { key: "intersection_summary", label: "Intersection Summary", supported: true },
    { key: "intersection_detail", label: "Intersection Detail", supported: true },
    { key: "intersection_detail_pdf", label: "Intersection Detail (PDF)", supported: true },
    { key: "highway_summary", label: "Highway Summary", supported: true },
    { key: "ramp_summary_excel", label: "TSAR: Ramp Summary (Excel)", supported: true },
    { key: "intersection_summary_pdf", label: "Intersection Summary (PDF)", supported: true },
    { key: "highway_summary_pdf", label: "Highway Summary (PDF)", supported: true },
    { key: "clean_highway", label: "Clean Road: Highway", supported: true },
    { key: "clean_highway_pdf", label: "Clean Road: Highway (PDF)", supported: true },
    { key: "clean_intersection", label: "Clean Road: Intersection", supported: true },
    { key: "clean_intersection_pdf", label: "Clean Road: Intersection (PDF)", supported: true },
    { key: "clean_ramp", label: "Clean Road: Ramp", supported: true },
    { key: "clean_ramp_pdf", label: "Clean Road: Ramp (PDF)", supported: true },
  ];
  function mockDayMatrixSnapshot() {
    const source = st.day_matrix_source || "ssor-prod dev-site";
    const days = st.day_matrix_days || [];
    const allRows = MOCK_DAY_ROWS;
    const hidden = st.day_matrix_hidden || [];
    const _visible = allRows.filter((r) => hidden.indexOf(r.key) < 0);
    const _byKey = {}; _visible.forEach((r) => { _byKey[r.key] = r; });
    const shown = mockApplyOrder(_visible.map((r) => r.key), st.day_matrix_row_order)
      .map((k) => _byKey[k]);
    const rowLabels = {}, rowSupported = {};
    allRows.forEach((r) => { rowLabels[r.key] = r.label; rowSupported[r.key] = r.supported; });
    // Per-row TSN datasets (parity with the real engine + the Everything mock):
    // Highway Log (×2) and Highway Sequence are district PDFs (the "12 TSN PDFs →
    // Consolidate" state); the rest resolve to a statewide workbook. A picked file
    // (matrix_tsn_files) overrides per report.
    const tsnMeta = {};
    shown.forEach((r) => {
      const sub = r.key;
      // Each PDF row shares its Excel sibling's TSN dataset (highway_log_pdf→
      // highway_log, intersection_detail_pdf→intersection_detail,
      // highway_sequence_pdf→highway_sequence, ramp_detail_pdf→ramp_detail) —
      // mirror the real engine (and the Everything mock) so the picker
      // reads/writes matrix_tsn_files under the right key.
      const tsnSub = (sub === "highway_log_pdf") ? "highway_log"
        : (sub === "intersection_detail_pdf") ? "intersection_detail"
        : (sub === "highway_sequence_pdf") ? "highway_sequence"
        : (sub === "highway_detail_pdf") ? "highway_detail"
        : (sub === "ramp_detail_pdf") ? "ramp_detail" : sub;
      const isPdfs = (tsnSub === "highway_log" || tsnSub === "highway_sequence");
      const file = (st.matrix_tsn_files || {})[tsnSub];
      const kind = file ? "file" : (isPdfs && st.mock_tsn_pdfs) ? "pdfs" : "consolidated";
      tsnMeta[sub] = {
        supported: !!r.supported,
        fmt: (sub === "highway_log_pdf" || sub === "intersection_detail_pdf"
              || sub === "highway_sequence_pdf" || sub === "highway_detail_pdf"
              || sub === "ramp_detail_pdf") ? "pdf" : "excel",
        source_kind: kind, pdf_count: kind === "pdfs" ? 12 : undefined,
        source_path: file || (kind === "consolidated"
          ? `…\\_tsn_input\\${tsnSub}\\tsn_${tsnSub}_consolidated.xlsx` : undefined),
        tsn_subdir: tsnSub, file: file || null,
        input_dir: `C:\\Tools\\TSMIS Exporter\\output\\All Reports (current)\\_tsn_input\\${tsnSub}` };
    });
    const cells = {};
    shown.forEach((r) => {
      cells[r.key] = {};
      const tsnReady = (tsnMeta[r.key] || {}).source_kind !== "pdfs";
      days.forEach((d, i) => {
        const present = !(r.key === "highway_log_pdf" && d === "2026-06-11");
        let cmp;
        if (!r.supported) cmp = { supported: false };
        else if (!present) cmp = mockCmp("missing");
        else if (!tsnReady) cmp = mockCmp("needtsn");
        else cmp = mockCmp(i === 0 ? [4, 1] : i === 1 ? [0, 0] : "notbuilt");
        cells[r.key][d] = { export: { present, mtime: 0,
          age_seconds: present ? (i + 1) * 86400 : null }, cmp };
      });
    });
    return { source, sources: mockSourceOptions(),
             day_hosts: mockDayHosts(source, days, mockAvail(source)),
             ...mockSourceInfo(source),
             days, today: MOCK_TODAY, rows: shown.map((r) => r.key), row_labels: rowLabels,
             row_supported: rowSupported, all_rows: allRows, hidden,
             tsn_meta: tsnMeta, cells,
             day_consolidated: Object.fromEntries(days.map((d, i) =>
               [d, { exists: i % 3 !== 0, fresh: i % 2 === 0, actionable: i % 4 !== 0 }])),
             available_days: [MOCK_TODAY, ...(mockAvail(source))],
             available_day_reports: mockDayReports(MOCK_DAY_REPORTS, source, true) };
  }
  // v0.26.0 "vs Baseline" matrix mock — day columns within one source, each cell
  // vs the picked baseline (an earlier day, or the Everything store).
  function mockBaselineOptions(source) {
    const days = mockAvail(source);
    const total = MOCK_DAY_ROWS.length;
    const opts = days.length
      ? [{ id: "store", label: "All Reports store", present: total, total }]
      : [];
    days.forEach((d, i) => opts.push({
      id: `day:${d}`, label: d, present: total - (i === days.length - 1 ? 3 : 0),
      total }));
    return opts;
  }
  function mockBaselineMatrixSnapshot() {
    const source = st.baseline_matrix_source || "ssor-prod dev-site";
    const days = st.baseline_matrix_days || [];
    const blId = st.baseline_matrix_baseline || "";
    const blDate = blId.indexOf("day:") === 0 ? blId.slice(4) : null;
    const hidden = st.baseline_matrix_hidden || [];
    const _visible = MOCK_DAY_ROWS.filter((r) => hidden.indexOf(r.key) < 0);
    const _byKey = {}; _visible.forEach((r) => { _byKey[r.key] = r; });
    const shown = mockApplyOrder(_visible.map((r) => r.key), st.baseline_matrix_row_order)
      .map((k) => _byKey[k]);
    const rowLabels = {}, rowSupported = {};
    MOCK_DAY_ROWS.forEach((r) => { rowLabels[r.key] = r.label; rowSupported[r.key] = r.supported; });
    const blPresent = {};
    shown.forEach((r, i) => {
      // the store covers everything; the oldest day misses a few reports —
      // exercises the "baseline not exported" cell state
      blPresent[r.key] = { present: !(blDate === "2026-06-11" && i % 4 === 3), mtime: 0 };
    });
    const cells = {};
    shown.forEach((r, ri) => {
      cells[r.key] = {};
      days.forEach((d, i) => {
        const present = !(r.key === "highway_log_pdf" && d === "2026-06-11");
        let cmp;
        if (!r.supported) cmp = { supported: false };
        else if (!blId) cmp = mockCmp("missing");
        else if (d === blDate) cmp = { supported: true, is_baseline: true };
        else if (!present) cmp = mockCmp("missing");
        else if (!blPresent[r.key].present) cmp = { supported: true, built: false,
          stale: false, missing_side: "baseline" };
        else cmp = mockCmp(i === 0 ? (ri % 3 === 0 ? [7, 2] : [0, 0]) : "notbuilt");
        cells[r.key][d] = { export: { present, mtime: 0,
          age_seconds: present ? (i + 1) * 86400 : null }, cmp };
      });
    });
    return { source,
             sources: mockSourceOptions(),
             day_hosts: mockDayHosts(source, days, mockAvail(source)),
             ...mockSourceInfo(source),
             days,
             baseline: { id: blId || null, kind: blId === "store" ? "store" : blDate ? "day" : null,
                         date: blDate,
                         label: blId ? (blId === "store"
                           ? `${source.toUpperCase()} (store)` : `${source.toUpperCase()} ${blDate}`) : null,
                         dir: blId ? "C:\\demo\\baseline" : null, present: blPresent },
             rows: shown.map((r) => r.key), row_labels: rowLabels,
             row_supported: rowSupported, all_rows: MOCK_DAY_ROWS, hidden, cells,
             available_days: mockAvail(source),
             available_day_reports: mockDayReports(MOCK_DAY_REPORTS, source, false),
             baseline_options: mockBaselineOptions(source) };
  }

  // M2-B "PDF vs Excel" matrix mock — 11 dual-edition families × day columns; each
  // cell self-checks the day's PDF export vs its Excel export (both from one run
  // folder). Every cell with BOTH editions present is buildable (no baseline).
  const MOCK_PVE_ROWS = [
    { key: "highway_log_pdf", label: "Highway Log", supported: true },
    { key: "intersection_detail_pdf", label: "Intersection Detail", supported: true },
    { key: "highway_detail_pdf", label: "Highway Detail", supported: true },
    { key: "highway_sequence_pdf", label: "Highway Sequence Listing", supported: true },
    { key: "ramp_detail_pdf", label: "TSAR: Ramp Detail", supported: true },
    { key: "ramp_summary", label: "TSAR: Ramp Summary", supported: true },
    { key: "intersection_summary_pdf", label: "Intersection Summary", supported: true },
    { key: "highway_summary_pdf", label: "Highway Summary", supported: true },
    { key: "clean_highway_pdf", label: "Clean Road: Highway", supported: true },
    { key: "clean_intersection_pdf", label: "Clean Road: Intersection", supported: true },
    { key: "clean_ramp_pdf", label: "Clean Road: Ramp", supported: true },
  ];

  function mockPveMatrixSnapshot() {
    const source = st.pve_matrix_source || "ssor-prod dev-site";
    const days = st.pve_matrix_days || [];
    const hidden = st.pve_matrix_hidden || [];
    const _visible = MOCK_PVE_ROWS.filter((r) => hidden.indexOf(r.key) < 0);
    const _byKey = {}; _visible.forEach((r) => { _byKey[r.key] = r; });
    const shown = mockApplyOrder(_visible.map((r) => r.key), st.pve_matrix_row_order)
      .map((k) => _byKey[k]);
    const rowLabels = {}, rowSupported = {};
    MOCK_PVE_ROWS.forEach((r) => { rowLabels[r.key] = r.label; rowSupported[r.key] = true; });
    const cells = {};
    shown.forEach((r, ri) => {
      cells[r.key] = {};
      days.forEach((d, i) => {
        // exercise a "needs export" cell: the oldest day is missing one family's
        // Excel edition, so its PDF-vs-Excel cell can't build.
        const excelMissing = (d === "2026-06-11" && ri % 3 === 1);
        const both = !excelMissing;
        const cmp = both ? mockCmp(i === 0 ? (ri % 2 === 0 ? [4, 1] : [0, 0]) : "notbuilt")
          : { supported: true, built: false, stale: false, missing_side: "excel" };
        cells[r.key][d] = { export: { present: both, mtime: 0,
          age_seconds: both ? (i + 1) * 86400 : null,
          pdf_present: true, excel_present: both }, cmp };
      });
    });
    return { source,
             sources: mockSourceOptions(),
             day_hosts: mockDayHosts(source, days, mockAvail(source)),
             ...mockSourceInfo(source),
             days, today: MOCK_TODAY,
             rows: shown.map((r) => r.key), row_labels: rowLabels,
             row_supported: rowSupported, all_rows: MOCK_PVE_ROWS, hidden, cells,
             available_days: [MOCK_TODAY, ...(mockAvail(source))],
             available_day_reports: mockDayReports(MOCK_PVE_DAY_REPORTS, source, true) };
  }
  // The ArcGIS reports + "Reports vs ArcGIS" mock (2026-09-02; v0.47.0). Parity
  // with arcgis_reports: 11 REPORTS (the ArcGIS reports tab — five build +
  // compare: Intersection Detail, Highway Detail and the three Clean Road files;
  // the rest have no build yet) and their 22 export EDITIONS (the matrix rows — Excel and PDF
  // each compare against their report's ONE ArcGIS build).
  const MOCK_AG_DROP = { fingerprint: "xlsx1:40:9c1e4b7a2f0d", exported: "2026-10-05",
                         exported_at: "2026-10-05T17:39:59", newest_at: "2026-10-05T19:03:05",
                         exported_source: "index", files: 41, index_present: true };
  const _NO_BUILD = "no ArcGIS build of this report yet";
  const _NO_CMP = "no comparison of the ArcGIS build against the site's export yet";
  const _NO_ED = "this edition is not consolidated yet, so it cannot be compared";
  // [key, label, code, buildable, comparable, editions: [key, label, code, consolidated]]
  const MOCK_AG_FAMILIES = [
    ["ramp_summary", "TSAR: Ramp Summary", "RS", false, false,
     [["ramp_summary", "TSAR: Ramp Summary", "RS", true], ["ramp_summary_excel", "TSAR: Ramp Summary (Excel)", "RS-XLSX", true]]],
    ["ramp_detail", "TSAR: Ramp Detail", "RD", false, false,
     [["ramp_detail", "TSAR: Ramp Detail", "RD", true], ["ramp_detail_pdf", "TSAR: Ramp Detail (PDF)", "RD-PDF", true]]],
    ["highway_sequence", "Highway Sequence Listing", "HSL", false, false,
     [["highway_sequence", "Highway Sequence Listing", "HSL", true], ["highway_sequence_pdf", "Highway Sequence Listing (PDF)", "HSL-PDF", true]]],
    ["highway_log", "Highway Log", "HL", false, false,
     [["highway_log", "Highway Log", "HL", true], ["highway_log_pdf", "Highway Log (PDF)", "HL-PDF", true]]],
    ["intersection_summary", "Intersection Summary", "IS", false, false,
     [["intersection_summary", "Intersection Summary", "IS", true], ["intersection_summary_pdf", "Intersection Summary (PDF)", "IS-PDF", true]]],
    ["intersection_detail", "Intersection Detail", "ID", true, true,
     [["intersection_detail", "Intersection Detail", "ID", true], ["intersection_detail_pdf", "Intersection Detail (PDF)", "ID-PDF", true]]],
    ["highway_detail", "Highway Detail", "HD", true, true,
     [["highway_detail", "Highway Detail", "HD", true], ["highway_detail_pdf", "Highway Detail (PDF)", "HD-PDF", true]]],
    ["highway_summary", "Highway Summary", "HS", false, false,
     [["highway_summary", "Highway Summary", "HS", true], ["highway_summary_pdf", "Highway Summary (PDF)", "HS-PDF", true]]],
    ["clean_highway", "Clean Road: Highway", "CR-HWY", true, true,
     [["clean_highway", "Clean Road: Highway", "CR-HWY", true], ["clean_highway_pdf", "Clean Road: Highway (PDF)", "CR-HWY-PDF", true]]],
    ["clean_intersection_mi", "Clean Road: Intersection (Master Intersection)", "CR-INT-MI", true, true,
     [["clean_intersection_mi", "Clean Road: Intersection (Master Intersection)", "CR-INT-MI", true], ["clean_intersection_mi_pdf", "Clean Road: Intersection (PDF, Master Intersection)", "CR-INT-PDF-MI", true]]],
    ["clean_intersection", "Clean Road: Intersection (IM tables)", "CR-INT", true, true,
     [["clean_intersection", "Clean Road: Intersection (IM tables)", "CR-INT", true], ["clean_intersection_pdf", "Clean Road: Intersection (PDF, IM tables)", "CR-INT-PDF", true]]],
    ["clean_ramp", "Clean Road: Ramp", "CR-RMP", true, true,
     [["clean_ramp", "Clean Road: Ramp", "CR-RMP", true], ["clean_ramp_pdf", "Clean Road: Ramp (PDF)", "CR-RMP-PDF", true]]],
  ];
  const MOCK_AG_ROWS = [];
  MOCK_AG_FAMILIES.forEach(([fam, _l, _c, buildable, comparable, eds]) => {
    eds.forEach(([key, label, code, cons]) => {
      const supported = buildable && comparable && cons;
      MOCK_AG_ROWS.push({ key, label, code, supported, buildable, family: fam,
        why: !buildable ? _NO_BUILD : !comparable ? _NO_CMP : !cons ? _NO_ED : "" });
    });
  });
  const _agOut = "C:\\Tools\\TSMIS Exporter\\output\\arcgis_reports\\";
  const _HD_LAYERS = ["Equation Points", "SHS Barrier", "SHS Landmark", "SHS Median", "SHS Travel Way L",
                      "SHS Travel Way R", "City", "County Code"];
  const mockAgBuilds = {};
  MOCK_AG_FAMILIES.forEach(([key, label, code, buildable, comparable, eds]) => {
    mockAgBuilds[key] = {
      key, label, code, available: buildable, comparable, built: false,
      why: !buildable ? _NO_BUILD : !comparable ? _NO_CMP : "",
      editions: eds.map(([k, l, c, cons]) => ({ key: k, label: l, code: c,
        comparable: buildable && comparable && cons,
        why: !buildable ? _NO_BUILD : !comparable ? _NO_CMP : !cons ? _NO_ED : "" })),
      layers: buildable ? _HD_LAYERS : undefined, missing_layers: [],
      path: _agOut + key + "_from_layers.xlsx" };
  });
  // Clean Road Intersection from Master Intersection reads that one layer.
  mockAgBuilds.clean_intersection_mi.layers = ["Master Intersection"];
  // Highway Detail: built from OLDER layers, so its rows read "from older layers".
  Object.assign(mockAgBuilds.highway_detail, {
    built: true, asof: "2026-08-19", rows: 51227, routes: 252, completion: "complete", trusted: true,
    mtime: 1789900000, drop_exported: "2026-08-19", drop_fingerprint: "xlsx1:40:0000older",
    drop_current: false, comparable_now: true, stale: true, stale_reason: "drop_changed" });
  // Clean Road Highway: built from the current layers (partial: 102 unplaceable spans).
  Object.assign(mockAgBuilds.clean_highway, {
    built: true, asof: "2026-10-05", rows: 57838, routes: 252, completion: "partial", trusted: true,
    mtime: 1791255000, drop_exported: MOCK_AG_DROP.exported, drop_fingerprint: MOCK_AG_DROP.fingerprint,
    drop_current: true, comparable_now: true, stale: false, stale_reason: "",
    path: "C:\\Tools\\TSMIS Exporter\\output\\arcgis_cleanroad\\clean_highway_built.xlsx" });
  // Intersection Detail: its last refresh failed, so the tab shows why.
  mockAgBuilds.intersection_detail.last_attempt = {
    status: "error", at: 1791256000,
    reason: "The ArcGIS layer library is missing the layer(s) this report is built from: IM Intersection Detail" };
  const MOCK_AG_DAY_REPORTS = {
    "ssor-prod": { "2026-06-18": ["ID", "HD", "HD-PDF"], "2026-06-17": ["HD", "ID-PDF"], "2026-06-11": [] },
    "ars-prod": { "2026-06-17": ["HD"], "2026-06-11": [] },
    "ssor-test": { "2026-06-16": [] },
  };
  function mockAgLabel(rk) {
    const r = MOCK_AG_ROWS.find((x) => x.key === rk);
    if (r) return r.label;
    return mockAgBuilds[rk] ? mockAgBuilds[rk].label : rk;
  }
  function mockAgFamily(rk) {
    if (mockAgBuilds[rk]) return rk;
    const r = MOCK_AG_ROWS.find((x) => x.key === rk);
    return r ? r.family : null;
  }
  function mockAgReportsInfo() {
    const reports = MOCK_AG_FAMILIES.map(([k]) => ({ ...mockAgBuilds[k] }));
    const cur = st.matrix_current;
    const running = !!(cur && cur.kind === "arcgis_build");
    return { root: "C:\\Tools\\TSMIS Exporter\\data\\arcgis_layers", drop: MOCK_AG_DROP,
             expected: 40, staged: 40, missing: [], unknown: [], index_present: true,
             builds: mockAgBuilds, reports,
             reports_root: "C:\\Tools\\TSMIS Exporter\\output\\arcgis_reports",
             buildable: reports.filter((b) => b.available).length,
             built: reports.filter((b) => b.built).length,
             running, running_rows: running ? (cur.rows || []) : [],
             queued: (st.matrix_queue || []).filter((j) => j.kind === "arcgis_build").length };
  }
  // The mock's report-refresh job: one report after another (st.matrix carries
  // the report being built, like the real ('matrix_cell', …) stream), then the
  // production end order (run_ended -> state -> matrix_refresh).
  function mockRunBuildJob(job) {
    const keys = job.rows || [];
    let i = 0;
    const started = Date.now();
    const step = () => {
      if (i > 0) {
        Object.assign(mockAgBuilds[keys[i - 1]], {
          built: true, asof: job.asof || MOCK_AG_DROP.exported, rows: mockAgBuilds[keys[i - 1]].rows || 16147,
          mtime: Date.now() / 1000, drop_exported: MOCK_AG_DROP.exported,
          drop_fingerprint: MOCK_AG_DROP.fingerprint, drop_current: true, comparable_now: true,
          completion: keys[i - 1] === "clean_highway" ? "partial" : "complete", trusted: true,
          stale: false, stale_reason: "", last_attempt: undefined });
        push({ t: "log", text: `${mockAgLabel(keys[i - 1])} ArcGIS report ready.` });
      }
      if (i >= keys.length) {
        st.task = null; st.matrix = null; st.matrix_current = null;
        push({ t: "run_ended" });
        pushState();
        push({ t: "matrix_refresh" });
        mockTryStartNext();
        return;
      }
      st.matrix = { phase: "building", row: mockAgLabel(keys[i]), cell: null, done: i,
                    total: keys.length, elapsed_s: (Date.now() - started) / 1000 };
      push({ t: "log", text: `Building ${mockAgLabel(keys[i])} from the ArcGIS layers as of ${job.asof || MOCK_AG_DROP.exported}` });
      pushState();
      i++;
      setTimeout(step, 900);
    };
    step();
  }
  // ---- ArcGIS ▸ Layers (v0.46.0): the layer library (the first 40 with the 2026-08-19
  // manual drop's row counts) + ArcGIS Pro's status. Parity with
  // arcgis_refresh.library_status() + arcgis_pro.status().
  const _HD = ["Highway Detail", "Clean Road: Highway"];
  const _ALL = ["Intersection Detail", "Highway Detail", "Clean Road: Highway"];
  const _ID = ["Intersection Detail"];
  const MOCK_AGL_LAYERS = [
    ["Traffic Volume Ramps", 75022, []], ["SHS Route Break", 969, _HD],
    ["SHS Ramp Pt", 83131, []], ["SHS Landmark", 81681, _HD],
    ["IM Intersection Point", 38920, []], ["Equation Points", 1570, _HD],
    ["SHS Travel Way R", 49297, _HD], ["SHS Travel Way L", 55554, _HD],
    ["Traffic Volume Segments", 84533, _HD], ["Terrain Type", 12004, _HD],
    ["SHS Tolls", 27, _HD], ["SHS Surface Type R", 55478, _HD],
    ["SHS Surface Type L", 62313, _HD], ["SHS Special Feature R", 20958, _HD],
    ["SHS Special Feature L", 24009, _HD], ["SHS Ramp", 17752, []],
    ["SHS Population", 12706, _ALL], ["SHS O Shld Width R", 56563, _HD],
    ["SHS O Shld Width L", 65236, _HD], ["SHS Non Add Mileage", 285, _HD],
    ["SHS Median", 51122, _HD], ["SHS Inv Network Date", 11847, _HD],
    ["SHS I Shld Width R", 30024, _HD], ["SHS I Shld Width L", 33722, _HD],
    ["SHS Highway Group", 24342, _ALL], ["SHS Forest HWY", 409, _HD],
    ["SHS District", 7013, []], ["SHS Design Speed", 15058, _HD],
    ["SHS Curb Landscape", 16877, _HD], ["SHS Barrier", 30975, _HD],
    ["SHS Access Control", 13296, _HD], ["County Code", 826353, []], ["City", 484260, _ALL],
    ["IM Complex Intersection Cross Reference", 24883, []],
    ["IM Complex Intersection Influence Segments", 58865, []],
    ["IM Intersection Approach Detail", 143389, _ID],
    ["IM Intersection Approach Segments", 143389, _ID],
    ["IM Intersection Detail", 38914, _ID], ["IM Intersection Route Table", 160785, []],
    ["Route Direction", 291, []],
    ["Calibration Point", null, []], ["HPMS F System", null, []],
    ["Posted Speed Limit", null, []], ["Master Intersection", null, []],
  ];
  const MOCK_AGL_SERVICE = "https://rhapps-prod.dot.ca.gov/server/rest/services/TSMIS/lrs_tsmis/FeatureServer";
  const MOCK_AGL_CSMS = "https://rhapps-prod.dot.ca.gov/ars/rest/services/TSMIS/csms_supporting_prod/FeatureServer";
  const mockAgl = {
    pro: { python: "C:\\Program Files\\ArcGIS\\Pro\\bin\\Python\\envs\\arcgispro-py3\\python.exe",
           how: "detected", found: true, chosen: "", chosen_missing: false },
    layers: MOCK_AGL_LAYERS.map(([name, rows, users], i) => ({
      name, file: `${String(i + 1).padStart(2, "0")}_${name}.xlsx`, present: true, rows,
      fields: 32, size: Math.round(rows * 190 + 9000), exported_at: "2026-08-19T12:14:14",
      exported_by: null, source: `${MOCK_AGL_SERVICE};VERSION=sde.DEFAULT/0`, used_by: users,
      last: null })),
    last_run: null, last_probe: null,
  };
  // County Code is staged but missing in the preview, so the "missing" row state shows;
  // so are the layers added 2026-11-18 and 2026-11-22, as in a library not refreshed since.
  for (const name of ["County Code", "Calibration Point", "HPMS F System", "Posted Speed Limit",
                      "Master Intersection"])
    Object.assign(mockAgl.layers.find((l) => l.name === name),
                  { present: false, file: null, rows: null, size: null, exported_at: null });
  function mockAglInfo() {
    const present = mockAgl.layers.filter((l) => l.present);
    const cur = st.matrix_current;
    return {
      root: "C:\\Tools\\TSMIS Exporter\\data\\arcgis_layers", service: MOCK_AGL_SERVICE,
      other_services: [{ url: MOCK_AGL_CSMS, layers: ["Master Intersection"] }],
      layers: mockAgl.layers.map((l) => ({ ...l })), present: present.length,
      expected: mockAgl.layers.length,
      missing: mockAgl.layers.filter((l) => !l.present).map((l) => l.name),
      unknown: ["99_Scratch Export.xlsx"], index_present: true,
      size: present.reduce((n, l) => n + (l.size || 0), 0),
      backup: !!mockAgl.last_run, last_run: mockAgl.last_run, last_probe: mockAgl.last_probe,
      pro: { ...mockAgl.pro },
      running: cur && (cur.kind === "arcgis_refresh" || cur.kind === "arcgis_probe") ? cur.kind : null,
      queued: (st.matrix_queue || []).filter((j) => j.kind === "arcgis_refresh" || j.kind === "arcgis_probe").length,
    };
  }
  function mockNowIso() {
    const d = new Date(), p = (n) => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
  }
  // The mock's layer job: step through the layers on a timer (st.matrix carries
  // the layer being exported, like the real ('matrix_cell', …) stream), then end
  // the job in the production order (run_ended -> state -> matrix_refresh).
  function mockRunLayerJob(job) {
    const names = job.kind === "arcgis_probe" ? [] : (job.layers || mockAgl.layers.map((l) => l.name));
    let i = 0;
    const started = Date.now();
    const finish = () => {
      if (job.kind === "arcgis_probe") {
        mockAgl.last_probe = { when: mockNowIso(), ok: true, rows: 27, fields: 33,
          message: "ArcGIS Pro read and exported SHS Tolls (27 rows, 33 columns) in 6.4 s.",
          library_match: true, dialect: "labels",
          facts: { arcgis_version: "3.3.5", portal: "https://rhapps-prod.dot.ca.gov/portal/", signed_in: true } };
        push({ t: "log", text: mockAgl.last_probe.message });
      } else {
        const failed = names.includes("Route Direction") ? ["Route Direction"] : [];
        names.forEach((n) => {
          const l = mockAgl.layers.find((x) => x.name === n);
          if (failed.includes(n)) {
            l.last = { name: n, status: "failed", message: "ERROR 000732: Input Rows: Dataset …/304 does not exist or is not supported" };
            return;
          }
          Object.assign(l, { present: true, file: l.file || `32_${n}.xlsx`, rows: l.rows || 826353,
            size: l.size || 161000000, exported_at: mockNowIso(),
            exported_by: "TSMIS Exporter 0.46.0 · ArcGIS Pro 3.3.5",
            last: { name: n, status: "exported", seconds: 4.2 } });
        });
        const msg = failed.length
          ? `Refreshed ${names.length - failed.length} of ${names.length} layer(s); 1 failed: Route Direction. Refresh them again to retry.`
          : `Refreshed ${names.length} layer(s).`;
        mockAgl.last_run = { status: failed.length ? "partial" : "ok", message: msg,
                             service: MOCK_AGL_SERVICE, started: mockNowIso(), finished: mockNowIso() };
        push({ t: "log", text: msg });
      }
      st.task = null; st.matrix = null; st.matrix_current = null;
      push({ t: "run_ended" });
      pushState();
      push({ t: "matrix_refresh" });
      mockTryStartNext();
    };
    const step = () => {
      if (i >= names.length) { finish(); return; }
      st.matrix = { phase: "layers", row: names[i], cell: null, done: i, total: names.length,
                    elapsed_s: (Date.now() - started) / 1000 };
      push({ t: "log", text: `Exporting ${names[i]} (${i + 1} of ${names.length})…` });
      pushState();
      i++;
      setTimeout(step, 220);
    };
    if (job.kind === "arcgis_probe") {
      st.matrix = { phase: "probe", row: null, cell: null, done: 0, total: 1 };
      pushState();
      setTimeout(finish, 1200);
    } else step();
  }
  function mockAgMatrixSnapshot() {
    const source = st.arcgis_matrix_source || "ssor-prod dev-site";
    const days = st.arcgis_matrix_days || [];
    const hidden = st.arcgis_matrix_hidden || [];
    const _visible = MOCK_AG_ROWS.filter((r) => hidden.indexOf(r.key) < 0);
    const _byKey = {}; _visible.forEach((r) => { _byKey[r.key] = r; });
    const shown = mockApplyOrder(_visible.map((r) => r.key), st.arcgis_matrix_row_order)
      .map((k) => _byKey[k]);
    const rowLabels = {}, rowSupported = {}, rowFamily = {};
    MOCK_AG_ROWS.forEach((r) => {
      rowLabels[r.key] = r.label; rowSupported[r.key] = r.supported; rowFamily[r.key] = r.family;
    });
    const dayReports = (MOCK_AG_DAY_REPORTS[source] || {});
    const cells = {};
    shown.forEach((r, ri) => {
      cells[r.key] = {};
      const b = mockAgBuilds[r.family];
      days.forEach((d, i) => {
        const exported = (dayReports[d] || []).indexOf(r.code) >= 0;
        let cmp;
        if (!r.supported) cmp = { supported: false, why: r.why };
        else if (!b.built) cmp = { supported: true, built: false, stale: true, reason: "missing",
                                   missing_side: exported ? "layers" : "both",
                                   verdict: null, diff_cells: null, one_sided: null };
        else if (!exported) cmp = mockCmp("missing");
        else cmp = mockCmp(i === 0 ? (ri % 2 === 0 ? [12, 3] : [0, 0]) : "notbuilt");
        cells[r.key][d] = { export: { present: exported, mtime: 0,
          age_seconds: exported ? (i + 1) * 86400 : null,
          subdir: exported ? r.key : null }, cmp };
      });
    });
    return { source,
             sources: mockSourceOptions(),
             day_hosts: mockDayHosts(source, days, mockAvail(source)),
             ...mockSourceInfo(source),
             days, today: MOCK_TODAY,
             rows: shown.map((r) => r.key), row_labels: rowLabels,
             row_supported: rowSupported, row_family: rowFamily, all_rows: MOCK_AG_ROWS, hidden, cells,
             library: { root: "C:\\Tools\\TSMIS Exporter\\data\\arcgis_layers", drop: MOCK_AG_DROP,
                        expected: 40, staged: 40, missing: [], unknown: ["99_Scratch Export.xlsx"],
                        index_present: true, builds: mockAgBuilds },
             available_days: mockAvail(source),
             available_day_reports: mockDayReports(MOCK_AG_DAY_REPORTS, source, false) };
  }
  // ---- the ArcGIS tab: "Three-way" matrix (v0.51.0) ----
  // The six Clean Road editions vs TSN vs their ArcGIS build. The preview shows
  // the states a real day lands in: Highway and Intersection with many "report
  // differs" cells (red), Ramp with a handful (amber), a Ramp print with none
  // (green), a stale cell and one not built yet. Counts are the 2026-10-22
  // dev-site export's real three-way results (layers of 2026-10-05).
  const MOCK_TW_FAMILIES = ["clean_highway", "clean_intersection", "clean_ramp"];
  const MOCK_TW_ROWS = MOCK_AG_ROWS.filter((r) => MOCK_TW_FAMILIES.indexOf(r.family) >= 0);
  const MOCK_TW_DAY_REPORTS = {
    "ssor-prod": { "2026-06-18": ["CR-HWY", "CR-HWY-PDF", "CR-INT", "CR-INT-PDF", "CR-RMP", "CR-RMP-PDF"],
                   "2026-06-17": ["CR-HWY", "CR-INT", "CR-RMP"], "2026-06-11": [] },
  };
  const MOCK_TW_COUNTS = {
    clean_highway: { report: 69394, arcgis: 74923, all: 17607, tsn: 49787, match: 1940514,
                     undecided: 161, missing_from_report: 5862, only_in_report: 3410,
                     records: { all: 46791 }, counted_columns: 46 },
    clean_intersection: { report: 2867, arcgis: 1011, all: 14, tsn: 2688, match: 670544,
                          undecided: 0, missing_from_report: 91, only_in_report: 0,
                          records: { all: 16122 }, counted_columns: 42 },
    clean_intersection_pdf: { report: 2867, arcgis: 1011, all: 14, tsn: 2688, match: 670544,
                              undecided: 0, missing_from_report: 91, only_in_report: 0,
                              records: { all: 16122 }, counted_columns: 42 },
    clean_ramp: { report: 5, arcgis: 4, all: 9, tsn: 15976, match: 257678, undecided: 0,
                  missing_from_report: 0, only_in_report: 0, records: { all: 15204 },
                  counted_columns: 18 },
    clean_ramp_pdf: { report: 0, arcgis: 0, all: 0, tsn: 15976, match: 257696, undecided: 0,
                      missing_from_report: 0, only_in_report: 0, records: { all: 15204 },
                      counted_columns: 18 },
  };
  function mockTwCmp(rk, i, exported, b) {
    if (!exported) return { supported: true, built: false, stale: true, reason: "missing",
                            missing_side: "export", missing_sides: ["export"] };
    if (!b.built) return { supported: true, built: false, stale: true, reason: "missing",
                           missing_side: "layers", missing_sides: ["layers"] };
    const tw = MOCK_TW_COUNTS[rk];
    if (i > 0 || !tw) return { supported: true, built: false, stale: true, reason: "missing",
                               missing_side: null, missing_sides: [] };
    return { supported: true, built: true, mtime: 1791300000, completion: "complete",
             stale: rk === "clean_intersection_pdf", reason: rk === "clean_intersection_pdf"
               ? "export_newer" : "fresh", missing_side: null, missing_sides: [], three_way: tw };
  }
  function mockTwSnapshot() {
    const source = st.three_way_matrix_source || "ssor-prod dev-site";
    const days = st.three_way_matrix_days || [];
    const hidden = st.three_way_matrix_hidden || [];
    const visible = MOCK_TW_ROWS.filter((r) => hidden.indexOf(r.key) < 0);
    const byKey = {}; visible.forEach((r) => { byKey[r.key] = r; });
    const shown = mockApplyOrder(visible.map((r) => r.key), st.three_way_matrix_row_order)
      .map((k) => byKey[k]);
    const builds = { ...mockAgBuilds };
    ["clean_intersection", "clean_ramp"].forEach((k) => {
      builds[k] = { ...mockAgBuilds[k], built: true, asof: "2026-10-05", completion: "complete",
                    trusted: true, comparable_now: true, stale: false, stale_reason: "",
                    drop_exported: MOCK_AG_DROP.exported, drop_current: true };
    });
    const dayReports = MOCK_TW_DAY_REPORTS[mockEnv(source)] || {};
    const cells = {}, tsnMeta = {}, rowLabels = {}, rowFamily = {};
    MOCK_TW_ROWS.forEach((r) => {
      rowLabels[r.key] = r.label; rowFamily[r.key] = r.family;
      tsnMeta[r.key] = { tsn_subdir: r.family, source_kind: "consolidated", ready: true,
                         source_path: `C:\\Tools\\TSMIS Exporter\\tsn_library\\${r.family}\\consolidated\\tsn_${r.family}_normalized.xlsx` };
    });
    shown.forEach((r) => {
      cells[r.key] = {};
      days.forEach((d, i) => {
        const exported = (dayReports[d] || []).indexOf(r.code) >= 0;
        cells[r.key][d] = { export: { present: exported, mtime: 0,
          age_seconds: exported ? (i + 7) * 86400 : null, subdir: r.key },
          cmp: mockTwCmp(r.key, i, exported, builds[r.family]) };
      });
    });
    return { source, sources: mockSourceOptions(),
             day_hosts: mockDayHosts(source, days, mockAvail(source)),
             ...mockSourceInfo(source), days, today: MOCK_TODAY,
             rows: shown.map((r) => r.key), row_labels: rowLabels, row_family: rowFamily,
             all_rows: MOCK_TW_ROWS.map((r) => ({ key: r.key, label: r.label, code: r.code,
                                                   family: r.family })),
             hidden, tsn_meta: tsnMeta, cells,
             library: { drop: MOCK_AG_DROP, builds },
             available_days: mockAvail(source),
             available_day_reports: mockDayReports(MOCK_TW_DAY_REPORTS, source, false) };
  }

  // ---- the Compare tab: "Three Days" matrix (v0.52.0) ----
  // The six Clean Road editions across a SET of three exported days. The preview
  // shows the states a real set lands in: Highway with many changes (red), Ramp
  // with a handful (amber), Intersection with none on the newest day, a stale
  // cell, and the print rows waiting on a day that has no PDF export. Counts are
  // the real 2026-10-30 → 11-03 → 11-06 dev-site results.
  const MOCK_TD_ROWS = MOCK_TW_ROWS.map((r) => ({ key: r.key, label: r.label, code: r.code }));
  const MOCK_TD_DAY_REPORTS = {
    "ssor-prod": { "2026-06-18": ["CR-HWY", "CR-HWY-PDF", "CR-INT", "CR-INT-PDF", "CR-RMP", "CR-RMP-PDF"],
                   "2026-06-17": ["CR-HWY", "CR-HWY-PDF", "CR-INT", "CR-INT-PDF", "CR-RMP", "CR-RMP-PDF"],
                   "2026-06-11": ["CR-HWY", "CR-INT", "CR-RMP"] },
    "ars-prod": { "2026-06-17": ["CR-RMP"], "2026-06-11": ["CR-RMP"] },
  };
  const mockTdPair = (paired, earlier, later, recs, cells) => ({
    paired, only_earlier: earlier, only_later: later, differing_records: recs,
    differing_cells: cells });
  const MOCK_TD_COUNTS = {
    clean_highway: {
      newest: 41355, middle: 1354, back: 4896, both: 68, same: 3587751, changed: 47673,
      added: 2543, removed: 470, middle_only: 317, two_day: 456, counted_columns: 72,
      records: { all: 50492, d12: 247, d23: 756, d13: 176, d1: 223, d2: 141, d3: 1787 },
      pairs: { "1-2": mockTdPair(50739, 399, 897, 883, 6407),
               "2-3": mockTdPair(51248, 388, 1963, 3929, 46601),
               "1-3": mockTdPair(50668, 470, 2543, 4000, 42862) } },
    clean_intersection: {
      newest: 0, middle: 4, back: 0, both: 0, same: 868348, changed: 4, added: 0,
      removed: 0, middle_only: 0, two_day: 0, counted_columns: 53,
      records: { all: 16384, d12: 0, d23: 0, d13: 0, d1: 0, d2: 0, d3: 0 },
      pairs: { "1-2": mockTdPair(16384, 0, 0, 4, 4), "2-3": mockTdPair(16384, 0, 0, 0, 0),
               "1-3": mockTdPair(16384, 0, 0, 4, 4) } },
    clean_ramp: {
      newest: 5, middle: 18, back: 0, both: 0, same: 486825, changed: 23, added: 1,
      removed: 0, middle_only: 0, two_day: 0, counted_columns: 32,
      records: { all: 15214, d12: 0, d23: 1, d13: 0, d1: 0, d2: 0, d3: 0 },
      pairs: { "1-2": mockTdPair(15214, 0, 1, 13, 18), "2-3": mockTdPair(15215, 0, 0, 1, 5),
               "1-3": mockTdPair(15214, 0, 1, 14, 23) } },
  };
  const mockTdCode = (rk) => (MOCK_TD_ROWS.find((r) => r.key === rk) || {}).code;
  const mockTdLabel = (rk) => (MOCK_TD_ROWS.find((r) => r.key === rk) || {}).label || rk;
  const mockTdArrow = (sid) => String(sid).split("_").join(" → ");
  function mockTdSnapshot() {
    const source = st.three_day_matrix_source || "ssor-prod dev-site";
    const avail = mockAvail(source);
    const sets = (st.three_day_matrix_sets || [])
      .filter((sid) => sid.split("_").every((d) => avail.indexOf(d) >= 0))
      .sort((a, b) => a.split("_").reverse().join().localeCompare(b.split("_").reverse().join()));
    const hidden = st.three_day_matrix_hidden || [];
    const visible = MOCK_TD_ROWS.filter((r) => hidden.indexOf(r.key) < 0);
    const byKey = {}; visible.forEach((r) => { byKey[r.key] = r; });
    const shown = mockApplyOrder(visible.map((r) => r.key), st.three_day_matrix_row_order)
      .map((k) => byKey[k]);
    const dayReports = MOCK_TD_DAY_REPORTS[mockEnv(source)] || {};
    const cells = {}, rowLabels = {};
    MOCK_TD_ROWS.forEach((r) => { rowLabels[r.key] = r.label; });
    shown.forEach((r) => {
      cells[r.key] = {};
      sets.forEach((sid, i) => {
        const days = sid.split("_");
        const exports = days.map((d, k) => {
          const present = (dayReports[d] || []).indexOf(r.code) >= 0;
          return { date: d, present, mtime: 0,
                   age_seconds: present ? (9 - 3 * k) * 86400 : null };
        });
        const missingDays = exports.filter((e) => !e.present).map((e) => e.date);
        let cmp;
        if (missingDays.length) {
          cmp = { supported: true, built: false, stale: true, reason: "missing",
                  missing_side: "day" + (days.indexOf(missingDays[0]) + 1),
                  missing_sides: missingDays.map((d) => "day" + (days.indexOf(d) + 1)),
                  missing_days: missingDays };
        } else if (i > 0 || !MOCK_TD_COUNTS[r.key]) {
          cmp = { supported: true, built: false, stale: true, reason: "missing",
                  missing_side: null, missing_sides: [], missing_days: [] };
        } else {
          const stale = r.key === "clean_intersection";
          cmp = { supported: true, built: true, mtime: 1794000000, completion: "complete",
                  stale, reason: stale ? "day3_newer" : "fresh", missing_side: null,
                  missing_sides: [], missing_days: [], three_day: MOCK_TD_COUNTS[r.key] };
        }
        cells[r.key][sid] = { exports, cmp };
      });
    });
    return { source, sources: mockSourceOptions(),
             day_hosts: mockDayHosts(source, avail),
             ...mockSourceInfo(source),
             sets: sets.map((sid) => ({ id: sid, days: sid.split("_") })),
             today: MOCK_TODAY, rows: shown.map((r) => r.key), row_labels: rowLabels,
             all_rows: MOCK_TD_ROWS.map((r) => ({ ...r })), hidden, cells,
             available_days: avail,
             available_day_reports: mockDayReports(MOCK_TD_DAY_REPORTS, source, false) };
  }

  // v0.16.0 mock job queue — mirrors gui_api: enqueue, run one at a time, auto-
  // advance. `kind` drives the run-mode/icon; `total` feeds the compare progress.
  let mockJobSeq = 0;
  function mockEnqueue(kind, scope, label, opts) {
    opts = opts || {};
    mockJobSeq++;
    const job = { id: mockJobSeq, kind, scope, label, status: "queued",
                  fast: !!opts.fast, total: opts.total || 1,
                  which: opts.which || "env", layers: opts.layers || null,
                  rows: opts.rows || null, asof: opts.asof || null,
                  mode: kind === "export" ? "export" : "consolidate" };
    st.matrix_queue = [...(st.matrix_queue || []), job];
    if (st.task || st.matrix_current) {
      push({ t: "log", text: `Queued (#${st.matrix_queue.length}): ${label}.` });
    }
    pushState();
    mockTryStartNext();
    return { ok: true, job_id: job.id, queued: st.matrix_queue.length };
  }
  function mockTryStartNext() {
    if (st.task || st.matrix_current || !(st.matrix_queue || []).length) return;
    const job = st.matrix_queue.shift();
    st.task = "matrix";
    st.matrix_current = { ...job, status: "running" };
    if (job.kind === "arcgis_refresh" || job.kind === "arcgis_probe") {
      push({ t: "run_started", mode: job.mode, label: job.label, workers: 1 },
           { t: "log", text: job.label });
      mockRunLayerJob(job);
      return;
    }
    if (job.kind === "arcgis_build") {
      push({ t: "run_started", mode: job.mode, label: job.label, workers: 1 },
           { t: "log", text: job.label });
      mockRunBuildJob(job);
      return;
    }
    if (job.kind !== "export") {
      st.matrix = { phase: "comparing", row: null, cell: null, done: 0, total: job.total };
    }
    pushState();
    const workers = job.fast ? (st.matrix_fast.workers || 3) : 1;
    push({ t: "run_started", mode: job.mode, label: job.label, workers },
         { t: "log", text: job.label });
    setTimeout(() => {
      const finished = st.matrix_current;
      st.task = null; st.matrix = null; st.matrix_current = null;
      // PRODUCTION order (v0.18.4 lesson): run_ended -> state -> matrix_refresh.
      // The mock used to push state first, which made order-sensitive bugs
      // (the queue-phantom) unreproducible in #mock.
      push({ t: "run_ended" });
      pushState();
      push({ t: "matrix_refresh" });
      // A by-day EXPORT chains a compare for the same scope (mirrors the real
      // bridge's export -> consolidate -> compare so the column fills itself).
      if (finished && finished.kind === "export" && finished.which === "day") {
        const cs = finished.scope === "cell" ? "cell" : finished.scope === "row" ? "row" : "column";
        mockEnqueue("compare", cs, finished.label.replace(/^Export /, "Compare "),
                    { which: "day", total: finished.total });
      } else {
        mockTryStartNext();      // auto-advance
      }
    }, 700);
  }

  // A fake TSMIS page screenshot (canvas → JPEG base64) so the preview modal
  // can be styled without the real app.
  function mockShotB64(envLabel, detail) {
    const c = document.createElement("canvas");
    c.width = 1280; c.height = 720;
    const g = c.getContext("2d");
    g.fillStyle = "#f4f6f9"; g.fillRect(0, 0, 1280, 720);
    g.fillStyle = "#1f3864"; g.fillRect(0, 0, 1280, 64);
    g.fillStyle = "#ffffff"; g.font = "bold 26px Segoe UI";
    g.fillText("TSMIS — Transportation System Management", 24, 42);
    g.fillStyle = "#c00000"; g.font = "bold 30px Segoe UI";
    g.fillText(envLabel, 1020, 44);
    g.fillStyle = "#222"; g.font = "20px Segoe UI";
    g.fillText("(mock screenshot) " + detail, 24, 120);
    g.strokeStyle = "#bbb";
    for (let i = 0; i < 14; i++) {
      g.strokeRect(24, 150 + i * 38, 1230, 38);
    }
    return c.toDataURL("image/jpeg", 0.75).split(",")[1];
  }

  function finishChecks() {
    st.checks.output = { status: "ok", text: "Output folder: writable" };
    st.checks.tools = { status: "ok", text: "Report tools (PDF/Excel): ready" };
    st.checks.browser_msedge = { status: "ok", text: "Microsoft Edge: ready" };
    st.checks.browser_chrome = { status: "bad", text: "Google Chrome: not installed" };
    st.checks_running = false;
    // simulate the launch update check finding a new release
    st.update = { phase: "available", version: "9.9.9", url: "#", size_mb: 148, can_apply: true };
    pushState();
    push({ t: "log", text: "Update available: v9.9.9 (148 MB) — click ‘Update to v9.9.9’ in the title bar to install it." });
  }

  function runMockExport(reports, routes, fast, workers, autoConsolidate) {
    st.task = "export"; st.fast_run = fast; st.last_summary = null;
    st.auth_dot = "busy";
    st.auth_text = reports.length > 1 ? `Exporting ${reports.length} report(s)…`
                                      : `Exporting ${repByKey(reports[0]).label}…`;
    pushState();
    const names = reports.map((k) => repByKey(k).label).join(", ");
    const nWorkers = fast ? workers : 1;
    let msg = `Starting export: ${names}`;
    if (routes.length !== ROUTES.length) msg += `   ·   ${routes.length} routes`;
    if (fast) msg += `   ·   FAST MODE (${workers} browsers)`;
    push({ t: "log", text: msg },
         { t: "run_started", mode: "export", label: "Working…", workers: nWorkers });
    for (let w = 1; w <= nWorkers; w++) {
      push({ t: "wstatus", w, text: "Starting browser…" });
    }

    const total = routes.length;
    let done = 0;
    let tick = 0;
    const counts = { saved: 0, empty: 0, skipped: 0, failed: 0, exists: 0 };
    timer = setInterval(() => {
      tick++;
      if (done >= total) {
        clearInterval(timer); timer = null;
        push({ t: "log", text: "" },
             { t: "log", text: `Done. ${total} routes handled — saved ${counts.saved}, already had ${counts.exists}, empty ${counts.empty}, skipped ${counts.skipped}, failed ${counts.failed}.` });
        if (autoConsolidate) {
          const AUTO_CONS = ["ramp_summary", "ramp_detail", "highway_sequence", "highway_log"];
          reports.filter((k) => AUTO_CONS.includes(k)).forEach((k) =>
            push({ t: "log", text: `Auto-consolidating ${repByKey(k).label}… done.` }));
        }
        // P1: the producer-owned outcome, mirroring the backend's outcome.py +
        // _build_export_summary (a skipped/failed run is partial, all-empty is
        // no_data). A plain mock export writes to a dated folder, so artifact is
        // new_unpromoted (no store swap).
        const completion = counts.failed || counts.skipped ? "partial"
          : (counts.saved + counts.exists) > 0 ? "complete"
            : counts.empty > 0 ? "no_data" : "no_data";
        const artifact = "new_unpromoted";
        push({ t: "run_ended", completion, artifact });
        st.task = null; st.fast_run = false; st.can_save_report = true;
        const failedRoutes = routes.slice(0, counts.failed);
        st.last_summary = {
          reports: reports.map((k, n) => ({ label: repByKey(k).label, ...counts,
            completion, artifact, failed_routes: n === 0 ? failedRoutes : [] })),
          totals: { ...counts }, failed_total: counts.failed, cancelled: false,
          completion, artifact,
          run_folder: "C:\\Tools\\TSMIS Exporter\\output\\2026-06-17 ssor-prod",
        };
        st.auth_dot = st.authed ? "ok" : "bad";
        st.auth_text = st.authed ? "Session ready" : "No saved login — click Log in";
        pushState();
        return;
      }
      const route = routes[done];
      const r = Math.random();
      const status = r < 0.82 ? "saved" : r < 0.88 ? "exists" : r < 0.94 ? "empty" : r < 0.97 ? "skipped" : "failed";
      counts[status === "exists" ? "exists" : status === "saved" ? "saved" : status === "empty" ? "empty" : status === "skipped" ? "skipped" : "failed"]++;
      done++;
      const w = 1 + (tick % nWorkers);
      push({ t: "wstatus", w, text: `[${String(done).padStart(3)}/${total}] Route ${route}: working… (${(Math.random() * 60 + 3).toFixed(0)}s)` });
      if (status === "saved") push({ t: "log", text: `Route ${route}: saved (${(Math.random() * 3 + 0.4).toFixed(1)} MB, ${(Math.random() * 40 + 8).toFixed(0)}s)` });
      if (status === "failed") push({ t: "log", text: `Route ${route}: FAILED — TSMIS site error (see failures folder)` });
      push({ t: "progress", p: { done, total, route, report: repByKey(reports[0]).label, report_i: 1, report_n: reports.length, ...counts } });
    }, fast ? 120 : 350);
  }

  function runMockBatch(reports, envs, fast, workers, auto) {
    st.task = "batch"; st.fast_run = fast; st.auth_dot = "busy";
    st.auth_text = "Export Everything…"; st.batch_resume = null;
    pushState();
    push({ t: "log", text: `Starting Export Everything: ${reports.length} report type(s) `
            + `across ${envs.length} environment(s)`
            + (fast ? `   ·   FAST MODE (${workers} browsers)` : "")
            + (auto ? "   ·   auto-consolidate" : "") },
         { t: "run_started", mode: "batch", label: "Working…", workers: fast ? workers : 1 });
    const envLabel = (key) => {
      const [s, e] = key.split("-");
      const sl = ((S.init.sources || []).find((x) => x.id === s) || {}).label || s.toUpperCase();
      const el = ((S.init.envs || []).find((x) => x.id === e) || {}).label || e;
      return `${sl} / ${el}`;
    };
    const stepViews = (curIdx) => envs.map((key, j) => ({
      key, label: envLabel(key),
      state: j < curIdx ? "done" : j === curIdx ? "running" : "pending",
    }));
    const reps = reports.map((k) => repByKey(k));
    const ROUTES_DEMO = ["005", "010", "099", "101"];
    let ei = 0;
    const nextEnv = () => {
      if (ei >= envs.length) {
        push({ t: "log", text: "" },
             { t: "log", text: `Export Everything finished — all ${envs.length} environment(s) done.` },
             { t: "run_ended" });
        st.task = null; st.fast_run = false; st.batch = null; st.batch_resume = null;
        st.auth_dot = st.authed ? "ok" : "bad";
        st.auth_text = st.authed ? "Session ready" : "No saved login — click Log in";
        pushState();
        return;
      }
      const key = envs[ei];
      st.batch = { label: envLabel(key), done: ei, total: envs.length,
                   src: key.split("-")[0], env: key.split("-")[1], steps: stepViews(ei) };
      pushState();
      push({ t: "log", text: "" },
           { t: "log", text: `========== ${key.toUpperCase()}  (${ei + 1} of ${envs.length}) ==========` });
      let ri = 0;
      const nextReport = () => {
        if (ri >= reps.length) { ei++; timer = setTimeout(nextEnv, 250); return; }
        const rep = reps[ri];
        let k = 0;
        const tick = () => {
          k++;
          const done = Math.min(k, ROUTES_DEMO.length);
          push({ t: "progress", p: {
            done, total: ROUTES_DEMO.length,
            route: ROUTES_DEMO[Math.min(k - 1, ROUTES_DEMO.length - 1)],
            report: rep.label, report_i: ri + 1, report_n: reps.length,
            saved: done, empty: 0, skipped: 0, failed: 0, exists: 0 } });
          if (k >= ROUTES_DEMO.length) {
            push({ t: "log", text: `  ${rep.label}: exported${auto && ri < 4 ? ", consolidated" : ""}` });
            ri++; timer = setTimeout(nextReport, 160);
          } else {
            timer = setTimeout(tick, fast ? 80 : 170);
          }
        };
        timer = setTimeout(tick, 110);
      };
      nextReport();
    };
    timer = setTimeout(nextEnv, 350);
  }

  const mockApi = {
    get_initial_state: async () => ({
      // P9: mirror the backend's bridge-enum surface (gui_api.get_initial_state ->
      // contract.initial_state_enums) so the preview's init payload matches production.
      contract: window.CONTRACT,
      app_name: "TSMIS Exporter", version: "0.58.3 (preview)",
      output_root: "C:\\Tools\\TSMIS Exporter\\output",
      log_dir: "C:\\Tools\\TSMIS Exporter\\data\\logs",
      // Mirror the real gate: Intersection is enabled (dev site); the reserved Highway
      // pair is DISABLED groundwork (greyed). Each carries its stable export-op `key`
      // (the selection contract, P3) plus display-order `idx`; `disabled` defaults false
      // and each entry may override it (the Highway pair sets it true).
      reports: REPORTS.map((r, i) => ({ idx: i, disabled: false, ...r })),
      cons_reports: [
        { key: "cons:highway_log_excel", label: "TSMIS Highway Log (Excel)", group: null, short: null, fmt: "Excel" },
        { key: "cons:highway_log_pdf", label: "TSMIS Highway Log (PDF)", group: null, short: null, fmt: "PDF" },
        { key: "cons:tsn_highway_log", label: "TSN Highway Log (PDF)", group: null, short: null, fmt: "PDF" },
        { key: "cons:highway_sequence", label: "Highway Sequence Listing", group: null, short: null, fmt: "Excel" },
        { key: "cons:highway_sequence_pdf", label: "TSMIS Highway Sequence (PDF)", group: null, short: null, fmt: "PDF" },
        { key: "cons:ramp_summary", label: "TSAR: Ramp Summary", group: "Ramp", short: "Summary", fmt: "PDF" },
        { key: "cons:ramp_summary_excel", label: "TSAR: Ramp Summary (Excel)", group: "Ramp", short: "Summary (Excel)", fmt: "Excel" },
        { key: "cons:ramp_detail", label: "TSAR: Ramp Detail", group: "Ramp", short: "Detail", fmt: "Excel" },
        { key: "cons:ramp_detail_pdf", label: "TSMIS Ramp Detail (PDF)", group: "Ramp", short: "Detail (PDF)", fmt: "PDF" },
        { key: "cons:intersection_summary", label: "Intersection Summary", group: "Intersection", short: "Summary", fmt: "Excel" },
        { key: "cons:intersection_summary_pdf", label: "TSMIS Intersection Summary (PDF)", group: "Intersection", short: "Summary (PDF)", fmt: "PDF" },
        { key: "cons:intersection_detail", label: "Intersection Detail", group: "Intersection", short: "Detail", fmt: "Excel" },
        { key: "cons:intersection_detail_pdf", label: "TSMIS Intersection Detail (PDF)", group: "Intersection", short: "Detail (PDF)", fmt: "PDF" },
        { key: "cons:highway_detail", label: "Highway Detail", group: "Highway", short: "Detail", fmt: "Excel" },
        { key: "cons:highway_detail_pdf", label: "TSMIS Highway Detail (PDF)", group: "Highway", short: "Detail (PDF)", fmt: "PDF" },
        { key: "cons:highway_summary", label: "Highway Summary", group: "Highway", short: "Summary", fmt: "Excel" },
        { key: "cons:highway_summary_pdf", label: "TSMIS Highway Summary (PDF)", group: "Highway", short: "Summary (PDF)", fmt: "PDF" },
        { key: "cons:clean_highway", label: "Clean Road: Highway", group: "Clean Road", short: "Highway", fmt: "Excel" },
        { key: "cons:clean_highway_pdf", label: "TSMIS Clean Road: Highway (PDF)", group: "Clean Road", short: "Highway (PDF)", fmt: "PDF" },
        { key: "cons:clean_intersection", label: "Clean Road: Intersection", group: "Clean Road", short: "Intersection", fmt: "Excel" },
        { key: "cons:clean_intersection_pdf", label: "TSMIS Clean Road: Intersection (PDF)", group: "Clean Road", short: "Intersection (PDF)", fmt: "PDF" },
        { key: "cons:clean_ramp", label: "Clean Road: Ramp", group: "Clean Road", short: "Ramp", fmt: "Excel" },
        { key: "cons:clean_ramp_pdf", label: "TSMIS Clean Road: Ramp (PDF)", group: "Clean Road", short: "Ramp (PDF)", fmt: "PDF" },
      ],
      compare_groups: [
        { id: "env", label: "Cross-environment" },
        { id: "tsn", label: "vs TSN" },
        { id: "self", label: "Self-consistency" },
      ],
      // Mirrors the real reports.COMPARE_REPORTS (26 rows as of v0.25.0: every report
      // has a cross-env ("— between environments") AND a vs-TSN comparator, plus each
      // PDF edition's PDF↔Excel + PDF↔TSN self/vs-TSN checks). Each row carries its
      // stable `cmp:*` key (P3), so selection/routing resolves by key — the order just
      // mirrors the registry for display parity.
      compare_reports: [
        { key: "cmp:highway_log:env", label: "Highway Log — between environments", kind: "folders", group: "env", family_group: null, subdir: "highway_log", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:highway_log_pdf:env", label: "Highway Log (PDF) — between environments", kind: "folders", group: "env", family_group: null, subdir: "highway_log_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:highway_log:tsn", label: "Highway Log — TSMIS vs TSN", kind: "files", group: "tsn", family_group: null, subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a per-route workbook (one route) or a consolidated workbook (all routes)", file_b_shape: "a per-route workbook (one route) or a consolidated workbook (all routes)" },
        { key: "cmp:highway_log:pdf_vs_tsn", label: "Highway Log — TSMIS (PDF) vs TSN (PDF)", kind: "files", group: "tsn", family_group: null, subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN (PDF)", file_a_shape: "a per-route workbook (one route) or a consolidated workbook (all routes)", file_b_shape: "a per-route workbook (one route) or a consolidated workbook (all routes)" },
        { key: "cmp:highway_log:pdf_vs_excel", label: "Highway Log — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: null, subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a per-route workbook (one route) or a consolidated workbook (all routes)", file_b_shape: "a per-route workbook (one route) or a consolidated workbook (all routes)" },
        { key: "cmp:highway_sequence:env", label: "Highway Sequence Listing — between environments", kind: "folders", group: "env", family_group: null, subdir: "highway_sequence", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:highway_sequence:tsn", label: "Highway Sequence Listing — TSMIS vs TSN", kind: "files", group: "tsn", family_group: null, subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:highway_sequence:pdf_vs_tsn", label: "Highway Sequence Listing — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: null, subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:highway_sequence:pdf_vs_excel", label: "Highway Sequence Listing — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: null, subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:highway_sequence_pdf:env", label: "Highway Sequence Listing (PDF) — between environments", kind: "folders", group: "env", family_group: null, subdir: "highway_sequence_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:ramp_summary:env", label: "TSAR: Ramp Summary — between environments", kind: "folders", group: "env", family_group: "Ramp", subdir: "ramp_summary", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:ramp_summary:tsn", label: "TSAR: Ramp Summary — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Ramp", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "the raw statewide TSN PDF, or the normalized TSN workbook" },
        { key: "cmp:ramp_summary:excel_vs_tsn", label: "TSAR: Ramp Summary — TSMIS (Excel) vs TSN", kind: "files", group: "tsn", family_group: "Ramp", subdir: null, file_a_label: "TSMIS (Excel)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "the raw statewide TSN PDF, or the normalized TSN workbook" },
        { key: "cmp:ramp_summary:pdf_vs_excel", label: "TSAR: Ramp Summary — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Ramp", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:ramp_summary_excel:env", label: "TSAR: Ramp Summary (Excel) — between environments", kind: "folders", group: "env", family_group: "Ramp", subdir: "ramp_summary_excel", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:ramp_detail:env", label: "TSAR: Ramp Detail — between environments", kind: "folders", group: "env", family_group: "Ramp", subdir: "ramp_detail", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:ramp_detail:tsn", label: "TSAR: Ramp Detail — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Ramp", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:ramp_detail:pdf_vs_tsn", label: "TSAR: Ramp Detail — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Ramp", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:ramp_detail:pdf_vs_excel", label: "TSAR: Ramp Detail — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Ramp", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:ramp_detail_pdf:env", label: "TSAR: Ramp Detail (PDF) — between environments", kind: "folders", group: "env", family_group: "Ramp", subdir: "ramp_detail_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:intersection_summary:env", label: "Intersection Summary — between environments", kind: "folders", group: "env", family_group: "Intersection", subdir: "intersection_summary", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:intersection_summary:tsn", label: "Intersection Summary — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Intersection", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "the raw statewide TSN PDF, or the normalized TSN workbook" },
        { key: "cmp:intersection_summary:pdf_vs_tsn", label: "Intersection Summary — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Intersection", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "the raw statewide TSN PDF, or the normalized TSN workbook" },
        { key: "cmp:intersection_summary:pdf_vs_excel", label: "Intersection Summary — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Intersection", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:intersection_summary_pdf:env", label: "Intersection Summary (PDF) — between environments", kind: "folders", group: "env", family_group: "Intersection", subdir: "intersection_summary_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:intersection_detail:env", label: "Intersection Detail — between environments", kind: "folders", group: "env", family_group: "Intersection", subdir: "intersection_detail", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:intersection_detail:tsn", label: "Intersection Detail — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Intersection", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:intersection_detail:pdf_vs_tsn", label: "Intersection Detail — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Intersection", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:intersection_detail:pdf_vs_excel", label: "Intersection Detail — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Intersection", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:intersection_detail_pdf:env", label: "Intersection Detail (PDF) — between environments", kind: "folders", group: "env", family_group: "Intersection", subdir: "intersection_detail_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:highway_detail:env", label: "Highway Detail — between environments", kind: "folders", group: "env", family_group: "Highway", subdir: "highway_detail", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:highway_detail:tsn", label: "Highway Detail — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Highway", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:highway_detail:pdf_vs_tsn", label: "Highway Detail — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Highway", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:highway_detail:pdf_vs_excel", label: "Highway Detail — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Highway", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:highway_detail_pdf:env", label: "Highway Detail (PDF) — between environments", kind: "folders", group: "env", family_group: "Highway", subdir: "highway_detail_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:highway_summary:env", label: "Highway Summary — between environments", kind: "folders", group: "env", family_group: "Highway", subdir: "highway_summary", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:highway_summary:tsn", label: "Highway Summary — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Highway", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "the raw statewide TSN PDF, or the normalized TSN workbook" },
        { key: "cmp:highway_summary:pdf_vs_tsn", label: "Highway Summary — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Highway", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "the raw statewide TSN PDF, or the normalized TSN workbook" },
        { key: "cmp:highway_summary:pdf_vs_excel", label: "Highway Summary — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Highway", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:highway_summary_pdf:env", label: "Highway Summary (PDF) — between environments", kind: "folders", group: "env", family_group: "Highway", subdir: "highway_summary_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:clean_highway:env", label: "Clean Road: Highway — between environments", kind: "folders", group: "env", family_group: "Clean Road", subdir: "clean_highway", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:clean_highway:tsn", label: "Clean Road: Highway — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_highway:pdf_vs_tsn", label: "Clean Road: Highway — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_highway:pdf_vs_excel", label: "Clean Road: Highway — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_highway_pdf:env", label: "Clean Road: Highway (PDF) — between environments", kind: "folders", group: "env", family_group: "Clean Road", subdir: "clean_highway_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:clean_intersection:env", label: "Clean Road: Intersection — between environments", kind: "folders", group: "env", family_group: "Clean Road", subdir: "clean_intersection", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:clean_intersection:tsn", label: "Clean Road: Intersection — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_intersection:pdf_vs_tsn", label: "Clean Road: Intersection — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_intersection:pdf_vs_excel", label: "Clean Road: Intersection — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_intersection_pdf:env", label: "Clean Road: Intersection (PDF) — between environments", kind: "folders", group: "env", family_group: "Clean Road", subdir: "clean_intersection_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:clean_ramp:env", label: "Clean Road: Ramp — between environments", kind: "folders", group: "env", family_group: "Clean Road", subdir: "clean_ramp", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
        { key: "cmp:clean_ramp:tsn", label: "Clean Road: Ramp — TSMIS vs TSN", kind: "files", group: "tsn", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_ramp:pdf_vs_tsn", label: "Clean Road: Ramp — TSMIS (PDF) vs TSN", kind: "files", group: "tsn", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSN", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_ramp:pdf_vs_excel", label: "Clean Road: Ramp — TSMIS (PDF) vs TSMIS (Excel)", kind: "files", group: "self", family_group: "Clean Road", subdir: null, file_a_label: "TSMIS (PDF)", file_b_label: "TSMIS (Excel)", file_a_shape: "a consolidated workbook (all routes)", file_b_shape: "a consolidated workbook (all routes)" },
        { key: "cmp:clean_ramp_pdf:env", label: "Clean Road: Ramp (PDF) — between environments", kind: "folders", group: "env", family_group: "Clean Road", subdir: "clean_ramp_pdf", file_a_label: "TSMIS", file_b_label: "TSN", file_a_shape: null, file_b_shape: null },
      ],
      batch_resume: null,
      batch_dest: "C:\\Tools\\TSMIS Exporter\\output\\All Reports (current)",
      routes: ROUTES,
      channels: [
        { id: "msedge", label: "Microsoft Edge", short: "Edge" },
        { id: "chrome", label: "Google Chrome", short: "Chrome" },
      ],
      channel: "msedge",
      sources: [{ id: "ssor", label: "SSOR" }, { id: "ars", label: "ARS" }],
      envs: [{ id: "prod", label: "Prod" }, { id: "test", label: "Test" }, { id: "dev", label: "Dev" }],
      site: { source: "ssor", environment: "prod" },
      fast: { default: 3, max: 30 },
      settings: mockSettingsPayload(),
      state: JSON.parse(JSON.stringify(st)),
    }),
    set_site_url: async (src, env, url) => {
      const key = `${src}-${env}`;
      if (url && !/^https?:\/\/.+/.test(url)) {
        return { error: "That doesn't look like a usable web address — it needs to start with https:// (or http://).",
                 site_urls: mockSiteUrlRows() };
      }
      const dflt = `https://tsmis.dot.ca.gov/index.html?env=${env}&src=${src}`;
      if (!url || url === dflt) delete mockUrlOverrides[key];
      else mockUrlOverrides[key] = url;
      push({ t: "log", text: url && url !== dflt
        ? `Site address for ${key} changed to ${url} (used from the next sign-in or export on).`
        : `Site address for ${key} reset to the default.` });
      return { ok: true, site_urls: mockSiteUrlRows() };
    },
    apply_site_preset: async (preset) => {
      if (preset !== "dev" && preset !== "prod") return { error: "Unknown site preset." };
      for (const src of ["ssor", "ars"]) for (const env of ["prod", "test", "dev"]) {
        const key = `${src}-${env}`;
        if (preset === "dev") mockUrlOverrides[key] = `https://tsmis-dev.dot.ca.gov/index.html?env=${env}&src=${src}`;
        else delete mockUrlOverrides[key];
      }
      push({ t: "log", text: "All site addresses set to the "
        + (preset === "dev" ? "development site (tsmis-dev.dot.ca.gov)." : "built-in production addresses.") });
      return { ok: true, site_urls: mockSiteUrlRows() };
    },
    download_chromium: async () => {
      st.task = "chromium"; st.auth_dot = "busy"; st.auth_text = "Downloading…";
      pushState();
      push({ t: "log", text: "Downloading the Built-in Chromium (~170 MB)…" },
           { t: "run_started", mode: "consolidate", label: "Downloading the Built-in Chromium…" });
      let pct = 0;
      const t2 = setInterval(() => {
        pct += 18;
        if (pct < 100) { push({ t: "log", text: `  Chromium 142.0.7444.52 (playwright build) — ${pct}% of 168 MiB` }); return; }
        clearInterval(t2);
        mockChromium.downloaded = true; mockChromium.downloaded_mb = 170;
        push({ t: "log", text: "Built-in Chromium downloaded. Restart the app, then pick it under Settings ▸ Export browser (browsers are probed at startup)." },
             { t: "settings", s: mockSettingsPayload() },
             { t: "run_ended" },
             { t: "modal", kind: "info", title: "Built-in Chromium downloaded",
               message: "The browser is in place. Restart the app, then choose it under Settings ▸ Export browser." });
        st.task = null; st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 500);
      return { ok: true };
    },
    delete_chromium: async () => {
      st.task = "chromium"; pushState();
      push({ t: "log", text: "Removing the downloaded Built-in Chromium…" },
           { t: "run_started", mode: "consolidate", label: "Removing the Built-in Chromium…" });
      setTimeout(() => {
        mockChromium.downloaded = false; mockChromium.downloaded_mb = 0;
        push({ t: "log", text: "Downloaded Built-in Chromium removed." },
             { t: "settings", s: mockSettingsPayload() },
             { t: "run_ended" });
        st.task = null; pushState();
      }, 1200);
      return { ok: true };
    },
    request_preview: async (w) => {
      setTimeout(() => {
        push({ t: "preview", w, img: mockShotB64("SSOR PROD", `Browser ${w} — Route 005 — Highway Log`), note: `Route 005`,
               url: "https://tsmis.dot.ca.gov/index.html?env=prod&src=ssor" });
      }, 900);
      return { ok: true };
    },
    verify_environment: async () => {
      st.task = "envcheck"; st.auth_dot = "busy"; st.auth_text = "Checking SSOR / Prod…";
      pushState();
      push({ t: "log", text: "Verifying environment: opening TSMIS on SSOR / Prod…" },
           { t: "run_started", mode: "consolidate", label: "Checking SSOR / Prod…" });
      setTimeout(() => {
        const match = Math.random() > 0.3;
        push({ t: "log", text: match ? "Environment check: the page is running SSOR / Prod — matches your selection."
                                     : "WARNING: the page is running SSOR / Dev, but SSOR / Prod is selected. Exports would hit SSOR / Dev." },
             { t: "preview", w: 0, img: mockShotB64(match ? "SSOR PROD" : "SSOR DEV", "Verify environment"),
               note: "Verify environment",
               url: `https://tsmis.dot.ca.gov/index.html?env=${match ? "prod" : "dev"}&src=ssor`,
               env_info: { ok: true, env: match ? "prod" : "dev", src: "ssor", matches: match, wanted: "SSOR / Prod" } },
             { t: "run_ended" });
        st.task = null; st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 1600);
      return { ok: true };
    },
    check_environments: async () => {
      if (st.task) return { error: "A task is already running." };
      st.task = "envscan"; st.auth_dot = "busy"; st.auth_text = "Checking environments…";
      const combos = [];
      for (const s of ["ssor", "ars"]) for (const e of ["prod", "test", "dev"]) combos.push([s, e]);
      const entry = (s, e, status, detail, reports) => ({
        key: `${s}-${e}`, source: s, environment: e,
        label: `${s.toUpperCase()} / ${e[0].toUpperCase()}${e.slice(1)}`,
        status, detail, reports: reports || {},
        url: `https://tsmis.dot.ca.gov/index.html?env=${e}&src=${s}`,
        checked_at: new Date().toTimeString().slice(0, 5),
      });
      const allReports = (over) => Object.fromEntries(
        REPORTS.map((r) => [r.label, (over || {})[r.label] || "ok"]));
      st.env_access = {};
      combos.forEach(([s, e]) => { st.env_access[`${s}-${e}`] = entry(s, e, "checking", "Checking…"); });
      pushState();
      push({ t: "log", text: "Checking sign-in and report access for every environment (six sites — this can take a few minutes)…" },
           { t: "run_started", mode: "consolidate", label: "Checking all environments…" });
      combos.forEach(([s, e], i) => setTimeout(() => {
        const broken = s === "ssor" && e === "test";   // the demo's bad site
        const greyed = s === "ars" && e === "dev";     // …and its greyed report
        let it;
        if (broken) {
          it = entry(s, e, "no_reports",
            "Signs in, but the report form couldn't load its data — reports would fail here.",
            allReports());
        } else if (greyed) {
          it = entry(s, e, "reports_off",
            "Sign-in and report data OK, but unavailable here: TSAR: Ramp Detail.",
            allReports({ "TSAR: Ramp Detail": "greyed" }));
        } else {
          it = entry(s, e, "ok", "Sign-in and report data OK.", allReports());
        }
        st.env_access[it.key] = it;
        push({ t: "log", text: `  ${it.label}: ${it.status === "ok" ? "OK" : "PROBLEM"} — ${it.detail}` });
        pushState();
        if (i === combos.length - 1) {
          push({ t: "log", text: "Environment check done: 4 of 6 sites OK — details next to each address in Settings." },
               { t: "run_ended" });
          st.task = null; st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
          pushState();
        }
      }, 650 * (i + 1)));
      return { ok: true };
    },
    get_settings: async () => ({ values: { ...mockSettings }, defaults: { ...mockSettings },
                                 export_browser: { value: mockSettings.export_browser || "auto",
                                   chrome_ok: true, chromium_present: true,
                                   labels: { chromium: "Built-in Chromium", chrome: "Google Chrome" } },
                                 tsn_library: mockTsnLibraryRows(), tsn_library_root: MOCK_TSN_ROOT,
                                 arcgis_layers: { ...MOCK_ARCGIS },
                                 meta: { update_support: "ok" } }),
    tsn_library_status: async () => ({ reports: mockTsnLibraryRows() }),
    open_tsn_library_folder: async () => { push({ t: "log", text: `(mock) open TSN library folder: ${MOCK_TSN_ROOT}` }); return { ok: true }; },
    import_tsn_raw: async (report) => {
      const m = mockTsnLib[report];
      if (!m) return { error: "Unknown TSN report." };
      m.present = true;
      m.raw_count = m.raw_count || (m.raw_kind === "district_pdfs" ? 12 : 1);
      m.current = false;                       // freshly imported raw → consolidated stale
      push({ t: "log", text: `Imported raw file(s) for ${m.label}. Rebuild to use them.` });
      return { ok: true, imported: m.raw_count, reports: mockTsnLibraryRows() };
    },
    rebuild_tsn_library: async (report) => {
      const m = mockTsnLib[report];
      if (!m) return { error: "Unknown TSN report." };
      if (!m.present) return { error: "No raw files imported yet — import first." };
      st.task = "consolidate"; pushState();
      push({ t: "log", text: `Rebuilding TSN library: ${m.label}…` },
           { t: "run_started", mode: "consolidate", label: `Rebuilding ${m.label}…` });
      setTimeout(() => {
        m.cons = true; m.current = true;       // a rebuild produces a current consolidated
        push({ t: "log", text: `${m.label} consolidated workbook ready.` }, { t: "run_ended" });
        st.task = null; pushState();           // → the "state" handler refreshes the panel
      }, 700);
      return { ok: true };
    },
    rebuild_stale_tsn_libraries: async () => {
      const stale = Object.keys(mockTsnLib)
        .filter((k) => mockTsnLib[k].present && !mockTsnLib[k].current);
      if (!stale.length) return { error: "Every imported TSN report is already up to date." };
      const labels = stale.map((k) => mockTsnLib[k].label).join(", ");
      const headline = `Rebuilding ${stale.length} out-of-date TSN report`
        + (stale.length === 1 ? "" : "s");
      st.task = "consolidate"; pushState();
      push({ t: "log", text: `${headline}: ${labels}…` },
           { t: "run_started", mode: "consolidate", label: `${headline}…` });
      setTimeout(() => {
        stale.forEach((k) => { mockTsnLib[k].cons = true; mockTsnLib[k].current = true; });
        push({ t: "log", text: `${stale.length} TSN report(s) rebuilt.` }, { t: "run_ended" });
        st.task = null; pushState();
      }, 700);
      return { ok: true, reports: stale.length };
    },
    set_setting: async (key, value) => {
      // Mirror the bridge: an unrecognised key is REFUSED, never silently
      // accepted. A toggle wired to the wrong endpoint has to look broken here
      // too, or the mock hides exactly the class of bug it exists to catch.
      if (!(key in mockSettings)) return { error: `'${key}' isn't one of the saved settings.` };
      const numeric = typeof mockSettings[key] === "number";
      const boolish = typeof mockSettings[key] === "boolean";
      // fast_workers floors at 2 (the matrix's effective minimum), like the engine.
      const floor = key === "fast_workers" ? 2 : 1;
      mockSettings[key] = numeric ? Math.max(floor, parseInt(value, 10) || mockSettings[key])
                        : boolish ? !!value : value;
      push({ t: "log", text: `(mock) setting ${key} = ${mockSettings[key]}` });
      // The snapshot derives the matrix worker count from fast_workers — mirror it
      // so the matrix-corner spinner round-trips like the real bridge.
      if (key === "fast_workers") {
        st.matrix_fast = { ...st.matrix_fast, workers: mockSettings.fast_workers };
        pushState();
      }
      return { ok: true, values: { ...mockSettings } };
    },
    reset_preview: async (includeInput) => ({
      targets: ["export run folder '2026-06-11 ssor-prod'", "export run folder '2026-06-11 ars-prod'",
                "output folder 'consolidated'", "output folder 'tsmis_highway_log_pdf'",
                "TSMIS Highway Log (PDF) consolidated workbook", "Export Everything store",
                "output folder 'run_reports'", "failure screenshots"]
        .concat(includeInput ? ["TSN input PDFs"] : []),
      files: includeInput ? 1480 : 1398, mb: includeInput ? 612.4 : 540.1,
      token: "mock-reset-token",        // real bridge issues a single-use confirm token
    }),
    start_reset: async (_includeInput, _token) => {
      st.task = "reset"; st.auth_dot = "busy"; st.auth_text = "Deleting reports…";
      pushState();
      push({ t: "log", text: "Deleting all reports…" },
           { t: "run_started", mode: "consolidate", label: "Deleting reports…" });
      setTimeout(() => {
        push({ t: "log", text: "  Deleted export run folder '2026-06-11 ssor-prod'." },
             { t: "log", text: "  Deleted failure screenshots." },
             { t: "log", text: "Done — deleted 1,398 file(s), freed 540.1 MB. Logs, your login and settings were kept." },
             { t: "run_ended" });
        st.task = null; st.days = []; st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 1800);
      return { ok: true };
    },
    run_validation: async () => {
      st.task = "validate"; st.auth_dot = "busy"; st.auth_text = "Validating…";
      pushState();
      push({ t: "log", text: "Validating: processing the samples on this PC…" },
           { t: "run_started", mode: "consolidate", label: "Validating the samples…" });
      setTimeout(() => {
        push({ t: "log", text: "Validation: TSN highway_log library current (raw files: 12)." },
             { t: "log", text: "Validation: comparing highway_log (ssor-prod) vs TSN… 969 diff cells [4.2s]" },
             { t: "log", text: "Validation complete: 6 of 6 sample comparisons OK. Evidence bundle saved:" },
             { t: "log", text: "  C:\\Users\\you\\AppData\\Local\\TSMIS Exporter\\tsmis_evidence_20260706_141530.zip" },
             { t: "run_ended" },
             { t: "state", s: st },
             { t: "modal", kind: "info", title: "Validation complete",
               message: "Processed 6 sample comparison(s); 6 succeeded.\n\nThe evidence bundle (everything a maintainer needs) was saved to:\nC:\\Users\\you\\AppData\\Local\\TSMIS Exporter\\tsmis_evidence_20260706_141530.zip" });
        st.task = null; st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 1400);
      return { ok: true };
    },
    save_support_bundle: async () => {
      push({ t: "log", text: "Support bundle saved (12 files): C:\\Users\\you\\Desktop\\tsmis_support.zip" });
      return { saved: true };
    },
    capture_site_source: async () => {                       // v0.26.0
      st.task = "consolidate"; st.auth_dot = "busy"; st.auth_text = "Capturing…";
      pushState();
      push({ t: "log", text: "Capturing the website source (SSOR-PROD)…" },
           { t: "run_started", mode: "consolidate", label: "Capturing site source…" });
      setTimeout(() => {
        push({ t: "log", text: "Signing in and opening the report page…" },
             { t: "log", text: "Saving the page (raw HTML + rendered DOM)…" },
             { t: "log", text: "Site build: 2026-08-19 09:35" },
             { t: "log", text: "Fetching every same-origin file the page uses (1 third-party skipped)…" },
             { t: "log", text: "  [ 1] config.js (2,431 bytes)" },
             { t: "log", text: "  [ 2] shared.js (142,059 bytes)" },
             { t: "log", text: "  [ 3] clean_highway.js (19,465 bytes)" },
             { t: "log", text: "✓ Captured 21 file(s)." },
             { t: "log", text: "  Folder: C:\\Tools\\TSMIS Exporter\\output\\site-capture\\2026-07-10 ssor-prod 141530" },
             { t: "run_ended" });
        st.task = null; st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 1200);
      return { ok: true };
    },
    open_site_captures_folder: async () =>
      push({ t: "log", text: "(mock) would open the site-capture folder" }),
    clear_saved_login: async () => {
      st.authed = false; st.auth_dot = "bad"; st.auth_text = "No saved login — click Log in";
      st.logins.file = { valid: false, age_h: null };
      push({ t: "log", text: "Saved login deleted — click 'Log in' to sign in again." });
      pushState();
      return { ok: true, removed: true };
    },
    open_failures_folder: async () => push({ t: "log", text: "(mock) would open the failures folder" }),
    ui_ready: async () => { setTimeout(finishChecks, 900); },
    ui_event: async () => {},
    log_js_error: async (m) => console.error("js error:", m),
    set_export_browser: async (ch) => {
      mockSettings.export_browser = (ch === "auto" ? "" : ch);
      const label = ch === "chromium" ? "Built-in Chromium"
        : ch === "chrome" ? "Google Chrome" : "automatic (Chrome-first)";
      st.export_browser = { ...st.export_browser,
        cls_label: ch === "chromium" ? "Built-in Chromium" : "Google Chrome" };
      push({ t: "log", text: `Export browser set to ${label} (Microsoft Edge is still `
            + `used for one-click sign-in and as a fallback).` }, { t: "state", s: st });
      return { ok: true };
    },
    set_site: async (src, env) => {
      push({ t: "log", text: `Site set to ${src.toUpperCase()} / ${env} (used by the next sign-in or export).` });
      // Simulate the quiet background active-env check: prove Edge one-click +
      // refresh this env's report flags (no modal, no per-combo log line).
      st.device_ok = true;
      st.logins = { ...st.logins, device: { ...st.logins.device, ok: true } };
      st.export_browser = { ...st.export_browser, normal: "Microsoft Edge · one-click", dot: "ok" };
      st.env_access = { ...st.env_access,
        [`${src}-${env}`]: { key: `${src}-${env}`, source: src, environment: env,
          label: `${src.toUpperCase()} / ${env[0].toUpperCase()}${env.slice(1)}`,
          status: "reports_off", checked_at: "now", url: "",
          detail: "Signed in; some report types are greyed out here.",
          reports: { "Highway Log": "greyed", "Intersection Detail": "missing" } } };
      push({ t: "state", s: st }, { t: "matrix_refresh" });
      return { ok: true };
    },
    start_checks: async () => {
      Object.keys(st.checks).forEach((k) => { st.checks[k] = { status: "busy", text: "checking…" }; });
      st.checks_running = true; pushState();
      setTimeout(finishChecks, 1200);
    },
    parse_routes_preview: async (raw) => {
      const toks = raw.split(/[\s,;]+/).filter(Boolean);
      const out = [];
      for (const t of toks) {
        const m = t.match(/^0*(\d+)([a-zA-Z]?)$/);
        const canon = m ? m[1].padStart(3, "0") + (m[2] || "").toUpperCase() : null;
        if (!canon || !ROUTES.includes(canon)) return { ok: false, error: `Unknown route: '${t}'. Routes look like 5, 99, 101 or 101U.` };
        if (!out.includes(canon)) out.push(canon);
      }
      return { ok: true, count: out.length, routes: ROUTES.filter((r) => out.includes(r)) };
    },
    start_export: async (reports, routesText, fast, workers, autoConsolidate) => {
      // Mock keeps runs short: a typed subset caps at 24 routes, "all" at 32.
      const routes = routesText ? ROUTES.slice(0, 24) : ROUTES.slice(0, 32);
      runMockExport(reports, routes, fast, workers, autoConsolidate);
      return { ok: true };
    },
    start_batch_export: async (reports, envs, fast, workers, auto) => {
      runMockBatch(reports, envs, fast, workers, auto);
      return { ok: true };
    },
    retry_failed: async () => {
      const s = st.last_summary;
      if (!s || !s.failed_total) return { error: "There are no failed routes to retry." };
      runMockExport(["ramp_summary"], ROUTES.slice(0, Math.max(2, s.failed_total)), false, 1, false);
      return { ok: true };
    },
    open_run_folder: async () => { push({ t: "log", text: "(mock) opened run folder" }); return { ok: true }; },
    resume_batch: async () => {
      const r = st.batch_resume || { pending: 1, reports: [] };
      st.batch_resume = null;
      const reps = (r.reports && r.reports.length) ? r.reports
        : ["ramp_summary", "ramp_detail", "highway_sequence", "highway_log"];
      const envs = Array.from({ length: r.pending || 1 }, (_, i) => `env-${i + 1}`);
      runMockBatch(reps, envs, false, 1, true);
      return { ok: true };
    },
    discard_batch: async () => { st.batch_resume = null; pushState(); return { ok: true }; },
    report_library_info: async () => ({
      dest: st.batch_dest || "C:\\Tools\\TSMIS Exporter\\output\\All Reports (current)",
      // One row per ENABLED export report — matches the real report_library_info
      // (Intersection is now enabled too, so it appears here).
      reports: [
        { label: "TSAR: Ramp Summary", subdir: "ramp_summary", present: true, mtime: 0, age_seconds: 2 * 3600 },
        { label: "TSAR: Ramp Detail", subdir: "ramp_detail", present: true, mtime: 0, age_seconds: 2 * 3600 },
        { label: "Highway Sequence Listing", subdir: "highway_sequence", present: true, mtime: 0, age_seconds: 3 * 3600 },
        { label: "Highway Log", subdir: "highway_log", present: true, mtime: 0, age_seconds: 6 * 86400 },
        { label: "Highway Log (PDF)", subdir: "highway_log_pdf", present: true, mtime: 0, age_seconds: 6 * 86400 },
        { label: "Intersection Summary", subdir: "intersection_summary", present: false, mtime: 0, age_seconds: null },
        { label: "Intersection Detail", subdir: "intersection_detail", present: false, mtime: 0, age_seconds: null },
      ],
    }),
    matrix_info: async () => mockMatrixSnapshot(st.matrix_baseline || "ssor-prod"),
    set_matrix_report: async (rk, visible) => {
      const hidden = new Set(st.matrix_hidden || []);
      if (visible) hidden.delete(rk); else hidden.add(rk);
      st.matrix_hidden = [...hidden];
      return { ok: true, hidden: st.matrix_hidden };
    },
    // Add all / Remove all for one matrix's report rows. The row keys come from
    // that matrix's own mock snapshot, so this cannot drift from what it draws.
    set_matrix_reports_all: async (which, visible) => {
      const store = {
        everything: ["matrix_info", "matrix_hidden"],
        day: ["day_matrix_info", "day_matrix_hidden"],
        baseline: ["baseline_matrix_info", "baseline_matrix_hidden"],
        pve: ["pve_matrix_info", "pve_matrix_hidden"],
        arcgis: ["arcgis_matrix_info", "arcgis_matrix_hidden"],
        three_way: ["three_way_matrix_info", "three_way_matrix_hidden"],
        three_day: ["three_day_matrix_info", "three_day_matrix_hidden"],
      }[which];
      if (!store) return { error: "Unknown matrix." };
      const snap = await mockApi[store[0]]();
      const keys = (snap.all_rows || []).map((r) => r.key);
      const hidden = new Set(st[store[1]] || []);
      keys.forEach((k) => { if (visible) hidden.delete(k); else hidden.add(k); });
      st[store[1]] = [...hidden];
      return { ok: true, hidden: st[store[1]] };
    },
    set_matrix_row_order: async (keys) => {
      st.matrix_row_order = (keys || []).filter((k) => typeof k === "string");
      return { ok: true, order: st.matrix_row_order };
    },
    set_matrix_env_order: async (keys) => {
      st.matrix_env_order = (keys || []).filter((k) => typeof k === "string");
      return { ok: true, order: st.matrix_env_order };
    },
    set_day_matrix_row_order: async (keys) => {
      st.day_matrix_row_order = (keys || []).filter((k) => typeof k === "string");
      return { ok: true, order: st.day_matrix_row_order };
    },
    set_day_matrix_day_order: async (days) => {
      const cur = st.day_matrix_days || [];
      const clean = (days || []).filter((d) => cur.includes(d));
      st.day_matrix_days = [...clean, ...cur.filter((d) => !clean.includes(d))];
      pushState(); return { ok: true, days: st.day_matrix_days };
    },
    set_matrix_env: async (env, visible) => {
      const hidden = new Set(st.matrix_hidden_envs || []);
      if (visible) hidden.delete(env); else hidden.add(env);
      if (hidden.size >= 6) return { error: "Keep at least one environment on the matrix." };
      st.matrix_hidden_envs = [...hidden];
      return { ok: true, hidden_envs: st.matrix_hidden_envs };
    },
    set_matrix_row_mode: async (rk, mode) => {
      const avail = mockMatrixModes(rk);
      const m = avail.find((x) => x.id === mode);
      if (!m) return { error: "Unknown comparison mode for this report." };
      if (!m.supported) return { error: "That comparison isn't available yet for this report." };
      st.matrix_modes = { ...(st.matrix_modes || {}), [rk]: mode };
      return { ok: true, mode };
    },
    set_all_matrix_modes: async (mode) => {
      if (mode !== "env" && mode !== "tsn") return { error: "Pick Cross-environment or vs TSN." };
      // Mirror gui_api.set_all_matrix_modes: apply to EVERY row that supports the
      // mode (all reports are vs-TSN capable as of v0.17.0) — derived from the
      // snapshot so it can't go stale. "env" clears all rows to cross-environment.
      const next = {};
      if (mode === "tsn") {
        const snap = mockMatrixSnapshot(st.matrix_baseline || "ssor-prod");
        snap.rows.forEach((rk) => {
          const modes = (snap.row_modes || {})[rk] || [];
          if (modes.some((m) => m.id === "tsn" && m.supported)) next[rk] = "tsn";
        });
      }
      st.matrix_modes = next;
      return { ok: true, mode };
    },
    set_matrix_tsn_file: async (subdir, path) => {
      st.matrix_tsn_files = { ...(st.matrix_tsn_files || {}) };
      if (path) st.matrix_tsn_files[subdir] = path; else delete st.matrix_tsn_files[subdir];
      return { ok: true };
    },
    pick_matrix_tsn_file: async (subdir) => {
      st.matrix_tsn_files = { ...(st.matrix_tsn_files || {}), [subdir]: "C:\\Users\\you\\Desktop\\tsn_highway_log.xlsx" };
      push({ t: "log", text: `(mock) picked TSN file for ${subdir}` });
      return { ok: true, path: st.matrix_tsn_files[subdir] };
    },
    consolidate_matrix_tsn: async (subdir) => {
      st.mock_tsn_pdfs = false;               // pretend the PDFs are now consolidated
      return mockEnqueue("tsn_consolidate", "consolidate",
                         "Consolidate TSN Highway Log PDFs", { total: 1 });
    },
    set_matrix_baseline: async (b) => {
      st.matrix_baseline = b;
      push({ t: "log", text: `Matrix baseline set to ${b}.` });
      pushState();
      return { baseline: b, recompute_pending: 5 };
    },
    set_matrix_fast: async (on) => {
      st.matrix_fast = { on: !!on, workers: st.matrix_fast.workers || 3 };
      push({ t: "log", text: `Matrix fast mode ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    set_matrix_preview_only: async (on) => {
      st.matrix_preview_only = !!on;
      push({ t: "log", text: `Matrix counts-only mode ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    set_matrix_formulas: async (on) => {
      st.matrix_formulas = !!on;
      push({ t: "log", text: `Matrix live-formulas workbook ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    set_day_matrix_formulas: async (on) => {
      st.day_matrix_formulas = !!on;
      push({ t: "log", text: `By-day live-formulas workbook ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    set_matrix_lite: async (which, on) => {
      const key = { everything: "matrix_lite", day: "day_matrix_lite",
                    baseline: "baseline_matrix_lite", pve: "pve_matrix_lite",
                    arcgis: "arcgis_matrix_lite" }[which];
      if (!key) return { error: "Unknown matrix." };
      st[key] = !!on;
      push({ t: "log", text: `(mock) ${which} lite copy ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    set_evidence_images: async (on) => {
      st.evidence = { ...st.evidence, on: !!on };
      push({ t: "log", text: `Evidence images ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    set_evidence_examples: async (n) => {
      const v = Math.max(1, Math.min(10, n | 0 || 2));
      st.evidence = { ...st.evidence, examples: v };
      push({ t: "log", text: `Evidence images: ${v} example(s) per column.` });
      pushState();
      return { ok: true, examples: v };
    },
    set_evidence_layout: async (layout) => {
      const v = ["pair", "stacked", "both"].includes(layout) ? layout : "pair";
      st.evidence = { ...st.evidence, layout: v };
      const label = { pair: "side-by-side", stacked: "stacked", both: "both layouts" }[v];
      push({ t: "log", text: `Evidence images: ${label}.` });
      pushState();
      return { ok: true, layout: v };
    },
    refresh_cell_export: async (rk, env) =>
      mockEnqueue("export", "cell", `Re-export ${rk} — ${env}`, { fast: st.matrix_fast.on }),
    refresh_row_export: async (rk) =>
      mockEnqueue("export", "row", `Re-export ${rk} — all environments`, { fast: st.matrix_fast.on }),
    refresh_column_export: async (env) =>
      mockEnqueue("export", "column", `Re-export all reports — ${env}`, { fast: st.matrix_fast.on }),
    refresh_cell_comparison: async (rk, env) =>
      mockEnqueue("compare", "cell", `Rebuild ${rk} — ${env}`, { total: 1 }),
    matrix_evidence_cell: async (rk, env) =>
      mockEnqueue("evidence", "cell", `Evidence images ${rk} — ${env}`, { total: 1 }),
    recompute_matrix: async (scope, row, env) => {
      const n = row ? 5 : env ? 4 : scope === "all" ? 18 : 6;
      const label = row ? `Rebuild ${row} — all environments`
        : env ? `Rebuild all reports — ${env}`
        : scope === "all" ? "Rebuild all comparisons" : "Refresh stale comparisons";
      return mockEnqueue("compare", row ? "row" : env ? "column" : scope, label, { total: n });
    },
    matrix_queue_remove: async (id) => {
      st.matrix_queue = (st.matrix_queue || []).filter((j) => j.id !== id);
      pushState(); return { ok: true, removed: true };
    },
    matrix_queue_move: async (id, dir) => {
      const q = [...(st.matrix_queue || [])];
      const i = q.findIndex((j) => j.id === id);
      const s = dir === "up" ? i - 1 : i + 1;
      if (i >= 0 && s >= 0 && s < q.length) { [q[i], q[s]] = [q[s], q[i]]; st.matrix_queue = q; pushState(); }
      return { ok: true, moved: i >= 0 };
    },
    matrix_queue_clear: async () => {
      const n = (st.matrix_queue || []).length;
      st.matrix_queue = [];
      if (n) push({ t: "log", text: `Cleared ${n} queued matrix job(s).` });
      pushState(); return { ok: true, cleared: n };
    },
    matrix_stop_all: async () => {
      const n = (st.matrix_queue || []).length;
      st.matrix_queue = [];
      const running = st.task === "matrix";
      if (n || running) push({ t: "log", text: `Stopping matrix work — cleared ${n} queued.` });
      pushState(); return { ok: true, cleared: n, cancelling: running };
    },
    open_cell_comparison: async (rk, env) => {
      push({ t: "log", text: `(mock) open comparison workbook: ${env}_${rk}.xlsx` });
      return { ok: true };
    },
    open_cell_evidence: async (rk, env) => {
      push({ t: "log", text: `(mock) open evidence workbook: ${env}_${rk} (evidence).xlsx` });
      return { ok: true };
    },
    open_comparisons_folder: async () => {
      push({ t: "log", text: "(mock) open comparisons folder" });
      return { ok: true };
    },
    // ---- Compare-tab "TSN by day" matrix (shares the queue) ----
    day_matrix_info: async () => mockDayMatrixSnapshot(),
    set_day_matrix_source: async (s) => {
      st.day_matrix_source = s; st.day_matrix_days = [];
      pushState(); return { ok: true, source: s };
    },
    add_day_matrix_day: async (d) => {
      const avail = [MOCK_TODAY, ...mockAvail(st.day_matrix_source)];   // today: always addable
      if (avail.indexOf(d) < 0) return { error: "That day has no Highway Log export for this source." };
      if ((st.day_matrix_days || []).indexOf(d) < 0) st.day_matrix_days = [...(st.day_matrix_days || []), d];
      pushState(); return { ok: true, days: st.day_matrix_days };
    },
    remove_day_matrix_day: async (d) => {
      st.day_matrix_days = (st.day_matrix_days || []).filter((x) => x !== d);
      pushState(); return { ok: true, days: st.day_matrix_days };
    },
    set_day_matrix_report: async (rk, visible) => {
      const hidden = new Set(st.day_matrix_hidden || []);
      if (visible) hidden.delete(rk); else hidden.add(rk);
      st.day_matrix_hidden = [...hidden];
      return { ok: true, hidden: st.day_matrix_hidden };
    },
    build_day_cell: async (rk, d) =>
      mockEnqueue("compare", "cell", `Rebuild ${rk} — ${d} vs TSN`, { total: 1 }),
    day_matrix_evidence_cell: async (rk, d) =>
      mockEnqueue("evidence", "cell", `Evidence images ${rk} — ${d}`,
                  { which: "day", total: 1 }),
    rebuild_day_matrix: async (scope, row, date) => {
      if (!(st.day_matrix_days || []).length) return { ok: true, nothing: true };
      const n = row ? (st.day_matrix_days || []).length : date ? 2 : 4;
      const label = row ? `Rebuild ${row} — all days vs TSN`
        : date ? `Rebuild all reports — ${date} vs TSN`
        : scope === "all" ? "Rebuild all by-day comparisons" : "Refresh stale by-day comparisons";
      return mockEnqueue("compare", row ? "row" : date ? "column" : scope, label, { total: n });
    },
    open_day_cell_comparison: async (rk, d) => {
      push({ t: "log", text: `(mock) open by-day comparison: ${d} ${rk}_vs_tsn.xlsx` });
      return { ok: true };
    },
    open_day_cell_evidence: async (rk, d) => {
      push({ t: "log", text: `(mock) open by-day evidence: ${d} ${rk}_vs_tsn (evidence).xlsx` });
      return { ok: true };
    },
    export_day_column: async () => {
      if ((st.day_matrix_days || []).indexOf(MOCK_TODAY) < 0)
        st.day_matrix_days = [...(st.day_matrix_days || []), MOCK_TODAY];
      return mockEnqueue("export", "column", `Export all reports — ${MOCK_TODAY}`,
                         { which: "day", total: 7, fast: !!(st.matrix_fast || {}).on });
    },
    export_day_row: async (rk) => {
      if ((st.day_matrix_days || []).indexOf(MOCK_TODAY) < 0)
        st.day_matrix_days = [...(st.day_matrix_days || []), MOCK_TODAY];
      return mockEnqueue("export", "row", `Export ${rk} — ${MOCK_TODAY}`,
                         { which: "day", total: 1, fast: !!(st.matrix_fast || {}).on });
    },
    export_day_cell: async (rk, d) => {
      if (d !== MOCK_TODAY) return { error: "Only today's column can be exported." };
      if ((st.day_matrix_days || []).indexOf(MOCK_TODAY) < 0)
        st.day_matrix_days = [...(st.day_matrix_days || []), MOCK_TODAY];
      return mockEnqueue("export", "cell", `Export ${rk} — ${d}`,
                         { which: "day", total: 1, fast: !!(st.matrix_fast || {}).on });
    },
    open_day_comparisons_folder: async () => {
      push({ t: "log", text: "(mock) open by-day comparisons folder" });
      return { ok: true };
    },
    // ---- Compare-tab "vs Baseline" matrix (v0.26.0; shares the queue) ----
    baseline_matrix_info: async () => mockBaselineMatrixSnapshot(),
    set_baseline_matrix_source: async (s) => {
      st.baseline_matrix_source = s; st.baseline_matrix_days = [];
      st.baseline_matrix_baseline = "";
      pushState(); return { ok: true, source: s };
    },
    set_baseline_matrix_baseline: async (b) => {
      b = b || "";
      if (b && !mockBaselineOptions(st.baseline_matrix_source || "ssor-prod dev-site")
            .some((o) => o.id === b))
        return { error: "That baseline has no exports for this source." };
      st.baseline_matrix_baseline = b;
      if (b) push({ t: "log", text: `vs-Baseline matrix baseline set to ${b}.` });
      pushState(); return { ok: true, baseline: b };
    },
    add_baseline_matrix_day: async (d) => {
      const avail = mockAvail(st.baseline_matrix_source);
      if (avail.indexOf(d) < 0) return { error: "That day has no export for this source." };
      if ((st.baseline_matrix_days || []).indexOf(d) < 0)
        st.baseline_matrix_days = [...(st.baseline_matrix_days || []), d];
      pushState(); return { ok: true, days: st.baseline_matrix_days };
    },
    remove_baseline_matrix_day: async (d) => {
      st.baseline_matrix_days = (st.baseline_matrix_days || []).filter((x) => x !== d);
      pushState(); return { ok: true, days: st.baseline_matrix_days };
    },
    set_baseline_matrix_report: async (rk, visible) => {
      const hidden = new Set(st.baseline_matrix_hidden || []);
      if (visible) hidden.delete(rk); else hidden.add(rk);
      st.baseline_matrix_hidden = [...hidden];
      return { ok: true, hidden: st.baseline_matrix_hidden };
    },
    set_baseline_matrix_row_order: async (keys) => {
      st.baseline_matrix_row_order = keys || [];
      pushState(); return { ok: true, order: st.baseline_matrix_row_order };
    },
    set_baseline_matrix_day_order: async (days) => {
      const cur = st.baseline_matrix_days || [];
      const clean = (days || []).filter((d) => cur.includes(d));
      st.baseline_matrix_days = [...clean, ...cur.filter((d) => !clean.includes(d))];
      pushState(); return { ok: true, days: st.baseline_matrix_days };
    },
    set_baseline_matrix_formulas: async (on) => {
      st.baseline_matrix_formulas = !!on;
      push({ t: "log", text: `vs-Baseline live-formulas workbook ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    build_baseline_matrix_cell: async (rk, d) =>
      mockEnqueue("compare", "cell", `Rebuild ${rk} — ${d} vs baseline`,
                  { which: "baseline", total: 1 }),
    rebuild_baseline_matrix: async (scope, row, date) => {
      if (!st.baseline_matrix_baseline) return { error: "Pick a baseline first." };
      if (!(st.baseline_matrix_days || []).length) return { ok: true, nothing: true };
      const n = row ? (st.baseline_matrix_days || []).length : date ? 2 : 4;
      const label = row ? `Rebuild ${row} — all days vs baseline`
        : date ? `Rebuild all reports — ${date} vs baseline`
        : scope === "all" ? "Rebuild all vs-baseline comparisons"
          : "Refresh stale vs-baseline comparisons";
      return mockEnqueue("compare", row ? "row" : date ? "column" : scope, label,
                         { which: "baseline", total: n });
    },
    open_baseline_cell_comparison: async (rk, d) => {
      push({ t: "log", text: `(mock) open vs-baseline comparison: ${d} ${rk}.xlsx` });
      return { ok: true };
    },
    baseline_matrix_evidence_cell: async (rk, d) =>
      mockEnqueue("evidence", "cell", `Evidence images ${rk} — ${d} vs baseline`,
                  { which: "baseline", total: 1 }),
    open_baseline_cell_evidence: async (rk, d) => {
      push({ t: "log", text: `(mock) open vs-baseline evidence: ${d} ${rk} (evidence).xlsx` });
      return { ok: true };
    },
    open_baseline_comparisons_folder: async () => {
      push({ t: "log", text: "(mock) open vs-baseline comparisons folder" });
      return { ok: true };
    },
    // M2-B — the PDF-vs-Excel matrix.
    pve_matrix_info: async () => mockPveMatrixSnapshot(),
    set_pve_matrix_source: async (s) => {
      st.pve_matrix_source = s; st.pve_matrix_days = [];
      pushState(); return { ok: true, source: s };
    },
    add_pve_matrix_day: async (d) => {
      const avail = mockAvail(st.pve_matrix_source);
      if (avail.indexOf(d) < 0) return { error: "That day has no export for this source." };
      if ((st.pve_matrix_days || []).indexOf(d) < 0)
        st.pve_matrix_days = [...(st.pve_matrix_days || []), d];
      pushState(); return { ok: true, days: st.pve_matrix_days };
    },
    remove_pve_matrix_day: async (d) => {
      st.pve_matrix_days = (st.pve_matrix_days || []).filter((x) => x !== d);
      pushState(); return { ok: true, days: st.pve_matrix_days };
    },
    set_pve_matrix_report: async (rk, visible) => {
      const hidden = new Set(st.pve_matrix_hidden || []);
      if (visible) hidden.delete(rk); else hidden.add(rk);
      st.pve_matrix_hidden = [...hidden];
      return { ok: true, hidden: st.pve_matrix_hidden };
    },
    set_pve_matrix_row_order: async (keys) => {
      st.pve_matrix_row_order = keys || [];
      pushState(); return { ok: true, order: st.pve_matrix_row_order };
    },
    set_pve_matrix_day_order: async (days) => {
      const cur = st.pve_matrix_days || [];
      const clean = (days || []).filter((d) => cur.includes(d));
      st.pve_matrix_days = [...clean, ...cur.filter((d) => !clean.includes(d))];
      pushState(); return { ok: true, days: st.pve_matrix_days };
    },
    set_pve_matrix_formulas: async (on) => {
      st.pve_matrix_formulas = !!on;
      push({ t: "log", text: `PDF-vs-Excel live-formulas workbook ${on ? "on" : "off"}.` });
      pushState(); return { ok: true, on: !!on };
    },
    build_pve_cell: async (rk, d) =>
      mockEnqueue("compare", "cell", `Rebuild ${rk} — ${d} PDF vs Excel`,
                  { which: "pdf_vs_excel", total: 1 }),
    rebuild_pve_matrix: async (scope, row, date) => {
      if (!(st.pve_matrix_days || []).length) return { ok: true, nothing: true };
      const n = row ? (st.pve_matrix_days || []).length : date ? 2 : 4;
      const label = row ? `Rebuild ${row} — all days PDF vs Excel`
        : date ? `Rebuild all reports — ${date} PDF vs Excel`
        : scope === "all" ? "Rebuild all PDF-vs-Excel comparisons"
          : "Refresh stale PDF-vs-Excel comparisons";
      return mockEnqueue("compare", row ? "row" : date ? "column" : scope, label,
                         { which: "pdf_vs_excel", total: n });
    },
    open_pve_cell_comparison: async (rk, d) => {
      push({ t: "log", text: `(mock) open PDF-vs-Excel comparison: ${d} ${rk}.xlsx` });
      return { ok: true };
    },
    open_pve_comparisons_folder: async () => {
      push({ t: "log", text: "(mock) open PDF-vs-Excel comparisons folder" });
      return { ok: true };
    },
    pick_batch_dest: async () => {
      st.batch_dest = "C:\\Users\\you\\Desktop\\All Reports";
      pushState(); return { dest: st.batch_dest };
    },
    skip_route: async () => push({ t: "log", text: "Skip requested — will move on once the current wait ends." }),
    cancel_run: async () => {
      push({ t: "log", text: "Cancel requested…" });
      setTimeout(() => {
        if (timer) { clearInterval(timer); timer = null; }
        push({ t: "log", text: "Cancelled." }, { t: "run_ended" });
        st.task = null; st.fast_run = false;
        if (st.batch) {
          st.batch_resume = { reports: [], total: st.batch.total,
                              pending: Math.max(1, st.batch.total - st.batch.done) };
          st.batch = null;
        }
        st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Idle";
        pushState();
      }, 700);
    },
    check_saved_signin: async () => {
      st.logins.checking = "file";
      pushState();
      setTimeout(() => {
        st.logins.checking = null;
        if (st.authed) st.logins.file.result = "ok";
        pushState();
      }, 800);
      return { ok: true };
    },
    retry_edge_signin: async () => {
      st.logins.checking = "device";
      pushState();
      push({ t: "log", text: "Retrying Edge sign-in…" });
      setTimeout(() => {
        st.logins.checking = null; st.device_ok = true;
        st.logins = { ...st.logins, device: { ok: true, primed: true, reason: null } };
        pushState();
        push({ t: "log", text: "Background sign-in check finished." });
      }, 800);
      return { ok: true };
    },
    start_login: async () => {
      st.task = "login"; st.login_phase = "starting";
      st.auth_dot = "busy"; st.auth_text = "Signing in…";
      pushState();
      push({ t: "log", text: "Starting sign-in…" });
      setTimeout(() => {
        st.login_phase = "open";
        st.auth_text = "Waiting — finish sign-in in the browser";
        pushState();
        push({ t: "log", text: "Browser opened. Complete sign-in (SSO + MFA), then click ‘I've signed in’." });
      }, 900);
    },
    finish_login: async () => {
      st.login_phase = "saving"; st.auth_text = "Saving session…";
      pushState();
      setTimeout(() => {
        st.task = null; st.login_phase = null;
        st.authed = true; st.login_label = "Sign in again";
        st.auth_dot = "ok"; st.auth_text = "Session ready";
        st.logins.file = { valid: true, status: "saved", result: "ok", age_h: 0.1 };
        pushState();
        push({ t: "log", text: "Session saved." });
      }, 1100);
    },
    cancel_login: async () => {
      st.login_phase = "cancelling"; pushState();
      setTimeout(() => {
        st.task = null; st.login_phase = null;
        st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Idle";
        pushState();
        push({ t: "log", text: "Cancelled." });
      }, 600);
    },
    consolidate_info: async (key, day) => {
      // Only "cons:tsn_highway_log" reads from a dropped-in input folder (those
      // district PDFs come from outside the app) — so it carries an input_note and
      // the day picker is hidden. The others read this app's own exports, day-aware
      // like the Excel one. Keyed by the stable consolidation-op key now (P3).
      const dropped = {
        "cons:tsn_highway_log": {
          note: "Drop the TSN district Highway Log PDFs into the input folder first.",
          dir: "C:\\Tools\\TSMIS Exporter\\input\\tsn_highway_log",
          out: "tsn_highway_log_consolidated.xlsx" },
      }[key];
      if (dropped) return {
        dest_dir: "C:\\Tools\\TSMIS Exporter\\output",
        out_path: "C:\\Tools\\TSMIS Exporter\\output\\" + dropped.out,
        exists: false,
        input_note: dropped.note,
        input_dir: dropped.dir,
      };
      // Days where THIS report was actually exported (mirrors the real
      // list_output_days_for_report filter) — varied per report so the preview
      // shows the picker narrowing as the report selection changes.
      const daysFor = {
        "cons:ramp_summary": st.days,
        "cons:intersection_detail": st.days.slice(0, 2),
      }[key] || st.days.slice(0, 3);
      return {
        dest_dir: `C:\\Tools\\TSMIS Exporter\\output\\${day || "(legacy)"}\\consolidated`,
        out_path: `C:\\Tools\\TSMIS Exporter\\output\\${day || "(legacy)"}\\consolidated\\${consByKey(key).label.replace(/[:\s]+/g, "_")}.xlsx`,
        exists: key === "cons:ramp_summary" && day === "2026-06-10",
        days: daysFor,
      };
    },
    open_consolidate_input: async () => push({ t: "log", text: "(mock) would open the input folder" }),
    pick_compare_file: async (side) => ({
      path: side === "TSMIS"
        ? "C:\\Users\\you\\Downloads\\tsmis_highway_log_route 1.xlsx"
        : "C:\\Users\\you\\Downloads\\tsn_highway_log_route 1.xlsx",
    }),
    pick_compare_folder: async () => ({
      path: "D:\\Archive\\2026-05-02 ssor-prod",
    }),
    start_compare_env: async (_key, dirA, dirB, wantFormulas, wantValues,
                              _confirmed = false) => {
      if (!wantFormulas && !wantValues) {
        return { error: "Tick at least one output (values and/or live formulas)." };
      }
      if (wantFormulas && wantValues && !_confirmed) {
        const token = `mock-compare-${Date.now()}-${Math.random()}`;
        const path = "C:\\Tools\\TSMIS Exporter\\output\\Environment Comparison (values).xlsx";
        mockCompareOverwrite = {
          token,
          launch: () => mockApi.start_compare_env(
            _key, dirA, dirB, wantFormulas, wantValues, true),
        };
        return {
          confirm_required: true, confirm_token: token, path,
          message: `The automatically created values workbook already exists:\n\n${path}\n\nOverwrite this exact file? The formulas workbook remains the file selected in the Save dialog.`,
        };
      }
      st.task = "compare";
      st.auth_dot = "busy"; st.auth_text = "Comparing…";
      pushState();
      push({ t: "log", text: `Starting comparison: ${dirA} vs ${dirB}` },
           { t: "run_started", mode: "consolidate", label: "Comparing — environments…" });
      setTimeout(() => {
        const match = Math.random() < 0.5;   // exercise both verdict paths
        if (match) {
          push({ t: "log", text: "SSOR-PROD rows: 48,112   ARS-PROD rows: 48,112   union: 48,112 locations across 280 routes" },
               { t: "log", text: "✓ EVERYTHING MATCHES — all 48,112 locations are identical in both environments." },
               { t: "run_ended" },
               { t: "modal", kind: "info", title: "Everything matches",
                 message: "✓ EVERYTHING MATCHES — all 48,112 locations are identical in both environments.\n\nThe saved workbook has the full breakdown and self-checks." });
        } else {
          push({ t: "log", text: "SSOR-PROD rows: 48,112   ARS-PROD rows: 48,090   union: 48,201 locations across 280 routes" },
               { t: "log", text: "✗ DIFFERENCES FOUND — 1,204 differing cell(s) on 312 matched row(s); 89 row(s) only in SSOR-PROD, 22 only in ARS-PROD." },
               { t: "log", text: "Routes only in SSOR-PROD (missing from ARS-PROD) (1): 254" },
               { t: "run_ended" },
               { t: "modal", kind: "warning", title: "Differences found",
                 message: "✗ DIFFERENCES FOUND — 1,204 differing cell(s) on 312 matched row(s).\n\nOpen the saved workbook for the cell-by-cell breakdown (Summary → Comparison → Only-in sheets)." });
        }
        st.task = null;
        st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 2400);
      return { ok: true };
    },
    start_compare: async (_key, _t, _n, wantFormulas, wantValues,
                          _confirmed = false) => {
      if (!wantFormulas && !wantValues) {
        return { error: "Tick at least one output (values and/or live formulas)." };
      }
      if (wantFormulas && wantValues && !_confirmed) {
        const token = `mock-compare-${Date.now()}-${Math.random()}`;
        const path = "C:\\Users\\you\\Downloads\\TSMIS_vs_TSN_Route1_Comparison (values).xlsx";
        mockCompareOverwrite = {
          token,
          launch: () => mockApi.start_compare(
            _key, _t, _n, wantFormulas, wantValues, true),
        };
        return {
          confirm_required: true, confirm_token: token, path,
          message: `The automatically created values workbook already exists:\n\n${path}\n\nOverwrite this exact file? The formulas workbook remains the file selected in the Save dialog.`,
        };
      }
      const kinds = wantFormulas && wantValues ? "values + live formulas"
        : wantFormulas ? "live formulas" : "values";
      st.task = "compare";
      st.auth_dot = "busy"; st.auth_text = "Comparing Highway Logs…";
      pushState();
      push({ t: "log", text: `Starting comparison: TSMIS vs TSN Highway Log (${kinds})` },
           { t: "run_started", mode: "consolidate", label: "Comparing Highway Logs…" });
      setTimeout(() => {
        push({ t: "log", text: "TSMIS rows: 317   TSN rows: 368   union: 386 locations" },
             { t: "log", text: "Matched rows with differences: 221 (971 differing cells); 78 fully identical" },
             { t: "log", text: "Routes only in TSMIS (missing from TSN) (2): 254, 259" });
        if (wantFormulas) push({ t: "log", text: "Live-formulas file: TSMIS_vs_TSN_Route1_Comparison.xlsx" });
        if (wantValues) push({ t: "log", text: "Values file: TSMIS_vs_TSN_Route1_Comparison" + (wantFormulas ? " (values)" : "") + ".xlsx" });
        push({ t: "run_ended" });
        st.task = null;
        st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 2400);
      return { ok: true };
    },
    confirm_compare_overwrite: async (confirmToken, accepted) => {
      const pending = mockCompareOverwrite;
      if (!pending || confirmToken !== pending.token) {
        return { error: "That comparison confirmation is no longer valid. Start the comparison again." };
      }
      mockCompareOverwrite = null;
      if (accepted !== true) return { cancelled: true };
      return pending.launch();
    },
    decline_overwrite: async () => push({ t: "log", text: "Consolidation cancelled (kept existing file)." }),
    start_consolidate: async (key, day) => {
      st.task = "consolidate";
      st.auth_dot = "busy"; st.auth_text = `Consolidating ${consByKey(key).label}…`;
      pushState();
      push({ t: "log", text: `Starting consolidation: ${consByKey(key).label}` + (day ? `   ·   ${day}` : "") },
           { t: "run_started", mode: "consolidate", label: `Consolidating ${consByKey(key).label}…` });
      setTimeout(() => {
        push({ t: "log", text: `Consolidated 31 file(s) -> Output: consolidated\\workbook.xlsx` }, { t: "run_ended" });
        st.task = null;
        st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 2600);
      return { ok: true };
    },
    save_run_report: async () => {
      push({ t: "log", text: "Run report saved: C:\\Users\\you\\Desktop\\run_report.csv" });
      return { saved: true };
    },
    // ---- the ArcGIS tab: "Reports vs layers" MATRIX + library (2026-09-02) ----
    // ONE layer build per report; each build records the drop it came from.
    // The preview shows the three build states the row headers render: Highway
    // Detail built from an OLDER drop (stale — rebuild), Intersection Detail not
    // built, Clean Road Highway built from the current drop but with no
    // comparison yet (no consolidator for the site's export).
    arcgis_matrix_info: async () => mockAgMatrixSnapshot(),
    set_arcgis_matrix_source: async (s) => {
      st.arcgis_matrix_source = s; st.arcgis_matrix_days = [];
      pushState(); return { ok: true, source: s };
    },
    add_arcgis_matrix_day: async (d) => {
      const avail = mockAvail(st.arcgis_matrix_source);
      if (avail.indexOf(d) < 0) return { error: "That day has no export for this source." };
      if ((st.arcgis_matrix_days || []).indexOf(d) < 0)
        st.arcgis_matrix_days = [...(st.arcgis_matrix_days || []), d];
      pushState(); return { ok: true, days: st.arcgis_matrix_days };
    },
    remove_arcgis_matrix_day: async (d) => {
      st.arcgis_matrix_days = (st.arcgis_matrix_days || []).filter((x) => x !== d);
      pushState(); return { ok: true, days: st.arcgis_matrix_days };
    },
    set_arcgis_matrix_report: async (rk, visible) => {
      const hidden = new Set(st.arcgis_matrix_hidden || []);
      if (visible) hidden.delete(rk); else hidden.add(rk);
      st.arcgis_matrix_hidden = [...hidden];
      return { ok: true, hidden: st.arcgis_matrix_hidden };
    },
    set_arcgis_matrix_row_order: async (keys) => {
      st.arcgis_matrix_row_order = keys || [];
      pushState(); return { ok: true, order: st.arcgis_matrix_row_order };
    },
    set_arcgis_matrix_day_order: async (days) => {
      const cur = st.arcgis_matrix_days || [];
      const clean = (days || []).filter((d) => cur.includes(d));
      st.arcgis_matrix_days = [...clean, ...cur.filter((d) => !clean.includes(d))];
      pushState(); return { ok: true, days: st.arcgis_matrix_days };
    },
    set_arcgis_matrix_formulas: async (on) => {
      st.arcgis_matrix_formulas = !!on;
      push({ t: "log", text: `Reports-vs-ArcGIS live-formulas workbook ${on ? "on" : "off"}.` });
      pushState(); return { ok: true, on: !!on };
    },
    build_arcgis_matrix_cell: async (rk, d) => {
      const row = MOCK_AG_ROWS.find((x) => x.key === rk);
      const b = row ? mockAgBuilds[row.family] : null;
      if (!row || !row.supported) return { error: "That comparison isn't available yet for this report." };
      if (!b.built) return { error: "this report's ArcGIS build isn't there yet — build it on ArcGIS ▸ ArcGIS reports" };
      return mockEnqueue("compare", "cell", `Rebuild ${mockAgLabel(rk)} — ${d} vs ArcGIS`,
                         { which: "arcgis", total: 1 });
    },
    rebuild_arcgis_matrix: async (scope, row, date) => {
      if (!(st.arcgis_matrix_days || []).length) return { ok: true, nothing: true };
      const n = row ? (st.arcgis_matrix_days || []).length : date ? 2 : 3;
      const label = row ? `Rebuild ${mockAgLabel(row)} — all days vs ArcGIS`
        : date ? `Rebuild all reports — ${date} vs ArcGIS`
        : scope === "all" ? "Rebuild all Reports-vs-ArcGIS comparisons"
          : "Refresh stale Reports-vs-ArcGIS comparisons";
      return mockEnqueue("compare", row ? "row" : date ? "column" : scope, label,
                         { which: "arcgis", total: n });
    },
    // ---- the ArcGIS tab: ArcGIS reports (v0.47.0) ----
    arcgis_reports_info: async () => mockAgReportsInfo(),
    refresh_arcgis_reports: async (keys, asof) => {
      const able = MOCK_AG_FAMILIES.filter(([, , , b]) => b).map(([k]) => k);
      keys = keys || [];
      const bad = keys.filter((k) => !able.includes(k));
      if (bad.length) return { error: `${bad.map(mockAgLabel).join(", ")} cannot be built from the layers yet.` };
      const rows = keys.length ? able.filter((k) => keys.includes(k)) : able;
      const label = (rows.length === 1 ? `Refresh the ${mockAgLabel(rows[0])} ArcGIS report`
        : keys.length ? `Refresh ${rows.length} ArcGIS reports` : "Refresh every ArcGIS report")
        + (asof ? ` as of ${asof}` : "");
      return mockEnqueue("arcgis_build", "cell", label,
                         { which: "arcgis", total: rows.length, rows, asof: asof || null });
    },
    build_arcgis_report: async (rk, asof) => {
      const fam = mockAgFamily(rk);
      if (!fam) return { error: "Unknown report." };
      return api.refresh_arcgis_reports([fam], asof);
    },
    open_arcgis_report: async (rk) => {
      const b = mockAgBuilds[mockAgFamily(rk)];
      if (!b || !b.built) return { error: "This report hasn't been built from the layers yet — refresh it on ArcGIS ▸ ArcGIS reports." };
      push({ t: "log", text: `(mock) open ${b.path}` });
      return { ok: true };
    },
    open_arcgis_cell_comparison: async (rk, d) => {
      push({ t: "log", text: `(mock) open Reports-vs-ArcGIS comparison: ${rk}_vs_layers ${d}.xlsx` });
      return { ok: true };
    },
    open_arcgis_comparisons_folder: async () => {
      push({ t: "log", text: "(mock) open Reports-vs-ArcGIS comparisons folder" });
      return { ok: true };
    },
    // ---- the ArcGIS tab: Three-way matrix (v0.51.0) ----
    three_way_matrix_info: async () => mockTwSnapshot(),
    set_three_way_matrix_source: async (s) => {
      st.three_way_matrix_source = s; st.three_way_matrix_days = [];
      pushState(); return { ok: true, source: s };
    },
    add_three_way_matrix_day: async (d) => {
      const avail = mockAvail(st.three_way_matrix_source || "ssor-prod dev-site");
      if (avail.indexOf(d) < 0) return { error: "That day has no export for this source." };
      if ((st.three_way_matrix_days || []).indexOf(d) < 0)
        st.three_way_matrix_days = [...(st.three_way_matrix_days || []), d];
      pushState(); return { ok: true, days: st.three_way_matrix_days };
    },
    remove_three_way_matrix_day: async (d) => {
      st.three_way_matrix_days = (st.three_way_matrix_days || []).filter((x) => x !== d);
      pushState(); return { ok: true, days: st.three_way_matrix_days };
    },
    set_three_way_matrix_report: async (rk, visible) => {
      const hidden = new Set(st.three_way_matrix_hidden || []);
      if (visible) hidden.delete(rk); else hidden.add(rk);
      st.three_way_matrix_hidden = [...hidden];
      return { ok: true, hidden: st.three_way_matrix_hidden };
    },
    set_three_way_matrix_row_order: async (keys) => {
      st.three_way_matrix_row_order = keys || [];
      pushState(); return { ok: true, order: st.three_way_matrix_row_order };
    },
    set_three_way_matrix_day_order: async (days) => {
      const cur = st.three_way_matrix_days || [];
      const clean = (days || []).filter((d) => cur.includes(d));
      st.three_way_matrix_days = [...clean, ...cur.filter((d) => !clean.includes(d))];
      pushState(); return { ok: true, days: st.three_way_matrix_days };
    },
    build_three_way_matrix_cell: async (rk, d) =>
      mockEnqueue("compare", "cell", `Three-way ${mockAgLabel(rk)} — ${d}`,
                  { which: "three_way", total: 1 }),
    rebuild_three_way_matrix: async (scope, row, date) => {
      if (!(st.three_way_matrix_days || []).length) return { ok: true, nothing: true };
      const n = row ? (st.three_way_matrix_days || []).length : date ? 6 : 6;
      const label = row ? `Three-way ${mockAgLabel(row)} — all days`
        : date ? `Three-way all reports — ${date}`
        : scope === "all" ? "Rebuild all three-way comparisons"
          : "Refresh stale three-way comparisons";
      return mockEnqueue("compare", row ? "row" : date ? "column" : scope, label,
                         { which: "three_way", total: n });
    },
    open_three_way_cell_comparison: async (rk, d) => {
      push({ t: "log", text: `(mock) open three-way workbook: ${rk}_three_way ${d}.xlsx` });
      return { ok: true };
    },
    open_three_way_comparisons_folder: async () => {
      push({ t: "log", text: "(mock) open the three-way comparisons folder" });
      return { ok: true };
    },
    // ---- the Compare tab: Three Days matrix (v0.52.0) ----
    three_day_matrix_info: async () => mockTdSnapshot(),
    set_three_day_matrix_formulas: async (on) => {
      st.three_day_matrix_formulas = !!on;
      push({ t: "log", text: `Three Days live-formulas workbook ${on ? "on" : "off"}.` });
      pushState();
      return { ok: true, on: !!on };
    },
    set_three_day_matrix_source: async (s) => {
      st.three_day_matrix_source = s;
      const avail = mockAvail(s);
      st.three_day_matrix_sets = (st.three_day_matrix_sets || [])
        .filter((sid) => sid.split("_").every((d) => avail.indexOf(d) >= 0));
      pushState(); return { ok: true, source: s, sets: st.three_day_matrix_sets };
    },
    add_three_day_matrix_set: async (a, b, c) => {
      const days = [...new Set([a, b, c].filter(Boolean))].sort();
      if (days.length !== 3) return { error: "Pick three different days." };
      const avail = mockAvail(st.three_day_matrix_source || "ssor-prod dev-site");
      const missing = days.filter((d) => avail.indexOf(d) < 0);
      if (missing.length)
        return { error: `${missing.join(", ")} has no export for this source (only exported days can be compared).` };
      const sid = days.join("_");
      if ((st.three_day_matrix_sets || []).indexOf(sid) < 0)
        st.three_day_matrix_sets = [...(st.three_day_matrix_sets || []), sid];
      pushState(); return { ok: true, set: sid, sets: st.three_day_matrix_sets };
    },
    remove_three_day_matrix_set: async (sid) => {
      st.three_day_matrix_sets = (st.three_day_matrix_sets || []).filter((x) => x !== sid);
      pushState(); return { ok: true, sets: st.three_day_matrix_sets };
    },
    set_three_day_matrix_report: async (rk, visible) => {
      const hidden = new Set(st.three_day_matrix_hidden || []);
      if (visible) hidden.delete(rk); else hidden.add(rk);
      st.three_day_matrix_hidden = [...hidden];
      return { ok: true, hidden: st.three_day_matrix_hidden };
    },
    set_three_day_matrix_row_order: async (keys) => {
      st.three_day_matrix_row_order = keys || [];
      pushState(); return { ok: true, order: st.three_day_matrix_row_order };
    },
    build_three_day_matrix_cell: async (rk, sid) =>
      mockEnqueue("compare", "cell", `Three days ${mockTdLabel(rk)} — ${mockTdArrow(sid)}`,
                  { which: "three_day", total: 1 }),
    rebuild_three_day_matrix: async (scope, row, sid) => {
      if (!(st.three_day_matrix_sets || []).length) return { ok: true, nothing: true };
      const label = row ? `Three days ${mockTdLabel(row)} — every set of days`
        : sid ? `Three days all reports — ${mockTdArrow(sid)}`
        : scope === "all" ? "Rebuild all three-day comparisons"
          : "Refresh stale three-day comparisons";
      return mockEnqueue("compare", row ? "row" : sid ? "column" : scope, label,
                         { which: "three_day", total: row ? 1 : 3 });
    },
    open_three_day_cell_comparison: async (rk, sid) => {
      push({ t: "log", text: `(mock) open three-day workbook: ${rk}_three_days ${sid.split("_").join(" ")}.xlsx` });
      return { ok: true };
    },
    open_three_day_comparisons_folder: async () => {
      push({ t: "log", text: "(mock) open the three-day comparisons folder" });
      return { ok: true };
    },
    open_arcgis_reports_folder: async () => push({ t: "log", text: "(mock) would open the arcgis_reports builds folder" }),
    // ---- the ArcGIS tab: Layers (v0.46.0) ----
    arcgis_layers_info: async () => mockAglInfo(),
    refresh_arcgis_layers: async (names) => {
      if (!mockAgl.pro.found) return { error: "ArcGIS Pro was not found on this PC." };
      const all = mockAgl.layers.map((l) => l.name);
      const pick = (names || []).length ? all.filter((n) => names.includes(n)) : all;
      if ((names || []).some((n) => !all.includes(n))) return { error: "Unknown layer." };
      const every = pick.length === all.length;
      return mockEnqueue("arcgis_refresh", "cell",
        every ? "Refresh all ArcGIS layers" : `Refresh ${pick.length} ArcGIS layer${pick.length === 1 ? "" : "s"}`,
        { which: "arcgis", total: pick.length, layers: every ? null : pick });
    },
    check_arcgis_pro: async () => {
      if (!mockAgl.pro.found) return { error: "ArcGIS Pro was not found on this PC." };
      return mockEnqueue("arcgis_probe", "cell", "Check ArcGIS Pro", { which: "arcgis", total: 1 });
    },
    choose_arcgis_python: async () => {
      Object.assign(mockAgl.pro, { python: "D:\\ArcGIS\\Pro\\bin\\Python\\envs\\arcgispro-py3\\python.exe",
                                   how: "chosen", found: true, chosen: "D:\\ArcGIS\\Pro\\bin\\Python\\envs\\arcgispro-py3\\python.exe" });
      push({ t: "log", text: "ArcGIS Pro's Python set to D:\\ArcGIS\\Pro\\bin\\Python\\envs\\arcgispro-py3\\python.exe." });
      return { ok: true, pro: { ...mockAgl.pro } };
    },
    clear_arcgis_python: async () => {
      Object.assign(mockAgl.pro, { python: "C:\\Program Files\\ArcGIS\\Pro\\bin\\Python\\envs\\arcgispro-py3\\python.exe",
                                   how: "detected", found: true, chosen: "" });
      push({ t: "log", text: "ArcGIS Pro's Python: finding it automatically again." });
      return { ok: true, pro: { ...mockAgl.pro } };
    },
    // ---- the ArcGIS tab: Clean Road vs TSN (v0.29.0) ----
    arcgis_status: async () => ({
      root: "C:\\Tools\\TSMIS Exporter\\data\\arcgis_layers",
      expected: 40, staged: 40,
      missing: [], unknown: ["99_Scratch Export.xlsx"],
      index_present: true,
      highway: {
        layers_ok: true, missing: [],
        built: mockAgBuilds.clean_highway.built
          ? { exists: true, asof: mockAgBuilds.clean_highway.asof, build_version: 1,
              completion: mockAgBuilds.clean_highway.completion,
              path: mockAgBuilds.clean_highway.path }
          : { exists: false, path: mockAgBuilds.clean_highway.path },
        tsn_raw: true, default_asof: "2025-09-08",
      },
    }),
    open_arcgis_layers_folder: async () => push({ t: "log", text: "(mock) would open the ArcGIS layers folder" }),
    open_arcgis_output_folder: async () => push({ t: "log", text: "(mock) would open the arcgis_cleanroad output folder" }),
    start_arcgis_build: async (asof) => {
      st.task = "consolidate";
      st.auth_dot = "busy"; st.auth_text = "Building from ArcGIS layers…";
      pushState();
      push({ t: "log", text: "Starting ArcGIS build: Clean Road Highway (ArcGIS)" + (asof ? `   ·   as of ${asof}` : "") },
           { t: "run_started", mode: "consolidate", label: "Building Clean Road Highway from the ArcGIS layers…" });
      setTimeout(() => push({ t: "log", text: "  SHS Highway Group: 7,050 as-of spans (214 cross-county)" }), 700);
      setTimeout(() => push({ t: "log", text: "  Traffic Volume Segments: 25,742 as-of spans" }), 1400);
      setTimeout(() => push({ t: "log", text: "  built 252/252 routes (60,102 rows)" }), 2200);
      setTimeout(() => {
        Object.assign(mockAgBuilds.clean_highway, {
          built: true, asof: asof || "2025-09-08", completion: "complete",
          drop_exported: MOCK_AG_DROP.exported, drop_fingerprint: MOCK_AG_DROP.fingerprint,
          drop_current: true, comparable_now: true, trusted: true, stale: false, stale_reason: "" });
        push({ t: "log", text: `Built 60,102 clean-road highway rows (252 routes) as of ${asof || "2025-09-08"}.` },
             { t: "run_ended" });
        st.task = null;
        st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 2900);
      return { ok: true };
    },
    start_arcgis_compare: async (wantFormulas, wantValues) => {
      if (!mockAgBuilds.clean_highway.built) return { error: "Build the Clean Road Highway workbook first — the comparison reads it as the ArcGIS side." };
      if (!wantFormulas && !wantValues) return { error: "Tick at least one output (values and/or live formulas)." };
      st.task = "compare";
      st.auth_dot = "busy"; st.auth_text = "Comparing…";
      pushState();
      push({ t: "log", text: "Starting comparison: Clean Road Highway — ArcGIS vs TSN" },
           { t: "run_started", mode: "consolidate", label: "Comparing — Clean Road Highway…" });
      setTimeout(() => push({ t: "log", text: "TSN consolidated workbook is already current; reused." }), 800);
      setTimeout(() => {
        push({ t: "log", text: "Comparison written: ArcGIS_vs_TSN_CleanRoadHighway_Comparison.xlsx (values + live formulas)" },
             { t: "run_ended" });
        st.task = null;
        st.auth_dot = st.authed ? "ok" : "bad"; st.auth_text = "Done";
        pushState();
      }, 3200);
      return { ok: true };
    },
    open_output_folder: async () => push({ t: "log", text: "(mock) would open the output folder" }),
    open_logs_folder: async () => push({ t: "log", text: "(mock) would open the logs folder" }),
    open_consolidated_folder: async () => push({ t: "log", text: "(mock) would open the consolidated folder" }),
    check_updates: async () => {
      if (st.update.phase === "available") {
        push({ t: "log", text: "An update is already waiting — see the title bar." });
      } else if (st.update.phase === "staged") {
        push({ t: "log", text: "An update is already downloaded — click ‘Restart to update’ in the title bar to install it." });
      } else {
        push({ t: "log", text: "Checking for updates…" });
        setTimeout(() => push({ t: "log", text: "You're on the latest version (v0.25.2 preview)." }), 600);
      }
      return { ok: true };
    },
    update_start: async () => {
      st.update = { phase: "downloading", progress: 0, version: "9.9.9", url: "#", can_apply: true };
      push({ t: "log", text: "Downloading update v9.9.9 (148 MB)…" });
      pushState();
      const t2 = setInterval(() => {
        st.update.progress = Math.min(100, (st.update.progress || 0) + 6);
        if (st.update.progress >= 100) {
          clearInterval(t2);
          st.update = { phase: "staged", version: "9.9.9", url: "#", can_apply: true };
          push({ t: "log", text: "Update v9.9.9 is downloaded and ready — click ‘Restart to update’ when you're done working (the app closes, updates itself, and reopens)." });
        }
        pushState();
      }, 130);
      return { ok: true };
    },
    update_apply: async () => {
      st.update = { ...st.update, phase: "applying" };
      push({ t: "log", text: "Restarting to finish the update — (mock) the app would close, update itself, and reopen." });
      pushState();
      return { ok: true };
    },
    open_release_page: async () => push({ t: "log", text: "(mock) would open the GitHub releases page" }),
    revert_to_previous: async () => {
      // The real revert lands on a version STRICTLY LOWER than the current build.
      st.update = { phase: "downloading", progress: 0, version: "0.14.1", url: "#", can_apply: true, revert: true };
      push({ t: "log", text: "Reverting to the previous version — finding it and downloading…" });
      pushState();
      const tr = setInterval(() => {
        st.update.progress = Math.min(100, (st.update.progress || 0) + 8);
        if (st.update.progress >= 100) {
          clearInterval(tr);
          st.update = { phase: "staged", version: "0.14.1", url: "#", can_apply: true, revert: true };
          push({ t: "log", text: "Previous version v0.14.1 is downloaded and ready — click ‘Restart to revert’ in the title bar." });
        }
        pushState();
      }, 130);
      return { ok: true };
    },
    get_compare_folders: async () => ({ folders: (st.days || []) }),
    // Item 15: the file-kind day picker. Mirrors the real endpoint's shape —
    // only CONSOLIDATED days, both sides resolved, file_b null when the TSN
    // side can't be resolved. The 'self' recipes fill both sides from one day;
    // the last mock day deliberately has no TSN file so the "this side only"
    // path stays exercised in the preview.
    get_compare_days: async (reportKey) => {
      const key = String(reportKey || "");
      if (!/^cmp:/.test(key) || /:env$/.test(key)) return { supported: false, days: [] };
      const fam = key.split(":")[1] || "report";
      const self = /pdf_vs_excel$/.test(key);
      const B = String.fromCharCode(92);         // "\" — see the note above
      const out = (d, name) => ["C:", "output", d, "consolidated", name].join(B);
      const lib = (name) => ["C:", "tsn_library", fam, "consolidated", name].join(B);
      const days = (st.days || []).slice(0, 3).map((d, i) => ({
        day: d,
        file_a: out(d, fam + (self ? "_pdf" : "") + " " + d + ".xlsx"),
        file_b: self
          ? out(d, fam + " " + d + ".xlsx")
          : (i === 2 ? null : lib("tsn_" + fam + "_normalized.xlsx")),
      }));
      return { supported: true, days, tsn_side: !self, tsn_resolved: !self };
    },
    pause_or_resume: async () => {
      st.paused = !st.paused;
      push({ t: "log", text: st.paused
        ? "Paused — finishing the current route(s), then holding. Click Resume to continue."
        : "Resumed." });
      pushState();
      return { ok: true };
    },
  };
  return mockApi;
}


// mock.js owns the mock boot (app.js auto-boots only in production).
boot(makeMockApi());
