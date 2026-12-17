# TSMIS Exporter — Roadmap & backlog

The single forward list — bugs to fix, features to add, and standing concerns. The **changelog**
(what already shipped, per release) is `CHANGELOG.md`; the narrative is
[history.md](history.md). This file is what's *left*.

> ### ▶ WHERE THINGS STAND (v0.58.2, 2026-12-17)
>
> **Current release: v0.58.2 (2026-12-17). Clean Road Highway's new layout reads and
> compares.** On 2026-12-15 the site removed Median Eff Date, Functional Class Code and
> Break Desc from both editions (49 printed columns, not 52) and 15 always-empty columns
> from the Excel file (74 → 56; the other seven unsourced columns stay, still empty).
> Every Clean Road Highway (Excel) comparison with those exports had stopped ("column
> layout differs"). Both layouts are known now, and a column any file lacks is greyed,
> never counted and named on the Notes sheet, in every comparison. The 12-15 vs 12-16
> Excel cell builds with the PDF cell's 24,749 cells and 458 one-sided segments; 74-column
> comparisons are unchanged cell for cell. The work PC rebuilds the failed cells (B0h).
> Exports up to 2026-11-25 have the 74.
>
> v0.58.1 (2026-12-17): **Clean Road prints from the 2026-12-16 export on read again.** The
> site now ends every print with a "Generated on" line, which the reader refused, so the
> work PC's Clean Road Highway (PDF) vs Baseline cells failed on 12-17. That line at the
> end, and a last page with no text, are skipped; all 502 prints of 12-15 and 12-16 read
> and match the Excel edition cell for cell.
>
> v0.58.0 (2026-12-11): **Clean Road Highway (PDF) has evidence images
> between two export days** (vs Baseline by day, and the Everything matrix between
> environments): close-ups of both prints, the changed cell boxed in red. On the
> 2026-11-03 vs 2026-10-30 dev-site exports, 251 examples covered all 40 changed columns,
> and a re-read of both prints found no problem. Long image titles wrap. The work PC owes
> nothing for it; a Clean Road Highway cell built with Evidence images on gets them.
>
> v0.57.1 (2026-11-22): **Three intersections are back in both Clean
> Road Intersection comparisons**: every date of theirs is Excel's day 0, which the
> builds read as no date, so each comparison listed them as missing (found by the
> 2026-11-22 audit of the six deliverables). The Master Intersection row now reads
> 16,256 paired, 87 / 128 one-sided, 5,585 cells; the IM-tables row 94 / 0. The
> 2026-11-19 Intersection deliverable was re-sent. The work PC rebuilds both builds (B0g).
>
> v0.57.0 (2026-11-22): **a second Clean Road Intersection comparison, built from the
> Master Intersection layer**, sits beside the IM-tables one, each labeled by its source;
> it is the default for problems raised with the vendor (the owner's call).
>
> v0.56.0 (2026-11-22): **the layer library refreshes the Master Intersection layer** as
> layer 44 from its own service (layer 204 of `csms_supporting_prod`). The work PC's
> first refresh ran the same day (B0f).
>
> v0.55.0 (2026-11-20): **the comparison matrices write a lite copy of
> each comparison**, the version the owner delivers (no Spot Check, Notes or Provenance
> sheet; a short Summary), each matrix with its own option. The six 2026-11-19 Clean
> Road deliverables went out as lite copies. The Reports vs ArcGIS files are named
> `_vs_ArcGIS`. The work PC turns the option on where it delivers from.
>
> v0.54.1 (2026-11-19): **the Clean Road comparison workbooks read like
> the site's own Clean Road files**: values in the TSMIS file's spelling, context columns
> showing the TSMIS file's own value, every count as in v0.54.0 (the six 2026-11-19
> comparisons rebuilt and held line by line, and spot-checked against the raw files).
> ArcGIS vs TSMIS speaks TSMIS, and an ARS export is described as SSOR's data a day
> behind. The work PC rebuilds the Clean Road rows to see it.
>
> v0.54.0 (2026-11-18): **the Clean Road builds are held against the
> vendor's source list, and the Highway build lists points the way the site's file
> does.** The vendor documented which layer each Clean
> Road attribute comes from; `clean_road_sources.py` holds it as data and a check
> holds the builds to it (Highway 29 of 29 columns, Ramp 9 of 9, from the listed layer
> and field). Each vs-TSMIS comparison now states the feature service its layers came
> from beside the export's data source, the Ramp build writes the create date the list
> names, and the Highway comparison joins the build's segments that begin where nothing
> the file reports changes (build-only segments 8,174 → 3,744 on the 2026-11-06
> export). The Highway build reads the point layers the way the site
> lists them (a point on its own roadbed; a zero-length row for every landmark,
> equation side and county end with no segment of its own; build version 3), the
> comparison reads those rows on either stretch that meets at their postmile, and a
> build an older version made now reads out of date. On the same export: 51,322
> paired rows (from 49,146), 3,180 only in the build (3,744), 1,889 only in the
> site's file (4,065). Calibration Point, HPMS F System and Posted Speed Limit joined
> the layer refresh (43 layers). Findings TW13–TW18 below say what is left and whose it
> is; the work PC has not run any of it (B0e).
>
> v0.53.0 (2026-11-13): **comparisons build 2.5–3× faster on the big
> reports, the window stays responsive while a job runs, and the app was gone over
> for people other than its owner.** The big comparison sheets are written as row
> XML directly, every package member byte-identical; matrix jobs, the TSN
> consolidation and the ArcGIS report build run in a worker process; a matrix tab
> opens from memos instead of re-hashing every built comparison
> ([comparison-engine.md](comparison-engine.md) §2b, [gui.md](gui.md)). Every matrix
> has **Add all / Remove all** above its Reports chips, the shipped guides describe
> the current app, and the updater asks the repository under its current name. The
> app still runs one task at a time (I1). The work PC owes the acceptance of both
> (B0c, B0d); what each pass found and left is groups I and J.
> v0.52.1: **the Three Days Matrix can also write a
> live-formulas copy of each comparison** (Matrix options ▸ Comparison output), the
> option the other matrices have: the same sheets with every number calculated in
> Excel from the three days' values, statewide reports included
> ([comparison-engine.md](comparison-engine.md) §9p).
> v0.52.0: **a three-day comparison sorts every changed
> Clean Road cell by when it changed** — on the newest day, on the middle day and
> kept, changed and back, or changed both times — on the Compare tab's new **Three
> Days Matrix**, each pair of days reading exactly as its two-day comparison does
> ([comparison-engine.md](comparison-engine.md) §9p, §12f). Its first run found the
> 2026-11-06 dev-site Highway export no longer leaves routes 101 and 099 blank (TW1);
> the work PC owes its own build of the cells (B0b). v0.51.1 and v0.51.2 checked the
> Clean Road builds against the raw layers and took the Highway build to 2 cells off
> its own layers (B0, TW12).
> v0.51.0: **a three-way comparison — TSMIS vs TSN vs
> ArcGIS — sorts every Clean Road cell by who disagrees**, so the cells where TSN and
> the layers agree and the report does not ("report differs") stand apart from the
> migration drift; every column traces to its ArcGIS layer, on the ArcGIS tab's new
> **Three-way** matrix ([comparison-engine.md](comparison-engine.md) §9o, §12e). Its
> first findings are group D-3w below. Every Clean Road comparison was re-verified on
> both real exports for the release (§9o).
> v0.50.0: **the three Clean Road files compare
> against the ArcGIS layers** on the Reports vs ArcGIS matrix (G1 shipped), both
> editions each, and a Clean Road row with no postmile no longer stops a
> comparison (the 2026-10-22 dev-site Highway export has 385 of them). The CA
> HIGHWAYS build also continues a same-county prefix change at the right
> postmile now, which halved its differing cells vs TSN.
> v0.49.1: every export run folder records which
> TSMIS site it came from** — `2026-10-06 ssor-prod dev-site` or `… main-site`
> (v0.49.0) — **and each day matrix picks which site's exports it compares**
> (v0.49.1: every source is offered as `· main site` and `· dev site`).
> Reports wait on the dev site until they are approved and then move to the main
> site (owner, 2026-10-06), so the same source and environment can be exported
> from either, and the comparisons are the approval evidence. A matrix reads its
> chosen site plus the folders from before the site was recorded, and exports
> today only from the site Settings points at; once a report moves, the Compare
> tab's folders mode compares its dev and main exports (C5). v0.48.0 made **every edition consolidate and compare** — 22
> matrix rows, 22 vs-TSN comparisons, 11 PDF-vs-Excel self-checks — off the
> owner's 2026-10-02 statewide export (a dev-site export), which closed C1 and C3.
> v0.47.0 laid the ArcGIS tab out end to end (**Layers → ArcGIS reports → Reports
> vs ArcGIS**), and v0.46.0's in-app layer refresh ran clean on the work PC on
> 2026-10-05 (40/40 layers). The comparison-audit ledger records **246 closed
> findings**; residual follow-ups below remain separate.
>
> **The output-audit program is complete.** All six RB bundles are merged;
> RB-5 shipped in v0.42.0 and RB-6 in v0.44.0. Historical prompts and named
> participants are records of that program, not a required workflow today.
>
> **The highest-priority acceptance task remains B1:** run v0.51.0 on the work
> PC — rebuild the TSN library once, then build the 2026-10-02 cells of the nine
> new rows and confirm the dev-box numbers below; export one report from the dev
> site and confirm its folder and files say `dev-site`, then compare it on the vs
> TSN matrix with `SSOR / Prod · dev site` picked; refresh the ArcGIS reports
> and compare one day per report, Excel AND PDF; then build one Three-way day.
> Changes since v0.32.0 have offline checks but still need that field run.
>
> **Small code follow-ups:** cancellation during report-form setup, console
> dual-edition coalescing, and the Unicode representation-only label (E5/E11).
> The next larger feature work is the remaining ArcGIS report builders (DA4) —
> each one lands as a registry row and lights up on both ArcGIS sub-tabs with no
> other wiring; source evidence determines which can ship.
>
> TSN is frozen at the September-2025 cutover. A newer TSN pull is not a
> dependency to wait for; comparisons measure migration drift as well as defects.
>
> Release history belongs in `CHANGELOG.md`; the inventory below owns current work.


---

## ▣ OPEN WORK INVENTORY (current as of v0.48.0, 2026-10-06)

**This is the index of remaining work.** Open items are listed alongside
explicitly marked completions so their history stays traceable. The themed
sections further down hold the detail and rationale; `CHANGELOG.md` records
what shipped. Re-verify an item against the code before acting on it.

### A. Comparison-audit ledger — all 246 findings closed (latest: v0.45.0)

**CMP-AUD-246 (v0.45.0)** — Highway Sequence Excel-vs-TSN equate seating is
fixed. E10 and the finding ledger hold the measured before/after results.
This closes that audit finding; it does not close the separately listed
operational and representation-label follow-ups.

**CMP-AUD-245 (found + fixed 2026-08-19, v0.39.1)** — the Highway Detail vs ArcGIS
projection counted the HF-01 *unavailable* marker as data and reported COMPLETE over a
PARTIAL build. Where the Clean Road build cannot place a source span it writes a reserved
non-asserting token; the v0.39.0 projection inherited the tokens but not the rule.
Statewide **207,030 → 206,875** differing cells, moving exactly the four marker-bearing
columns and no others. Red→green in `check_arcgis_report`.


**CMP-AUD-244 (found + fixed 2026-08-18, v0.38.2)** — Highway Detail vs TSN was counting
the paired-roadbed **ditto** convention as data. TSN prints one roadbed concrete and the
other as width-matched `+` runs (a POINTER to the paired row); TSMIS expands them. The
engine has had `ditto_nonasserting` since the Highway Log work, but Highway Detail's
schema never switched it on, so 14,490 pointer-vs-value cells were reported as
differences. Statewide: **174,837 → 160,347** differing cells, asserted cells down by
exactly the same 14,490, **pairing completely untouched** (48,477 paired / 2,850
only-TSMIS / 11,606 only-TSN all unchanged), 20 rows became fully identical. Both vs-TSN
flavors are on; the PDF-vs-Excel self-check is explicitly OFF (both sides expand, so a
stray `+` there must still flag). Red→green in `check_highway_detail_ditto`.

A1–A5 as listed here through v0.37.0 (CMP-AUD-186 · 053 · 133 · 142 · 045-HD) were all
closed on 2026-08-18 — see the status banner above for what each became, and the
[finding ledger](planning/comparison-perfection/comparison-audit-findings.md) for the
per-finding remediation records. The project record is
[COMPLETION-PLAN.md](planning/comparison-perfection/COMPLETION-PLAN.md).

The one thing that is *not* closed is not a defect and never will be: **TSMIS
REPLACED TSN**, so the TSN side of every vs-TSN comparison is frozen at the 09/2025
cutover and the gap to a live TSMIS export only grows. Read those differing-cell
counts as migration drift, not defect — see C4 + D5.

### B. Owed by the owner (work PC only — this dev box cannot reach TSMIS)

| # | Item | Notes |
|---|---|---|
| B0 | **Refresh the three Clean Road builds on the work PC with v0.51.2 and rebuild the Reports vs ArcGIS and Three-way matrices before any Clean Road comparison is used or delivered again.** | The v0.51.0 builds are wrong in place (the build version was informational until 2026-11-18, so nothing marked them stale): ArcGIS ▸ ArcGIS reports ▸ Refresh all reports, then Reports vs ArcGIS and Three-way ▸ rebuild. The Highway comparisons delivered from v0.51.0 carry more than half false differences by the raw-layer check (`tools/clean_road_layer_check.py`: 54% of the cells it judged, before the independent rows' other roadbed was counted); v0.51.1 took the build to 458 cells off its own layers, v0.51.2 to 2. Re-deliver from v0.51.2 and run the check on the delivered workbook first. The `CRH-SW` vs-TSN canary needs its re-bless (B1). |
| B0h | **Rebuild the Clean Road cells that failed on 2026-12-17 (v0.58.1 for the PDF rows, v0.58.2 for the Excel rows).** | Compare ▸ vs Baseline Matrix: the Clean Road: Highway (PDF) row, 2026-12-15 and 2026-12-14 against the 2026-12-16 baseline (both ended "1 of 1 attempted: 1 failed" in v0.58.0), then any other matrix's Clean Road PDF row with a 2026-12-16 or later export. The saved prints read as they are. On the dev box the 12-15 vs 12-16 cell built complete: 53,030 segments paired, 440 / 18 one-sided, 24,749 cells on 2,505 segments, 79 evidence examples. Since v0.58.2 also the Clean Road: Highway (Excel) rows with a 2026-12-15 or later export, which stopped with "column layout differs"; on the dev box the 12-15 vs 12-16 Excel cell built complete with the PDF cell's 24,749 cells and 458 one-sided segments, and the eighteen columns the new files lack read grey and uncounted. |
| B0g | **Build both Clean Road Intersection builds on the work PC (v0.57.1).** | ArcGIS ▸ ArcGIS reports: **Clean Road: Intersection (Master Intersection)** and **(IM tables)** ▸ **Build** / **Refresh**, as of the export day (v0.57.0 builds read *built by an older version of the app*), then Reports vs ArcGIS ▸ their rows (Excel and PDF editions). The Master Intersection files are `clean_intersection_mi_vs_ArcGIS …`; its Notes should name the Master Intersection service as the build's data source and say "layers exported" with the layer's own date. On the dev box the 2026-11-19 export read 16,256 paired, 87 / 128 one-sided, 5,585 cells, and the IM-tables row 16,384, 94 / 0, 3,071 ([comparison-engine.md](comparison-engine.md) §9n). Intersection Detail builds read stale too (they printed Excel's day 0 as 00-01-01); refresh before comparing them again. |
| B0f | **Refresh Master Intersection on the work PC (v0.56.0) and send it.** | **Done 2026-11-22:** both layer lists read, the layer matched by name at 204, 24,296 rows in 40 s; the export is in the corpus and the comparison built from it shipped in v0.57.0 (B0g). |
| B0e | **Refresh the layers and rebuild Clean Road Highway on the work PC (v0.54.0).** | (1) ArcGIS ▸ Layers ▸ **Refresh all layers**: the library is 43 layers now; Calibration Point, HPMS F System and Posted Speed Limit are new and come last. Calibration Point is exported with the clause `NetworkId = 2`, a first on a real ArcGIS Pro: if that layer alone fails, send its message from the Layers tab (the other 42 are not affected). Its size is not known from here. (2) ArcGIS ▸ ArcGIS reports: Clean Road Highway and Clean Road Ramp read *built by an older version of the app — refresh it*; refresh them as of the export day. (3) Rebuild the Reports vs ArcGIS and Three-way rows for Clean Road Highway and read the Notes sheet's POINT ROWS and SEGMENTS paragraphs against the counts in [comparison-engine.md](comparison-engine.md) §9n. **2026-11-19: step (1) ran on the work PC with v0.54.0 — 43 of 43 layers, Calibration Point 66,685 rows of `NetworkId = 2`, HPMS F System 883,352, Posted Speed Limit 2,586 (ArcGIS Pro 3.3.5, matched by id, not signed in).** Steps (2) and (3) were run on the dev box with that library and the 2026-11-19 ARS export (§9n "Same-day layers, an ARS export"); the work PC's own rebuild of them is still open. |
| B0b | **Build the three-day comparison on the work PC (v0.52.0; the live-formulas copy since v0.52.1).** | Compare ▸ Three Days Matrix ▸ pick the three days ▸ *Add these three days* ▸ *Compare all*. Tick *Also write a live-formulas copy* first when the auditable copy is wanted, and run `tools/three_day_formulas_check.py` on a copy before it is delivered. The dev box built 10-30 → 11-03 → 11-06 for the three Excel editions ([comparison-engine.md](comparison-engine.md) §9p); the work PC also has the prints. Before delivering a workbook run `tools/three_day_check.py` on it ([verification-and-testing.md](verification-and-testing.md)). |
| B0d | **Check the 2026-11-13 readiness pass on the work PC (v0.53.0; group J has what it left open).** | The dev box cannot reach TSMIS, so these were verified against the mock, a fresh packaged copy and the real bridge only. (1) **Sign-in off the network:** with the VPN off, click Log in — the message should read *The TSMIS site could not be reached … Check the network / VPN connection*, not a raw `Page.goto` error. (2) **The title bar's "Export via"** should name a browser that is installed on that PC (on an Edge-only PC: Microsoft Edge, and the start-up line *Google Chrome isn't available on this PC — exports will use Microsoft Edge instead*). (3) **Updates:** click the version chip — it should answer from `EagleBearerYS/TSMIS-Reports-Exporter` (this is the first release that asks the repository's current name). (4) On each matrix: **Remove all**, click two reports, **Add all**; and on the vs TSN matrix **Export today →** should ask before starting and name how many reports. (5) On a report the main site greys out, an Export tab run should end with the site's message plus the line about the development site, and Export Everything should log that environment as *stopped: …* with the reason rather than *stopped unexpectedly (ReportUnavailableError)*. (6) Note the install folder's path length: over 100 characters the Activity log should say so at start-up. |
| B0c | **Accept the performance work on the work PC (v0.53.0; group I has what it left open).** | Everything was measured on the dev box only. (1) Open the vs TSN, PDF vs Excel and ArcGIS matrix tabs twice each: the first open after the update re-reads every built cell once, the second should be well under a second. A `data\cache\` folder with two small JSON files appears; deleting it only costs one slower open. (2) Start a matrix job and use the window while it runs: tabs and buttons should answer at once, and Task Manager shows a second `TSMIS Exporter.exe` for the job's duration. **If the work PC refuses the child process** the log says `worker processes disabled for this session: …` and the job runs inside the window as before — report that line, it decides whether IT needs to allow the app to start itself. Press Stop mid-job once and confirm the job ends and the next one starts. (3) Rebuild one comparison cell and one three-day cell and confirm the workbooks open and read as before. Their contents were shown identical to v0.52.1's on the dev PC — 34 comparison cells across all six matrices, 18.5 GB of sheet XML, no value differing ([comparison-engine.md](comparison-engine.md), "The equality sweep") — so anything else is a bug. `--self-test` on the work PC should print `comparison writer: direct rows active, 8 package members identical to openpyxl's`; "NOT active" means the speed-up is not in effect there (the output is still right) and is worth reporting. (4) Start the app five times in a row and confirm the window comes up complete each time — a window that shows *The app's interface didn't finish loading* is the fault item 4 of [gui.md](gui.md) ("Where the time went") fixed; send the log if it ever appears. |
| B1 | **The work-PC acceptance run — now against v0.51.1. THE TOP PRIORITY: everything since v0.32.0 is offline-verified only.** | Comparison + evidence output intentionally differ from v0.26.2/v0.27.x: re-run both sides, never reconcile old against new. TSN libraries rebuild once; PDF-sourced workbooks re-consolidate once. Then the carried v0.30–v0.32 items in [the backlog plan §4](planning/v0.30-owner-backlog-plan.md): Retry Edge sign-in, the PDF vs Excel Matrix, a fast-mode dual-format run, a pre-v0.32 partial resume, one Excel-row evidence run. **New for v0.37.0:** a Highway Summary export → consolidate → vs-TSN run, and one Highway Detail evidence generation (its evidence lane just opened — see D1). **New for v0.38.x:** re-consolidate Highway Detail (PDF) and confirm it reports COMPLETE with a clean PDF-vs-Excel cell; let the TSN Highway Detail library rebuild once (v4) and confirm the Report View's DCR + ADT columns are populated; and run a **both-editions Highway Summary** export to confirm one render saves both files in the right order. **New for v0.38.2:** drag a day COLUMN on each by-day matrix and confirm it moves on screen (it never did before); toggle a report chip on a matrix and confirm it responds instantly; and — the one worth watching on a STOCKED TSN library — confirm the matrices repaint quickly after the first render, now that the raw manifest memoizes instead of re-hashing every raw source each time. **New for v0.40.0–v0.41.0 (all comparison-speed work, offline-verified only):** rebuild a few cells and confirm the workbooks still open and read as before (output is byte-identical by construction, so anything else is a bug); and tick **Counts only** under Comparison output, refresh a matrix, and confirm the cells show `counts only — build to certify` in grey with NO workbooks written, that a zero-difference cell reads `match*` rather than a green tick, and that building one for real replaces the preview with a normal green result. **New for v0.41.2 — and note the v0.41.0 line above was untestable until now**: the Counts only checkbox never persisted, so confirm FIRST that it stays ticked, mirrors onto the by-day matrix, and survives an app restart. Then run it over a STALE cell that already has a workbook and confirm the workbook is left on disk untouched and the cell reads **counts confirmed** with a green left edge when the numbers still agree (grey ground, still offering a build — never a green tick). **New for v0.42.2:** consolidate a statewide Highway Sequence (PDF) export and confirm it reports COMPLETE with no ⚠ unparsed-line note — a single printed row the site renders with a blank Highway Group used to be dropped and take the whole 252-route consolidation to partial with it. **New for v0.44.0:** on the DEV site, export one route of each Clean Road report and confirm a workbook lands with the full legacy header (on prod the trio may still fail fast as "currently unavailable" — expected until prod catches up); run Settings ▸ Capture website source once and confirm the folder holds `index.html` plus every module under its site name with the BUILD_DATE in the manifest; open each matrix's add-day picker and confirm every day lists the reports it holds. **Also new for v0.44.0 — RB-6 rode this release:** after updating, every vs-TSN cell reads STALE once because HF-08 moved each TSN dataset's identity token (deterministic bytes); press Rebuild TSN library where offered, rebuild the cells, and confirm the counts come back unchanged — that is the one acceptance leg the reviews could not run offline. Then re-run one folder comparison against an empty other side and confirm it refuses in under a second with the usual "nothing was exported here" message. **New for v0.45.0:** open the ArcGIS tab and confirm it lands on "Reports vs layers" with the library card naming the staged drop's export date and every report as a row (nine greyed *no build yet*); your existing Highway Detail build should read *from an older drop — rebuild* once — rebuild it from the row's ▤ button (a queued job, ~25–30 min) and confirm the row turns green with the drop's date; add an exported day and build one Highway Detail cell, then open its workbook and confirm the Notes state the build's as-of beside the export day. Rebuild one Highway Sequence Excel-vs-TSN cell and confirm its one-sided counts drop (the equate seat, CMP-AUD-246). Collect a support bundle once and confirm a zip is written. **New for v0.45.1:** build the Intersection Detail cells for an export made on or after 2026-09-25 (the site's September Excel edition) — vs TSN, PDF vs Excel, and vs Baseline against an older day — and confirm each builds instead of refusing (no re-export or re-consolidation needed); open one vs-TSN workbook's Report View and confirm Int St Eff-Date differences now count toward Major. **New for v0.45.2:** on the DEV site, export one route of each Clean Road (PDF) edition together with its Excel edition and confirm both files land, the PDF opening on the cover page with every column on one landscape page width. **v0.46.0 — the in-app layer refresh: DONE on the work PC 2026-10-05.** Check ArcGIS Pro passed (Pro 3.3.5, signed in to the rhapps-prod portal, SHS Tolls 27 rows / 33 columns, domain labels) and Refresh all layers exported 40/40 in 83 min with every file's rows equal to the server's count and no warnings; the only notes were the one-time column renames of a manual library (`Shape.STLength()` → `Shape__Length` on 28 line layers, `FROM`/`TO` → `FROM_`/`TO_` on Route Direction — same values, nothing reads them). Drop filed at `ground-truth/Clean Road and ArcGIS layers/All Layers 10.05 (in-app refresh)/`. **New for v0.47.0:** open ArcGIS ▸ **ArcGIS reports** and confirm every report is listed (eight greyed *build coming later*) and the existing builds read *built from older layers*; press **Refresh all reports** (one queued job, report after report — Highway Detail ~25–30 min) and confirm each row turns *current* as of 2026-10-05. Then on **Reports vs ArcGIS** confirm the Excel and PDF rows of Highway Detail and Intersection Detail both read *vs ArcGIS as of 2026-10-05*, add an exported day that has both editions, and build one cell of each — the two editions should agree with each other as closely as their PDF-vs-Excel self-check does. **New for v0.48.0:** after updating, press **Rebuild TSN library** for Ramp Summary, Intersection Summary and the three Clean Road datasets (import `CA HIGHWAYS` / `CA INTERSECTIONS` / `CA RAMPS` into the Clean Road slots first if they are not there), then on the by-day vs TSN matrix build the 2026-10-02 SSOR-prod cells of the nine new rows and the six new PDF vs Excel cells. The dev box measured: Clean Road Ramp 15,204 paired / 10 TSMIS-only / 206 TSN-only, Intersection 16,201 / 260 / 425, Highway 47,746 / 3,989 / 12,337 (both editions alike); the summaries' second editions give their sibling's exact verdicts; every PDF vs Excel cell matches. Different numbers on the work PC are a finding to report, not to reconcile. **New for v0.49.0:** with Settings ▸ "Use development site" on, export one route of any report and confirm the folder is `<today> ssor-prod dev-site`, every file in it starts with that name, and the run report under `output/run_reports` has a Site column reading `dev site: https://tsmis-dev.dot.ca.gov/…`. On the vs TSN matrix pick `SSOR / Prod · dev site`: the new day should say *dev site* and the older days *site not recorded*. **New for v0.49.1:** switch Settings to the production addresses and confirm the dev-site Clean Road days are still offered under `SSOR / Prod · dev site` and build one cell; with that source picked, today's export buttons should be gone and **Export today** disabled, and picking `SSOR / Prod · main site` should bring them back. **New for v0.50.0:** on ArcGIS ▸ **ArcGIS reports** press **Refresh all reports** and confirm the Clean Road Highway, Intersection and Ramp rows each build and read *current*; on **Reports vs ArcGIS** build the 2026-10-22 dev-site cells of all six Clean Road rows (Excel and PDF). The dev box measured Intersection 16,382 paired / 93 build-only / 3 export-only, Ramp 15,214 / 0 / 0, Highway 47,557 / 9,590 / 4,078; each PDF row should match its Excel row. Then rebuild the 2026-10-22 Clean Road Highway vs TSN cell, which used to stop on the blank-postmile rows, and confirm its Notes sheet counts them on routes 001 and 003. Rebuild the CA HIGHWAYS build and re-bless `CRH-SW-E4` against the staged TSN extract. **New for v0.51.0:** on ArcGIS ▸ **Three-way** build the 2026-10-22 dev-site cells of the six rows. The dev box measured, Excel and PDF alike: Ramp 15,204 records on all three, 5 report-differs cells; Intersection 16,122, 2,867 report-differs, 91 missing from the report; Highway 46,791, 69,394 report-differs, 5,862 missing from the report. Open one Report differs list, follow a row's link into the grid, and check its value in the layer the row names (Layers ▸ Open layers folder). On the vs Baseline matrix, compare a Clean Road day against an earlier one and confirm the extract date column is grey and uncounted (Ramp 10-22 against 10-02: 20 differing cells, not 15,234). |

### C. Waiting on the vendor / the site

| # | Item | Unlock |
|---|---|---|
| C1 | ~~**Clean Road exports**~~ — **DONE (v0.48.0).** The export shipped 2026-09-02 and the print editions in v0.45.2; the owner's 2026-10-02 statewide export of both editions (`ground-truth/All Reports 10.2`) unlocked the rest | v0.48.0 ships the consolidators (the print read with pypdfium2), the site-export-vs-TSN comparisons, PDF vs Excel and cross-environment. The site-export-vs-our-ArcGIS-build comparator shipped in v0.50.0 (G1). |
| C2 | **Route History export flow** | Dev-site only, greyed reserved placeholder (stable id 15). |
| C3 | ~~**Statewide Highway Summary PRINTS**~~ — **DONE (v0.48.0)** | The 2026-10-02 export carried 252 prints; `consolidate_tsmis_highway_summary_pdf` reads them into the Excel edition's exact workbook (miles equal on all 252 routes), with vs TSN, PDF vs Excel and cross-environment. |
| C4 | ~~A same-date TSN Highway Summary print~~ **— THERE WILL NEVER BE ONE.** Not a wait; a permanent property | **TSMIS REPLACED TSN.** The site says so on every report cover page ("TASAS — TSMIS has officially replaced the TASAS — TSN database"), and every TSN source we hold is from the one final pull (HD extract REF 2025-09-08; the RD / RS / IS / HS prints all 09/15/2025). The TSN side is a FROZEN historical snapshot and will not be refreshed. See D5 for what that means for the comparisons. |
| C5 | **DEF-01 — permanent/main-site parity** | The frozen output-audit archive is a DEV-site export; equivalence is not established and must not be assumed. Needs a review-ready permanent-site export. Reports wait on the dev site until approved (owner, 2026-10-06), so this unlocks per report as each one moves to the main site; the 2026-10-02 statewide delivery is a dev-site export too. **Since v0.49.0 every run folder records its site** (`… dev-site` / `… main-site`), so a report's first main-site export lands beside its dev-site exports instead of on top of them, and the Compare tab's folders mode compares the two directly (sides `SSOR-PROD DEV` / `SSOR-PROD MAIN`). |
| C6 | **DEF-03 — baseline Intersection Detail (2 decisions)** | Needs a prior **SSOR-prod** Intersection Detail export for a second day. |

### D. Found during the v0.37.0 work — open

| # | Item | Notes |
|---|---|---|
| D1 | ~~Highway Detail (PDF) has no ENV evidence~~ | **DONE (v0.38.3.)** `evidence_highway_detail` gained `env_fields` / `env_locate` / `env_value` / `env_box`, so the TSMIS-vs-TSMIS print lane now covers all five `_pdf` rows. The hooks reuse the vs-TSN TSMIS locator wholesale — same LOCKSTEP walk, same geometry — differing only in the KEY: `locate_tsmis` took a `key_fn`, and the env flavor keys records by the print's own glued Post Mile text (`R012.243`) where vs-TSN keys on the canonical roadbed-aware form. Shipped together with the **vs-Baseline matrix's** evidence lane, which is the same env flavor picked by DAY instead of by environment. |
| D2 | ~~The Reset cleanup misses the two Intersection Excel export folders~~ | **Done (v0.38.0)** — `gui_worker_maint._LEGACY_OUTPUT_DIRS` now lists `intersection_detail`, `intersection_summary` and `highway_summary_pdf`. |
| D3 | ~~`check_report_wiring` only asserts Reset coverage for `fmt == "pdf"` rows~~ | **Done (v0.38.0)** — `test_reset_covers_every_export` now derives from the EXPORT registry and asserts every enabled export's subdir, skipping only the app-DISABLED placeholders. It fails on all three historical omissions. |
| D4 | ~~The Highway Summary vs-TSN cell is PERMANENTLY amber~~ | **DECIDED + DONE (v0.38.2).** Owner ruling 2026-08-18: *"the TSN summary is locked — that is the file we are working with from the old database and we can't change it. If there is a blank spot we just have to disregard it and deal with it."* A MASKED value (`**********`, the figure overflowed its column) no longer makes the build partial: TSMIS replaced TSN, so the print is a frozen artifact and that gap can never close. The build now returns **complete / 0 skipped**, and the masked category is still shown ONE-SIDED with its TSMIS value (`MEDIAN BARRIER: Z- NO BARRIER`, 12,628.607) and recorded in the sidecar as `tsn_masked_categories` — disregarded, never zeroed, never hidden. **A category the print never MENTIONS still reports PARTIAL**, because that signals a parse or taxonomy drift rather than a locked source. `normalization_version` → 2 so an existing library rebuilds once. Red→green in `check_tsn_highway_summary_masked`. |
| D5 | **The TSN side is FROZEN at the 09/2025 cutover — so vs-TSN measures DRIFT, not agreement** | TSMIS replaced TSN, so there is no fresher TSN to pull (C4). Every vs-TSN comparison therefore pairs a live TSMIS export against a fixed September-2025 baseline, and the gap grows every month: at the 2026-08-17 export it is ~11 months, which is what dominates HD's 174,837 differing cells and HS's 89-of-92 differing categories. **Read those counts as migration drift, not defect.** The rows that stay diagnostic are the STRUCTURAL ones — HD's 2,850 only-TSMIS / 11,606 only-TSN (21 unconstructed TSN routes TSMIS doesn't export) and HS's 4 only-TSMIS categories. A canary IS still bindable, because the TSN half can no longer move: bind it to (frozen TSN snapshot × a NAMED TSMIS export), and re-running that exact pair detects TSMIS-side parser/consolidator regressions. It can never go to zero, and should not be expected to. |

### D-arc. Found building "Reports vs layers" (v0.39.0) — open

| # | Item | Notes |
|---|---|---|
| DA1 | ~~The three block effective dates are the weakest columns~~ — **CLOSED 2026-08-20 (v0.39.2)** | The rule was wrong, not just weak. `_block_eff_date` took the OLDEST date among all five member layers — measured on route 001 only, and its own docstring called it a candidate. Measured against the real 2026-08-17 export over 44-46k joined rows, each block's date is its **PRIMARY layer's own**: the travel way IS the roadbed, the median layer IS the median; surface / shoulders / special features / barrier / curb are attributes hanging off it. Falls back to the NEWEST of the rest only where the primary has no covering span (2.3% / 0.1% / 0.4%). **`LB Eff` 56.7%→79.0% · `Med Eff` 55.5%→79.4% · `RB Eff` 57.4%→79.7%**; statewide differing cells **211,448 → 180,078**, fully identical rows **9,525 → 19,132**, no other column regressed, pairing moved 41 rows. Every single-layer and pairwise alternative scored lower and all three blocks ranked identically and independently — a rule, not a fit. Opt-in (`primary_eff`); see DA5. Red→green in `check_arcgis_report`. |
| DA2 | ~~`RU Eff` has no source~~ — **CLOSED 2026-08-19 (v0.39.1)**. The Clean Road build carries `THY_POPULATION_EFF_DATE` from `SHS Population.InventoryItemStartDate` as a build-only 75th column (`chc.BUILD_ONLY_COLUMNS`; `chc.HEADER` stays exactly TSN's 74 because the library loads the raw extract through it as an exact gate, and `chc.ARC_HEADER` is the strict superset the build writes). CONTEXT vs TSN, which has no counterpart; COUNTED in the report comparison. **Measured: 4,470 differing cells on 45,138 matched rows = 90.1% agreement** — 4th-best of the 35 counted columns and above the 87% `Acc-Cont Eff` precedent it was modelled on. Every printed column now has a source; the report comparison has no context columns left. Side effect, disclosed: `RU Eff` is a printed column, so a change in it is a record boundary — records went 51,197 → 51,277 against the export's 51,327 (gap 130 → 50), but only 14 of those 80 new records paired, so one-sided rows grew by 52 (0.1%). Those are places our eff date changes and the report does not split — a small follow-on question, not a regression. **Owed on the owner's machine: the `CRH-SW-E2` clean-road canary re-bless** — the built sheet gained a column, and though it is context (counted cells should be unchanged, as `check_clean_road` proves on the synthetic library) the statewide run needs the staged TSN extract, which the dev box does not have. The old entry, for reference: | The report prints the Rural/Urban effective date on **99.3%** of rows (51,327 rows, 334 blank, 1,194 distinct). The 74-column THY table — TSN's own schema, which ours mirrors — carries eff dates for four blocks (`THY_LEFT_ROAD_EFF_DATE`, `THY_MEDIAN_EFF_DATE`, `THY_RIGHT_ROAD_EFF_DATE`, `THY_ACCESS_EFF_DATE`) but for population carries only `THY_POPULATION_CODE` / `THY_POPULATION_GROUP_CODE`. No date column, so the projection has nothing to print and emits empty + CONTEXT (counting it would be ~45,000 false differences). **The data is NOT missing.** `SHS Population.InventoryItemStartDate` is populated on all 12,706 rows and its as-of distribution matches the report's `RU Eff` in the same rank order — `1964-01-01` and `2010-12-31` lead both, 1,237 distinct layer values vs 1,194 printed — i.e. it IS the printed date. **Closing it is a known pattern**: `THY_ACCESS_EFF_DATE` already carries `SHS Access Control`'s `InventoryItemStartDate` the same way, and that single-layer passthrough shape scores 87.0% (vs ~56% for the three composite dates in DA1), so `RU Eff` should land near it rather than with the weak ones. **Cost, and why it is still an owner call:** it adds a 75th THY column TSN has no counterpart for, so it must be CONTEXT in the clean-road vs-TSN comparison, and it re-shapes the Clean Road build — a canary re-bless. |
| DA3 | ~~A same-date pair has never been run~~ — **CLOSED 2026-08-19** | Run on the 2026-08-19 layer drop, rebuilt as-of 2026-08-17 to match the export. **The vintage gap was not what the differences were made of**: closing eleven months moved the differing-cell count under 2% (see the measured block below). The drift explanation is therefore RETIRED — what remains is structural, and DA1 is most of it. Vintage still has to match for a run to mean anything, so the warning stays; it just is not the answer. Note the as-of does NOT follow the layer library — `resolve_default_asof()` takes it from the staged TSN extract, so a default build off fresh layers still reconstructs 2025-09-08. Set it explicitly in the Clean Road sub-tab's as-of box. |
| DA4 | **The other reports** — Intersection Detail DONE; Highway Log / Highway Sequence / Ramp open | **Intersection Detail SHIPPED**, and it proved the recipe generalizes past the shape Highway Detail set: it is a POINT report, so no segmentation, no merge rule, and it needed NO CA INTERSECTIONS clean-road build first — `IM Intersection Detail` already holds one row per intersection. `arcgis_reports.py` is now the registry the endpoints, the picker and the checks derive from, so the next report is a table row plus its two modules. Measured same-date statewide: 15,177 paired, 8,862 differing cells, 33 of 36 columns ≤1.3%. Its three rules and the residual are [comparison-engine.md](comparison-engine.md) §9l. **Still open:** Highway Log, Highway Sequence, and the Ramp reports (the Ramp ones want the CA RAMPS mapping — group G). **2026-09-02 — the lane is now the ArcGIS tab's MAIN view, a by-day matrix** (`arcgis_matrix.py`, [comparison-engine.md](comparison-engine.md) §12d): every registry report is a row (the unbuilt ones greyed with the reason), each column an exported day, each cell the report's ONE layer build vs that day's export. One build per report like the TSN library (owner decision), stamped with the drop it came from (`arcgis_layers.drop_info`: the manifest's own export timestamp + a content fingerprint) so a fresher drop reads the row stale; the as-of defaults to the drop's export date, never the TSN extract's; a build gates on its own `REQUIRED_LAYERS`. The three Clean Road files are rows too (G1 re-targeted). Locked by `check_arcgis_matrix`. Owed on the work PC: one real build + one real cell through the shipped queue. |
| DA7 | **The Intersection Detail residual — 3 columns carry it** | `ML Eff-Date` 11.8%, `R/U` 8.7%, `HG` 5.6%; everything else is ≤1.3%. The ML/CS Eff-Date class is mostly the export printing a legacy default (`1964-01-01`) where the layer holds a real date — a finding about the report, not a build gap, and exactly what this lane exists to separate. `R/U` and `HG` are span-layer coverage: the carry-forward rule (DA-measured, per column) took them from 84.0%/90.7% to 91.3%/94.5%, and the rest is genuine holes in the layers. Worth one census before treating any of it as a defect. |
| DA8 | **~500 intersections have no Minor approach legs** | 3.2–3.6% of paired rows have the whole CS block blank on our side where the export prints values (CS mast arm/channelization/flow/lanes + Xing Line Lgth). The Major/Minor rule is right — this is the population where the layer records no Minor leg at all. Check whether a 4-way with all-Major legs supplies the cross-street values from the second Major pair before changing the rule. Disclosed in the comparison's Notes as a known weak spot. |
| DA5 | ~~The Clean Road build still uses the OLD block-eff-date rule~~ — **CLOSED 2026-08-20 (v0.39.3)** | Measured, and the DA1 rule wins there too, so it is now the DEFAULT for both builds. The dev box was never actually blocked: the extract is not staged in `tsn_library/` but `CA HIGHWAYS 09.08.2025.xlsx` sits in the corpus. Scored on a same-dated build, 52k joined rows — `LEFT` 57.73%→59.83%, `MEDIAN` 54.37%→62.01%, `RIGHT` 58.85%→60.15%. Confirmed end to end by a same-layers A/B of the statewide comparison: **differing cells 287,193 → 281,393 (−5,800), fully identical rows 2,841 → 3,687 (+846), pairing IDENTICAL at 52,629** — the rule moves values only. **Open, and bigger than the rule:** neither rule explains ~40% on the TSN side (both cap near 60%, where the same columns reach 79–80% against the report). Something else differs between our reconstruction and TSN's table on these columns. |
| DA6 | **Row boundaries are still not aligned — partially fixed, mostly DOWNSTREAM of DA1** | Censused rather than guessed. Of the report's 6,327 one-sided postmiles: **62.3% we never cut at all**, 37.7% we cut and the merge removed. Only **2.9%** of OUR one-sided postmiles are slivers near one of theirs, so the two sets are genuinely independent, not the same boundary misplaced. **Fixed (v0.39.3):** a landmark whose text REPEATS the record before it now starts its own record — worth +85 records (the old rule let an identical description merge). **Not fixed, and the diagnosis matters:** ~63% of our extra boundaries are driven by `LB Eff` / `RB Eff` / `Med Eff` changing, and those columns are still only 79–80% accurate — so most spurious splits are CAUSED by a wrong eff date rather than by a boundary rule. On their side `Description` leads (3,394 of 6,327), pointing at landmark coverage. Chase DA1's residual before treating this as its own defect. |

**Measured 2026-08-19 — the SAME-DATE baseline.** Read off the shipped comparison's own
Summary sheet (an earlier ad-hoc script produced numbers that did not reconcile with each
other or with the export's real row count; those are withdrawn). Both sides 2026-08-17:
the 2026-08-19 layer drop rebuilt as-of the export's day.

| | |
|---|---|
| Source table (the report's OWN build) | 54,649 rows · 252 routes · 102 unplaceable spans / 172 marked anchors |
| Report records | **51,064** (3,585 merged away) |
| TSMIS export rows | **51,327** |
| Paired locations | **45,097** · 5,967 only-ArcGIS · 6,230 only-TSMIS |
| Differing cells | **180,078** on 25,965 rows · **19,132 rows fully identical** |
| Counted columns | **35** — every column the report prints (DA2 closed) |

Per-column agreement is 81–99.5% everywhere except the three block effective dates
(55–57%, DA1). **The ~11-month-gap run of the same export measured 207,030 differing
cells against 206,875 at the same date — 155 apart, under 2%** — which is what retires
the drift explanation: the disagreement is structural, not temporal.

The headline 211,448 is ABOVE that 206,875 only because `RU Eff` joined the counted
columns (DA2): it contributes 4,470 of its own, and the remaining +103 is pairing noise
from 14 rows that re-paired. Read as agreement rather than as a total, the run improved —
a column that was 100% blank now agrees 90.1% of the time.

The 155 are themselves the CMP-AUD-245 fix, not network change: the marker cells that
were being counted as differences. Post-fix, exactly four columns move (`LB #Ln` −76,
`LB Wid` −77, `RB OT-TO` −1, `RB OT-TR` −1) and the other thirty are identical.

### D-3w. Found by the three-way comparison (v0.51.0) — open

"Report differs" = TSN and the ArcGIS layers agree and the TSMIS report does not. These are
the first readings of the 2026-10-22 dev-site export against the 2025-09 TSN extracts and the
2026-10-05 layers ([comparison-engine.md](comparison-engine.md) §9o). They are findings about
the REPORT, not migration drift (D5), but they come from a dev-site export: confirm each on a
main-site export (C5) before raising it with the TSMIS team.

| # | Item | Notes |
|---|---|---|
| TW1 | **Routes 101 and 099: the Clean Road Highway export leaves the median and the right roadbed blank** | About 2,100 of route 101's 2,939 rows have the median columns and the right roadbed's lanes and widths blank (only its surface type is filled); on route 099 the median on 803 of 1,495 rows, the right roadbed on 518. The 10-02 export is the same. TSN and the layers both carry a divided highway there. About 26,000 report-differs cells: 90% of the median block's, 67% of the right roadbed's. The largest single finding. **Gone from the 2026-11-06 dev-site export** (found 2026-11-09 by the three-day comparison, [comparison-engine.md](comparison-engine.md) §9p): route 101 has neither block blank on any of its 4,124 rows (2,277 and 2,100 of 2,931 on 10-30 and 11-03), route 099 on none of 1,800 (901 and 518 of 1,495). Confirm on the work PC by rebuilding the Three-way cell for 11-06, then close. Route 096 carried the same blanks on 11-03 only (every one of its 273 rows; 323 rows and no blanks on 10-30 and 11-06). |
| TW2 | **The left roadbed lags a change by one segment** | 19,365 report-differs cells in the left-roadbed block; in 10,447 the site's value is the previous segment's TSN value (the previous one's alone 7,426 times, the next one's alone 706). Check a few in the raw per-route export before raising it. |
| TW3 | **The district code lags a county line** | 101 cells: the site carries the previous county's district into the next county's first segment (005 MER 0.794 reads 06, not 10). |
| TW4 | **Intersection begin dates are the geometry date** | `INX_MAIN_BEGIN_DATE` 1,961 and `INX_CROSS_BEGIN_DATE` 502: the site writes the geometry date where TSN and the layer carry the leg's own date. Known since v0.50.0 as an ArcGIS difference; TSN now confirms the layer. Seg order IDs blank or different: 290. |
| TW5 | **76 intersections gone from the 10-22 export** | Route 072's LA part (65) and route 083 (11) are in TSN and the layers but not in the 10-22 export (the 10-02 export misses 15). Five route-071 ramp descriptions dropped "RTE 83/" in the same export. Check a later export before calling either a defect: route 083 may have changed after the 2026-10-05 layers. **2026-11-19: still missing.** The ARS export of 2026-11-19, against layers refreshed that morning, leaves out the same 76 (072 LA 65, 083 SBD 11) of the Intersection vs layers comparison's 94 build-only rows; the other 18 are single intersections on 18 routes. Same-day layers rule out a layer change, so this is the site's file. |
| TW6 | **Three-way for the other reports** | The engine is report-agnostic (`three_way.ThreeWaySchema`); a report needs a TSN source, an ArcGIS build and an adapter. Highway Detail and Intersection Detail have both. Not requested yet. |
| TW7 | **The site reads a span's end point as inside it** (found 2026-11-03) | A segment that begins where one span ends and a gap begins reads the ended span's value. SHS Special Feature R has no span over 001 LA 3.453–3.613, yet the export prints `Z` on the row from 3.453. The site's `queryRangeLayer` matches `m <= ToARMeasure`. The 473 Special Features cells where our build is blank and the site has `Z` are rows the layer leaves without a span; check how many begin where a span ends before raising it. TSN writes `Z` for "none" by convention. |
| TW8 | **`THY_TOLL_FOREST_CODE` is the raw Forest_Hwy flag** (found 2026-11-03) | The site writes SHS Forest HWY's `1` where TASAS codes a forest highway `2` (`1` is TASAS's toll code), and it never writes a toll: it reads only layer 115 (`clean_highway.js`). 188 report-differs cells (TSN and the build say 2) and 974 where all three differ (TSN 0). On toll roads the site writes 0 against the build's 1 on 330 cells; TSN agrees with the build on 77 of them. Since 2026-11-19 the two-sided ArcGIS vs TSMIS comparison reads the build's codes as the site writes the column (forest 2 as 1, toll as none; the owner: the TSMIS version is the default), so this finding shows in the vs-TSN comparison and the three-way only. |
| TW9 | **The site's layers changed after the 2026-10-05 library** (found 2026-11-03) | Ramp: the 2026-10-02 export matches our build exactly (0 cells); every one of the 20 cells on 10-22 is a later edit. Five route-071 ramps carry a re-inventory dated 2026-05-21, and SHS Ramp gained rows for `094_002700` / `094_003100` (SHS Ramp Pt already had both points; the 10-02 export left their attributes blank, as our build does). SHS Travel Way L has no span on route 036 past HUM 20.422 in the library: left lanes and travel-way width are blank in our build on 162 rows through TRI, SHA and TEH (322 cells), filled in TSMIS and TSN. Refresh the layers and rebuild before reading any of these as a defect. |
| TW10 | **Equations the Equation Points layer does not carry** (found 2026-11-03) | 204 `THY_EQUATE_CODE` cells: TSMIS and TSN mark `E` where the layer has no point (001 LA 3.613, 001 SLO R60.261). The site derives its equations from the LRS calibration points (two at one odometer with different postmiles, `hsl.js`), which the library does not export. |
| TW11 | **The export prints inventory the library retired at a 2025 recalibration** (found 2026-11-03) | Where a project's inventory replaced the old at a recalibration, the library's current span carries the project, and the old spans are retired that day, end-dated to the project's start. The 10-22 export prints the old ones, and TSN, older, agrees with it. 099 KER 22.092–28.055 (calibration 2025-05-02): SHS Median H, 22 ft, from 2014-01-27 where the export has the J, 46 ft of 1984 and 1990, and Travel Way R 4 lanes, 48 ft where it has 3, 36 (300 build-only cells). 099 MAD R7.408–10.001 (2025-05-01): the 2022-08-29 widening (76). 101 SB 2.052–4.589 (2025-03-02): the 2022-10-13 widening (138). Check whether the dev site reads the LRS as of an earlier date before raising it. |
| TW12 | **The Highway build's remaining raw-layer disagreements** (open, 2026-11-04; v0.51.2 took them from 458 cells to 2) | By `tools/clean_road_layer_check.py` the v0.51.2 build differs from its own layers on 2 cells of 1,459,913 judged (10-30 layers): 001 SB 12.504–12.505's median date (the build keeps the span that begins 11.7 miles earlier, the site's tie-break the 0.001-mi span's), and 004 SJ 19.84–19.867's Special Feature L (no span at the midpoint; the layer's .19.99 → .19.84 runs backwards and the site snaps to .19.867 → .19.877). Beyond the check's reach: the site reads a span's end point as inside it and snaps to the nearest span within 0.005 mi where a layer has a gap (005 TEH 33.34–35.11 Special Feature R, 005 LA 28.939–29.255 Median, 038 SBD 4.252), and reads by AR where a layer's postmiles sit off its AR (070 BUT R21.321–21.392's inner shoulder L: 0.035 mi; the build reads the span the postmiles say). The v0.51.1 residual (227 base-row cells, 61 on 680 SOL, 170 window-clipped other-roadbed cells) traced to five placement rules, all changed in v0.51.2 ([planning/cleanroad-highways.md](planning/cleanroad-highways.md)). Not a blocker at this size; a cluster that grows is. |
| TW13 | **The site's Clean Road Highway file changes from run to run with no data change** (found 2026-11-17) | Six export days (2026-10-02, 10-22, 10-30, 11-03, 11-06 SSOR; 11-13 ARS), rows keyed on route + county + prefix + postmile + suffix. 238 of 252 routes have the same row count on every day. Route 001 has a different count on every day (2,673 / 2,699 / 2,505 / 2,661 / 2,769 / 2,800); 005 has 3,214 on 10-30 and 3,458 on the other five; 003 runs 336 / 286 / 198 / 335 / 336 / 329; 002 has 133 on 11-06 and 212 otherwise; 096 has 273 on 11-03 and 323 otherwise. Rows present the day before and the day after and missing on the day between: 240, 672, 173 and 273, nearly all attribute-change rows, on those routes. One case end to end: SHS Barrier and SHS Curb Landscape both change at 001 ORA R0.170 (OBJECTID 8 → 16 in each layer); the site's file has a row there on 10-30 only, and on the other five days prints the old values through to R0.204. The Highway Log pipeline swallows a failed or cut-short layer query (`catch { break; }`, pages requested without an order), which would produce exactly this, but the cause is not confirmed from here. Ask the vendor; a cheap test is two exports of route 001 taken minutes apart. Until it is fixed, part of every Highway comparison's one-sided rows on these routes is the site's own run-to-run difference. |
| TW15 | **What the Highway one-sided rows are** (measured 2026-11-18 on the 2026-11-06 export, 10-30 layers, build version 3) | 51,322 paired, 3,180 only in the build, 1,889 only in the site's file, 45,236 differing cells; the build has 2,365 zero-length rows. The two build rules of 2026-11-17 are done (a point belongs to its roadbed; every landmark, equation side and county end is a row), which paired 2,176 more rows and took the site-only rows from 4,065. **None of the classes left is a build artifact**; each is measured, with its cause, in [planning/cleanroad-highways.md](planning/cleanroad-highways.md) "What is left on the Highway file": rows the site's change-point scan never makes (TW17: 1,182), one-day losses (TW13: 266), the same boundary keyed up to 0.005 mi apart (245 pairs), the first segment of a postmile space listed under another key (321), site rows at retired LRS boundaries (TW16: 1,134 of 1,222), equations (TW10 / TW18: 275), rows with no postmile (186). Method: classify every one-sided row by what changes against the row that ends where it begins, then test each suspected cause against the paired rows as a control (the scripts are kept with the corpus's Clean Road analysis files). |
| TW14 | **The vendor's source list against the site's code** (2026-11-17) | The list (2026-11-16, [planning/cleanroad-highways.md](planning/cleanroad-highways.md)) names attributes the site's file has no column for (posted speed limit, toll facility name, through lanes; ramp side of highway, length and lanes), a toll type its code does not read (TW8), a ramp create date the file leaves blank, and for Intersection a `Master Intersection` layer on another service that the site's code does not read (it reads the IM tables, as the build does). **Owner, 2026-11-18:** add the three layers; the Intersection source he will come back on. Calibration Point #1, HPMS F System #91 and Posted Speed Limit #107 are in the layer refresh since then (B0e owes the first export). **Owner, 2026-11-22:** a comparison built from the Master Intersection layer beside the IM-tables one, labeled, and the default for problems raised with the vendor; the work PC exported the layer the same day and the comparison shipped in v0.57.0. A difference only that comparison shows lies in the layer, a copy someone refreshes by running tools, not in the report. |
| TW16 | **The site's range queries keep retired LRS rows** (found 2026-11-18; the mechanism behind TW11) | Every range-layer query filters on the inventory dates alone (`getDateFilter`: `InventoryItemStartDate` / `EndDate`); only landmarks and route breaks ask for `LRSToDate IS NULL`. For the 18 layers the change-point scan reads, that keeps 434,092 retired rows beside 172,749 current ones on 2026-11-06. `_lrsDedupRetired` drops a retired row only where a current one has the same postmile extent and start date, and `_lrsPickCurrent` only where both hold the lookup measure. Where a recalibration came with new inventory the retired rows stay, at stale AR measures: their begins become change points (1,134 of the 1,222 site-only attribute rows lie under a retired row, against 71% of paired rows) and their values can be read (0.71 differing value cells a paired row where a retired row lies over the place, 0.42 where none does). Not yet replayed cell by cell. The fix on the site is the as-of filter the build uses (`LRSFromDate <= day < LRSToDate`). |
| TW17 | **Rows the site's change-point scan never makes** (found 2026-11-18) | `hl_queryAttributeChangePairs` collects the FromARMeasure of 13 layers on `_P` routes and 5 on `_S`. Measured on 2026-11-06, each a build row with no site row: **660** where only a layer outside that list changes (SHS Special Feature R #135: 290; a city's END: 356, since only city begins are rows; tolls and forest 10; non-add 2), though `clean_highway.js` lists every one of those columns as a record trigger; **200** where a span ends and none follows, since only a span's begin is a change point (080 CC 2.538: the barrier ends, the site's row runs on to 2.565 with it); **142** on the left roadbed of an independent alignment, where only the five left-roadbed layers are scanned (080 NEV R5.934L to R8.835L, the median barrier); **180** lost to a duplicate check with no county in its key (`_pmKeyOf`, `_attrPmBest`, `basePmKeys`: one change point per PM prefix + postmile + suffix on a ROUTE, dropped when any landmark on the route holds that key): 6.7% of the missing rows against 0.08% of paired rows have a landmark in another county at their postmile, 3.9% against 0.3% another change point. In each the site's file carries the old value on to its next row. |
| TW18 | **Equations and the left roadbed at a boundary: what the layers cannot say** (found 2026-11-18) | (1) The site pairs the postmile network's calibration points into equations (`queryEquationPointsFromNetwork`); the Equation Points layer lacks part of them (TW10), which leaves 275 site-only equation rows and 190 zero-length rows where the site's row is an equation and the build's a landmark. Calibration Point is in the refresh now (TW14); wire and measure it on the first real export, with the postmile-space ends it gives for free. (2) At a postmile where two stretches meet the site reads the left roadbed at the LRS's own translation of the postmile, which lands either side of the boundary by less than 1e-5 (001 SLO R7.531 reads the stretch that begins, 001 MEN R56.064 the one that ends). The comparison takes either (`_settle_point_rows`). (3) The site's county-end row reads the left roadbed from an EARLIER stretch where the left alignment's measure runs past the right's (001 ORA 33.719: surface C, shoulders 12 / 10, where the county's last stretch has H, 8 / 8): its `CE_TOL` cut keeps only spans that end before the right alignment's boundary. (4) Highway Detail's layer build still reads the point layers the old way (`site_points=False`); it can take these rules after its own measurement. |

### E. Hygiene / low priority

| # | Item | Notes |
|---|---|---|
| E1 | ~~**5 grandfathered silent-swallow baseline entries no longer match**~~ | **CLOSED - 2026-08-31.** The count had drifted to **7** (the roadmap said 5): `day_matrix._folder_newest_mtime` x2 went with the v0.40.x consolidation onto `artifact_store.newest_report_file_mtime`, plus entries in `artifact_store`, `auth_nav`, `edge_device` and `owned_dir` whose enclosing def moved. Pruned with `check_silent_swallows.py --write-baseline` while the scan reported **0 NEW** swallows, so nothing new was grandfathered: the diff is **7 removals, 0 additions**, 113 entries retained. The check now reports 0 stale. |
| E2 | ~~**33 ruff F401s in `build/check_*.py`**~~ | **CLOSED - already done (v0.38.2); the line was stale.** Verified 2026-08-31: `ruff check --select F401 build` reports **All checks passed**, and `pyproject.toml` selects F401 with per-file ignores only for `scripts/common.py`, `scripts/gui_worker.py` and `scripts/matrix.py` - none for `build/`. So the rule is live there and finds nothing. |
| E3 | **gh-pages landing-page regen** | Owed since v0.17.0; website only ([website.md](website.md)). |
| E4 | **Clean-road sliver policy** | The 0.001-mi boundary-calibration class (rows keyed 9.256 vs 9.257) pairs one-sided today; a few hundred statewide. |
| E5 | The smaller standing items | In the themed sections below: cancel-latency, console `run_cli_multi` coalescing, the wide-layout visual check, the shared whitespace-collapse helper, and doc/comment reference drift. Narrow-mode polish is already closed. |
| E9 | ~~**`check_updater` had a wall-clock flake that could fail a RELEASE**~~ | **CLOSED - 2026-08-31, found the hard way.** The v0.42.1 `release` workflow failed on `a persistent marker denial is retried within the bounded window` while `checks` passed TWICE on the same commit, so no GitHub release or assets were published until the job was re-run. The test drove `_wait_for_helper_ready` with a 0.01s budget and asserted the bounded loop polls more than once; on a loaded runner the first `read_text` can consume the whole budget, giving exactly one read. Widened to 0.5s against the same 0.001s interval (~500x headroom, still half a second) - test-only, no product change. |
| E6 | ~~Comparison speed — the two measured leftovers~~ — **CLOSED 2026-08-20 (v0.40.1)** | **(a) DONE.** Both sides were read twice: the loader read the consolidated TSMIS and the TSN workbook, then the Report View re-opened and re-parsed the same two files for its own columns. Those columns now ride the read the comparison already performs, with the projections factored so the capture and the standalone reader share ONE expression, and a fallback re-read whenever a caller doesn't thread the dict. **Interleaved 3 paired rounds on statewide Intersection Detail: 229.2s → 191.7s, 16.4% (1.20x), package digest identical across all six runs.** The re-reads themselves measured 14.0s (ID) and 27.9s (HD). Applies to the two Excel comparators and their two PDF flavors; guarded in `check_compare_{intersection,highway}_detail_tsn` (red-tested: removing the capture fails the gate). **(b) NOT TAKEN, now measured rather than asserted.** The one available lever was swapping openpyxl's pure-Python serializer for `lxml`: it produces **different bytes** (`8bbc51f8…` vs the canonical `4590abe3…`) and is worth **~2%** — it fails the byte-identity bar and buys nothing, besides adding a compiled dependency to the frozen work-PC bundle. An undistorted phase breakdown of the current 129s ID comparison shows why there is no hot spot left: `_write_data_sheet` 31.0s (24%), `_write_snapshot_sheet` 21.9s (17%), `_write_report_view` 20.5s (16%), `_write_comparison` 16.4s (13%), input loading 12.0s (9%), everything else 27.3s (21%). Writing is **70%** of the comparison, spread across four writers each serializing content the workbook must contain. The only remaining lever is writing LESS, which changes the output — see the note below. |
| E7 | ~~**The startup Edge sign-in check never says whether it WORKED**~~ (owner, 2026-08-20) | **CLOSED - v0.42.1.** `_maybe_active_env_check` announced the check and `_on_active_env_done` closed with a bare "Background sign-in check finished.", outcome-free by design - so the pane confirmed a check ran and never whether the saved session is good, the one thing wanted at startup. It now ends on ONE line built from the fields the check already posts (`via_device` / `signed_in` / `had_file` / `reason`): device sign-in, saved sign-in still works, NOT signed in + why, or stopped early having re-checked nothing. That last case is deliberately NOT phrased as a failed sign-in. UI-neutral per the console-free rule; four outcomes locked in `check_gui_bridge`. |
| E10 | ~~**Excel vs TSN reports ~311+ PHANTOM one-sided rows from the equate convention**~~ (found 2026-08-31, from an owner question) | **CLOSED - 2026-09-02 (CMP-AUD-246).** Census first, through the shipped loaders on the 2026-08-31 pull: the PDF edition paired **444** TSN keys the Excel edition missed and **444 of 444** were the equate seat (214 annotation rows, 229 `E`-suffixed targets, 1 data row at an annotation postmile the export had seated an `E` on) - the "137 unattributed" were annotation rows the first count had not recognized. TSN declares 998 relations statewide, every one a bare-postmile `EQUATES TO` annotation followed by exactly one `E` row of the same route, none unclaimed. The fix mirrors the self check with TSN in the print's role: `compare_highway_sequence_tsn._load_pair` derives the relations from the loaded TSN rows (`equate_relations`) and seats the export's suffix on the target row BEFORE the keys are built (`seat_equate_suffixes`; fails open - no record, no unique row, or a suffix on both rows leaves the relation as exported; a multi-row target resolves by the row printing TSN's Description). Nothing else moves: the annotation's Description/HG/FT stay compared and counted, so the by-design equate differences stay disclosed. **Bound 7.9 canary pair: 57,072 / 3,422 / 12,732 -> 57,518 / 2,976 / 12,286 (+446 paired per side, 0 pairs lost), differing cells 30,005 -> 30,954** (the newly paired annotations carry their by-design cells); 2026-08-31: 56,613 / 3,366 / 13,191 -> 57,052 / 2,927 / 12,752. Seated 224 (7.9) / 220 (8.31) of 998; the residual PDF-pairs-Excel-misses is 47 / 39, all still equate rows the export lists elsewhere or ambiguously. **PDF-vs-TSN byte-for-byte unchanged** (8.31: 57,035 / 2,943 / 12,769, 29,569 cells before and after). The evidence adapter loads through the same pair loader. Red->green in `check_compare_highway_sequence_tsn` (11 checks fail pre-fix); the Summary + Notes disclose the seat counts per run. Existing workbooks keep their old bytes until rebuilt. The release-version gate in `matrix_state.producer_identity` marks an older release's comparison stale; `check_matrix_producer_version` verifies that upgrade behavior. |
| E8 | ~~**The support bundle refuses to build when a TSN library carries BOTH sidecar shapes**~~ (found 2026-08-31, during RB-5) | **CLOSED - 2026-09-02.** `evidence._state_entries` no longer collapses `_state/` into its parent: every sidecar is bundled under its REAL relative path, so the organized `consolidated/_state/X.outcome.json` and the legacy sibling `consolidated/X.outcome.json` are two members, the duplicate-member guard stays, and the bundle now also shows whether an install has organized its state. Red->green in `check_evidence_bundle` (`test_both_sidecar_shapes_bundle`: pre-fix the collector returned ok=False and wrote no zip). |
| E11 | **Unicode representation-only label** (`RB5-R2-FU-001`) | Still open after H2 closed. `compare_core.representation_only` strips non-ASCII letters, so `CAÑON` vs `CAON` is incorrectly labelled representation-only. Verified with synthetic input on 2026-09-05. The difference remains flagged and counted; fix the disclosure classification while preserving comparison truth and totals. |


> **Where comparison speed went next — SHIPPED in v0.41.0.** E6(b) closed with
> "writing is 70% and every byte of it is required", which is only true while the
> workbook is the deliverable. **Counts only** (`mode="preview"`) skips that 70%
> rather than shaving it: the comparison runs in full and returns its typed
> truth without writing anything — statewide Intersection Detail 185.9s → 20.4s
> (9.1x), counts identical to the build's including the per-column breakdown.
> The design constraint named here before it was built held: a preview commits
> no artifact, so it has no generation and cannot certify a cell, and it is kept
> that way structurally (its own store, outside `_staleness`; never `mx-match`;
> cleared by a real build). See [comparison-engine.md](comparison-engine.md) §2c.

### F. Design-first / gated — **NOTHING OPEN.** All of F is shipped (verified 2026-08-18)

F was stale: it read as an unstarted architectural project long after the work had
landed. A Step-0 code verification of all 13 owner observations (2026-08-18, at the
owner's "you can do all the F") found **every one already implemented** — most in
v0.30.0–v0.32.0, the last one fixed that day. The evidence, item by item:

| # | Item | Verified state |
|---|---|---|
| F1 | **Output-model unification** (items 9 / 10 / 11 / 13) | **DONE.** Its own spec has said "RESOLVED IN EFFECT" since 2026-07-23. Re-proved in code: all three export surfaces (`exporter`, `exporter_parallel`, `gui_worker_export`) default to `output_run_dir(src, env)/subdir` — there is no second export layout; `paths.py` owns every comparison tree (`comparisons_root` / `manual_comparisons_dir` / `arcgis_comparisons_dir`); `resolve_route_file` front-anchors the run identity on per-route files and `stamped_consolidated_filename` on consolidations. |
| F2 | ~~sol-002 — export-engine mechanics~~ | **DONE, and the Sol dispatch is moot** (owner, 2026-08-18: "that sol plan was from way before"). Its charter was item 12 + the export side of 9/13, all shipped in v0.32.0: coalescing runs on BOTH paths — `run_export_combined` (standard) and `run_export_parallel_combined` (fast mode) — guarded by `check_coalesce_editions`, with `check_route_file_naming` holding the dated-name contract. |
| F3 | The [app-consistency backlog](planning/app-consistency-backlog.md) | **DONE — 13 of 13.** 1 (`compare_timings` wired into `gui_worker_matrix` for logging + ETAs) · 2 (`pdf_excel_matrix.py`) · 3 (`check_report_wiring`) · 4 (**was a real bug — fixed v0.38.2**; the day-column drag persisted but never repainted) · 5 (`day_out_path`/`out_path` embed day + source + baseline token) · 6 (`list_output_days_for_report` behind the consolidate picker) · 7 (`manual_comparisons_dir()`) · 8 (`get_compare_folders` filters, folder-kind) · 9/10/11/13 (F1 above) · 12 (F2 above). |

Its one living descendant, **item 15** (a consolidate-style day dropdown for FILE-kind
manual comparisons), **shipped in v0.38.2** — see the Compare-tab entry below. This
whole family is now closed.

### G. The next large build

| # | Item | Notes |
|---|---|---|
| G1 | ~~**CA INTERSECTIONS + CA RAMPS clean-road builds**~~ (DEF-05) — **SHIPPED v0.50.0 (2026-10-23).** Both builds exist and all three Clean Road rows compare against the site's export, both editions each ([comparison-engine.md](comparison-engine.md) §9n). They follow the site's own pipelines (`clean_intersection.js` / `clean_ramp.js`). Measured on the 2026-10-22 dev-site export vs the 2026-10-05 layers: Intersection 16,382 paired, 4,079 differing cells (2,548 of them the begin dates the site fills with the geometry date); Ramp 15,214 paired, 20 cells; Highway 47,557 paired, 169,817 cells. The vs-TSN comparison of the two new builds is not wired (no request). The old entry: **re-targeted 2026-09-02 to the Reports-vs-layers matrix** | On the v0.29.0 CA HIGHWAYS pattern; mappings already censused in [planning/cleanroad-highways.md](planning/cleanroad-highways.md). The site now exports all three Clean Road files, so each build is a ROW of the ArcGIS tab's matrix (`arcgis_reports.py` already lists `clean_highway` / `clean_intersection` / `clean_ramp`; Highway's build exists; the site's exports consolidate since v0.48.0, so what its row waits on is the build-vs-export comparator): our build vs the site's export, TSMIS vs TSMIS. The vs-TSN comparison of the same builds stays available on the Clean Road sub-tab pattern. The two TSN slots are live since v0.48.0 (the site exports compare against them). |

### H. The bounded output-audit program — COMPLETE: RB-6 MERGED 2026-09-02, shipped in v0.44.0

The post-comparison output program
([START-HERE.md](planning/post-comparison-perfection-output-audit/START-HERE.md))
completed Stages 1–3 and all six implementation bundles. Its records remain
available for the evidence and decisions behind the shipped fixes.
**All six bundles are merged.** RB-5 merged 2026-08-31 after two independent
review approvals and shipped in v0.42.0 (H1 and H2). RB-6 — the last — was
implemented 2026-08-31 on `hotfix/rb-6-hygiene-and-guards`, returned once for
the HF-08 post-rebuild evidence (`RB6-R1-EG-001`, supplied), approved by two
independent reviews and **merged 2026-09-02 (`154e83b`); it shipped in v0.44.0**
(H3–H5). What the program leaves behind is not code: the ONE-TIME vs-TSN
re-comparison HF-08 forces after the update (B1), and the VEN-01 vendor defect
that only a corrected export can close.

| # | Item | Bundle | Verified state (H3–H5 re-verified 2026-08-31, during RB-6 Stage 4) |
|---|---|---|---|
| H1 | ~~**HF-06 — Highway Sequence self-check equation classification**~~ (PCOA-FINAL-011, P1) | RB-5 | **CLOSED — v0.42.0.** The self check normalizes the by-design equate relation before comparing: statewide **3,714 → 7** differing cells over the same 60,254 locations, the seven survivors being genuine one-sided `E` markers that must keep reporting. Pair-aware, so the moved suffix closes too; fires only where the print declared an equate; a duplicate postmile group it cannot resolve by content is left alone. HSL vs-TSN counts unmoved. |
| H2 | ~~**HF-09 — representation-only difference classification**~~ (PCOA-FINAL-013, P2) | RB-5 | **CLOSED — v0.42.0.** Five families gain one Summary line saying how much of the differing-cell total is punctuation/spacing/quoting/case rather than data (HL 1,243, HSL 12, ID 1, RD-PDF 3, plus Clean Road). Disclosure only — every cell keeps its `D` state and every published total is unchanged, proved base-vs-head per family. Follow-up **RB5-R2-FU-001**: the class key keeps only ASCII, so a dropped accented letter can be *labelled* presentation-only; it stays flagged and counted. |
| H3 | ~~**HF-07 — missing-side fast fail and export coverage truth**~~ (PCOA-FINAL-015 / -018, P2) | RB-6 | **CLOSED — merged 2026-09-02, shipped in v0.44.0.** The preflight refuses through the empty side's OWN loader before anything is parsed: measured on the real 217-print statewide Intersection Detail export, **439.9 s → 0.49 s**. The export-only set had to be re-derived — `highway_summary` gained its comparisons in v0.37.0, so it is `ramp_summary_excel` / `intersection_summary_pdf` / `highway_summary_pdf` now, still 343 of 2,380 files (14.4%). |
| H4 | ~~**HF-08 — TSN normalization identity determinism**~~ (PCOA-FINAL-017, P2) | RB-6 | **CLOSED — merged 2026-09-02, shipped in v0.44.0; the one-time re-comparison it forces is owed on the work PC (B1).** Root cause ESTABLISHED and it is **two** clocks: openpyxl stamps `docProps/core.xml` with the wall clock at save, and `zipfile` stamps every member's `date_time` at MS-DOS two-second resolution — which is why early probes looked clean by luck. Both are pinned at an opt-in save boundary used only by the TSN library. **Expect ONE full re-comparison after this merges**: the fix moves every dataset's identity token once, by design. |
| H5 | ~~**HF-11 — source-side escalation and must-not-regress guards**~~ (PCOA-FINAL-020 / -021 / -022) | RB-6 | **CLOSED — merged 2026-09-02, shipped in v0.44.0; VEN-01 stays open on the vendor's side.** Both prose guards are executable and fail against a deliberate regression; no `scripts/` change. Route 140 became [VEN-01](vendor-escalations.md) — and the census sharpened it: the four columns are blank on **one day only** (2026-07-23), complete two weeks earlier, complete in that day's own print, complete on the same day's route 138. |

**Read the plan against today's code before starting, not just as written.** It
froze at **v0.35.0** and the tree has moved thirteen releases since. RB-6's
implementation had to correct three stale scope statements against live code —
the export-only set, the count of supported TSN datasets, and one print family
the plan assumed had a parser — all recorded in
[RB-6/IMPLEMENTATION.md](planning/post-comparison-perfection-output-audit/hotfix-bundles/RB-6/IMPLEMENTATION.md).
`IMPLEMENTATION-PLAN.md` remains authoritative over the per-bundle `BUNDLE.md`,
and every Stage 4 must record the exact clean `main` base before touching code.

**Weigh the process cost honestly when ranking this.** Each bundle carries two
independent adversarial review rounds, and RB-2 consumed ten of them on column
widths. Per the standing proportionality rule, match review depth to what the
change can actually break: H2 cannot move a single count by contract, and H1 is
scoped to one comparator's self check.

### I. Performance — what the 2026-11-12 work left open

The responsiveness and comparison-speed work (released in v0.53.0) took what was
measured and safe:
memoized matrix snapshots, the direct row writer, cheap loads, matrix jobs in a
worker process, one grid refresh per finished job, the page-server queue. What
it measured and did NOT take is below, largest first. The record of what shipped
is [gui.md](gui.md) ("Where the time went when the app felt slow"),
[comparison-engine.md](comparison-engine.md) §2b and
[planning/vs-tsn-comparison-speed.md](planning/vs-tsn-comparison-speed.md).

| # | Item | Notes |
|---|---|---|
| I1 | **Two lanes instead of one task gate** `[L]` | The app still runs ONE task at a time: `TaskCoordinator` holds a single claim, a second matrix job queues, anything else is refused. The jobs that matter no longer compete for the interpreter (matrix jobs run in their own process), so the gate is now the only thing stopping an export from running while a comparison builds. Design: a **browser lane** (export, sign-in, check, website capture — everything that drives Edge or the TSMIS session) and a **compute lane** (consolidate, compare, matrix jobs, ArcGIS builds), each keeping today's single claim and epoch-stamped terminals; the state snapshot carries one task per lane and the page shows two progress strips. To settle first: an export landing in a day folder a consolidation is reading (the fingerprint already detects it — decide refuse vs re-run), which lane Stop addresses, and how the one log pane attributes interleaved lines. Not a small change: every `_claim_task_error` caller and every `S.st.task` reader in the page assumes one task. |
| I2 | **Several matrix cells at once** `[M]` | With jobs in child processes, a matrix job could build N cells in N processes. Bound it by memory, not cores: measure the peak working set of a statewide Highway Sequence and Clean Road Highway cell first, then cap N so the largest pair fits the work PC. Cells that share a TSN library or a consolidated workbook must not rebuild it twice (today's in-job reuse is per process). |
| I3 | **PDF consolidation is one process** `[M]` | Consolidating a PDF edition parses route after route with pdfplumber on one core. Routes are independent, so a process pool is the largest remaining wall-clock win for PDF editions. The per-route workbook writer was already taken from 10.2 s to 0.9 s on a 3,000-row route; parsing was not touched. |
| I4 | **The writers still on a cell object per value** `[S each]` | `compare_core._SheetRows` serves the four big comparison sheets and the three-day grid. The Report View writers (Highway Detail, Intersection Detail), the three-way workbook, the three-day list sheets and the live-formulas copies still build an openpyxl cell per value. Same acceptance bar as the rest: every package member byte-identical against `main` (`check_xlsx_fast_rows` plus an A/B on real exports). |
| I5 | **The commit's read-back and the zip** `[S]`, needs a decision | On the largest workbooks about 5 s goes to re-reading the counts out of the finished package (`_comparison_counts_from_xml`) and about 4 s to deflate. The read-back is a guard on what was written, so removing it is a correctness decision, not a tuning one. A lower compression level leaves every member's content identical but changes the package bytes and its size — decide whether the output lock is on members (as checked today) or on the file. |
| I6 | **Loading the site's own exports** `[M]` | `xlsx_fast_read` shortcuts apply to workbooks this app wrote (inline strings, no `<dimension>`). The site's exports carry `t="str"` cells and a dimension, so their loads are unchanged. A streaming reader for the loaders would cover them; it has to return openpyxl's values and types exactly (`check_xlsx_fast_read` is the model). |
| I7 | **The classic Consolidate / Compare tabs and the evidence camera run in-process** `[M]` | Their workers carry callables and typed results that do not cross a process boundary as they stand, so `job_host.hosted` leaves them on threads and the window still competes with them. Make their arguments and messages plain data, then host them. |
| I8 | **Start-up imports** `[S]` | About 1.2 s of a warm start is imports (openpyxl alone ~0.28 s). Deferring what the first paint does not need is cheap, but every deferred import has to stay in the frozen bundle's contract (`check_app_modules`, the self-test's dynamic-module list). |

### J. Handing the app to other people — what the 2026-11-13 pass left open

The readiness pass ([gui.md](gui.md), "What a first-time user needed") fixed what
a new user would trip on and could be proven here. These are the things it found
and did NOT change — owner decisions first, then work, largest first.

| # | Item | Notes |
|---|---|---|
| J1 | **Which TSMIS site a fresh copy points at** — owner decision | A new install uses the main site (`site_target`), while most reports still live only on the development site, and the owner's own copy has the development preset on. The quick start and the unavailable-report message now both point at Settings ▸ Use development site; defaulting to it, or asking on first run, is the alternative. |
| J2 | **Older copies ask GitHub for updates under the account's OLD name** — owner action | v0.52.1 and older carry `yunusshaikh7/TSMIS-Reports-Exporter` and reach the releases only through GitHub's redirect, which ends if anyone registers that name (they could then publish a "newer release" those copies would offer). Registering the old name again on a spare account closes it. The repository's *Website* field and the `gh-pages` page's canonical / Open Graph / sitemap addresses also still name the old Pages URL, which no longer resolves ([website.md](website.md)). |
| J3 | **How TSN files and ArcGIS layers reach other people** — owner decision | Every vs-TSN comparison needs files only the owner holds; the app says where they go (Settings ▸ TSN reports) but nobody else has them. A copied `tsn_library` also reads STALE once (the freshness check wants the consolidated workbook's exact mtime, though its content hash is already bound) — accept a matching digest `[S]`. The Export Everything store cannot be handed over at all: its ownership markers bind to the folder's volume and file id. |
| J4 | **One copy at a time, and a fixed loopback port** `[M]` | Nothing stops a second copy starting (a double-click during a slow start): both then share `config.json`, the batch manifest and the Edge sign-in profile. pywebview also serves the window from the fixed port 42001. A named-mutex guard must let through the update swap's relaunch, the worker child (`multiprocessing` re-launches the exe) and the `--self-test` / `--collect-evidence` branches — which is why it was not added the day before a release. |
| J5 | **One word per thing** `[M]`, mostly mechanical | The wording review counted five verbs for building a comparison, four meanings of *Refresh*, *site / environment / source / target* for one pair, six nouns for TSN data, and *Log in / Sign in / session* mixed. The footers now all say Build all / Rebuild stale and the site buttons say development site / main site; the rest (sub-tab names, *Self-consistency* vs *PDF vs Excel*, *Three-way* vs *Three Days*, the sign-in vocabulary) is a rename the owner should pick once. |
| J6 | **Engine words that still reach the screen** `[S each]` | The partial / capped comparison dialogs (*deterministic positional fallback*, *typed outcome*), the TSN out-of-date reasons in Settings (*normalizer version*, *identity stamp*), storage-safety refusals (*ownership lease*, *kept last-good*), the matrix cells *pairing capped — re-scope* and *verdict/counts disagree*, and Activity-log lines that print row keys (`highway_log_pdf · ssor-test (env)`). All are rare paths; each needs its meaning confirmed before it is reworded. |
| J7 | **Export Everything skips nothing** `[M]` | One report the site does not offer still ends that environment (now with the reason and what to do). Leaving that report out and finishing the rest would need the batch manifest to record a per-report skip, and Resume to honour it. |
| J8 | **Maintainer tools in everyone's Settings** `[S]`, owner decision | *Validate & package results*, *Capture website source* and the per-environment site addresses are visible to every user. An "advanced" toggle would hide them. Messages that say *contact the maintainer* name nobody. |
| J9 | **Smaller, found and left** | *Refresh all reports* is enabled with no layers; *Rebuild stale* on an empty matrix answers *Every comparison is current*; the Consolidate tab offers an Export day of *(older exports)* on a fresh copy; the six-environment scan after the first sign-in holds the task gate for minutes (`env_check_after_signin` defaults on); the saved session and Edge profile live beside the exe, so a OneDrive-synced folder syncs them; the owner-only ACL is granted to bare `%USERNAME%` (unverified on Azure-AD-joined PCs). |

---

## How to maintain this file

- **Format.** Open item `- [ ]`; done `- [x] ~~…~~ **Done (vX.Y.Z / <commit>)**`. Tag features
  with a rough size `[S/M/L]`; tag code-review findings with severity `P0–P3` + a `slug`.
- **Sections (keep this order; don't reshuffle):** *Next patch* (the immediate worklist) →
  *Feature backlog* → *Standing & cross-cutting* → *Shipped (reconciled record)*. File new items
  under the matching section; start a new theme only if nothing fits. Bugs go under *Next patch*
  (or the findings record), not the feature backlog.
- **Reconcile every session / after each release** — the list rots otherwise. Compare the open
  items + the version table against `git tag` / `version.py` / `CHANGELOG.md`; check
  off what shipped (one line), update the version table to reality, and **flag anything deferred
  across multiple releases** for a keep / drop / bump decision. Record *what* shipped; the owner
  decides *where* deferred items go next.
- This is the backlog, **not** the changelog — keep "done" notes to one line; detail lives in
  `CHANGELOG.md` and the docs.

---

## Next version (v0.18.5) — what's actually owed

> **v0.18.2 / v0.18.3 / v0.18.4 shipped as field-driven hotfixes (2026-06-29)** — v0.18.2: comparison
> progress feedback, the large-report formulas-twin skip, Route Suffix in the Report View; v0.18.3: the
> intersecting-route-postmile 0-vs-blank fix + one-sided locations in the Report View; v0.18.4: the matrix
> queue-phantom (a finished compare stuck "running" in the queue panel). None completed the work-PC field
> sign-off below, so that sign-off (plus the small ride-alongs) now cuts as **v0.18.5**, and the
> "operational / enterprise-ready" claim moves with it.

> The single live worklist. Almost everything still owed collapses into ONE effort — the **work-PC
> field sign-off** (the dev PC can't reach TSMIS). The §J2 dispositions + the Phase-3 list below are
> the historical reconciliation record; *Feature backlog* / *Standing* hold the longer tail.
> v0.18.0's final review found **no offline leftover** — the only product TODO is this field gate;
> everything else is already **Shipped** (§ below) or an explicit **deferral** (the minor opportunistic
> carry-overs from the overhaul are under *Standing → Restructure leftovers*).

**1 — Work-PC field sign-off (GATES v0.18.5).** One session on the locked-down PC: run v0.18.4,
`--collect-evidence`, and confirm the live paths the dev PC can't. Full checklist + acceptance
criteria: [work-pc-validation.md](work-pc-validation.md) §3.
- [ ] The two **v0.18.1 field bugs** live — Intersection export selects on the **nested dev menu**
  (`data-value`); the matrix / by-day **queue clears** after a job drains; the flat **prod** menu still selects.
- [ ] **Carried live paths** — partial **keeps last-good**; stage-and-swap under Defender/lock; a real
  **paused-batch resume across a restart**; the **v0.17→v0.18 self-update**; both frozen exes + the source ZIP run.
- [ ] **P8c** — exact `select_report`, CDP open-on-demand / close-on-capture, cancel-in-recover latency.
- [ ] **Intersection Detail (PDF)** live — export → consolidate → PDF-vs-TSN / PDF-vs-Excel on the real files.
- [ ] **Evidence-driven parser fixes** (need the returned real PDFs) — ramp-summary parse-failure
  misattribution + duplicate-pop misassignment, via the P12 row-oracle. Land offline-RED-proven, then re-bless.

→ Cut **v0.18.5** as the operational sign-off ("enterprise-ready" is claimed here, never before).

**2 — Small & ready (ride along with the sign-off run):**
- [ ] **TSN-library auto-rebuild on a normalization-code change** [S] — `tsn_load_*.build_into` stores
  ALREADY-normalized values, so a normalization fix (e.g. v0.18.3's numeric-0 postmile) does NOT reach an
  existing library; compare-time `_normalized_row` can't recover lossy values (a 0 blanked at build time stays
  blank). Today the user must hit Settings ▸ TSN reports ▸ Rebuild, and it "looks unfixed" until they do (the
  v0.17.6 trap recurring — bit the v0.18.3 Intrte-Postmile fix). Fix: stamp the library with a normalization
  version + auto-rebuild from the stored raw when stale. *(Deferred — user "fine for now" 2026-06-29.)*
- [ ] **gh-pages landing-page regen** — owed since v0.17.0; website only ([website.md](website.md)).
- [ ] **cancel-latency** [S] — poll `should_cancel` in `preflight` / `select_report` (the ~60 s county-enable
  wait) / `_recover` (mid-batch re-login) so Stop interrupts the after-sign-in / recovery windows (same opt-in
  `should_cancel` pattern; verify live — the waits are field-hardened). *(v0.17.1 follow-up.)*
- [x] ~~**narrow-mode** [S] — (<980 CSS px, e.g. 1366×768 @150% DPI) matrix-tab polish~~ — **CLOSED
  2026-08-21, already fixed; this entry had gone stale.** Measured in the `#mock` at exactly 910×512
  (a 1366×768 work PC at 150% DPI): **the stray idle cards are gone** — preflight, completion and
  progress are all hidden on the matrix sub-tab — the grid renders with all its cells, and there is
  **zero horizontal overflow on any of the six tabs**. The rules the entry says are trapped in
  `@media (min-width:980px)` were moved out into a "matrix mode at ANY width" section, which is what
  hides the cards and tightens the cells regardless of window size.
  **The "cramped Matrix-options panel" is now a deliberate decision, not a defect.** A
  `@media (max-width: 979px)` block caps it at `46vh` (measured 235px of 561px content, scrolling
  internally) and caps the log at `22vh` and the grid wrap at `62vh`. That is the right trade and the
  CSS says why: below the breakpoint the columns STACK, so an uncapped ~530px options card would push
  the grid you opened the tab for into a sliver at the top of a very long scroll. Capping it is what
  keeps the grid worth looking at. Re-open only if the owner wants a different split, not as a bug.
- [ ] **wide-layout column split — needs ONE look in a real window** [S] — a note from the v0.38.2
  session says `body.matrix-wide .col-config { flex-grow: 3.4 }` computes to `1`, i.e. the matrix
  column never actually widens. **Unverifiable in the `#mock`**: the preview pane does not composite
  frames, so width and computed flex values there are unreliable (it reported `flex-grow: 0` and 2px
  columns at 1280px while the same page measured correctly at 800px). By inspection the CSS is right
  — only two rules match `.col-config`, `flex: 1 1 0` (grow 1) and the higher-specificity
  `body.matrix-wide` grow 3.4, both inside the same matching media block, and nothing sets 0 — so
  this is either already fine or a subtle cascade issue that only a real window will show. **Open the
  app on a normal monitor, switch to the Everything ▸ Comparison-matrix sub-tab, and see whether the
  left column visibly takes ~3.4x the right.** If it does, delete this item. Cost: ten seconds.
- [x] **Manual Compare: consolidate-style day dropdowns** [M] — **DONE (v0.38.2).** Every FILE-kind
  recipe now offers an Export-day dropdown that fills BOTH sides: the same day's other edition for a
  PDF-vs-Excel self-check, the TSN library's current dataset for a vs-TSN one. It lists only days
  already CONSOLIDATED (it resolves files, never builds one), defaults to the newest so the common
  case needs no clicks, labels a day whose TSN side is unresolved as "this side only", and drops to
  a browse sentinel the moment a file is hand-picked. `get_compare_days` resolves the two sides by
  inverting `report_catalog.MATRIX` on `tsn_key`/`self_key` (`compare_file_sides`), so a new report
  joins automatically; `check_report_wiring.test_compare_day_picker_resolves` fails if a recipe ever
  declares a comparison whose consolidator was never registered.
- [ ] **Console `run_cli_multi` coalescing** [S] — the `.bat` multi-export doesn't coalesce dual-edition
  pairs; share `_coalesce_groups` (move it off `gui_worker_export` to a neutral module) so the CLI groups
  too. (GUI standard path v0.19.2; fast mode + matrix steps v0.32.0.)

**Site-gated (not on our schedule):** **Highway Summary enablement** — export shipped app-side (v0.19.1)
but the report is still `cs-disabled` on the site; consolidate/compare integration follows the Highway
Detail recipe once a real export exists (see *Feature backlog*). Highway Detail itself is DONE (v0.20.0).

**Parked — pull in only by a separate decision:** code-signing (SignPath cert), DPAPI at-rest auth,
`compare_core` min-cost-pairs, the A3 / C1 / D1 / F1 feature backlog, and the two
upstream TSMIS-team reports (all in *Standing & cross-cutting* / *Feature backlog* below).

---

## v0.18.0 — audit reconciliation (§J2 dispositions)

v0.18.0 pulled in the offline-doable Phase-3 audit residue and dispositioned the rest. Every
still-open finding at the v0.17.1 baseline now has an individual outcome (this supersedes the open
checkboxes in the *Next patch* section below — that list is the historical worklist):

**Resolved in v0.18.0** (a phase implements + locks it):
- **P0** — `handle-no-default-branch` (the `_handle` else-log), `gui-worker-stale-tkinter-docstring`,
  `env-compare-side-label-cap-truncates-distinguisher`, `ramp-summary-combined-sheet-hardcoded-coordinates`
  (schema-length guard).
- **P1** — `run-report-only-written-when-per-route-nonempty`; `pdf-page-skip-unlogged-when-no-prior-geometry`
  + `pdf-stale-geometry-carryforward-silent-corruption` escalated to a producer-owned **partial** so dropped
  output is never promoted/cached as complete.
- **P6** — `support-bundle-settings-future-leak` (the diagnostic-settings allowlist).
- **P7a** — `device-ok-inferred-from-any-completed-run`, `reset-token-consumed-before-task-gate`.
- **P8c** (offline-proven code; **live acceptance → v0.18.1**) — `select-report-substring-match-no-exact-guard`
  (exact-match guard), `edge-login-cdp-port-unauthenticated-loopback` (open-on-demand / close-on-capture),
  `select-report-not-rearmed-between-routes-on-stale-form`, `login-busywait-no-cancel-check`,
  `unlogged-no-download-empty-on-pdf-and-misc`.
- **P10 / §J updater set** — `size-and-checksum-guards-both-skippable` → **fail-closed** checksum,
  `extractall-zip-slip-relies-on-stdlib`, `staged-exe-launched-from-user-writable-dir-no-recheck` (re-hash
  before swap), `no-rollback-when-relaunch-launches-partial-tree`, `swap-log-grows-unbounded` (rotate),
  `webview-cache-cleared-on-every-dev-launch` (frozen-only), `immediate-death-check-narrow-window` (hardened
  window), `dl-socket-timeout-may-fail-slow-large-downloads` (timeout + bounded retry),
  `releases-list-capped-100-revert-blindspot` (paginate). Plus a hash-pinned reproducible build +
  `release.yml` per-variant `.sha256` enforcement.
- **P12** — `reset-follows-junctions-symlinks` (junction/symlink guard, dev-PC verified) **and the M03
  destination-ownership marker, NOW IMPLEMENTED** (the deferred R1-M03 item); `consolidate-overwrite-toctou`
  (confirm-then-appears re-check at the final replace); the independent **PDF expected-row oracle** harness.

**v0.18.1 evidence-driven** (offline harness shipped; **real-PDF / work-PC acceptance owed** — RM04):
- `ramp-summary-parse-failure-misattributed-to-source`, `ramp-summary-duplicate-pop-pattern-misassignment`,
  `pdf-consolidator-no-row-count-verification` (the P12 row oracle), and the stale-geometry **emit**
  elimination — **RESOLVED in v0.26.2**: a carried-geometry page is now VALIDATED read-only
  (`pdf_table_lib.carried_line_crossings` — every printed token's chars must land in ONE window, the
  same char-center test `assign_columns` places by, so a 0 score certifies the assignment); a
  committed fixture reproduces the exact failure mode (a foreign/drifted layout splits tokens), and
  only a page whose text does NOT fit the carry keeps the ⚠ + PARTIAL. The blanket flag had marked
  every HL (PDF) day "inputs incomplete" (~280 normal zebra-parity band-less pages per statewide
  set — the work-PC field report of 2026-07-10); statewide census + re-verify in
  `ground-truth/All Reports 7.9/_verification-scripts/`.
- The carried live-verify set (P1 partial-keeps-last-good, P2 stage-and-swap, P3 resume-across-restart, the
  P8c live paths, the P10 v0.17→v0.18 self-update, **and the Intersection Detail (PDF) live reconciliation**).
  Full checklist: [work-pc-validation.md](work-pc-validation.md) §3.

**Discovered during P11 (docs reconciliation):**
- `wait-js-fstring-interpolation-unvalidated` (P3) — **RESOLVED in v0.18.1.** The plan's §J2 had recorded
  this Resolved in P8b, but at the v0.18.0 HEAD `exporter.py` still interpolated `spec.wait_js(route)` with
  **no config-error validation**. v0.18.1 added `exporter._build_wait_condition(spec, route)`, which
  validates the spec's `wait_js` is a non-empty JS arrow string before interpolating and otherwise raises a
  clear `PreflightError` + `log.error` (instead of a cryptic Playwright eval error / a full route timeout).
  `route` is app-controlled, so this is a config tripwire, not input sanitization. Locked by
  `check_export_engine.test_wait_condition_validation`.
- `non-hl-loaders-dont-collapse-tab-whitespace` (CR-002) — the Highway Log and Highway Sequence vs-TSN
  loaders collapse tab/whitespace at load, but **Ramp Detail and Intersection Detail do not**. A known
  normalization inconsistency; **still deferred** (low impact — the locked counts stand). Revisit if a
  tab-bearing value ever causes a spurious diff.

**Hard-deferred (each needs an explicit separate user decision — RM06):**
- **DPAPI at-rest auth** (O2 / `auth-file-plaintext-no-acl-dpapi`) — DPAPI breaks `storage_state_is_portable`;
  v0.18.0 did the ACL/atomic-write half (P6), not encryption.
- **Runtime signature / code-signing cert** (A03 / `update-trust-is-tls-plus-sibling-sha-only`) — blocked on
  the SignPath cert; workflow signing parity only, no runtime signature verification yet.
- **`compare_core` `min-cost-pairs` greedy-not-optimal** — inside the regression-locked engine; any fix needs
  a full cell-for-cell re-proof and the 8+ duplicate-key-group frequency is unquantified.

---

## Next patch — code-review fixes (Phase 3 review, 2026-06-18)

> **Reconciled by v0.18.0 — see the §J2 dispositions above.** The open `- [ ]` items below are the
> historical Phase-3 worklist; their v0.18.0 outcome (Resolved / v0.18.1 evidence-driven / hard-deferred)
> is recorded in that section. Kept here for the code anchors + the field-verify notes.

A read-only review (6 risk-domain auditors + adversarial refutation) over commit `0a4c071`
confirmed **45 findings (5 P1 · 17 P2 · 23 P3)**; 12 candidates were rejected on refutation. Full
report with code anchors + fix sketches: `code-review/AUDIT-phase3-0a4c071.md` (git-ignored). Do
the field bug + P1s first.

### Field-reported (work-PC logs — CONFIRMED in the field)
- [x] **`update-stage-rename-no-retry`** ✅ **Done (this update)** — wrapped the extract→staged
  rename (+ the follow-on cleanup rmtree) in the swap step's `_retry` (12×0.5 s) so a transient
  Defender/indexer lock retries instead of aborting the stage. Locked by `check_updater.py`
  (`test_stage_rename_retries` + `test_retry_recovers_transient_oserror`). ⚠ FIELD-VERIFY on the
  work PC that staging no longer fails (the Defender timing only reproduces there). Original
  evidence: `code-review/field-update-stage-rename.md`; note in
  [internals/updater-swap.md](internals/updater-swap.md) §3.

### P1 — product-risk / data-loss / security (do first)
- [x] **P1 `navigate-accepts-wrong-env-after-one-reload`** ✅ **Done (this update)** — added
  `common.require_site_params(page)` on the export path (after `require_signed_in`), raising
  `PreflightError` when the app is on a different env/src than selected; no-ops when undeterminable.
  Locked by `check_export_engine.py` (`test_require_site_params`). ⚠ LIVE work-PC re-test (only a
  real site returning the wrong env after OAuth truly exercises it).
- [x] **P1 `empty-routes-read-as-export-complete`** ✅ **Done (this update)** — `renderCompletion`
  shows an amber "Finished with no data" when `saved+exists===0 && empty>0`; `appendLog` no longer
  paints a `saved 0` summary green. Verified in the `#mock` preview.
- [x] **P1 `transient-export-click-failure-recorded-empty`** ✅ **Done (this update)** — a no-download
  `EmptyExport` now PROPAGATES from `_attempt_route`; `_process_route` retries it once in-loop and
  records `empty` only if it reproduces (a positive `is_empty` match stays immediate empty). Locked by
  `check_export_engine.py` (`test_attempt_route_empty` + `test_process_route_empty_retry`). ⚠ LIVE
  work-PC re-test (the true transient click flake only occurs against the real site).
- [x] **P1 `reset-deletes-unvalidated-batch-dest`** ✅ **Done (this update)** — `reset_targets` now
  scopes the Export-Everything store to its known `<src-env>/` children (never rmtree's the dest
  wholesale; foreign files untouched); `reset_preview` returns the real `str(path)`s and the confirm
  dialog shows each under its label. Locked by `check_b3_batch.py` (`test_reset_scopes_batch_dest`);
  dialog verified in the `#mock`.
- [ ] **P1 `update-trust-is-tls-plus-sibling-sha-only`** — auto-update authenticity = TLS (Windows
  store → a TLS-inspection root is trusted) + a same-release `.sha256`; **no signature**.
  Code-signing (Standing § below) is the fix; consider a pinned-in-build public key.

### P2 — bounded correctness / robustness / IT
- [x] **P2 PDF Highway Log silent-drop trio** (`pdf-stale-geometry-carryforward-silent-corruption`,
  `pdf-page-skip-unlogged-when-no-prior-geometry`, `pdf-consolidator-no-row-count-verification`)
  ✅ **Done (v0.17.0 Phase 1)** — `consolidate_tsmis_highway_log_pdf.parse_pdf` now returns a `stats`
  dict (emitted / skipped_no_geometry / stale_geometry_pages); data-looking lines on a page with no
  column band are COUNTED + logged (WARNING), pages parsed with carried-forward geometry are flagged
  once each (NOTE), and `consolidate()` leads with a ⚠ INCOMPLETE / carried-forward banner. Reporting
  only — the row-emit logic is byte-identical (PDF comparisons unchanged). Locked by
  `check_tsmis_pdf_reconcile.py`. (The TSN sibling already logs per-route row counts.)
- [x] **P2 `report-error-text-blanket-swallow-hides-fatal`** / **`highway-sequence-errored-route-can-record-empty`**
  ✅ **Done (this update)** — `report_error_text` now LOGS the swallowed probe exception (no longer
  silent), and Highway Sequence's `is_empty` keys on the POSITIVE "No results found" text (hsl.js)
  instead of Export-button absence, so an error page is no longer misread as empty. Locked by
  `check_export_engine.py` (`test_report_error_text` + the Highway Sequence marker checks). ⚠ LIVE
  work-PC re-test of the error-page path.
- [x] **P2 `auto-consolidate-rmtree-out-dir-before-export`** ✅ **Done (this update)** — the Everything
  store now STAGE-AND-SWAPS: each report exports into a `.staging` sibling, swapped into place only on
  a clean finish (discarded on cancel/crash), so a failed refresh never destroys the last-good copy.
  Locked by `check_b3_batch.py` (`test_swap_store_dir`). ⚠ LIVE work-PC re-test of the end-to-end
  crash-preserves-last-good path.
- [ ] **P2 `edge-login-cdp-port-unauthenticated-loopback`** — the headed-Edge fallback opens an
  unauthenticated CDP port on `127.0.0.1` for the whole live SSO session. Open it only when CDP
  recapture is needed; close on capture.
- [ ] **P2 `auth-file-plaintext-no-acl-dpapi`** — re-confirms the auth-at-rest item (Standing §).
- [x] **P2 updater integrity** (`size-and-checksum-guards-both-skippable`,
  `immediate-death-check-narrow-window`, `no-rollback-when-relaunch-launches-partial-tree`,
  `swap-log-grows-unbounded`, `dl-socket-timeout-may-fail-slow-large-downloads`)
  ✅ **Done (sol-001, integrated 2026-07-17 @ merge `7a7f0e7`).** Checksum verification is
  fail-closed even when size is absent (proved); the 1.5 s death poll → a **nonce readiness
  handshake** (the staged helper must prove it opened the original PID handle before the old app
  closes — no arbitrary window); a partial rollback now **suppresses relaunch** (never starts a
  mixed tree) and the dialog stays truthful; the helper log rotates at 256 KiB; the download has a
  60 s socket timeout + bounded retry. Red→green in `check_updater`; backward-compatible across all
  upgrade/revert directions. Work-PC re-verify (frozen swap/relaunch + Revert) owed. See
  [docs/agent-handoffs/STATUS.md](agent-handoffs/STATUS.md) "sol-001 integration record".
- [ ] **P2 `select-report-substring-match-no-exact-guard`** — `select_report` uses `has_text` +
  `.first` (substring) while the env-scan uses exact-first; a future superstring option could
  silently mis-export. Match exactly.
- [x] **P2 `parallel-reconcile-uses-read-strict-not-lock-tolerant`** / **`parallel-crash-plus-cancel-skips-reconciliation`**
  ✅ **Done (this update)** — extracted `_reconcile_unaccounted`: it now uses the lock-tolerant
  `_can_resume` (an Excel-locked-but-complete file is trusted, not re-failed) and still reconciles on
  cancel when a worker CRASHED (so a crash's orphaned routes always reach the run report). Locked by
  the new `check_parallel_reconcile.py`. ⚠ LIVE work-PC re-test of the real crash+cancel path.
- [ ] **P2 `handle-no-default-branch`** — `gui_api._handle` silently drops an unrecognized message
  kind; add a logging `else`.
- [ ] **P2 ramp-summary parsing** (`ramp-summary-parse-failure-misattributed-to-source`,
  `ramp-summary-duplicate-pop-pattern-misassignment`) — a parser schema-miss is attributed to the
  source PDF; the Population-group pattern disambiguates two identical regexes only by document order.

### P3 — hygiene (batch where cheap; 23 items)
- [ ] Stale `gui_worker.py` Tkinter module docstring; the magic `wait_for_timeout(1000)`;
  `update_helper.log` rotation; dev WebView-cache clearing; the `_min_cost_pairs` greedy cliff at
  8+ duplicates; ramp-summary combined-sheet hard-coded coordinates; etc. — full list in the report.

---

## v0.15.0 — the Everything comparison matrix  ✅ SHIPPED (2026-06-19)

**Shipped — v0.15.0** (tag pushed, GitHub release live; updater offers it to users). Built on
`feat/everything-matrix`, merged to `main`. Carried an **app-wide UI polish + motion pass** —
the matrix controls set the bar and the rest of the app was brought up to it (motion tokens,
bordered secondary buttons, consistent title-bar-vs-card controls, reduced-motion-safe entrance
animations); see [gui.md](gui.md) "Motion layer + control polish". (Items below kept for the
work-PC live-verify list.)

- [x] **Stage-1 foundation audit** — see the closed-findings record below.
- [x] **8 groundwork code-review fixes** — the field bug + 4 P1s + 3 P2s above are checked off.
- [x] **Comparison matrix [L]** — report × environment grid on the Everything tab. Engine
  `scripts/matrix.py` orchestrates `compare_env` (compare_core untouched): per-cell export +
  comparison freshness (mtime staleness), comparisons cached per baseline under
  `<dest>/comparisons/<baseline>/` (stable dateless names) + a `_results.json` verdict/count cache,
  baseline switch = explicit full recompute. Cells show the **discrepancy count, color-coded**
  (green identical → amber/red by magnitude, stale, needs-export). Per-cell refresh-export
  (live) / refresh-comparison (offline) + refresh-all. Bridge in `gui_api` (`matrix_info`,
  `set_matrix_baseline`, `refresh_cell_export`, `refresh_cell_comparison`, `recompute_matrix`);
  workers `MatrixCompareWorker` / `MatrixExportWorker` (the latter reuses ExportWorker with NO
  manifest, so it can't clobber a paused batch). Locks: `check_matrix.py`, `check_matrix_bridge.py`.
- [x] **export-date-in-UI [S]** — per-(report,env) freshness from file mtime
  (`report_library.cell_ages`), surfaced in the matrix cells (no filename changes — the store
  overwrites in place). Lock: `check_report_library.py`.
- [x] **Intersection app-wide disable [S]** — one gate (`reports.DISABLED_EXPORT_SUBDIRS` +
  `export_reports_status`) shows Intersection **greyed/unpickable** (not hidden) in the Export tab +
  Everything report lists, excludes it from the Saved-reports library + matrix, and rejects it
  server-side; `EXPORT_REPORTS` indices stay stable. Flip back by emptying the set. Lock:
  `check_intersection_gate.py`.
- [x] **Matrix → Everything sub-tab + multi-mode + TSN [L]** (the new phase) — the matrix moved to a
  full-width **sub-tab** of Everything; Highway Log is now **two rows** (Excel + PDF); each row has a
  **comparison-mode dropdown** (cross-env / vs TSN (Excel|PDF) / TSMIS PDF-vs-Excel; greyed where no
  code) + a **TSN file picker**. A **config zone** under the slim activity log holds report +
  **environment-column** show/hide toggles and a global "set all". Refresh is per-cell / **per-row** /
  **per-column** / all, **cancellable + resumable**. TSN drops → `<dest>/_tsn_input/<subdir>/`, sheets →
  `<dest>/comparisons/tsn/`. Additive only — the manual compare code is untouched (the PDF *consolidator*
  gained an additive input_dir/out_path override). App-wide **motion layer** + slow theme cross-fade
  landed alongside. Locks: `check_matrix.py`, `check_matrix_tsn.py`, `check_matrix_bridge.py`.

**Owed on the work PC (live; can't verify on the dev PC):** the field bug's Defender-timing fix; the
wrong-env backstop; the transient-empty retry; `report_error_text`/Highway-Sequence empty;
batch stage-and-swap crash-preserves-last-good; parallel crash+cancel reconciliation; the
matrix's **live per-cell Refresh export** + a full **baseline-switch recompute over a real 6-env
store**; and the **live TSN / PDF-vs-Excel comparisons** (consolidate-store-folder → compare glue;
the compare adapters themselves are already golden-locked). Before releasing: bump `version.py` +
`build/release_notes.md`.

---

## v0.16.0 — matrix queue + fast mode + Compare-tab "TSN by-day" matrix  ✅ SHIPPED (2026-06-19)

Two undertakings, one feature release (committed in stages A → shared-engine factor → B).
Also the release that **field-tests the updater rename-retry fix** (v0.15.0 → v0.16.0).
`compare_core` stays untouched — orchestration only. Golden coverage:
`check_matrix_bridge.py` (queue) + `check_day_matrix.py` (by-day matrix).

**A — Everything-matrix upgrades (commit `a5d7d05`):**
- [x] **Row/column header buttons with distinct icons** — two buttons per header matching the
  cells: ↻ **live re-export** (one report × all envs, or all reports × one env; bulk confirms
  first) + ⟳ **rebuild-comparison** (`recompute_matrix`).
- [x] **Fast (parallel) mode for matrix exports** — toggle in the config zone, reuses the global
  `fast_workers` (`settings.get/set_matrix_fast`); routes through `MatrixBatchExportWorker`
  → `ExportWorker(workers=N)`.
- [x] **Editable, matrix-scoped job queue** — a 2nd action **queues** instead of being rejected;
  jobs run one at a time + auto-advance from `_end_task`; view / remove / reorder / clear /
  stop-all. New manifest-free `MatrixBatchExportWorker`. Gate+popleft claimed atomically (no
  queue↔gate race); an error that ends a matrix job clears the pending queue (no cascade).
  Cuts held: no per-job fast, no drag-drop, no cross-restart persistence, no whole-matrix button.

**B — Compare-tab "TSN by-day" matrix (commit `868d673`):** rows = report types, columns =
exported **days** you add, each cell = (report, day) **vs TSN**; ONE data source (default
SSOR/Prod); no cross-env, no live re-export. New Compare sub-tab; **Highway Log Excel + PDF**
supported, RS/RD/HSL **greyed**. Days from `output/<date src-env>/`; outputs to
`output/comparisons/tsn-by-day/<date src-env>/<row>_vs_tsn.xlsx`. New `day_matrix` engine +
`DayMatrixCompareWorker` + `day_matrix_*` bridge + `day_matrix_*` settings. Everything KEEPS its
vs-TSN (latest-refresh dashboard).

**Cross-cutting:**
- [x] **Shared TSN comparison engine** (commit `21ecdb5`) — `matrix.consolidate_and_compare_tsn`
  ("consolidate TSMIS store folder → `compare_highway_log[_pdf]` TSMIS_*_VS_TSN → write") used by
  BOTH matrices (differ only by source folder + output path); byte-identical to the prior
  Everything output (same consolidate-to-temp → same compare → same out_path).
- [x] **One queue serves both matrices** — a `which: env|day` discriminator on the Job routes to
  `MatrixCompareWorker` vs `DayMatrixCompareWorker`; one queue panel renders in both places.
- **Deviation from the plan's "auto-consolidate WITH prompt":** the user-facing consolidated
  artifact (the **TSN** district-PDF → workbook) already prompts (the existing
  `consolidate_matrix_tsn` flow, reused by both matrices). The TSMIS side is consolidated to a
  throwaway temp per build (internal plumbing), kept **silent** — prompting on every cell build
  would be hostile. Revisit if a per-build TSMIS-consolidation prompt is actually wanted.

**Owed work-PC live verification:** matrix queue auto-advance under real exports; fast mode (N
browsers, bounded, no `batch_job.json` clobber); a row/column live re-export; the by-day matrix
building two real days vs TSN; auth-error clearing the queue; and **the updater field test —
v0.15.0 → v0.16.0 stages with no manual redownload**.

---

## Shipped in v0.16.1 (`polish/matrix-tabs` → `main`, tag `v0.16.1`)

Released 2026-06-19. Fast-forwarded onto `main` and tagged; `release.yml` built + published.
All verified offline (34 golden checks, adversarial reviews); **live behavior is still
work-PC-only to verify** (matrix re-export pause/skip/preview, consolidated reuse over real
exports, the updater field-test v0.15.0→v0.16.1). Beyond the bullets below, v0.16.1 also: gave
the **"vs TSN Matrix"** full-width parity + its own config corner + a fast-mode **worker
picker** + independent per-matrix formulas; **restructured the Compare sub-tabs** to
Cross-environment / vs TSN / vs TSN Matrix (HL cross-env back in "env"); **generalized the
vs-TSN matrix to every report** (HL wired, the rest greyed groundwork) as staging for v0.17.0;
and fixed the dark-mode checkbox eyesore. Next: **v0.17.0** — see `docs/v0.17.0-prompt.md`.

- **Matrix review polish** — queue robustness (`_on_error` clears the queue only when a matrix job
  was running; dispatch wrapped so it can't stick the gate; taskbar flash on queue-drain), worker
  error lines name the cell, corrupt-cache logging, a11y (aria-labels + focus rings), by-day report
  toggles + Build-all, all-hidden empty state, `mx-na` legend swatch.
- **Pause/Resume + Skip + live preview on matrix re-export** — the events were already forwarded to
  `ExportWorker`; widened `pause_or_resume`/`skip_route`/`request_preview` to matrix EXPORT jobs +
  `MatrixBatchExportWorker.on_worker` + buttons.
- **Persist + reuse date/env-stamped consolidated** — both matrices persist the consolidated to the
  run/store `consolidated/` (the Consolidate-tab file) and reuse until a source is newer; `force`
  re-consolidate; per-day consolidated badge.
- **Opt-in live-formulas workbook** — `(formulas)` twin beside values (best-effort 2nd pass;
  values stays canonical). `settings.matrix_formulas` + toggle in both config zones.
- **Intersection export ENABLED + dev-site URL switch** — `DISABLED_EXPORT_SUBDIRS` emptied;
  Settings ▸ "Use development site" (`tsmis-dev.dot.ca.gov`, `gui_api.apply_site_preset`). See the
  Intersection consolidate/compare entry in the backlog below (groundwork; build when the user
  supplies exported Intersection + TSN data).
- **Short/wide-laptop layout fix** — the matrix no longer scrolls after ~2 rows: hidden page
  heading on the matrix sub-tab, cell actions as a hover overlay, inline column header, 82→50px row
  floor + tighter chrome. All 5 rows fit at 1440×720; labels readable (longest ellipses + tooltip).

---

## Feature backlog

- [ ] **Clean Road Files (Highway / Intersection / Ramp)** [L] — **EXPORT SHIPPED 2026-09-02;
  the consolidate/compare tiers wait on real files.** Staged 2026-07-22 off the dev site 7.21
  capture (a "Clean Road Files" dropdown group: `clean_highway` / `clean_intersection` /
  `clean_ramp`, all `cs-disabled`, no `clean_*.js` module) as reserved-DISABLED groundwork —
  stable ids **16/17/18**. The dev site 9.1 capture (`site-captures/TSMIS Dev Site 9.1/`,
  BUILD_DATE 2026-08-19) un-greyed the three options and ships their modules, so
  `export_clean_road.py` now carries real Excel-sibling specs and the trio left
  `reports.DISABLED_EXPORT_SUBDIRS` (Route History is the one placeholder left). Each export
  is the site's flat legacy-CSV replica with the FULL header (74 THY / 55 INX / 34 RAM columns
  — the first two are exactly the TSN extracts' headers; Ramp adds `RAM_HPMS_ID` +
  `RAM_RAMP_ROUTE_NAME` to TSN's 32), the unsourced columns present-and-blank (22 / 10 / 13).
  Verified offline by driving the shipped `select_report` + Generate over the real captured
  site JS with every ArcGIS query stubbed (docs/reports.md); live data + the download are
  work-PC only (B1).
  **The TSN side is already delivered and staged:** `report_catalog.TSN` carries three library
  slots for the owner's clean-road extracts (`CA HIGHWAYS 09.08.2025.xlsx` 60,083×74,
  `CA INTERSECTIONS 09.03.2025.xlsx` 16,626×55, `CA RAMPS 09.08.2025.xlsx` 15,410×32 —
  `THY_*`/`INX_*`/`RAM_*` database fields, i.e. the UNDERLYING tables rather than the TSAR
  projections; measured: CA HIGHWAYS holds exactly the same 60,083 records as the Highway Detail
  TSN extract but **74 columns instead of 56**). `tsn_load_clean_road` deliberately ships **no
  normalizer** — the normalized shape is decided by the comparison it feeds, and no Clean Road
  report exports from the site yet, so any projection written now would be a guess. Its builders
  return a typed error naming that state; the raw is still counted and the folders are created.
  **Unlock for the next tiers:** a statewide work-PC export of each report. Then per report:
  census the real files, write the consolidator (a `consolidate_xlsx` wrap — the site emits
  the full legacy header, so the TSN projection can stay verbatim like Highway's), bump that
  slot's `normalization_version`, add the comparator + matrix rows. For Highway two
  comparisons open up with all three sides THY-shaped — the site export vs TSN, and the site
  export vs OUR ArcGIS build. The vendor's own column→layer mapping (`clean_highway.js`) has
  been cross-checked against `clean_highway_columns.PROVENANCE` (2026-09-02, detail in
  [planning/cleanroad-highways.md](planning/cleanroad-highways.md)): it agrees layer-for-layer
  on every attribute column and on the primary-layer block eff-date rule, and it names two
  sources we mark unsourced — `THY_FUNCTIONAL_CLASS_CODE` ← layer 91 `F_System` and
  `THY_LAST_SIG_CHG_DATE` ← the newest significant-change layer date. See
  [reports.md](reports.md) footnote 7.
- [x] **ArcGIS layer processing → build our own Clean Road CA HIGHWAYS** [L] — **SHIPPED
  v0.29.0 (2026-07-22), same-day from the owner's full 40-layer per-layer drop.** The ArcGIS
  tab: library status vs the agreed 40-layer manifest (`clean_road_layers.py` — INDEX-verified,
  dialect-normalized), the CA HIGHWAYS overlay build (`consolidate_clean_highway.py` — THY-shaped
  74 columns, per-column `Provenance` sheet with FeatureServer sources, as-of the TSN extract's
  date), the live TSN normalizer (`tsn_load_clean_road.build_into_highway`, marker v1), and the
  ArcGIS-vs-TSN comparison (`compare_clean_highway_tsn.py`, both flavors, 23 context columns
  present-but-never-counted per the owner's decision, the full column→layer audit in the Notes).
  Measured build rules + the five probe rounds' findings: the SHIPPED section of
  [planning/cleanroad-highways.md](planning/cleanroad-highways.md). Pinned by
  `build/check_clean_road.py`. **Follow-ups (small, tracked):**
  - [ ] a **sliver policy** for the 0.001-mi boundary-calibration class (rows keyed 9.256 vs
    9.257 pair one-sided today; ~a few hundred statewide);
  - [x] ~~upgrade the ADT profile trio to compared~~ — **DONE v0.29.1** (owner decision: a
    wholesale column difference is exactly the signal to surface; the Notes name the two known
    model-fit classes inside the count). Fitting TSN's cross-county profile-continuation +
    overlap-vintage arithmetic exactly remains a nice-to-have REFINEMENT (it would shrink the
    ADT-family counts to pure data differences; measured on 001: THY's LA-0.0 line fits
    endpoints at ORA 32.953 → LA 1.2035);
  - [x] ~~a TASAS city-code table~~ — **DONE v0.29.1**: `scripts/city_codes.py`, DERIVED from
    statewide co-location (21,906 rows voted, 99.92%; ALHAMBRA resolved to its majority ALH);
    THY_CITY_CODE is compared, unmapped names pass through visibly. If Caltrans ever supplies an
    official table, swap it in and re-verify;
  - [ ] the **offset pair stays context** (each side's offsets are its own derived cumulative;
    ours diverges at every segmentation sliver — the sliver already counts once on END
    PM/LENGTH); a policy decision could upgrade them later;
  - [ ] the exact TSN **block effective-date composite** rule (oldest-member ≈ 70%; the residual
    shows honestly in the comparison);
  - [ ] attribute holes on multi-county spans whose ODOMETERS are blank (the chain walk needs
    them) — re-export or accept;
  - [x] **CA INTERSECTIONS / CA RAMPS builds** — **DONE (v0.50.0)**, on the site's own
    pipelines rather than the TSN pattern; compared with the site's export (G1).

- [x] **Ramp Summary vs TSN (AGGREGATE)** [M] — **DONE (v0.17.0).** The first AGGREGATE comparator
  + the shared `summary_layout.py` familiar-layout renderer. `consolidate_ramp_summary` completed to
  the full 16 ramp types (added TSN-only **P/V** "Dummy" classes); `compare_ramp_summary_tsn` sums
  the consolidated TSMIS workbook vs the statewide TSN PDF (key = category), with a "Summary by
  Category" familiar sheet via `extra_sheet_writer`. Registered in `tsn_library` (+
  `tsn_load_ramp_summary.build_into`), live in both matrices, golden `check_compare_ramp_summary_tsn.py`.
  Historical v0.17.0 canary (now superseded; implementation-history evidence only): 31 both /
  1 only-TSMIS / 27 diff / TSMIS 15215 vs TSN 15410. The accepted Stage-8 contract is maintained in
  [tsn-parsers.md](tsn-parsers.md) and the comparison-perfection dashboard.
- [ ] **Intersection consolidate + compare-vs-TSN** [M] — **IN PROGRESS (v0.17.0).** Export enabled
  (dev site, via Settings ▸ "Use development site"). **Done:** `consolidate_intersection_detail`
  (thin `consolidate_xlsx` wrapper); **`consolidate_intersection_summary`** (block-walk category summer,
  218 routes → 16,473) + **`compare_intersection_summary_tsn`** (AGGREGATE; 11-block union taxonomy;
  the diverged CONTROL/INTERSECTION-TYPE codes show one-sided via `Cat.sides`; 3-column TSN PDF parser;
  canary 72 union / 56 both / 10 only-TSMIS / 6 only-TSN; 16473 vs 16626) — live in both matrices, golden
  `check_compare_intersection_summary_tsn.py` + `check_consolidate_intersection.py`. The shared
  `summary_layout.py` (spec + block-walk + familiar sheet) backs both Summary reports.
  **`compare_intersection_detail_tsn`** (FLAT; read TSMIS by position — the planning "pair-order
  reversal" was a shifted-header misread; `Y↔1 / N↔0` boolean normalize + Notes indicator;
  cross-street attrs + Date of Record context; canary 16180 both / 5520 diff; 16473 vs 16626) +
  `tsn_load_intersection_detail` + golden check — live in both matrices. **Intersection is now COMPLETE
  (both reports consolidate + compare vs TSN).** The vs-TSN comparators flip on in BOTH matrices via
  `matrix.tsn_comparator_for`.
  Recipes: [reports.md](reports.md) / [comparison-engine.md](comparison-engine.md); schema + counts:
  [tsn-parsers.md](tsn-parsers.md); resume state: [v0.17.0-prompt.md](v0.17.0-prompt.md).
- [x] **Highway Sequence vs TSN (FLAT, route+county+PM)** [M] — **DONE (v0.17.0; the LAST report).**
  New `consolidate_tsn_highway_sequence` (word-level parse of the 12 district `Highway Locations` PDFs
  → one normalized workbook; 2-char G/RF flag split into HG+FT; equate annotation lines emitted) +
  `compare_highway_sequence_tsn` (FLAT with a **county-relative key** — CA postmiles restart per county,
  so `key_normalizer` composites `"COUNTY POSTMILE"`; TSMIS read by position with prefix+PM+suffix
  re-glued; FT + Description compared, HG/City/Distance context with a Notes indicator). Registered in
  `tsn_library` + `matrix.tsn_comparator_for`, live in both matrices, golden
  `check_compare_highway_sequence_tsn.py`. Canary: 57,070 both / 3,369 only-TSMIS / 12,688 only-TSN /
  5,538 diff (FT 699 + Description 4,839); 60,439 vs 69,758 rows; 242 routes both. **This completes
  v0.17.0's comparator goal — ALL 6 reports + HL-PDF now compare vs TSN in both matrices.** See
  [tsn-parsers.md](tsn-parsers.md).
- [x] **Phase 4 UX (ride-along)** [M] — **DONE (v0.17.0).** **4a** Settings ▸ TSN reports status panel
  (per-report raw/consolidated/current dot + Import raw… / Rebuild over `tsn_library`); **4b**
  drag-to-reorder rows + columns on both matrices (`matrix.apply_order` + persisted order lists). 4c
  (per-cell/row consolidate) + 4d (add-day pipeline) were found to already exist (Everything matrix
  re-export + recompute + refresh-consolidated; by-day per-day refresh) → not rebuilt (user decision).
  A 6-lens adversarial-review workflow over the session's change set confirmed + fixed 3 minor issues
  (incl. Intersection wrongly greyed in the by-day matrix). Verified in `#mock`; suite 42/42.
- [x] **All cross-environment comparisons complete** [S] — **DONE (v0.17.0; Phase 5 closed).** Every
  report now compares env-vs-env: `compare_env.INTERSECTION_SUMMARY` (AGGREGATE-per-route, route-keyed
  via the consolidator block-walk), `compare_env.INTERSECTION_DETAIL` (flat route+PM), and
  `compare_env.HIGHWAY_LOG_PDF` (flat, both sides parsed from the PDF export — the accurate HL source,
  via `flat_pdf_loader`). The HL-PDF matrix env cell is no longer greyed; `tsn_matrix_extra_rows()` is
  empty (all 7 reports are full matrix rows, every cell coded). Golden
  `check_compare_env_intersection.py` + `check_compare_env_highway_log_pdf.py`; all verified on real
  exports + in `#mock`. **The full comparison grid is now complete: every report × {cross-env, vs TSN},
  plus Highway Log's PDF↔Excel self-check.**
- **v0.17.0 is COMPLETE + release-prepped** (all consolidators + comparators + UX + every
  cross-env comparison; `version.py` → 0.17.0 and the `CHANGELOG.md` section are in). It also
  shipped the **login/browser overhaul** (background Edge one-click check + the export-browser
  indicator/setting) and **env-check matrix flags**. **Still owed:** push the `v0.17.0` tag to cut
  the release, and **work-PC verification** of live export/compare with real TSN data (the dev PC
  can't reach TSMIS).

From a notebook brainstorm (2026-06-16); size `[S/M/L]`. Their original version buckets are now in
the Shipped record below. **⚠ A3 and D1 were the planned v0.13 *and* v0.14 themes but got displaced
both times by interface + Highway Log work — deferred 3× and now unscheduled. Decide: bump, drop,
or accept as someday.**

- [ ] **A3 — Results tab / in-app file browser** [M] (#9) — a tab to open the latest per-route
  files, consolidated workbooks, comparison outputs, failure screenshots, and run reports without
  digging through folders. The v0.13.0 Everything-tab **Saved reports** library + env-labeled
  filenames, and now the **comparison matrix** (this-update: a per-cell view of what's been exported
  + compared, with freshness, in the Everything tab), are a partial down-payment on the
  "what's been produced, where" index this needs. **A3 stays parked** (do not revive). *(deferred 3×.)*
- [ ] **C1 — Deeper self-audit so outputs are trustworthy as deliverables** [?] (#1) — **NEEDS
  SCOPING — much may already exist.** Comparisons already have a live SELF-CHECK, a VERDICT banner,
  the v0.11.0 incompleteness contract, write-path safety, and CI COM-recalc. Identify the real gap
  first: likely extend the same self-audit to **consolidations + exports**, or surface a single
  plain-English **trust summary** to the user.
- [ ] **D1 — Adaptive fast mode** [M] (#10) — persist route durations/failures across runs in a
  durable aggregated store (keyed by route+report; survives updates), then recommend/auto-set worker
  count, push historically slow routes later, and retry chronically-slow ones serially sooner.
  Per-run CSVs exist (`run_report.py`) but aren't aggregated/persistent. *(deferred 3×.)*
- [ ] **F1 — "All routes in a district / all in a county"** [M] (#11) — the site forces
  district → county → route and won't let route be "all", so we must enumerate. Needs a
  district→routes / county→routes mapping, likely sourced live from how the site repopulates the
  route dropdown after a district/county pick. **Most research-heavy — do a small site-behavior
  spike before committing to a UX.**
- [x] **Highway Detail — FULLY INTEGRATED (v0.20.0)**: export (v0.19.1/2) + consolidators + vs-TSN /
  cross-env / PDF↔Excel comparators + `tsn_library` entry + both matrices, schema verified against the
  full statewide bundle. **Still owed:** **Highway Summary** consolidate/compare [S] — export shipped
  (v0.19.1) but the report is still `cs-disabled` on the site (no real export to verify a schema
  against); integrate via the same recipe when the site turns it on and a statewide sample exists.
  Live-export verification of the Highway reports against the site is owed (the dev PC can't reach it).
- [x] **Coalescing — fast mode + matrix steps SHIPPED (v0.32.0)** — `run_export_parallel_combined`
  generates each route once across N browsers and saves every edition off that render;
  `ExportWorker._run_specs` dispatches coalesced groups to it in fast mode, and
  `MatrixBatchExportWorker._grouped_steps` coalesces queued edition steps per environment
  (one pass fills both matrix cells). The console `run_cli_multi` residue is its own
  bullet in the active backlog above.
- [x] **Visual evidence — SHIPPED (v0.21.0)** for Highway Detail vs-TSN (both matrix toggles; see
  [comparison-engine.md](comparison-engine.md) §13). **v0.22.0 added Intersection Detail** —
  `evidence_intersection_detail` locates the TSN side on the STATEWIDE print's fixed monospace
  template (indexed once per file, cached on size+mtime — the ID half of the parse-cache
  follow-up), and `availability()` went per-report so the toggle hint names which report still
  needs its prints. **Follow-ups, none started:**
  - [x] **Highway Log evidence adapter — SHIPPED (v0.24.0)** (`evidence_highway_log`: ditto-aware
    via `compared_cell`, per-print sentinel routing, TSN prints read from the library raw/).
  - [x] **Highway Sequence evidence adapter — SHIPPED (v0.25.0)** (`evidence_highway_sequence`:
    context-field-aware via `compared_cell`, the HL per-print sentinel routing, TSN prints read
    from the library raw/).
  - [ ] **TSN district-parse cache for HIGHWAY DETAIL + HIGHWAY LOG + HIGHWAY SEQUENCE** [S] — an
    HD statewide
    evidence run still spends ~10–20 min re-extracting words from ~4,300 district-print pages
    every run, and the HL (v0.24.0) + HSL (v0.25.0) adapters' per-print routing full-scans their
    12 district prints
    likewise; give all three the mtime-keyed index cache the ID adapter shipped with in v0.22.0.
  - [ ] **PDF-vs-Excel self-check evidence** [M] — needs a synthetic render of the Excel side (no
    second PDF exists); park until someone actually asks for it. (The HL/HSL rows'
    `vs_pdf`/`vs_excel`
    self-check modes deliberately show no camera for the same reason.)
  - [ ] **Evidence on the Compare tab's direct file-pair flow** [S] — the matrix surfaces were the
    ask; the manual pick-two-files compare has no toggle (its TSMIS-PDF folder can't be inferred
    from the picked files — needs a picker or the standard-location assumption). The v0.24.0
    "What you'll get" text points users at the matrix pages meanwhile.
  - [ ] **Ramp Detail evidence adapter** [M] — blocked on the same work-PC PDFs as its print
    parser (below). The TSN side is already in hand: the Ramp Detail statewide TSN print
    (`ground-truth/Ramp Detail TSN print 9.15/` → `tsn_library/ramp_detail/pdf/` once flagged).
  - [x] **Clean Road Highway (PDF) evidence on its two-day cells — RELEASED v0.58.0
    (2026-12-11)** (`evidence_clean_highway`; vs Baseline by day, and the Everything
    matrix between environments). The panels are close-ups, because the print's text is
    1.4–3.1 pt. Its vs-TSN side is the CA HIGHWAYS Excel extract, so that lane has none.
    Clean Road Intersection and Ramp (PDF) are not wired.
- [x] **Highway Sequence (PDF) integration — SHIPPED (v0.25.0)** off the first real work-PC print
  set (`ground-truth/HSL PDF + IS Bundle 7.9`, 252 routes): census-first parser
  (`consolidate_tsmis_highway_sequence_pdf` — wrapped-desc hyphen-aware rejoin, PM-less rows, the
  diagnostics-trailer hard stop; 60,493/60,493 parse-back), `compare_highway_sequence_pdf`
  (PDF↔TSN pairs BETTER than Excel↔TSN — the print shares TSN's equate convention; PDF↔Excel
  flagged a route-037 "Excel-dropped" Description — later proven a cross-bundle artifact of
  pairing a 7.8 Excel with a 7.9 print, not an Excel defect; CMP-AUD-193), both matrix rows +
  all special-case mirrors, and the evidence adapter above.
- [x] **Ramp Detail (PDF) integration — DONE (v0.26.0, unreleased).** Off the first real work-PC
  pair (`ground-truth/All Reports 7.9`, 126 routes): the census-first print parser
  (15,216/15,216 parse-back, 0 unclassified/strays), `consolidate_tsmis_ramp_detail_pdf` (the
  Excel layout + the two PRINT-ONLY columns the Excel export drops — On/Off + Ramp Type),
  `compare_ramp_detail_pdf` (PDF↔TSN GRADUATES those two columns to compared — +151 verified
  cells statewide; PDF↔Excel 15,212/15,216 identical, the 4 = `_x000d_` Excel escapes), both
  matrix rows + every special-case mirror, `evidence_ramp_detail` (the ID statewide-print
  pattern; TSN library v3 sidecar; e2e 16/8-of-8 + 12/6-of-6). See
  [reports.md](reports.md) / [tsn-parsers.md](tsn-parsers.md).
- [x] **Highway Detail 7.9/ARS print parse gap — CENSUSED + FIXED (v0.26.0).** The 254 unpaired
  lines decomposed into THREE uncensused record shapes (the 7.9 drop has NO ssor-prod HD prints,
  so the ars pair is the only same-build set): (1) sparse rows whose roadbed blocks print codes
  but **no effective dates** (the old "a line 2 always carries a TASAS date" guard dropped them),
  (2) line 2s whose date lands across a shifted window grid (the per-window date test missed it —
  now tested on raw text as the fast accept, with censused furniture tests carrying the date-less
  path), and (3) **outdented equate descriptions starting with a PM-shaped token** that `_is_line1`
  misread as new records (orphaning the real record AND minting a phantom — route 101's 190).
  Re-verified statewide: consolidation **COMPLETE, 0 orphans, 0 single-line records**; PDF↔Excel
  50,171/50,730 matched identical; one-sided fell 1,273 → **1,019 (476 PDF / 543 Excel)** — near-all
  the newly-parsed sparse attribute-only rows at REPEATED postmiles whose duplicate-row pairing
  tie-breaks differ between renders (enumerated on the Only-in sheets; 9 Excel-only carry real
  descriptions). Scripts + expected numbers → `All Reports 7.9/_verification-scripts/`. Follow-up
  [S]: census the duplicate-PM pairing classes if the vendor conversation needs them attributed.
- [x] **Day-vs-baseline comparisons — the "vs Baseline Matrix" — SHIPPED (v0.26.0, unreleased).**
  Same report + format + source, one exported day diffed against an EARLIER pull (a run-folder
  day or the Export-Everything store) — `scripts/baseline_matrix.py` orchestrating the untouched
  `compare_env.compare_folders` per row (an additive `labels=` override names the sides), a third
  Compare sub-tab with its own config corner, all 12 rows, per-baseline artifact store under
  `output/comparisons/baseline-by-day/`, two-folder fingerprint freshness, the shared job queue.
  Locked by `build/check_baseline_matrix.py` (incl. one REAL build per baseline kind); the
  UI verified on the `#mock`. See [comparison-engine.md](comparison-engine.md) §12c. **Owed on
  the work PC:** a real two-day baseline run (the dev PC has no run-folder history).
- [ ] **Shared whitespace-collapse helper** [XS] — `compare_highway_log._hl_normalize` and
  `compare_highway_sequence_tsn._v` carry the same tab/newline collapse
  (`compare_ramp_detail_pdf._collapse` joined the family in v0.26.0, flavor-local by design);
  homing one helper in `compare_tsn_common` needs a locked-comparator re-bless, so it waits for
  a release that re-blesses HL anyway (audit finding, 2026-07-08 — cosmetic, no behavior drift).
- [x] **Ramp Summary (Excel) edition — SHIPPED (v0.25.1**, same day it was backlogged**).** The
  site's `rs_exportToExcel` wired as `ramp_summary_excel` (stable id 13) — the INVERSE of the
  print editions. Shipped alongside **Intersection Summary (PDF)** (`ints_printAll`, id 14) and
  the greyed **Route History** placeholder (id 15), so every enabled on-site report exports in
  both formats the site offers (see the capability matrix in [reports.md](reports.md)). All
  three export-only; the consolidate side (RS-Excel consolidator, IS-PDF print parser) waits for
  real work-PC files, Lesson-13 style.
- [x] **Intersection Detail July-2026 format — SHIPPED (v0.22.0).** The site reshaped the report
  (35 columns; see [reports.md](reports.md) Reports 5–6 + 6b and
  [tsn-parsers.md](tsn-parsers.md) Intersection Detail): consolidators/comparators updated with a
  pre-update-workbook refusal, the comparison re-baselined (canary 163,310 → **21,675**), the TSN
  library moved to normalization v3 (new shape + District/County sidecar), evidence enabled.
- [x] **Intersection Summary July-2026 watch — CLOSED (v0.25.0).** The fresh 7.9 export showed the
  July update touched IS too, but only ONE header (`MAINLINE MASTARM` → `MASTERARM`): fixed with a
  parse-only Section alias + a section-partition layout-drift tripwire (see
  [tsn-parsers.md](tsn-parsers.md) Intersection Summary). The route-170 thread CLOSED with the
  `All Reports 7.9` drop: absent from all four intersection exports across BOTH data sources
  (matching dev) — a data-side removal, not an export glitch.

---

## Standing & cross-cutting (open)

### Security / IT
- [ ] **Code-sign the executable** — the one big remaining IT lever (removes most Defender / DLP /
  SmartScreen friction on the unsigned `.exe`, and is the real fix for the P1 auto-update-trust
  finding above). **In progress:** SignPath Foundation cert applied for; `build.ps1 -Sign`
  self-signs for local/test; `release.yml` has a gated SignPath step (inert until
  `SIGNPATH_ENABLED=true` + secrets). *Remaining:* approval → flip the gate on (add the
  with-browser pair) → enable updater signature verification. See
  [it-and-security.md](it-and-security.md) §7. The updater checksum + staged-item allowlist
  (v0.11.0) are the integrity half; the signature half waits on the trusted cert.
- [ ] **Auth file at rest** — `storage_state` is plaintext JSON (documented, not encrypted).
  Defense-in-depth; consider Windows DPAPI (`CryptProtectData`) if IT ever requires it. (Same as the
  P2 `auth-file-plaintext-no-acl-dpapi` finding.)

### Live-export verification (owed on the work PC — this dev PC can't reach TSMIS)
- [ ] **EmptyExport 60 s cap** rests on the site's "Export button present ⟺ data loaded" contract.
  Confirm live it doesn't false-positive on a slow-but-valid load.
- [ ] **Intersection empty markers** (`td.hl-empty` / `Total Intersections = 0`) — verify against the
  live site once intersections finalize (still site-side development; markers may drift).
- *(The bulk of this — plus the carried §J2 live-verify set: the wrong-env backstop, the empty-routes UX,
  the staging retry, `report_error_text`/Highway-Sequence empty — is consolidated as the **work-PC field
  sign-off** in [Next version](#next-version-v0185--whats-actually-owed) above.)*

### Upstream / external (report to the TSMIS team)
- [ ] **DEV-SITE SSOR REGRESSION (2026-07-09, build 14:41)** — the Route History "restore" line in
  `main.js`'s report-change handler re-hides the Query Method box for SSOR on every report pick
  (clobbers the `checkTsmisHiGroup()` un-hide), so NO SSOR user can export on dev; prod fine. Fix
  = restore `'block'` unconditionally. Relayed to the user with the one-line fix (see
  `site-captures/TSMIS Dev Site 7.9` in the local index); blocks route-170 IS, the HD coalesced
  pair, and all ID/IS/HD dev exports.
- [x] Site hardcodes `highway_sequence_listing.xlsx` as *Ramp Detail*'s export filename (cosmetic
  for us — we rename via `save_as`). **Fixed by the vendor in the dev 7.9 build**
  (`ramp_detail_<route>.xlsx`); prod follows whenever that build promotes.
- [ ] Ramp Summary **source-data** inconsistency on 9 routes (see the Shipped record — not our bug).

### Restructure leftovers (opportunistic — low priority, none release-blocking)
> v0.18.0's final review found the branch **offline-complete** (no product-code leftover). These are the
> only minor hygiene / conditional carry-overs from the overhaul — do them opportunistically.
- [ ] **Non-HL tab/whitespace normalization** — the Highway Log & Highway Sequence vs-TSN loaders collapse
  tab/whitespace at load; **Ramp Detail & Intersection Detail do not** (the disposition is recorded in §J2
  above). Low impact — the locked counts stand; revisit only if a tab-bearing value ever causes a spurious diff.
- [ ] **P11 doc/comment line-ref drift** — the v0.18.0 leaf-split moved code, so some `docs/internals/*`
  inline `file:line` refs + a few source comments still point at pre-split locations (the deeper per-row
  churn the P11 docs reconciliation explicitly deferred; the v0.18.1 docs pass fixed `export-engine.md` §6).
  Fix opportunistically when you next touch those files.
- [ ] **Cold-start / matrix-snapshot perf baselines** (R1-A01) — the import-cost baseline shipped
  (`build/measure_baselines.py`); the runtime cold-start / matrix-snapshot baselines were deferred to the
  first phase that touches a hot path. Measure then, not before.

### Comparison semantics — open questions (verify before changing anything)
> Observations, **not** confirmed defects. Each needs a code-verification pass FIRST; a change here
> moves comparison counts, so it rides the `compare_core` rules in `project-guide.md` (cell-for-cell proof
> against the independent oracle, both workbook flavors, an explained canary re-bless).
- [ ] **Ramp Detail's `-` null marker may be handled two ways** (noticed 2026-08-08 during the RB-4
  evidence inspection). vs-TSN projects `-` to blank before comparing
  (`compare_ramp_detail_pdf._NULL_MARK`), while the cross-environment comparator appears to compare
  the literal `-` as a value — an env evidence image shows Area 4 as ssor-test `'-'` vs ssor-prod
  `'Y'` with no normalization disclosure. **Both evidence images are honest about what they show, so
  this is not an evidence defect.** It may also be correct as-is: the env lane compares two prints of
  the same shape, so `-` against `Y` can be a genuine difference rather than a null. Verify which it
  is; if intended, record the reasoning in [comparison-engine.md](comparison-engine.md) so it is not
  re-litigated.

### Dormant / watch (no action unless the data changes)
- [x] **Med Wid flavor-parity gap — resolved in Phase-3 E1 (2026-07-12).** Python, values,
  formula Comparison, and independent Spot Check now share the approved narrow ASCII grammar via
  exact string canonicalization and hidden staged helpers; no Excel `VALUE()` coercion remains.
  The adversarial grammar/fuzz, formula-length, physical-width, and installed-Excel gates own the
  contract. Detail in [comparison-engine.md](comparison-engine.md) (Med Wid formula/value parity).

---

## Shipped (reconciled record)

What landed, so the open list stays honest. Full changelog: `CHANGELOG.md`.

### Version buckets — reconciled to reality (current: v0.26.0, IN PROGRESS — unreleased)

| Version | Date | What actually shipped |
|---|---|---|
| **v0.11.0–0.11.1** ✅ | Jun 16 | Audit-hardening patch (no-download fast-fail, token redaction, updater SHA-256, PM-keyed compares, incompleteness contract); TSN converter proven flawless. |
| **v0.12.0** ✅ | Jun 16 | **A1, A2, B1, B2, B3** — self-describing filenames, compare-folder filter, Pause/Resume, auto-consolidate, Export Everything. |
| **v0.13.0–0.13.1** ✅ | Jun 17 | UI/UX declutter, run lifecycle + ETA + completion summary, completion notification, accessibility, Compare sub-tabs, revert-to-previous, env-check split, Everything-store labeling/colour-coding; duplicate-key similarity pairing. |
| **v0.14.0–0.14.3** ✅ | Jun 18–19 | **Highway Log PDF** consolidator + PDF-sourced comparisons + corrected 31-column labels + roadbed-aware key + HL Compare sub-tab + consolidate-label clarity + UI-vs-logic audit + the IT-README handout. |
| **v0.15.0** ✅ | Jun 19 | The **Everything comparison matrix** (report × env, cross-env + vs-TSN, two Highway Log rows) + an app-wide UI/motion polish pass. |
| **v0.16.0–0.16.1** ✅ | Jun 19 | Matrix **queue + fast mode**; the Compare-tab **vs-TSN-by-day** matrix; pause/skip/preview, reused consolidated, opt-in formulas; Intersection **export** + dev-site switch. |
| **v0.17.0** ✅ | Jun 20 | **All-report TSN + cross-env comparison** (every report × {env, TSN} + HL PDF↔Excel); Intersection **consolidators**; **canonical TSN library** + Settings panel; one-stop **Export-today** by-day column; **login/browser overhaul** + **env-check matrix flags**; drag-reorder. |
| **v0.17.1** ✅ | Jun 21 | Matrix-tab blank-space + cramped-options fixes; Stop/Clear interrupts a stuck sign-in; TSN picker default + self-documenting TSN library; gitignore security fixes. |
| **v0.18.0** ✅ | Jun 26 | **Structural & engineering overhaul** (engine leaf split / `common.py` shim, the outcome + transactional-artifact contracts, report-catalog SoT, GUI endpoint split + front-end modularization, `compare_core` byte-identical) + **Intersection Detail (PDF)** (CR-002) + updater/packaging hardening + the work-PC evidence kit. Released as the offline-validated candidate. |
| **v0.18.1** ✅ | Jun 26 | **Field-validated close-out** — site-menu-safe selection (pick by stable `data-value` + reveal the `cs-submenu` fly-out; prod-safe), website-style report grouping, Highway Detail/Summary reserved-disabled groundwork (stable ids 8/9), the matrix queue-phantom fix, `wait_js` validation, and the Intersection Detail "Roadbed"→"Route Suffix" rename. `compare_core` untouched. |
| **v0.18.2** ✅ | Jun 29 | **Hotfix** (field-driven) — comparison **progress feedback** (the ~17k-row Intersection Detail vs-TSN build narrates its formerly-silent "Report View" stretch; `_PROGRESS_EVERY` 10k→2.5k ⇒ Stop lands sooner), **skip the live-formulas twin** for huge bulk matrix rebuilds (> `_FORMULAS_TWIN_MAX_ROWS` Comparison rows; the values copy is still complete, the skip is logged, the manual Compare tab is unaffected), and **Route Suffix surfaced in the Report View** (soft: red, not Major). `compare_core` output byte-identical. |
| **v0.18.3** ✅ | Jun 29 | **Hotfix** (field-driven) — two Intersection Detail vs-TSN comparison fixes: the **intersecting-route postmile** no longer false-flags where both sides are 0 (`_norm_num`/`_norm_bool` preserve a numeric 0 instead of blanking it via `str(v or "")`, so TSN's numeric-0 reads `0` and matches TSMIS's `'0.000'`; statewide canary **163,353→163,310**, −43, only that field), and the **Report View marks one-sided locations** "Only in TSMIS/TSN" (a side-colored band, kept out of the Major/Diffs tally) instead of an all-red row. `compare_core` untouched. |
| **v0.18.4** ✅ | Jun 29 | **Hotfix** (field-driven) — the **matrix job-queue phantom**: a finished/cancelled compare lingered in the queue panel marked "running" (BOTH matrices) until the next job replaced it. Backend was correct (the job released + state pushed); the panel is a `.mc-group` whose bare `display:flex` outranked the UA `[hidden]{display:none}`, so `group.hidden=true` never hid it, and `renderQueuePanel` didn't clear the row list on the empty path. Fix = `.mc-group[hidden]{display:none}` + clear the list every path. Frontend-only; reproduced + verified in `#mock` with the production event order (which the mock's own order masked). |
| **v0.18.5** ✅ | Jul 6 | **The audit release** — every confirmed full-repo-audit finding, no new features: TSN library **normalization-version stamp + auto-rebuild from raw** (comparisons self-heal after an update), a real `0` never reads as blank (the `str(v or "")` sites), and the offline check suite now **gates every release** (`run_checks.py` + `release.yml needs: offline-checks`). `compare_core` re-blessed (2.79M cells identical). |
| **v0.19.0** ✅ | Jul 6 | **Usability + trust + structural cleanup** — one-click **"Validate & package results"**; the same report grouping on every tab; add-today to the by-day matrix; laptop side-pane fix; + the R–V structural waves (shared comparator/PDF substrates, `gui_api`/`gui_worker`/`matrix`/`app.js` splits, ruff F821 blocking CI, `checks.yml` = one runner step, SEC-02/05/06 hardening, `compared_cell` re-blessed 2,789,732 cells identical). Work-PC sign-off received. |
| **v0.19.1** ✅ | Jul 7 | **Highway Detail/Summary EXPORT enabled** (the v0.18.1 reserved pair; export-only — consolidate/compare still owed) + **validation phantom-env fix** (`_envs_with_data` walked the store's `_tsn_input` TSN-drop folder as an environment → the Validate run now reads 18/18). |
| **v0.19.2** ✅ | Jul 7 | **Highway Detail (PDF)** print edition (stable id 10, `hd_printAll` — confirmed on the 7.7 dev capture) + **dual-edition coalescing** (selecting both editions of one report generates it once and saves both; `run_export_combined`, standard path — fast mode + CLI are follow-ups). Locked by `check_coalesce_editions`. |
| **v0.19.3** ✅ | Jul 7 | **Hotfix** (field-driven) — the per-route stale-form guard (`_ensure_report_armed`) false-"drifted" on **every** route for a grouped-menu report: it compared the visible `.cs-value` (the short leaf label "Detail") to the full `spec.label` ("Highway Detail") and re-selected each route (correct exports, but log spam + wasted work). Fix = key on the hidden `#reportSelect`'s stable `data-value` (`current_report_value`), text read only as fallback. Affects both Highway Detail editions. Regression-covered in `check_export_engine` + `check_fake_site` (new `test_current_report_value`); `compare_core` untouched. |
| **v0.20.0** ✅ | Jul 7 | **Highway Detail full integration** — consolidators (Excel `consolidate_highway_detail` + PDF-sourced `consolidate_tsmis_highway_detail_pdf` on `pdf_table_lib`), the **vs-TSN comparator** (`compare_highway_detail_tsn`: new opt-in `CompareSchema`, canonical roadbed-aware PM key, PS column, NA/zero-pad/length/WDA normalizations, ID-style **Report View** + **Notes**), the PDF flavors (PDF↔TSN + PDF↔Excel), a `tsn_library` statewide-xlsx entry, both matrices + by-day rows, catalog/`.bat`/mock parity. Schema verified against the full statewide bundle (252 routes / 51,243 rows vs the 60,083-row TSN extract; TSN PDFs cross-checked ≥99.9% vs the extract → the Excel is the library source). `compare_core` untouched (byte-identical; new behavior rides the new schema). Highway Summary stays export-only. |
| **v0.21.0** ✅ | Jul 8 | **Visual evidence** — the manual "screenshot both PDFs and circle the cell" workflow automated as a decoration of the Highway Detail vs-TSN comparisons: per differing column, N (1–10) random verified example rows rendered as highlighted snippets from BOTH PDFs (the app's (PDF) export + the TSN district prints in `tsn_library/highway_detail/pdf/`), each example parse-back-verified against the compared values before it's shown; `… (evidence).xlsx` + a two-layout image folder beside each comparison (keep-last-good). One shared toggle+count on both matrix pages (`evidence_images`/`evidence_examples`), ONE hook in `consolidate_and_compare_tsn`. TSN library v2 appends the District/County sidecar (D2 auto-rebuild). Pillow + pypdfium2 now SHIP (~20 MB; the frozen self-test proves the render path). Locked by `check_visual_evidence`. |
| **v0.21.1** ✅ | Jul 8 | **Hotfix** (field-driven) — the `tsn_library/highway_detail/pdf/` drop folder v0.21.0 pointed at but never created: `TsnEntry.evidence_pdfs` drives `ensure_layout` (folder + hint file; README refreshes when its generated text changes), and `matrix_info`/`day_matrix_info` re-push state so dropping the PDFs + re-entering a tab un-greys the evidence toggle without a restart. |
| **v0.22.0** ✅ | Jul 8 | **Intersection Detail July-2026 format + evidence** — the site's report overhaul absorbed end-to-end: 35-column SoT, the PDF parser rewritten for the reshaped print (cover pages, rowB bands + print-only intersection numbers, padded postmiles; pre-update workbooks/PDFs refused with re-export hints), the vs-TSN comparison re-baselined against the same-run 7.8 statewide bundle (parity 217/217 routes / 576k cells / 0 real diffs; canary 163,310 → **21,675**; Notes + Report-View Major classification rewritten to the data — soft = Int St/ML/CS Eff-Date + Route Suffix), `Xing Line Lgth`↔`X_CROSS_OVERRIDE` newly compared, TSN library **v3** (new shape + District/County sidecar), and **evidence images for both ID rows** via `evidence_intersection_detail` (the statewide TASAS print on a fixed monospace template, indexed once + cached; 16,584/16,584 records, 30/32 fields 100.00% parse-back). `availability()` went per-report; `compare_core` untouched. |
| **v0.22.1** ✅ | Jul 8 | **Evidence workbook: both layouts** — "… (evidence).xlsx" gains a second image tab: **Evidence (stacked)** + **Evidence (side-by-side)** (previously stacked-only; the pair files lived only in the images folder). Engine-level (`_image_sheet`), so HD + ID both get it. |
| **v0.23.0** ✅ | Jul 8 | **On-demand per-cell evidence** — a camera action on built, fresh vs-TSN cells (both matrices) generates/refreshes the evidence set for the EXISTING comparison: no re-compare, toggle-independent (`matrix.run_evidence_only` + `evidence_for_cell`/`evidence_for_day_cell`, an `evidence` queue job, endpoints `matrix_evidence_cell`/`day_matrix_evidence_cell`). The freshness gate refuses when the store/consolidated/TSN moved past the comparison ("refresh the comparison" hint) so images can't illustrate a diff set the workbook doesn't carry; `availability()` gains the `row_reports` map the JS gate reads. Verified e2e on the 7.8 mini-store (real compare → on-demand run → warm-cache re-run → staleness refusal). |
| **v0.24.0** ✅ | Jul 9 | **Highway Log evidence + two print editions + the comparison standards audit + evidence-toggle clarity** — (1) `evidence_highway_log`: both HL rows render evidence images (compared_cell-judged so dittos/Med-Wid never enumerate; per-print sentinel routing since HL's 31 columns carry no district — records carry their own `src`/dist/cnty, the engine prefers them, cross-print collisions skip via the uniqueness gate; TSN side reads the SAME district prints from `tsn_library/highway_log/raw/`, no duplicate drop). (2) **Highway Sequence (PDF)** + **Ramp Detail (PDF)** export-only print editions (stable ids 11/12; `hsl_printAll` portrait / the shared async `printAll()` dispatcher with a `showPrompt` auto-answer + `Promise.race` bound, landscape; coalescing automatic). (3) The audit: HSL re-verified statewide on the fresh 7.8 bundle (library rebuild byte-identical, counts within ~54 rows of the canary, FT-diff census: 681/698 = the by-design equate pairings — Notes updated); Ramp Detail gained a Notes sheet + stale-library re-normalization (idempotence proven on 15,410 real rows) + a width gate; Ramp Summary gained spec notes. (4) The evidence toggle spells itself out per report (✓/○/no-support lines + row-header camera badges); disabled Create-comparison explains why; (PDF) picker rows explain print editions. `check_day_matrix`/`check_matrix_tsn` made HERMETIC (sandbox `TSN_LIBRARY_ROOT` — a stocked dev library flipped their staged fixtures). |
| **v0.25.0** ✅ | Jul 9 | **Highway Sequence (PDF) fully integrated + the Intersection Summary July fix** — off the first real work-PC print set (`ground-truth/HSL PDF + IS Bundle 7.9`, delivered same day): (1) the census-first print parser (`consolidate_tsmis_highway_sequence_pdf` — header-anchored per-page windows, wrapped-desc HYPHEN-AWARE rejoin, PM-less END-OF-ROUTE/CITY-END rows, the "Unresolved Intersections" trailer hard-stop; parse-back **60,493/60,493 rows / 59,082 fully equal** vs the 7.8 Excel — residual = the equate-representation classes + 4 `_x000D_` + the route-037 Description the Excel export DROPS). (2) `compare_highway_sequence_pdf` (PDF↔TSN pairs BETTER than Excel↔TSN — both 57,505 vs 57,071, the print shares TSN's equate convention; PDF↔Excel both 59,946 / identical 59,082; per-flavor Notes sheets) + the `HIGHWAY_SEQUENCE_PDF` env adapter + BOTH matrix rows (env/tsn/vs_excel modes; every special-case mirrored: `matrix_state`, `matrix_build`, `day_matrix`, `gui_worker_maint`, the console menu, the mock). (3) `evidence_highway_sequence` — the HL per-print sentinel routing, context-fields never enumerate (`compared_cell`), TSN prints from `tsn_library/highway_sequence/raw/` (`_TSN_PDFS_IN_RAW`). (4) **Intersection Summary**: the July `MASTARM`→`MASTERARM` rename absorbed via a parse-only Section alias + the section-partition layout-drift tripwire (every block but the site-under-counted Highway Group must sum to the route total); verified on the fresh 217-route export (route 170 missing — flagged). |
| **v0.25.1** ✅ | Jul 9 | **Every edition, everywhere** — (1) **TSAR: Ramp Summary (Excel)** (stable id 13, `rs_exportToExcel` via the shared Export-button save — the site button the app never wired; the INVERSE of the print editions); (2) **Intersection Summary (PDF)** (id 14, `save_intersection_summary_pdf`: `ints_printAll` PREPENDS a cover to the inline count tables — no pagination — `window.print` overridden, `.rs-cover`+`.ints-total` verified, total re-read as the empty backstop, portrait; in `_PAGE_REBUILDING_SAVES`); both coalesce with their siblings (shared `data_value`). (3) **Route History Table** (id 15) wired as reserved-DISABLED groundwork (`DISABLED_EXPORT_SUBDIRS={"route_history"}`, greyed in the picker — the dev site's embedded-SSRS report has no export flow; the v0.18.1 Highway-pair pattern). Export-only; consolidate/compare/matrix untouched. Gate checks re-pointed (`check_intersection_gate._RESERVED`, stable-ids 13–15, catalog baseline + mock parity). |
| **v0.25.2** ✅ | Jul 9 | **Hotfix** (field-driven, same evening) — a plain (non-fast, non-store) export of a coalesced Excel+PDF pair crashed instantly: `run_export_combined` did `Path(out_dirs[i])` on the truthy `[None, None]` list `_prep_edition` passes when there is no store base → `TypeError … not NoneType` before the browser launched. Latent since v0.19.2 (fast mode never coalesces; the Everything store always passes real staging dirs) — the user's first standard-mode pair run (2026-07-09 18:30, three attempts) was the first field exercise. Fix = `_combined_output_dirs`: a None ENTRY falls back to that spec's dated run folder (run_export's `out_dir=None` semantics, per edition). Regression-locked in `check_coalesce_editions.test_combined_output_dirs`. |
| **v0.26.0** 🚧 | Jul 10 (in progress) | **Ramp Detail (PDF) fully integrated** — the LAST export-only print edition graduated off the first real work-PC pair (`All Reports 7.9`): the census-first parser (parse-back **15,216/15,216 rows**, 0 unclassified), the consolidator carrying the Excel layout **plus the two print-only columns the Excel export DROPS** (On/Off, Ramp Type), `compare_ramp_detail_pdf` (PDF↔TSN **graduates On/Off + Ramp Type to compared** — +151 verified cells statewide vs the Excel baseline; PDF↔Excel **15,212/15,216 identical, 0 one-sided** — the 4 = the Excel's `_x000d_` escapes), the `RAMP_DETAIL_PDF` env adapter + BOTH matrix rows (every special-case mirrored), `evidence_ramp_detail` (the ID statewide-print pattern — fixed template censused 400/400 vs the raw extract; TSN library **v3** District/County sidecar; e2e 16 examples across 8/8 PDF-row columns + 12 across 6/6 Excel-row columns; dual-row discipline: the Excel row never enumerates the print-only columns). **+ the "vs Baseline Matrix"** — day-vs-baseline comparisons for all 12 reports (an earlier day or the Everything store as the baseline; `baseline_matrix.py` over the untouched `compare_env.compare_folders` with an additive `labels=` override; a third Compare sub-tab + config corner; per-baseline artifacts under `comparisons/baseline-by-day/`; locked by `check_baseline_matrix`) **+ the evidence full-width-band crop fix** (`_crop_window`: a blank cell's red box / neighbor text no longer clips — the HSL complaint; verified on 99 regenerated examples) **+ the HD-PDF July-print parser fix** (the 254-orphan census: date-less sparse roadbed rows, window-split dates, outdented PM-shaped equate descriptions — all parse; single-line records kept with a blank attribute tail) **+ one-click website-source capture** (Settings; `site_capture.py`, local-only — see [it-and-security.md](it-and-security.md)) **+ mock parity fixes** (the by-day mock gained the two HD rows + the HSL/HD-PDF fmt flags it had drifted on). |

> **The planned "A3 / D1" buckets never shipped** — v0.13 became a UI/UX release and v0.14 became
> Highway Log accuracy, displacing A3 (results tab) and D1 (adaptive fast mode) each time. They're
> now in the Feature backlog above, flagged 3×-deferred.

### Closed findings & decisions (record)
- [x] **`main` reconciled to v0.18.1** (2026-06-27) — a `-s ours` supersede merge (`9514359` = `d775ca0`
  v0.18.1 + `068b697` v0.17.8) fast-forwarded `origin/main` to the v0.18.1 tree; **no force-push**, the
  forward-ported v0.17.2–v0.17.8 line preserved as ancestry, `v0.18.0`/`v0.18.1` tags intact; the merged
  `refactor/v0.18.0-structural-overhaul` branch retired (local + origin). The diverged-histories problem
  (the CR-002 forward-port) is closed.
- [x] **Stage-1 foundation audit — consolidate + cross-env compare VERIFIED on the full 6-env
  batch** (2026-06-18; HSL / Ramp Detail / Ramp Summary). 18/18 consolidations + 15/15 cross-env
  comparisons (baseline SSOR-PROD) proven cell-accurate ≥3 independent ways (independent
  from-scratch recompute · values-flavor content · Summary literals · Excel-COM F9 of the
  formulas flavor with SELF-CHECK all OK + flavor parity) + raw-source spot checks. **Zero tool
  bugs.** The Ramp Summary "Source ≠ total" 9-route quirk reproduces identically on all 6 envs
  (SOURCE quirk, correctly flagged RED — not fixed away; geometric parser cross-check = 0
  mismatches across 756 PDFs). HSL cross-env (no prior audit) now covered: an apparent diff-cell
  over-count was traced to duplicate-PM pairing — an independent OPTIMAL recompute matches the
  workbook exactly (the engine's similarity pairing is correct; ~4,474 dup groups/pair). ARS-PROD
  == SSOR-PROD for RD/RS; HSL has 2 genuine ARS-PROD diffs (real source difference, confirmed).
  The 2026-06-16 closed finding below reproduces exactly. New lock: **`build/check_compare_highway_sequence.py`**
  (HSL adapter end-to-end: PM key, "Highway Locations" sheet, "(col X)" unnamed-column labels)
  wired into `checks.yml`. Full report: `code-review/AUDIT-stage1-foundation.md` (git-ignored).
- [x] **Cross-env Ramp comparisons VERIFIED on real data** (2026-06-16, 3-env × 126 routes,
  ≥3 independent methods): v0.11.0 PM re-key correct (Ramp Detail PROD-vs-TEST true diff = 8 cells /
  4 rows + 10 TEST-only, vs the old 1,451-cell positional inflation); Ramp Summary PROD-vs-TEST = 32
  genuine diff cells / 9 routes; PROD==ARS. Regression-locked by `build/check_compare_ramp_detail.py`
  + `check_compare_ramp_summary.py`.
- [x] **Ramp Summary source-data inconsistency on 9 routes** (005/008/010/094/110/134/210/280/605):
  the source PDF's own Ramp-Types breakdown sums short of its stated Total by 1–9 ramps, identically
  across envs. **`parse_pdf` is CORRECT** (0 mismatches vs an independent geometric extraction over
  378 PDFs × 14 ramp types); `_audit_ok` flags these RED on purpose (`⚠ Source ≠ total: <section>`,
  commit `59b0be6`). **Do NOT "fix" the parser to force them green.** (Upstream report is open above.)
- [x] **`extractall` / junction-traversal safety** (2026-06-16) — verified safe: `shutil.rmtree`
  refuses a top-level junction and doesn't recurse a nested one; `reset_targets` builds its list from
  path constants only; the updater's `extractall` is sanitized by 3.11 + SHA-256-verified.
- [x] **Audit investigate-list residue** (2026-06-16) — SELF-CHECK independence (live formulas, not
  the Python mirror); `_wait_pid_exit` PID-recycle (fail-safe); `safe_release_url` URL provenance
  (FIXED, locked by `build/check_updater.py`); env-scan CONFIG bleed (fail-closed). All closed.
- [x] **E1 — env-check day-caching** — DECIDED AGAINST (2026-06-16): the `env_check_*` Settings
  toggles already cover it, and access info is advisory-only (never gates a real export).
