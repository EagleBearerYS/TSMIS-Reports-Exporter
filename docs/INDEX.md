# TSMIS Reports Exporter — knowledge library

The canonical, deduplicated home for everything we know about this project, written
for contributors and coding agents working on the repo. Each file is the **single source of
truth** for its domain; where topics overlap, the owner holds the detail and the
others link to it.

**Start here:** [`project-guide.md`](project-guide.md) is the shared **working guide** — it carries the
project snapshot and the non-negotiable conventions, and points into this library.
Read the conventions there first, then come here for the deep dive on whatever you're
touching.

## Current status and work

**Current release v0.58.3 (2026-12-21)**

- [Sign-in and recovery](auth-and-signin.md) covers background checks, saved
  sessions, Edge, and export fallback. The desktop header remembers its last
  source and environment in `config.json`.
- [GUI](gui.md) and [engine](engine-and-reliability.md) cover startup, selection
  and batch recovery. See [deployment](it-and-security.md) before sharing.
- [Comparison coverage and remaining code](comparison-coverage.md) maps the
  supported reports to the live registry. Older Three Days and
  Three-way results need a one-time rebuild. See [work-PC checks](work-pc-validation.md)
  for field verification and the [roadmap](roadmap.md) for decisions.

v0.58.2 (2026-12-17) — **Clean Road Highway's 56-column layout of
2026-12-15 reads and compares.** The site removed Median Eff Date, Functional Class Code and
Break Desc from both editions and 15 always-empty columns from the Excel file (74 → 56).
`clean_road_columns.later_layouts` names each layout by its first export day; every reader
takes exactly the known headers onto the full one and refuses any other, a print's printed
columns pick its layout, and a column any file lacks is context in every comparison: grey,
never counted, named on the Notes sheet ([reports.md](reports.md), Clean Road). Two
74-column files compare as before, cell for cell.

v0.58.1 (2026-12-17): **Clean Road prints from the 2026-12-16 export on read again.** The
site now ends every print with `Generated on <date>, <time>`, under the table (past its
right edge) or alone on the last page; `clean_road_print` skips exactly that line at the
end, and a last page with no text, and still refuses anything else outside the columns.

v0.58.0 (2026-12-11): **Clean Road Highway (PDF) has evidence
images between two export days**: the vs Baseline Matrix by day and the Everything
matrix between environments (`evidence_clean_highway`). The print's 1.4–3.1 pt text needs
close-ups, so the adapter plans windows and row bands (`env_zoom`) that the engine checks
and renders (`_zoom_plan_problem`, `_zoom_strip`), and a long title wraps at 1,900 px. Its
vs-TSN side is an Excel extract, so that lane has none
([comparison-engine.md](comparison-engine.md) §13).

v0.57.1 (2026-11-22): **three intersections are back in both
Clean Road Intersection comparisons.** Their every date is Excel's day 0, 12/30/1899;
`clean_road_layers.to_serial` read openpyxl's bare `time(0, 0)` for it as no date, so
both builds left them out and each comparison listed them as missing. The site's
'99-12-30' reads as that day on a TSMIS file, and a build names the export date of
its own layers ([comparison-engine.md](comparison-engine.md) §9n, "Excel's day 0";
[lessons.md](lessons.md) §19).

v0.57.0 (2026-11-22): **a second Clean Road Intersection
comparison, built from the Master Intersection layer** the vendor's list names
(`arcgis_report_clean_intersection_mi`), beside the IM-tables one and the default for
problems raised with the vendor. It is a report row of its own, compared with the same
exports (`arcgis_reports._EXPORTS_OF`), and both rows are labeled by their source. On
the 2026-11-19 export it reads 5,585 differing cells against the IM-tables row's 3,071,
most of the difference blanks in the layer ([comparison-engine.md](comparison-engine.md)
§9n, "Intersection from Master Intersection").

v0.56.0 (2026-11-22): **the layer library refreshes the Master
Intersection layer** as library layer 44 from its own service (layer 204 of
`csms_supporting_prod`; `arcgis_refresh.LAYER_SERVICES`;
[planning/cleanroad-highways.md](planning/cleanroad-highways.md), "Master
Intersection, the list's Intersection source").

v0.55.0 (2026-11-20): **the comparison matrices write a lite
copy of each comparison, the version the owner delivers.** `lite_copy.py` makes
`<name> (lite).xlsx` from the finished values workbook: no Spot Check, Notes or
Provenance sheet, and a Summary cut to its title, counts and differences-by-field
table, every other part copied byte for byte. Each of the five comparison matrices has
its own *Also write a lite copy* option; a partial comparison gets none. The Reports
vs ArcGIS files are named `_vs_ArcGIS`, and a cell built under the old `_vs_layers`
name still opens until it is rebuilt ([comparison-engine.md](comparison-engine.md) §4,
§12d).

v0.54.1 (2026-11-19): **the Clean Road comparison workbooks
read like the site's own Clean Road files.** Every value of both sides is written the
way the TSMIS file writes that column (`compare_clean_road_tsn.rows_as_written`), a
context column shows the TSMIS file's own value (`CompareSchema.context_display_side`),
and the pairing reads the compared spelling back (`CompareSchema.likeness_text`), so the
six 2026-11-19 comparisons rebuilt to v0.54.0's counts column by column. ArcGIS vs
TSMIS speaks TSMIS (names, Notes, toll / forest codes), an ARS export is described as
SSOR's data a day behind, and two presentation bugs are fixed (the vs-ArcGIS title, the
Notes' escape line) ([comparison-engine.md](comparison-engine.md) §9n).

v0.54.0 (2026-11-18): **the Clean Road Highway build lists
points the way the site's file does, and the layer library holds 43 layers.** A
landmark, an equation side or a county end with no segment of its own is a zero-length
row read at its point (build version 3). The vs-TSMIS comparison joins build segments
that begin where nothing the file reports changes and reads a zero-length row on
either stretch that meets at its postmile, and a build an older builder made reads
out of date. On the 2026-11-06 export: 51,322 paired rows (49,146 without these
changes), 3,180 only in the build (8,174), 1,889 only in the site's file (4,065)
([comparison-engine.md](comparison-engine.md) §9n;
[planning/cleanroad-highways.md](planning/cleanroad-highways.md), "Points, read the
way the site lists them" and "What is left on the Highway file"). `clean_road_sources.py`
holds the vendor's source list as data and `check_clean_road_sources.py` holds the
builds to it. Calibration Point, HPMS F System and Posted Speed Limit joined the layer
refresh; no build reads them yet. The work PC owes the refresh and the rebuilds
([roadmap.md](roadmap.md) B0e).

v0.53.0 brought faster comparisons, a window that stays responsive, and a readiness
pass for new users. The big comparison sheets are
written as row XML directly (Clean Road Ramp vs TSN 88 s → 28 s, every package member
byte-identical), matrix jobs run in a worker process so the window keeps answering,
and a matrix tab opens from memos instead of re-hashing every built comparison
([comparison-engine.md](comparison-engine.md) §2b; [gui.md](gui.md), "Where the time
went when the app felt slow"). Every matrix has **Add all / Remove all** above its
Reports chips, first-run defects and layout at the default window size are fixed, and
`Start Here.txt` and the IT notes describe the current app and are held to the UI by
`check_shipped_readmes.py` ([gui.md](gui.md), "What a first-time user needed"). The
app still runs one task at a time ([roadmap.md](roadmap.md) I1).

v0.52.1 gave the Three Days Matrix the
**Comparison output** option the other matrices have: *Also write a live-formulas
copy* writes `… (formulas).xlsx` beside each three-day workbook, the same sheets with
every number calculated in Excel from the three days' values, and
`tools/three_day_formulas_check.py` holds a copy against its values workbook in
Excel. v0.52.0 added the **three-day comparison** itself. Compare ▸
**Three Days Matrix** compares one report's exports on three days at once and sorts
every changed cell by when it changed: on the newest day, on the middle day and
kept, changed and back, or changed both times; records are added, removed, or on the
middle day only. It loads each day through the vs Baseline matrix's own adapter, so
each pair of days reads exactly as its two-day comparison does, and
`tools/three_day_check.py` checks a workbook against the raw per-route files with
none of the comparison's code. Rows: the six Clean Road editions
([comparison-engine.md](comparison-engine.md) §9p, §12f; [gui.md](gui.md)).

Since v0.51.2 the Clean Road Highway build from the
ArcGIS layers differs from its own layers on 2 cells of the 1.46 million the
raw-layer check can judge (458 in v0.51.1): a span's part stays off another visit of
the same postmiles, every layer's odometer comes from Highway Group at its AR, a
prefix change runs through a third space of its county window by window, and the Left
block of a divided row is read off the Left layers whatever the windows say. v0.51.1
had fixed seven build defects found by checking the builds cell by cell against the
site's export, TSN and the raw layer files; 54% of the differences in the delivered
2026-10-22 Highway comparison were the build's own. `tools/clean_road_layer_check.py`
is the raw-layer check that runs before any delivery ([comparison-engine.md](comparison-engine.md)
§9o, [verification-and-testing.md](verification-and-testing.md)). Since v0.51.0 a
three-way comparison puts each Clean Road file beside TSN and the ArcGIS build at once
([comparison-engine.md](comparison-engine.md) §9o, §12e); since v0.50.0 the Clean Road
files compare against the ArcGIS layers and every run folder records which TSMIS site
it came from; since v0.48.0 every edition of every report consolidates and compares
(22 rows). The comparison-audit ledger records 246
closed findings. Confirm release state in `version.py` and `CHANGELOG.md`;
the roadmap tracks remaining acceptance, follow-ups, and feature work.

- **Start every session at [roadmap.md](roadmap.md)** — its `▣ OPEN WORK INVENTORY`
  is the definitive list of what is left, and the banner above it says where things
  stand and what is next. Re-verify a line against the code before acting on it.
- **Completed output-audit program:**
  [planning/post-comparison-perfection-output-audit/START-HERE.md](planning/post-comparison-perfection-output-audit/START-HERE.md)
  records the completed program. All six RB bundles are merged; RB-5 shipped in
  v0.42.0 and RB-6 in v0.44.0. Its dated approvals and role assignments are history,
  not a live queue. Remaining follow-ups are in the roadmap.
- **Planning and handoff records:** [planning/README.md](planning/README.md)
  distinguishes reusable references from historical plans. Model names in old
  filenames, evidence paths, and sign-offs preserve provenance; they do not
  restrict who may perform a role today. The closed mission in
  [agent-handoffs/STATUS.md](agent-handoffs/STATUS.md) is also historical.

## The docs

| Doc | Read this when… |
|---|---|
| [project-guide.md](project-guide.md) | Shared project context and working conventions for every contributor; both root instruction files redirect here. |
| [architecture.md](architecture.md) | You need the big picture — the console-free core + two front-ends, the `Events` seam, the single report registry, run folders, the data-location model, **"The app today"** (the six tabs and the three source lanes, current at v0.41.0), and the v0.12→v0.18 feature buckets as a historical record. |
| [engine-and-reliability.md](engine-and-reliability.md) | You're touching the export loop's runtime behavior — resume + integrity gate, skip/cancel, retry, the fast-fails (`EmptyExport`/`ReportError`/`ReportUnavailableError`), timeouts, fast mode, preflight, run reports. |
| [auth-and-signin.md](auth-and-signin.md) | Anything about signing into TSMIS — the token-in-hash session model, the `CONFIG` lexical-global trap, device sign-in / Edge recapture / portability, LNA pre-grant, signed-in detection, the two login chips. |
| [gui.md](gui.md) | You're in the desktop GUI — pywebview/WebView2, the threading + queue model, Python↔JS layering, the **five pywebview traps**, the `#mock` preview and its gotchas. |
| [reports.md](reports.md) | You need the report catalog, a single report's `ReportSpec`/save/empty behavior, the `cs-disabled` rule, or the "add a report / consolidator / comparison" recipes. |
| [comparison-engine.md](comparison-engine.md) | You're in `compare_core` — the regression lock + harness, the two flavors, key-field / roadbed key / duplicate-pairing, ditto non-asserting, the verdict / incompleteness contract, write-path safety, the comparison families (including the ArcGIS-sourced ones, §9j Clean Road, §9k–§9l the reports rendered from the layers, §9m the last nine editions (v0.48.0), §9n the Clean Road files vs the layers, §9o the three-way TSMIS vs TSN vs ArcGIS comparison (v0.51.0), and their by-day matrices in §12d–§12e), the **speed contract** (§2b — the composite-style cache and the streamed package read, both output-locked) and the **counts-only preview** (§2c — what it does and why it can never certify), and the **visual-evidence decoration** (§13 — the five print-crop adapters: Highway Log, Highway Sequence, Intersection Detail, Ramp Detail, and **Highway Detail** since v0.37.0; its env evidence joined in v0.38.3, so all five PDF rows support that lane). |
| [planning/comparison-perfection/README.md](planning/comparison-perfection/README.md) | You want to know **why a comparison behaves the way it does**. The comparison-perfection project's record — **COMPLETE, shipped as v0.28.0**; **246/246 CLOSED** — the HD pre-release block (133 · 142 · 186 · 192 + 045-HD) fell to the vendor's 2026-08-17 release in v0.37.0 / v0.38.0, and subsequent fixes include 244 (v0.38.2), 245 (v0.39.1), and 246 (v0.45.0). Audit ledgers, source bindings, canary bindings and advisory reviews in one folder. It is a record, not a worklist. |
| [planning/comparison-perfection/comparison-phase4-tsn-source-rebaseline.md](planning/comparison-perfection/comparison-phase4-tsn-source-rebaseline.md) | You're auditing or changing a vs-TSN source, normalizer, comparator, or evidence adapter — exact 29-member comparison-truth and 14-member evidence manifests, source roles, member hashes, raw identity facts, known admission defects, and the Phase-4 source-first gates. |
| [highway_log/columns.md](highway_log/columns.md) | You need the corrected 31-column Highway Log labels (the vendor mislabeled most) — `highway_log_columns.py`, tooltips, the Legend sheet. |
| [highway_log/pdf-and-tsn-parsing.md](highway_log/pdf-and-tsn-parsing.md) | You're parsing a Highway Log PDF — the TSMIS cell-rect parser and the TSN character-window parser (with the 3 description guards), the two PDF formats, the flawless-validation results. |
| [highway_log/comparison-study.md](highway_log/comparison-study.md) | You need the `+`/`++` **ditto domain convention** and the raw evidence behind it (the "pointer to the paired roadbed, not data" finding + the roadbed-encoding split §7b). |
| [tsn-parsers.md](tsn-parsers.md) | You need a **non-HL report's TSN format + comparison schema** — the per-report TSN file format, column→TSMIS mapping, key field, normalization, and approved sample counts (filled during v0.17.0). HL's own TSN specifics stay under highway_log/. |
| [build-and-release.md](build-and-release.md) | You're building/packaging/releasing — PyInstaller `app.spec`, `prune_bundle.ps1` + the DLP guard, the three browser-channel variants, the full **updater** (swap mode / MOTW / SHA-256 / revert), and CI (`release.yml` / `checks.yml`). |
| [it-and-security.md](it-and-security.md) | You need the IT/DLP/security view — what the app talks to, files it touches, browser flags, the **work-PC capability model**, the read-only audit's findings + the "good designs," and code-signing. |
| [website.md](website.md) | You're touching the **`gh-pages` landing page** — the single-screen layout, the live-resolving Download button, the System/Light/Dark toggle, screenshot/OG regeneration (`tools/screenshots.py`), favicon, and SEO (sitemap/Search Console). |
| [verification-and-testing.md](verification-and-testing.md) | You need to verify a change — the golden `check_*.py` catalog, the COM-recalc compare loop, the `#mock` preview, the owed live-export, where the real test data + website source live (local only), and the diagnostics. |
| [work-pc-validation.md](work-pc-validation.md) | You're running the **work-PC operational sign-off** (still owed) — the credential-safe `--collect-evidence` kit, the manual fallback, the §K2 work-PC acceptance checklist, and the sign-off process. The current acceptance target and additions are maintained in `project-guide.md` and [planning/v0.30-owner-backlog-plan.md](planning/v0.30-owner-backlog-plan.md) §4; do not use this document's historical v0.18.x narrative as a release target. |
| [vendor-escalations.md](vendor-escalations.md) | A comparison is reporting a defect the app **cannot fix** because it is in the source TSMIS produced — the owner-facing record of each one, what was measured against what, and the exact on-delivery test that closes it. Currently one open: **VEN-01**, route 140's Highway Log Excel export dropping four columns its own print carries. |
| [lessons.md](lessons.md) | You want the project's hard-won judgment — the three field failures, "refactor to one core," regression-lock discipline, "consolidate from raw," "verify agent claims," audit methodology. Distilled; links to the owners. |
| [history.md](history.md) | You want the narrative — how a one-day console script became a self-updating desktop app, the dead ends and reverts, the field failures that rewrote the design, and the four threads running through all of it (17 chapters, through v0.41.0). |
| [roadmap.md](roadmap.md) | **You're picking what to work on next** — the `▣ OPEN WORK INVENTORY` is the definitive remaining-work list (owner-owed acceptance run, vendor/site waits, the ArcGIS findings, output-audit follow-ups, hygiene, and the next large build), with the themed sections below it holding the rationale. |
| [planning/cleanroad-highways.md](planning/cleanroad-highways.md) | You're building or changing a **Clean Road** file from the ArcGIS layers — the measured overlay model, the 74-column THY coverage census, the layer-export input contract, and the already-censused CA INTERSECTIONS / CA RAMPS mappings that the next large build (roadmap G1) starts from. |
| [planning/vs-tsn-comparison-speed.md](planning/vs-tsn-comparison-speed.md) | You're about to make a comparison faster — the v0.40–v0.41 record: what shipped, what was deliberately not taken and why, the measured phase breakdown (writing is 70%), and the benchmarking method that keeps numbers honest on a loaded box. |
| [code-review-prompt.md](code-review-prompt.md) | You're running an audit — the reusable, project-tailored read-only review prompt. |
| [agent-prompts.md](agent-prompts.md) | You're starting the **roadmap-curator** or the **fix-implementer** agent — the post-compact restart line + the fix-implementer prompt. |
| [roadmap-curator.md](roadmap-curator.md) | The **to-do-list manager's** operating manual — point a cloud or local agent at this one file to run the roadmap curator (intake ideas + keep the list synced as patches ship). |

## Internals (deep-dive, for future development)

Code-level walkthroughs under `docs/internals/` — the exhaustive "how it actually works"
companions to the topic docs above (algorithms, data/control flow, edge cases, extension
points), every claim anchored to `file:symbol`.

| Internals doc | Deepens | Covers |
|---|---|---|
| [internals/compare-core.md](internals/compare-core.md) | comparison-engine | `run_compare` end to end: the duplicate-pairing + per-route alignment algorithms, the streaming sheet build, the exact formula construction, the two-flavor mirror, the write-path guards. |
| [internals/highway-log-data-processing.md](internals/highway-log-data-processing.md) | highway_log/pdf-and-tsn-parsing + columns | The pdfplumber char→line→column geometry (fixed vs per-page windows), the 30→31 mapping, the description guards, the ramp-summary parse, the consolidator streaming core, the ditto/roadbed algorithms. |
| [internals/gui-bridge.md](internals/gui-bridge.md) | gui | The full Python⇄JS message lifecycle (kind→handler→event→renderer table), the single-task gate, every worker's `run()`, the env-scan concurrency, the JS boot/dispatch. |
| [internals/auth-state-machine.md](internals/auth-state-machine.md) | auth-and-signin | `navigate_with_auth` as an explicit state machine, the layered sign-in order, the three-step Edge recapture, portability probe, device-mode handles, the concurrency rules. |
| [internals/export-engine.md](internals/export-engine.md) | engine-and-reliability | The per-route loop step by step, the save strategies' mechanics, `_recover`/`_retry_failed_routes`, `wait_with_skip_option`, the parallel engine + crash reconciliation, where each error class is raised. |
| [internals/updater-swap.md](internals/updater-swap.md) | build-and-release | The download→stage→two-phase-swap pipeline, the PID wait + rename rollback, the staged allowlist, `update_support` tiers, revert resolution, cache clearing. |

## Find it fast (topic → doc)

- **Sign-in / OAuth / device SSO / managed Edge** → auth-and-signin.md (+ lessons.md for the field story)
- **pywebview traps / WebView2 / the `#mock`** → gui.md
- **Resume / retry / skip / cancel / timeouts / fast mode** → engine-and-reliability.md
- **`compare_core` / flavors / regression lock / roadbed key / ditto** → comparison-engine.md
- **Highway Log columns / PDF & TSN parsing / ditto evidence** → highway_log/
- **A non-HL report's TSN format / key / comparison schema** → tsn-parsers.md
- **Updater / swap mode / MOTW / DLP / `app.spec` / CI** → build-and-release.md
- **Work-PC constraints / what's safe for IT / audit findings** → it-and-security.md
- **Golden checks / how to verify / test-data locations** → verification-and-testing.md
- **Adding a report / consolidator / comparison** → reports.md
- **ArcGIS layers / Clean Road / rendering a report from the layers (ArcGIS reports) / the Reports-vs-ArcGIS matrix / the three-way comparison** → planning/cleanroad-highways.md + comparison-engine.md §9j–§9o and §12d–§12e + gui.md (the ArcGIS tab)
- **Which layer and field a Clean Road column comes from / the vendor's source list / which feature service a comparison's layers came from** → planning/cleanroad-highways.md "The vendor's source list"; code: `clean_road_sources.py`; proof: `check_clean_road_sources`
- **Why a Clean Road Highway row is one-sided / zero-length rows / landmarks, equations and county ends as rows / what the site's file leaves out** → planning/cleanroad-highways.md "Points, read the way the site lists them" + "What is left on the Highway file"; roadmap TW13–TW18; code: `consolidate_clean_highway.py` (`site_points`), `compare_clean_highway_arcgis.py`; proof: `check_clean_road_points`
- **Refreshing the layer library / ArcGIS Pro's Python / the export worker (v0.46.0)** → gui.md "The ArcGIS tab" (Layers) + it-and-security.md §1 (the one other program the app starts); code: `arcgis_pro.py`, `arcgis_refresh.py`, `arcgis_worker/export_layers.py`; proof: `check_arcgis_refresh` + `arcgis_selftest.py`
- **Making a comparison faster (and the rules that keep it output-locked)** → comparison-engine.md §2b–§2c + planning/vs-tsn-comparison-speed.md

## Conventions, archive, and external resources

- **Conventions** (console-free core, UI-neutral strings, no AI attribution, never commit
  the auth file, regression-lock discipline, call the timeout accessors, branch off `main`)
  live in [`project-guide.md`](project-guide.md).
- **`CHANGELOG.md`** (repo root) is the user-facing changelog, one section per version.
  `release.yml` publishes each release body from the matching section + the shared
  `build/release_notes_header.md` (via `build/gen_release_notes.py`); history.md is the narrative.
- **Real test data + the live TSMIS website source are LOCAL ONLY** (under
  `C:\Users\Yunus\Downloads\TSMIS\…` on the dev PC) and are **never** committed, copied
  into the repo, or pushed — the website source is Caltrans-internal. Read that
  corpus's `_INDEX.md` before choosing a fixture; see verification-and-testing.md
  for the repo-side rules.
- Durable knowledge belongs in this `docs/` library. Prior session notes were
  incorporated here; a contributor does not need any assistant's private memory
  directory or local configuration to work on the project.
