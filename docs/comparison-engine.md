# Comparison Engine

What this doc covers: `compare_core.py` — the one schema-parameterized engine behind every
comparison type — its internals, the regression lock that guards it, the two output flavors,
the verdict / incompleteness contract, the key-field / roadbed / duplicate-pairing logic, the
write-path safety guards, and the three comparison families that delegate to it.

This doc OWNS `compare_core` internals and the regression-lock harness. For the
**code-level walkthrough** (the alignment/pairing algorithms, the exact formula
construction, and the two-flavor mirror), see
[internals/compare-core.md](internals/compare-core.md). Sibling docs:
[reports.md](reports.md) (the `COMPARE_REPORTS` registry, sub-tab wiring),
[verification-and-testing.md](verification-and-testing.md) (the golden checks + verification
loops referenced here), [highway_log/columns.md](highway_log/columns.md) (the corrected
Highway Log column labels), [highway_log/comparison-study.md](highway_log/comparison-study.md)
(the `+`/`++` ditto DOMAIN convention + evidence), and
[highway_log/pdf-and-tsn-parsing.md](highway_log/pdf-and-tsn-parsing.md) (how the inputs are
parsed).

---

## 1. One engine, many comparisons

All comparisons are built by ONE engine: `scripts/compare_core.py`. It was extracted (v0.10.0)
verbatim-then-parameterized from the approved TSMIS-vs-TSN Highway Log workbook
(`compare_highway_log.py`) so the SAME proven engine builds the cross-environment comparisons
too. A report-specific `CompareSchema` carries everything that varies (side names, header,
normalizer/date fields, label nouns, widths, note fragments); the engine's formula and label
text are fixed.

The CALLER (each comparison module) owns file loading and shape validation. Phase 2
represents each loaded input as a typed `LoadedSide` carrying rows plus exact completion,
skipped/failed counts, diagnostics, and identity slots. Compatibility adapters still pass
the following two row shapes into `run_compare`, together with the reduced input coverage:

- **per-route**: `[key, f1..fn]`, `has_route=False`.
- **consolidated**: `[route, key, f1..fn]`, `has_route=True`.

Entry point: `run_compare(sc, rows_t, rows_n, has_route, out_path, *, events, confirm_overwrite,
mode, name_a, name_b, warnings, commit_guard, input_completion, skipped_inputs,
failed_inputs, failures, coverage_diagnostics)` → an additively extended
`ConsolidateResult`. Its
`comparison_outcome`, `artifact_generation`, and `attempt_state` fields are the machine
contract; legacy `verdict`, completion fields, and `summary_lines` remain display/
compatibility data. GUI/console can still drive comparisons and consolidators through the
same outer result type.

The two public adapter boundaries—`compare_tsn_common.run_files_compare` for file recipes and
`compare_env.EnvCompare.compare_folders` for folder recipes—apply
`comparison_contract.comparison_result_boundary` to every returned path. Dependency or missing-
input failures, source/alias preflight rejection, malformed input shape, overwrite cancellation,
`no_data`, and artifact-commit failure therefore return a fail-closed typed
`ComparisonOutcome` plus terminal `AttemptState`; they are never inferred from `summary_lines`.
When such a path committed no workbook, `artifact_generation` remains `None` and the attempt's
`generation_id` remains empty. Only a transaction that actually commits comparison bytes may
invent an `ArtifactGeneration`.

The three comparison families (see [§9](#9-the-three-comparison-families)) are all `run_compare`
callers with different schemas.

---

## 2. The correctness lock

`compare_core` is **correctness-locked, not history-locked**. Formula/label/equality/
identity/pairing changes require independent semantic evidence, both workbook flavors,
installed Excel, and an exact explanation of every deliberate delta. Historical bytes remain a
valuable regression input only when they are correct; they do not veto a confirmed shared defect.

> **Historical context.** v0.18.0's structural overhaul left `compare_core.py`
> **byte-for-byte unmodified** (`git diff origin/main…HEAD -- scripts/compare_core.py` is
> empty); the dormant `context_fill` opt-in that the `main` branch added in v0.17.8 was
> **deliberately NOT forward-ported** (it had no live user — CR-002-RM3), so `git grep
> context_fill` is **0**. All new comparison behavior in v0.18.0 (the Intersection Detail
> "Report View", its control-type crosswalk) rides the existing opt-in `CompareSchema`
> fields (notably `extra_sheet_writer`) that default to the no-op original.

**Why:** the per-route comparison format is approved from the user's Route-1 sample. The v0.10.0
extraction was only accepted because **756,892 cell positions** (values, formulas, fonts, fills,
number formats, widths, conditional-formatting rules, calc mode) matched exactly across 4
workbooks (the real Route-1 + consolidated pairs, both flavors).

**Historical Route-1 sample counts** were **299 both / 18 (TSMIS-only) / 69 (TSN-only) /
221 diff rows / 969 diff cells**.
The 969 was **971** before the v0.11.0 TSN totals-block fix dropped Route-1's 2 leak-caused
Description false positives. (project-guide.md / older notes that still say 971 are stale — 969 is
current.)

**The harness** lives OUTSIDE the repo at `%TEMP%\tsmis_regress\` (regenerate `before/` from a
pre-change checkout if the folder is gone):

| Script | Role |
|---|---|
| `make_minis.py` | a 3-route consolidated pair from the Downloads consolidated files |
| `gen_outputs.py before\|after` | runs `compare()` on the real `tsmis/tsn_highway_log_route 1.xlsx` pair + the minis, `mode="both"` |
| `diff_outputs.py` | exhaustive cell diff (values, formulas, styles, CF, calc mode) |
| `test_env_compare.py` | planted-difference fixtures for `compare_env` (missing route / removed rows / edited cells must be reported exactly) |
| `com_verify.ps1` | real Excel COM: F9 the formulas flavor, every SELF-CHECK row must read OK |

**The opt-in rule for genuinely report-specific behavior:** every Highway-Log-only
behavior is a `CompareSchema` field that defaults to the no-op original. When the flag is OFF
(every non-HL comparison), the equality formula, Spot Check verdict, Python mirrors, helper keys
and MATCH lookups should remain semantically invariant. This is how the engine gained
ditto/roadbed/legend behaviors without re-running approval on the other comparisons. The
in-repo golden checks (`build/check_compare_*.py`) lock the engine on synthetic fixtures; see
[verification-and-testing.md](verification-and-testing.md). Shared defects are fixed globally,
even when doing so changes the default workbook.

**Verification flow** (the only "test suite" this no-tests repo has for the comparison): real
input pairs live at `C:\Users\Yunus\Downloads\TSMIS\ground-truth\inputs` (per-route `tsmis_highway_log_route
1.xlsx` + `tsn_…`, and consolidated `…consolidated 1.xlsx`, 50k/60k rows — both-flavors
generate+verify ≈ 12 min, run in background). A throwaway `%TEMP%` verifier regenerates the
workbook and checks every cell against expectations rebuilt from the module's own helpers plus a
semantic key→row mirror; deliver samples to Downloads as
`TSMIS_vs_TSN_<scope>_Comparison_vN_SAMPLE.xlsx` for the user to approve (bump N per iteration,
delete superseded). Excel is installed — COM automation works for empirical behavior tests (e.g.
proving whole-row `57:57` link targets don't scroll right while bounded ranges do).

### How the writer stays fast (§2b)

A statewide comparison is dominated by two costs that have nothing to do with
comparison rules: building cells, and reading the finished workbook back. Both
were reduced in v0.40.0 **without any output changing** — the acceptance bar for
this whole area is that the produced package stays byte-identical, so there is
no mode, no toggle, and no second writer to keep in step.

**Composite cell styles are registered once.** openpyxl's `font` / `fill` /
`alignment` / `border` descriptors re-walk and re-hash a style component on
every assignment, and the writers hand out a handful of shared component
instances across millions of cells — a statewide Ramp Detail run calls
`compare_core._styled_cell` 1,339,433 times. `_styled_cell` now registers each
distinct component set once per workbook and copies the resulting `StyleArray`
onto later cells. Three properties keep it output-neutral, and
`check_compare_style_cache.py` holds all three:

- **Each cell owns its `StyleArray`.** The guard's `number_format='@'`, the
  Highway Log ditto tint, and the Summary grid's explicit formats all mutate a
  cell after construction; a shared prototype would leak those to siblings.
- **The cache is keyed by component IDENTITY and retains its components.** An
  equal-but-distinct object simply gets its own entry (both converge on the same
  registered ids), and holding the references makes a recycled `id()` impossible
  rather than merely unlikely.
- **Style is bound BEFORE the value.** openpyxl sets `number_format` while
  binding a date, so a style copy applied afterwards would erase it. (The
  ordering was the other way round when this arrived on `codex/`; no call site
  passes a date today, which is exactly why it needed a lock rather than a
  comment.)

**The commit no longer reloads its own output through openpyxl — twice.**
`artifact_store.comparison_counts` reads the finished package directly —
resolving the Comparison sheet through real package relationships, never a
guessed member name, and decoding only the cell types the values contract can
carry. It enforces the SAME Status/Diffs schema. It is also stricter than
openpyxl in places (duplicate or unsafe ZIP members, a non-worksheet sheet, a
malformed metadata part, out-of-order rows), and **strictness on a commit gate
is a hazard** — refusing a good workbook would stop a real comparison
publishing. So it never decides a refusal: anything it declines goes to
`_comparison_counts_openpyxl`, which remains the authority on what may be
rejected.

That streamed pass also proves everything `_openable_xlsx` proves, so a typed
comparison's VALUES artifact takes ONE pass rather than an openpyxl load plus a
count read. That second half matters more than it looks: **`_openable_xlsx` is
not cheap on a large artifact**, despite what its docstring used to claim.
openpyxl sizes every read-only sheet on construction, and openpyxl's write-only
writer emits no `<dimension>`, so sizing parses each worksheet to its END —
**10.3 s on the 30.8 MB Intersection Detail comparison, 44.2 s on the statewide
120 MB Highway Detail one.** The gate itself is unchanged for every other caller
(ordinary consolidations keep it, and it still decides refusals); it just is not
run twice over the same bytes any more.

Measured through the shipped comparators on the real corpus, values mode, same
consolidated inputs. **This is a developer machine with other software running,
so single runs swing widely** — the headline figure comes from ALTERNATING the
two versions on the same inputs (`--writer historical`), which puts the drift on
both sides:

| Measurement | v0.39.3 | v0.40.0 | Reduction |
|---|---:|---:|---:|
| Intersection Detail, statewide — 3 paired rounds, medians | 569.9 s | 346.6 s | 39.2% |
| Intersection Detail, statewide — quiet-moment pair | 202.6 s | 127.9 s | 36.9% |
| Comparison counts on the 30.8 MB artifact, back to back | 16.9 s | 5.0 s | 70.4% |

Two facts do NOT depend on machine load, and they are the ones to hold on to:

- **Output is identical.** Across all six interleaved statewide runs plus the
  standalone ones, the Intersection Detail package digest was a single value;
  statewide Highway Detail (48,477 paired rows, 120.6 MB, 27 members) was
  byte-identical to v0.39.3's output; Highway Log route 1 matched in BOTH
  flavors. Every blessed canary held — HD 160,347 differing cells, ID
  21,675 / 687, HL 969 / 87.
- **A comparison commit now makes ZERO openpyxl loads of its own output**, where
  it made two full reads. That is a count, not a duration, and
  `check_comparison_artifact_schema` asserts it.

**Neither input is read twice (v0.40.1).** Highway Detail and Intersection
Detail print a Report View replica that needs a few columns the comparison
itself doesn't carry — the TSN-only ADT block, the TSMIS Location. Those used to
be fetched by re-opening the same two workbooks the loader had just read
(measured: 14.0 s on Intersection Detail, 27.9 s on Highway Detail). The loaders
now collect them in the pass they were already making, via an `extras` dict the
comparator threads from `compare()` to `add_report_view`.

Two rules keep that a speed change. Each projection lives in ONE function
(`_tsn_onesided_row`, `_tsmis_location_of`, `_onesided_row_from_normalized`)
that both the in-pass capture and the standalone reader call, so they cannot
drift. And `extras` is an optimization, never a contract: `_rv_captured` falls
back to the original read whenever a caller didn't thread the dict, so the two
PDF-sourced flavors, the same-source self-check, and any future caller keep
working untouched. The row sets provably cannot disagree — `exact_raw_rows`
raises on a TSN row missing its identity claims and `_physical_id_key` refuses a
consolidated row with no usable county, so a row one reader keeps and the other
drops cannot exist in an accepted workbook. `check_compare_highway_detail_tsn`
and `check_compare_intersection_detail_tsn` hold the capture equal to the
re-read on both the raw and the normalized-library path.

Interleaved on statewide Intersection Detail, 3 paired rounds: **229.2 s →
191.7 s (16.4%, 1.20x)**, package digest identical on all six runs.

**The big sheets' rows are written directly (2026-11-12).** v0.41.0 concluded that
writing was "70% of a comparison, with no hot spot". The hot spot was the per-cell
machinery itself, and it was hidden by where it was measured: **the shipped bundle
has no lxml**, so every cell goes through openpyxl's pure-Python path — a
`WriteOnlyCell`, a type-inferring bind, a `ValueError` raised and caught per styled
cell inside `_values_to_row` (its message formats the cell's `repr`), three
ElementTree elements, and five `file.write` calls. Measured on the shipped
configuration that is ~8 µs a cell, and a statewide comparison writes millions.
A dev box with lxml installed never sees it; **benchmark with
`build\.venv\Scripts\python.exe`, which has no lxml, or you are timing a different
writer.**

`compare_core._SheetRows` now serializes a row of the data, snapshot, Comparison
and Only-in sheets as ONE string, written through the same text stream openpyxl is
writing that sheet to (`xlsx_fast_rows`). Everything around the rows — the sheet
header, widths, conditional formatting, comments, the styles table, the package —
is still openpyxl's. What makes it a speed change and not a second writer:

- **Each fragment reproduces one branch of `etree_write_cell`** (inline string with
  or without `xml:space`, number, formula, error, Boolean, empty styled cell), with
  the same escaping function, and `_put` decides a cell's type the way
  `set_safe_literal_cell` and `Cell._bind_value` do between them.
- **Anything else is openpyxl's.** A date, a Decimal, a non-finite float, a row
  with its own height raises `Unsupported`, and that whole row is rebuilt from real
  cells. So is every row when the stream cannot be driven directly (lxml installed,
  `TSMIS_CLASSIC_XLSX=1`) and whenever `_styled_cell` has been swapped — which is
  what the output-lock checks and `benchmark_vs_tsn_speed.py --writer historical`
  do to build their control, so those now compare the direct path against the
  historical one without being edited.
- **Styles register at the same moment.** A composite's id is taken the first time
  a directly-written cell uses it, which is when openpyxl would have registered it,
  so `styles.xml` comes out in the same order. A row that is filled twice (declined,
  then rebuilt) registers the same styles in the same order — which requires a
  `fill` to describe the same cells every time it is called.
- **A row the caller still has to touch is built from real cells** (`cells()`): the
  Highway Log ditto tint and its hover comment.

Three smaller changes ride with it, each exact:

- **Text widths are assembled, not re-measured.** Sizing a sheet measures every
  distinct value in the real font. Under Pillow's BASIC layout a string's length is
  its glyph advances plus each adjacent pair's kerning, all multiples of 1/64 px, so
  `_font_length` builds it from per-character and per-pair tables and gets the SAME
  float `getlength` returns (`check_text_measure`: 32,304 measurements, 0 off). A
  font on any other layout engine is measured directly.
- **`_xl_trim` skips the regex when there is no space** to trim.
- **Inputs are loaded once, not parsed three times.** Inside
  `xlsx_fast_read.cheap_sizing()` — which wraps every file comparator's loader —
  openpyxl's "does this sheet carry a `<dimension>`?" is answered from the sheet's
  head instead of a parse to its last row (the cost §2b already names for the
  commit gate; each input paid it once per open, and each is opened about three
  times), and a plain `<is><t>…</t></is>` is read from its `<t>` instead of through
  a `Text` object. The rows are openpyxl's, values and types
  (`check_xlsx_fast_read`). It is opt-in and NOT applied to the commit gates: the
  one thing it changes is that a sheet damaged past its head fails when its rows
  are read instead of when the workbook is opened.

Measured on the shipped configuration, same inputs, against a pristine `main`
checkout. Every row is byte-identical on every package member:

| Comparison (real exports) | `main` | now | |
|---|---:|---:|---:|
| Clean Road Ramp vs TSN, values (279 MB of XML) | 87.7 s | 27.5 s | 3.2× |
| Highway Sequence vs TSN, both flavors (1.1 GB of XML) | 324.3 s | 128.3 s | 2.5× |
| Clean Road Ramp, three days (2 interleaved rounds) | 15.6 s | 11.8 s | 1.3× |

`check_xlsx_fast_rows` holds the byte bar on every cell shape, on rows the direct
path must decline, and on whole workbooks in every mode; `check_compare_style_cache`
still holds it against the pre-cache writer. The three-day grid uses the same sink
(`row_mixed`, whose `plain` is the bare-value form of `put`). **Not converted yet:**
the Highway Detail and Intersection Detail Report Views, the three-way workbook and
the three-day lists — each builds its own cells and is the next place to look.

**The equality sweep (2026-11-12).** The table above is three comparators called
directly. The whole change — the direct rows, the cheaper input loads, the route
workbook writer, the read-side memos and the worker process — was then held to the
same bar through the shipped path. The released tree (`main`, v0.52.1) and this tree
each got a sandbox with its own copy of the same real exports, and each ran the
matrix workers the window starts (`gui_worker_matrix`): the released tree on a
thread, this tree in a worker process, as it ships. Everything either wrote was then
compared.

| What ran in both trees (real exports) | Cells | Sheet XML compared |
|---|---:|---:|
| vs TSN by day — Highway Detail, Highway Sequence, Highway Log, Intersection Detail, Ramp Detail, Ramp Summary (both editions), Intersection Summary, Highway Summary, Clean Road Highway / Intersection / Ramp, Ramp Detail (PDF), Clean Road Ramp (PDF) | 14 of the 22 rows | 11.9 GB |
| vs Baseline — Clean Road ×3 (11-06 vs 10-30); Highway Log, Intersection Detail, Ramp Detail, two summaries (10-02 vs 07-23) | 8 | 4.2 GB |
| PDF vs Excel — Ramp Detail, Clean Road Ramp, the three summaries | 5 of the 11 rows | 0.4 GB |
| Reports vs ArcGIS — Clean Road Ramp, Intersection | 2 | 0.8 GB |
| Three-way — Clean Road Ramp, Intersection | 2 | 0.1 GB |
| Three Days — Clean Road Highway, Intersection, Ramp (with the live-formulas copy) | 3 | 1.1 GB |
| TSN library rebuild — Highway Log (12 district PDFs), Intersection Detail, Ramp Detail | 3 datasets | 0.1 GB |
| PDF conversion, eight consolidators, 595 real PDFs — every per-route workbook and each consolidated workbook | 682 files | 0.3 GB |

**Result: no value differs anywhere.** In every one of the 41 comparison workbooks,
every package member is byte-identical except `docProps/core.xml` (the creation time)
and three kinds of cell that name the run rather than the data: the sandbox folder
inside a source path, and — on the Provenance sheet — the sha256 of an input
workbook that side had just rebuilt. Each such hash was checked to be that file's
own, and the two files to hold identical members (they differ only in their own
creation time). The 18 consolidated inputs the two trees rebuilt are member-identical;
so are the three TSN datasets and all 682 PDF-conversion files. The published typed
outcome — counts, per-column breakdown, pairing trace — is the same value for value
(55,011 compared; where the cells were compared as files, the content-addressed
payload chunk is the same file byte for byte). The window's own snapshot endpoints
return the same cell values from the released tree as from this one on a first read,
on repeat reads served from the memos, and in a fresh process that loaded the memos
from disk (33 cells, 619 values, nine reads).

What the sweep did **not** run through the matrix: eight PDF-edition rows vs TSN
(Highway Log, Intersection Detail, Highway Detail, Highway Sequence, the Intersection
and Highway Summary prints, Clean Road Highway and Intersection) and six PDF vs Excel
rows (the same families less the two summaries). Their PDF conversion is in the last
table row — a subset of routes for the four largest families, and Clean Road
Highway's prints go through the consolidator Ramp's and Intersection's do — and
their comparators write the same `compare_core` sheets as every row above, but those
comparators themselves were not run. Nor were the Everything matrix and the manual
Compare tab (the same adapters), ArcGIS report builds or the evidence images (the
last two are not touched by this change beyond the worker process). And it ran on
the dev PC from source: inside the packaged exe the writer is held by the self-test's
own byte comparison ([build-and-release.md](build-and-release.md), step 3b).

How it was run, for the next output-locked change: two `git worktree` checkouts (the
base, and a second one with the working tree's changes copied over), a private copy
of the export days / `tsn_library` / `arcgis_layers` in each (never a junction — the
workers write into the day folders), the worker class driven with the arguments the
GUI passes, then a member-by-member diff of both trees with the hashes streamed in
1 MB blocks. Two lessons cost time: run at most two jobs at once on a 16 GB PC (the
PC went down with four running plus a diff that read whole sheets into memory), and
leave the live-formulas copy off for statewide cells once one large cell has covered
it — it roughly doubles the base tree's time.

### Counts only — the preview mode (§2c)

`mode="preview"` is the fourth comparison mode beside `formulas` / `values` /
`both`, and it asks for no output at all. `run_compare` runs the loaders,
normalization, keys, duplicate pairing, the cancellation and Excel-limit gates
and `count_diffs` exactly as a real build does, then returns its typed outcome
and stops before the writers. Since writing is ~70% of a comparison, that is
roughly an order of magnitude: **statewide Intersection Detail, same session,
185.9 s to build vs 20.4 s to preview (9.1x), with every count identical —
including the per-column breakdown.**

The numbers are the build's numbers by construction, not by agreement: there is
one `_headline_truth` / `_headline_verdict` pair and both paths call it, and
everything upstream is literally the same code in the same order. That property
is the whole reason the mode is worth having, so `check_comparison_preview`
holds it directly.

**A preview cannot certify anything, and that is the point.** It writes no
workbook, so there is no committed artifact, so by
`comparison_result_boundary` there is no `artifact_generation` and no
`attempt_state.generation_id` — the contract already says such a terminal is
legal and uncertifiable. The matrix layer keeps it that way structurally rather
than by convention:

- previews live in `comparisons/_previews.json`, their own versioned store,
  deliberately outside `_results.json` AND outside `_staleness`, so no code path
  exists by which a preview becomes a cell's verdict;
- `matrix_state._preview_for` offers one only when the certified cell is not
  already fresh, and only while the preview still describes the inputs on
  disk — the same three input-side agreements a trusted cache must satisfy (the
  folder fingerprint, the per-source identity tokens, the semantic producer
  version), plus "no input moved after it ran". Anything else is dropped, not
  shown with a caveat;
- a succeeded real build CLEARS the cell's preview, exactly as it clears the
  attempt badge — a real generation always wins;
- the renderer paints `mx-preview`, never `mx-match`. **A preview that counted
  zero differences shows `match*`, not a green tick**, because "no differences"
  and "certified identical" are different claims.

Off by default (`settings.matrix_preview_only`), because the workbook is the
deliverable and a user who forgot the option was on would find no file. The log
says "counts only, no workbook" on every affected line for the same reason.

**What happens to the workbook a stale cell already holds: nothing.** A preview
writes no file, so the previous comparison sits on disk untouched. `_preview_for`
therefore also reports `confirms` (v0.41.2, `matrix_state._preview_confirms`) —
true when the preview re-derived that workbook's OWN published counts, so its
saved numbers still describe today's inputs. Both sides must be COMPLETE, the
workbook's counts must come from a trusted published sidecar (`_staleness`
leaves them `None` otherwise, so an untrusted or missing generation can never
confirm), and verdict + differing cells + one-sided rows must all agree.

The cell then reads **"counts confirmed"**: the same muted `mx-preview` ground
and italic provisional number, plus an `mx-confirmed` accent (a success-coloured
left edge and sub-line). It is deliberately an accent and not a promotion —
**equal headline counts do not make the workbook's cell-by-cell content equal to
what a rebuild would write** (the same totals can arise from different rows), so
the flag confirms the NUMBERS and says nothing about the FILE. The cell stays
stale, uncertified and buildable, and `confirms` never enters `_staleness`
(`check_comparison_preview` asserts that structurally, alongside the count,
completion, trust and no-workbook cases).

`build/benchmark_vs_tsn_speed.py` is the repeatable harness; `--writer historical`
swaps `_styled_cell` back to the pre-cache assignment sequence so the same real
inputs can be run both ways and the package digests compared. CI cannot reach
the corpus, so `check_compare_style_cache.py` holds the same byte-for-byte A/B
on a synthetic fixture in both flavors.

**What was deliberately NOT taken.** The branch this came from also reused one
attempt-local TSN certification, skipping four of the `_require_source_identity`
checkpoints in `matrix_build` and replacing them with a single guard at the
cache `os.replace`. Its own benchmark priced that entire identity surface at
0.298 s → 0.075 s — about 0.2 s against a 60 s saving — so it bought ~0.3% of
the improvement in exchange for weakening an audited contract. It was dropped;
every checkpoint runs as before.

---

## 3. CompareSchema (the parameterization)

`@dataclass CompareSchema` — defaults reproduce the approved TSMIS-vs-TSN wording; new comparison
types override the data-shape fields and side names.

| Field | Default | Purpose |
|---|---|---|
| `report_name` | (required) | titles/messages, e.g. "Highway Log" |
| `header` | (required) | per-route columns `[key, f1..fn]` |
| `side_a` / `side_b` | `"TSMIS"` / `"TSN"` | side sheet/tab names, also emitted into formulas |
| `id_noun` / `id_noun_plural` | `"location"` / `"locations"` | row-identity noun in labels ("row", "route" for others) |
| `pair_noun` | `""` | duplicate-key example noun in the pairing note ("postmile"); `""` ⇒ `id_noun` |
| `sides_noun` | `"systems"` | "both systems" / "both environments" |
| `medwid_fields` | `()` | field NAMES normalized like Med Wid |
| `date_fields` | `()` | field NAMES date-formatted on Spot Check |
| `data_widths` / `cmp_widths` | `{}` | field name → column width — a FLOOR, never a ceiling (see the width note below) |
| `scope_flat` / `scope_consolidated` | "Per-route" / "Consolidated (all routes)" | Summary scope label |
| `one_sided_note_extra` / `trim_note_extra` | `""` | appended to the yellow/blue note / TRIM note |
| `key_field` | `0` | which header column is the row-identity key (see [§5](#5-key-field-which-column-is-a-rows-identity)) |
| `header_comment` | `None` | `callable(label)->Comment\|None`, hover tooltip on each header cell (HL only) |
| `legend_writer` | `None` | `callable(wb)` run after sheets, before save — appends a Legend sheet (HL only) |
| `ditto_nonasserting` | `False` | `+`-run ditto markers never count as a difference (HL only) — [§7](#7-ditto-non-asserting-highway-log-only) |
| `ditto_resolver` | `None` | DISPLAY-only resolver: tint + comment each ditto cell with its paired value (HL only) |
| `key_normalizer` | `None` | `callable(row, off, key_field)->str` canonical identity token IN PLACE OF the raw key (HL roadbed key) — [§6](#6-roadbed-aware-key-normalizer-tsmis-vs-tsn-only) |
| `context_fields` | `()` | field NAMES shown but NON-ASSERTING — never count as a diff, never get the ≠ mark; the cell coalesces to whichever side has a value (v0.17.0; Ramp Detail's TSN-only DB columns) |
| `context_header_fill` | `""` | presentation-only (v0.32.0, the clean-road 74-column ask): a solid-fill hex tinting every `context_fields` column HEADER on the Comparison/data/Only-in sheets, with a hover note ("shown for reference, never counted"); values/states/counts and the veryHidden snapshots untouched. Default `""` → headers byte-identical everywhere |
| `context_display_side` | `""` | display-only (v0.54.1, "the comparison sheet should look like the raw Clean Road file"): a side label (`side_a` or `side_b`) whose OWN value a matched context cell shows, blank where that side's is blank, in the Python truth, the values workbook and the formula twin alike; a name that is neither side is refused. Default `""` → the coalescing display, byte-identical. The Clean Road comparisons name the TSMIS file's side |
| `likeness_text` | `None` | pairing-only (v0.54.1): `callable(field_name, text)` giving the text the character likeness of `_pair_cost_components` reads for a cell, in place of the shown text, so a loader that writes values in a display spelling cannot change which rows of one repeated key pair (without it, the Clean Road spelling moved 1 Highway cell between two columns on 2026-11-19, totals equal). Equality, states and counts never read it. The Clean Road two-sided schemas pass `as_compared`, the exact inverse of `rows_as_written`. Default `None` → byte-identical |
| `extra_sheet_writer` | `None` | `callable(wb, ctx)` run after the sheets, before save — appends a custom sheet: the familiar-layout rollup (v0.17.0; the Summary reports) and the Intersection Detail **"Report View"** replica (v0.17.8 / §9f). `ctx = {rows_a, rows_b, has_route, sc, side_a, side_b}` |
| `report_view_diff_check` | `()` | optional `(sheet, Diffs-column, physical-row-repeat)` aggregate Summary invariant for typed two-line Report Views; requires `extra_sheet_writer`. It detects total-count drift, not same-count value changes. |

Both v0.17.0 fields keep the lock: default `()`/`None` → `is_context` is always False / no extra
sheet, so every existing comparison (and the Route-1=969 HL canary) is byte-identical.
`field_indices` still includes context columns (they show), but the per-field equality + the
Comparison-cell formula + the Spot Check skip them, so they contribute zero diff cells.

Derived: `n_fields = len(header)-1`; `field_indices` = every header index except `key_field`, in
display order (`key_field==0` gives `[1..n]` — the original byte-identical path).

**`_sref(name)`** quotes a side name for an Excel formula sheet reference: BARE when it's a plain
identifier (`TSMIS`, `TSN` stay unquoted — byte-identical to the approved sample), QUOTED
otherwise (`'SSOR-PROD'`, `'Only in TSMIS'`). It deliberately quotes names that look like a cell
reference (`A1`..`ZZ9999999`) so a side named like a cell can't be misread. Every formula that
names a side goes through `_sref`, so cross-env labels work without touching the locked TSMIS/TSN
text.

---

## 4. Workbook structure + the two flavors

### Sheets (display order, also creation order in the streaming workbook)

`Summary` / `Spot Check` / `Comparison` / `(Routes)` / `Only in <A>` / `Only in <B>` / `<A>` /
`<B>`. The `Routes` sheet exists only in the consolidated (`has_route`) shape.

- **Summary** — row counts, match status, route coverage (consolidated), per-field diff counts,
  the **verdict banner**, live **SELF-CHECK** rows, how-to notes. First sheet ⇒ active on open.
- **Spot Check** — one row under a microscope: type a Comparison row number (or find by key), the
  sheet lays it out field-by-field with the RAW values from both data sheets next to an
  INDEPENDENTLY recomputed verdict (same TRIM / Med-Wid rules, computed straight from the data
  sheets, NEVER reading the Comparison's answer) and an `Agree?` OK/CHECK column. **The two source
  rows themselves are derived independently too (CMP-AUD-218):** the row's hidden literal key
  token (Comparison's trailing `__CMP_E2_KEY_V1_TOKEN` column, written in both flavors) is
  MATCHed into each side's literal `Key (helper)` column — Comparison's stored row links are
  never consumed for row matching — and the **Row integrity** line (row 14, loud CF)
  EXACT-compares Comparison's claimed rows/status against that derivation, so a consistently
  relinked pair or a falsely one-sided status says CHECK. Opens pre-set to
  `first_diff_row` (the first matched row with differences). Stays LIVE in both flavors.
- **Comparison** — one row per `(route,) key + occurrence` in document order. Matched cells show
  the matched value; differing cells show `a ≠ b` in red. Hidden, versioned state-mask columns
  carry one `E` / `D` / `N` / `U` code per field (equal, different, non-asserting, one-sided).
  Conditional formatting, row `Diffs`, Summary field counts, and Spot Check read those codes;
  `_DIFF_MARK = " ≠ "` is presentation only and literal source text containing it is ordinary
  content. One-sided rows are tinted yellow (A-only) / blue (B-only) and show that side's values.
- **Only in <A>** / **Only in <B>** — every one-sided union row in union order, full field data
  pulled live from that system's data sheet. Consolidated mode adds a "Missing from <other>"
  column ("entire route" — tinted — vs "this <noun> only"). NOTE: one-sided rows have ALWAYS been
  in the Comparison sheet too (via `union_keys`' single-side emit); these tabs exist because
  65k-row sheets buried them.
- **Routes** (consolidated only) — per-route coverage: Both / A-only / B-only with live per-route
  row / matched / with-diffs / differing-cell counts.
- **<A>** / **<B>** — the two inputs copied in, with a leading "Comparison row" back-link column
  (A) and a literal opaque "Key (helper)" column at the end. Route/key columns stay in their input
  position. A Med-Wid field appends five hidden, versioned TRIM/CORE/VALID/MASK/CANON helpers;
  formula mode keeps them live and values mode writes their exact literal twin. Hidden freshness
  chunks compare every current source/helper cell against the corresponding very-hidden
  `__CMP_E2_SNAPSHOT_A/B` sheet, with a tail sentinel for appended rows.
- **`__CMP_E2_SNAPSHOT_A/B`** — very-hidden immutable build snapshots containing every source cell,
  opaque helper, and literal Med-Wid stage. They certify that row identity and duplicate assignment
  still match the visible source sheets; they are not user-facing comparison tabs.

### Two flavors via `mode=` ("formulas" | "values" | "both")

`run_compare(..., mode=...)` — the GUI Compare tab has two checkboxes (both ticked by default;
≥1 required). The mirror that powers the run summary (`count_diffs` / `_field_value`) ALSO
produces the literal cells and literal state masks of the values workbook. Formula mode derives
the same state codes with blank-safe, case-sensitive `EXACT` expressions. The Phase-3 E1 gates
lock Python counts, values displays/masks, formula displays/masks, Summary, Spot Check, and
conditional formatting to that one state model. Familiar secondary views remain separately
tracked in Phase 7, but any post-build source/helper mutation now invalidates the workbook's
certifying headline.

| | formulas | values |
|---|---|---|
| cells | statuses, state masks, displays, per-field diffs, and summary counts are LIVE observations; any source/helper edit makes Summary say `REGENERATE REQUIRED` because build-time identity/pairing is stale | the same sheets / CF / links, but the bulk is plain computed RESULTS plus literal state masks; edits likewise invalidate certification |
| consolidated calc | ~2M formula cells; ships in **manual calculation mode** (`calcMode="manual"`, `calcOnSave=False`, `fullCalcOnLoad=False`); opens instantly showing blank/0, user presses F9 once, then saves (per-route files stay automatic) | automatic calc, no F9 banner |
| size | larger | ~⅓ the size; opens instantly |
| live in values flavor | n/a | ONLY the Spot Check sheet + the SELF-CHECK rows stay live (they recount the literal sheets) |

`mode="both"` writes the picked name (formulas) + `<name> (values).xlsx` next to it.
The values workbook is the canonical transactional member and commits first; formulas is
best-effort and a failure is reported truthfully without retracting committed values. A
pre-existing derived values twin requires a single-use server token bound to that exact path;
a decline, mismatch, replay, or late unapproved twin fails closed.

Every public comparator owns one `artifact_store.commit_workbook` transaction. It binds the
effective selected/discovered source identities, rejects every final/derived destination that
canonically or physically aliases a source (including hardlinks and linked directories),
exclusively reserves unpredictable regular-file temps, validates their identity and workbook
shape, and rechecks before publication/cleanup. Everything-Matrix callers additionally pass a
target-aware `commit_guard`; direct and baseline callers use the same transaction without a
user-destination lease.

After workbook promotion, the transaction attaches one UUID `ArtifactGeneration`, the exact
requested/committed member set, and each member's SHA-256, size, and mtime. Central classic
`mode="both"` publishes values plus the optional formulas workbook as peers in that one
generation. `consolidation_meta.write_comparison_outcomes` first protects every member with a
conservative sentinel. Schema v3 stores one canonical compressed `ComparisonOutcome` in shared,
content-addressed sibling chunks and keeps a small identical manifest in each peer envelope;
strict inline schema-v2 records remain read-compatible. The writer holds a permanent parent-scoped
thread/process lease through sentinel creation, process-interruption-safe no-replace chunk
installation (power-loss durability is not claimed — directory entries are never fsynced and
readers fail closed on torn state, CMP-AUD-131), every
final, sentinel cleanup (identity-bound: Windows deletions go through a verified handle so a
same-path foreign replacement survives, CMP-AUD-130), and an exact-own-generation postcheck. Conflicting chunk names use one of
eight deterministic exact-byte fallback slots and are never replaced. Readers validate every
envelope, peer, sentinel, workbook digest, manifest, and generation binding before decoding the
shared payload once. The decoded limit is 64 MiB in at most sixteen 4 MiB chunks with a 32:1
pre-decompression expansion ceiling. Interrupted, missing, mixed-schema, mismatched-generation,
replaced, over-limit, malformed, or digest-tampered generations remain untrusted. A successful
result carries a matching succeeded `AttemptState`.

This artifact identity is deliberately separate from the public terminal-result contract above.
A returned failure/cancellation/`no_data` attempt is still typed even when it produced no reusable
artifact, but it has no `ArtifactGeneration`, no member sidecar, and no generation ID to offer a
consumer. Conversely, a failure while publishing metadata for already-committed bytes retains the
real generation/attempt axes in their fail-closed publication state rather than fabricating or
discarding identity.

All production consumers call `consolidation_meta.require_published_comparison`: returned status,
typed outcome, committed generation, succeeded attempt, trusted/current persisted sidecar, member
digests, and generation IDs must agree exactly. A returned/persisted disagreement is not repaired
or inferred from workbook prose. The compatibility bridge will eventually be replaced by the
Phase-5 generation manifest.

Current limitation: Matrix `also_formulas` builds values and formulas through two comparator calls,
so those twins still receive different generation IDs. Unifying them, the last-complete versus
unpromoted-partial policy, universal source/producers identity, and durable failed-attempt history
remain Phase-5 work (CMP-AUD-075/082/084/089). Exact-generation evidence publication remains the
separate Phase-7 transaction; the typed public terminal boundary does not claim either later-phase
closure.

### The lite copy (`lite_copy.py`, v0.55.0)

The version of a values workbook the owner delivers. His 10.30 Clean Road deliverables
were the app's values workbooks lightened by hand; `lite_copy.write_lite_copy` makes
the same thing from a finished values workbook, as `<name> (lite).xlsx` beside it:

- **Sheets:** the full list minus `Spot Check`, `Notes` and `Provenance`, in order,
  each sheet's state kept (the snapshot sheets stay very hidden). Every other part is
  the values workbook's own compressed bytes, copied as they are, so the copy can never
  disagree with the workbook it came from and takes under a second even for the
  175 MB Highway comparisons. Only the Summary sheet, the workbook part (its sheet list,
  the filter names' sheet positions, the active tab), its relationships and the
  content-types list are rewritten.
- **Summary:** the title without its `— Discrepancy Report (…)` tail
  ("TSMIS vs TSN — Clean Road Highway"), then every row from **ROW COUNTS** up to the
  **FIELD-LEVEL DISCREPANCIES** banner (the row counts, match status and route
  coverage), one blank row, and the **DIFFERENCES BY FIELD** table to its last field.
  The verdict line, the keyed-on and sources lines, the field-level block, SELF-CHECK
  and the notes are left out, and with them the verdict's conditional format. Kept rows
  hold the full Summary's own cells; only their row numbers change.
- **Refusals:** it reads `_write_summary`'s layout and refuses anything else with a
  `ValueError` (no Summary, a missing block, blocks out of order, parts a renumbering
  would have to move), so a Summary that changes shape can never produce a wrong lite
  copy quietly; `check_lite_copy` fails first. A workbook past the plain zip limits
  (4 GiB) takes the slower zip64 path, which re-compresses every part.
- **In the matrices:** each comparison matrix (Matrix, vs TSN, vs Baseline, PDF vs
  Excel, Reports vs ArcGIS) has its own *Also write a lite copy* option
  (`settings.get_<matrix>_lite`, one bridge endpoint `set_matrix_lite(which, on)`).
  After every successful values commit `matrix._settle_lite_copy` writes the copy when
  the option is on and removes a prior one when it is off, like the formulas twin, so a
  `(lite)` file never outlives the generation it was made from. Only a COMPLETE
  comparison gets one (`require_published_comparison`, completion `complete`): the lite
  Summary leaves out the notes that would say an input was missing, so a partial
  comparison writes none and the run log says why. The copy is guard- and
  alias-checked like every matrix output and has no manifest of its own.

### Streaming write (`write_only`)

The workbook is written in openpyxl's **STREAMING (`write_only`) mode**: the consolidated
comparison carries ~2M formula cells, which normal in-memory mode cannot save in reasonable time
or RAM (same reason the consolidators stream). Streaming rules: sheets created in DISPLAY order;
`freeze_panes` / widths / `auto_filter` / conditional formatting set BEFORE rows are appended;
styled cells are `WriteOnlyCell`s.

**Column widths (RB-2, amended v0.39.1).** A Comparison field cell renders
`"<A value> ≠ <B value>"`, so columns are FITTED to the widest pair their data can produce —
measured in pixels at the bold 10pt the difference rule uses, never by character count.
A schema's `cmp_widths` entry is a **floor**. Two rules bound the result:

- **Identity columns are never capped.** RB-2 briefly capped them at 60 and clipped 4,978 real
  cells; a clipped key reads as a different location, and nothing wraps it. They are widened to
  fit, and only Excel's own 255 ceiling stops them (a column that lands there WRAPS).
- **Value columns stop at `_CMP_FIELD_MAX_WIDTH` (60) and wrap past it.** One outlier otherwise
  sizes the column for every row: statewide Highway Detail has a `Description` whose TSMIS side is
  a `" / "`-joined pile of landmark names, and that single 272-character pair display pinned the
  column at the full 255 — wider than the other thirty-three field columns combined. The bound
  never falls below the schema's own declared width, and a bounded column wraps, so the cap costs
  reading room and never content (`_capped_field_positions` feeds `_ceiling_wrapper`).
  `check_workbook_presentation` proves both rules, and that nothing is clipped either way.

---

## 5. Key field (which column is a row's identity)

A row's key is `CompareSchema.key_field`, the column that IS its identity — **not necessarily
`header[0]`** (v0.11.0). `keys_for(rows, has_route, key_field, key_normalizer)` builds
`[(route, key, occurrence)]` in file order; repeats of the same `(route, key)` are numbered
`1..`. After exact duplicate pairing, each final tuple receives a versioned opaque ordinal
helper token used by every workbook `MATCH`; raw components are never delimiter-flattened. The key sits at
`r[(1 if has_route else 0) + key_field]`; the column stays in its display position everywhere —
only the alignment identity and the Comparison sheet's lead column change.

Settings in use:

- **Highway Log** keys on **Location** (its first column → `key_field=0`).
- **Cross-env Highway Sequence and Ramp Detail** key on the granular **`PM`** (postmile), NOT
  their coarse first column (County / a district-county-route Location that repeats for hundreds
  of rows). `EnvCompare.key_col="PM"` → `_resolve_key_field` matches it in the loaded header
  (stripped, case-folded) and falls back to the first column **with a log warning** if absent
  (layout drift degrades, never crashes).

Why it mattered: the coarse key aligned rows positionally within the group and inflated
diffs/one-sided rows. PROD-vs-DEV Highway Sequence went **15,797 → 5,070 diff cells** when re-keyed
on PM; cross-env Ramp Detail PROD-vs-TEST was a delivered **1,451 diff cells / 563 rows** that was
~99.4% positional-misalignment inflation (TEST inserts ramps mid-list on routes 005/010S/071/091/101)
— the TRUE difference is **8 cells / 4 rows** (routes 014/395/780/880 missing Area 4 + R/U in
TEST) + 10 genuinely TEST-only ramps. The v0.11.0 PM re-key was validated against real 3-env data
(every number reproduced ≥3 independent ways): PM is NOT unique within ~10 county-crossing routes,
so the engine's `(PM, occurrence#)` keying is the correct design.

### Blank-key-field SELF-CHECK bug (v0.11.0 fix)

Cross-env Highway Sequence failed 6/9 SELF-CHECK rows while Highway Log passed 9/9. Root cause was
**blank values in the key field** (HwySeq County was blank on 4 SSOR-PROD / 117 SSOR-DEV rows),
NOT occurrence collisions. Two general engine bugs (any report with a blank-able key field): (A)
self-checks counted rows via `COUNTA(<keyfield-col>)-1` → undercounted blank rows → false CHECK;
(B) a live-COUNTIFS occurrence key mis-numbered blank-key rows (Excel's blank-criterion quirk) so
they didn't reconcile with the build's literal `#`. **Fix:** the data sheets now write **literal
lookup keys in the formulas flavor too** (not a live COUNTIFS — see `run_compare`'s `hk_t`/`hk_n`
and `_write_data_sheet`), and SELF-CHECK / row counts use the always-present back-link column A +
the numeric occurrence column instead of `COUNTA(<key field>)`. Verified Excel-COM (6/9 CHECK +
wrong verdict → 9/9 OK + correct); locked by `build/check_compare_blankkey.py`.

---

## 6. Roadbed-aware key normalizer (TSMIS-vs-TSN only)

`CompareSchema.key_normalizer` (opt-in; v0.14.0). On a divided highway the TWO sources encode the
roadbed of a segment's two rows DIFFERENTLY:

- **TSMIS (PDF + Excel)** suffix the Location: `R021.466R` / `…L`.
- **TSN** omits the suffix (`R021.466`) and instead **dittos** the non-subject 8-column block (a
  Left-block-dittoed row IS the right roadbed).

Keying on the raw Location therefore SPLIT the same physical roadbed row into a false one-sided
pair (~1,400 rows / TSMIS-vs-TSN comparison, hiding ~4,800 genuine diffs). The suffix↔dittoed-block
correspondence is **100%** (audit-verified, raw-PDF traced: suffix R → left-block-dittoed = right
roadbed 788/788; L → 658/658). `highway_log_columns.roadbed_canonical_location` (set as the
TSMIS-vs-TSN schema's `key_normalizer`) derives the roadbed from the suffix when present, else from
the dittoed block, appending it to suffix-less Locations so the same roadbed row keys identically.

The key **STRICTLY REFINES** (can split, never merge): 0 roadbed crossings (vs 6.2% for a naive
postmile-only pairing), 0 over-merges (TSN 59,156 raw → 59,482 norm keys). The trailing equation
`E` marker and the leading alignment prefix are PRESERVED and deliberately NOT reconciled (a
route-start `R000.000` never collapses into a bridge `000.000`; `E` variants stay distinct).

`keys_for` gained the `key_normalizer` param: `None` = byte-identical raw-Location key, so every
non-HL comparison AND cross-env TSMIS-vs-TSMIS are untouched. It is **cleared on
`compare_env._HL_BASE`** (cross-env compares two TSMIS exports — SAME roadbed encoding, both
suffix — so the unifier is unnecessary and would only perturb the validated cross-env output;
it is a TSMIS-vs-TSN tool). PDF-vs-Excel is INVARIANT (both sources already suffix). The DATA
sheets still show each source's raw Location — only the match/alignment key TOKEN is unified.

**Effect on real data:** PDF-vs-TSN both 45,352 → 46,755 (+1,403 paired), one-sided
5,207/14,731 → 3,804/13,328, diff_cells **170,243 → 175,048** (~4,805 hidden diffs surfaced).
Excel-vs-TSN similarly → **179,328**. PDF-vs-Excel invariant (5,370). Trailing-R/L one-sided
residual 1,446 → 30. Residual: ~11 Excel rows whose own export bug drops the suffix AND blanks
(not dittos) the block stay conservatively one-sided (roadbed unrecoverable there). Locked by
`build/check_highway_log_roadbed.py`; study doc §7b in
[highway_log/comparison-study.md](highway_log/comparison-study.md).

---

## 7. Ditto non-asserting (Highway Log only)

`CompareSchema.ditto_nonasserting` (opt-in; v0.14.0). A cell whose value is a `+`-run ditto marker
(`+`, `++`, `+++`) is **NON-ASSERTING**: it NEVER counts as a difference against the other side
(its real value is compared on the paired roadbed's own row). The DOMAIN convention — a `+`-run
marks a fully-dittoed ROADBED BLOCK meaning "this roadbed is not the subject of this row; its value
is on the paired roadbed's own row" — and its structural evidence are owned by
[highway_log/comparison-study.md](highway_log/comparison-study.md). The detector is
`highway_log_columns.is_ditto`; the engine carries a local mirror `_is_plus_run` (so the generic
engine has no HL import), gated entirely by `ditto_nonasserting` so it is inert for every other
comparison.

Wired through (all gated): the Comparison equality formula (`_eq_with_ditto` wraps the eq with
`OR(_isditto_xl(t), _isditto_xl(n), eq)` so a ditto on EITHER side is equal), the Spot Check
verdict, `_field_value`, `count_diffs`, `_row_diff_count`. The detection is **column-agnostic**
(`_is_plus_run` checks the value, not the column) — so counting was correct even before the
display fix that added the median/AC band; a v0.14.2 fix made the *display* resolver
column-agnostic too (marks all 1,020 median/AC dittos on TSN divided-highway rows, 340 each in
AC / Med TY/CL/BA / Med Wid, not only the two 8-column roadbed blocks).

**Display (`ditto_resolver`):** the data sheets keep the RAW `++` in the cell (the non-asserting
diff needs to detect the `+`-run) but tint it lavender (`_DITTO_FILL = "E4DFEC"`) and attach a
comment with the paired-roadbed value ("Ditto ('++') … resolves to: 11. Not counted as a
difference."). `highway_log_columns.display_fills` is a route-aware wrapper over
`fill_paired_roadbed`. `None` for every other comparison ⇒ data sheets stay byte-identical.

**Impact:** flag OFF = byte-identical (Route-1 unchanged at 969). On real PDF-vs-Excel consolidated
the flag removed EXACTLY **14,896** ditto cells; both/one-sided rows unchanged; values flavor 0
residual ` ≠ `. Impact varies by structure: ~14,900 cells on PDF-vs-Excel (same report, ditto rows
align 1:1) but only ~1,200 on the TSN comparisons (TSN's roadbed-decomposed rows mostly land as
one-sided, not matched-row diffs). Locked by `build/check_compare_ditto.py`.

**Tab fix (related, HL loader only):** the TSMIS Excel export pads Description with trailing TAB
characters, which Excel's TRIM (and `_xl_trim`) do NOT strip → an otherwise-identical description
(`END BR 5-95` vs `END BR 5-95\t\t\t`) showed as a phantom difference. `compare_highway_log.
_hl_normalize` collapses `[\t\n\r\f\v]` → space at LOAD time (HL loader only — other comparisons
go through `normalize_value` directly), so TRIM then collapses them and both flavors agree.

---

## 8. Verdict, incompleteness, and write-path safety

### The verdict (v0.10.0)

Every comparison LEADS with a one-line human answer. `summary_lines[0]` is
`✓ EVERYTHING MATCHES …` / `✗ DIFFERENCES FOUND …` / `⚠ COULD NOT COMPARE EVERYTHING …`.
`ComparisonOutcome.verdict` is `"match"` / `"diff"`, backed by exact `ComparisonCounts`; the legacy
outer verdict mirrors it. Classic UI, Matrix, and validation accept the verdict only from the
trusted returned/persisted generation. `summary_lines` is never parsed as state. The workbook's
Summary carries the same human verdict as a big banner cell right under the title (B3, or B4 under
the manual-calc F9 banner) — a LIVE formula in the formulas flavor (CF green/red keyed on the
`✓`/`✗` first character), a literal in the values flavor. For a complete comparison,
**match ⟺ zero differing cells AND zero one-sided rows**.

### Incompleteness contract (v0.11.0)

An unreadable input is NEVER silently dropped. Loaders reduce both sides into exact completion,
skipped/failed counts, warnings/failures, and diagnostics before `run_compare` commits anything.
An incomplete run may keep outer `status="ok"` because it produced a useful workbook, but its typed
completion is `partial`, its verdict is forced to `diff`, and `summary_lines[0]` leads with the
literal **`⚠ COULD NOT COMPARE EVERYTHING`**. The in-workbook Summary banner uses `✗` so the
existing red CF still applies. Classic UI titles it "Comparison incomplete" from typed completion;
Matrix renders it amber, never with a checkmark or `match`, and treats it as retryable stale. The
skipped files are listed in the notes (first 20, then "…and N more"). A clean match therefore also
requires `completion=complete` and zero skipped/failed inputs.

### Write-path safety (v0.11.0)

- **Formula-injection guard.** Free text beginning `= + - @` (`_FORMULA_LEAD`) or matching an
  Excel/openpyxl error token would otherwise be interpreted as a formula/error cell rather than
  source text. `set_safe_literal_cell` and the guarded writer paths force such values to STRING
  cells (`data_type="s"`) so Excel shows them verbatim. The value is kept
  byte-for-byte (only the cell TYPE changes), so equal sides still compare equal and clean data is
  unchanged — the regression lock is unaffected. Applied to raw input cells on the data sheets, the
  key cells, the helper key, the Comparison/Only-in/Routes literal id cells — never to the engine's
  own `=formula`/HYPERLINK cells. The same guard is in the openpyxl consolidators and visual-evidence
  summaries/captions. Scope confirmed
  by source verification: the free-text Description columns (ramp detail / HSL / highway log /
  intersection detail) re-emitted raw.
- **Load-time canonicalization.** `normalize_value` renders dates/datetimes/times to a fixed ISO
  string and actual Booleans to exact uppercase `TRUE` / `FALSE` text at LOAD time. Numeric 1/0
  and integer subclasses remain numeric. This prevents locale-dependent dates and Python's
  bool-is-an-int inheritance from splitting the two flavors. Callers apply it per cell; the
  copied-source writer stores every finite numeric as its exact `_xl_trim` text so Excel cannot
  rewrite Decimal scale, exponent notation, or precision. NaN/infinity fail before prompts or
  workbook creation. The shared literal helper also retains its >15-significant-digit backstop
  for non-source callers; engine-owned counts/occurrences remain numeric.
- **Limit / collision guards.** `excel_limit_error` checks before writing: a workbook past
  `XL_MAX_ROWS=1,048,576` or `XL_MAX_COLS=16,384` fails cleanly (with guidance to compare a smaller
  scope) instead of openpyxl raising mid-write (losing the partial file) or silently dropping
  columns. `run_compare` also rejects, before writing, any sheet name over 31 chars and any
  side-name⇄fixed-sheet-name collision (a side literally named `Summary`/`Comparison`/`Routes`/
  `Only in …` would collide).

### Med Wid formula/value parity (Phase-3 E1)

Both flavors now implement one narrow, decimal-exact grammar:
`ASCII-digits[.ASCII-digits][optional one printable-ASCII suffix]`. The suffix must be U+0021
through U+007E and cannot itself be a digit or dot. Leading integer zeros and trailing fractional
zeros are insignificant; suffix case is significant. Signs, leading decimals, exponents,
multiple suffixes, Unicode digits/letters, and control-character suffixes remain raw text.

Python canonicalizes with strings/`Decimal` semantics and never binary float. Formula mode uses
five short hidden stages per Med-Wid source field (TRIM, CORE, VALID, MASK, CANON) and compares
CANON with `EXACT`; it never calls `VALUE`, `NUMBERVALUE`, or another lossy/coercive numeric
function. Values mode writes the same stages as literals. Spot Check owns an independent staged
twin and preserves a true blank before `INDEX` can coerce it to numeric zero. Every generated
formula is checked against Excel's 8,192-character ceiling and all hidden physical columns count
toward the 16,384-column preflight.

---

## 9. The three comparison families

All built by `compare_core`. The GUI Compare pane renders one **sub-tab per `COMPARE_GROUPS` id**
(v0.16.1: `env` "Cross-environment" default, `tsn` "vs TSN"; the GUI appends a third sub-tab, the
day-keyed "vs TSN Matrix", on its own). Every report's "between environments" compare lives in
`env` (Highway Log included now); the file-based TSMIS-vs-TSN compares live in `tsn` (every report
as of v0.17.0). Each `COMPARE_REPORTS`
row `(label, module_or_adapter, kind, group)` shows only under its group. `kind` is `"files"`
(file-vs-file) or `"folders"` (folder-vs-folder) — independent of `group`. See
[reports.md](reports.md) for the registry + sub-tab wiring.

> **Shared substrate (`compare_tsn_common`, imported as `ctc`).** The five non-HL vs-TSN
> FILE comparators (§9c Ramp Detail, §9d Ramp Summary, §9e Intersection Summary, §9f
> Intersection Detail, §9g Highway Sequence) share one substrate: `ctc.norm_pm` /
> `ctc.iso_date` (the postmile/date normalizers), `ctc.make_notes_writer` (the Notes-sheet
> builder), and `ctc.run_files_compare` (the load-both-sides-then-`compare_core` driver). A
> comparator supplies its own loaders + `CompareSchema` and calls `ctc.run_files_compare`;
> Highway Log keeps its own (older) driver. **Intersection Detail (PDF)** adds
> `compare_intersection_detail_pdf` — `TSMIS_PDF_VS_TSN` + `TSMIS_PDF_VS_EXCEL`, reusing
> §9f's schema and loaders, the exact parallel of §9b's Highway Log (PDF) pair.

### 9a. TSMIS vs TSN Highway Log — `compare_highway_log.py` (`"files"`, group `highway_log`)

Schema + loaders + `suggest_name`. Takes a TSMIS Highway Log and a TSN Highway Log — **either two
per-route workbooks (31 columns) or two consolidated ones (`Route` + 31)**. Shapes are
auto-detected by `highway_log_columns.recognize()` (accepts EITHER the corrected labels OR the old
vendor labels — it aligns by POSITION and relabels to the canonical header for display); mixed
shapes are rejected with guidance.

`_SCHEMA` sets: `side_a="TSMIS"` / `side_b="TSN"`, `id_noun="location"`, `pair_noun="postmile"`,
`medwid_fields=(hlc.HEADER[19],)` ("Med Wid/Var [Med Wid]"), `date_fields=("Date of Rec",
"Sig Chg. Date")`, `header_comment=hlc.comment_for`, `legend_writer=hlc.write_legend_sheet`,
`ditto_nonasserting=True`, `ditto_resolver=hlc.display_fills`,
`key_normalizer=hlc.roadbed_canonical_location`. (Highway Log corrected columns →
[highway_log/columns.md](highway_log/columns.md).)

It writes the approved discrepancy workbook — Summary / Comparison / **Only in TSMIS / Only in
TSN** / TSMIS / TSN, plus a **Routes sheet in consolidated mode**. Consolidated mode adds a
"Missing from <other>" column ("entire route" rows tinted, v0.9.0) so wholly-missing routes are
impossible to overlook. Med Wid compares after zero-pad normalization (TSMIS `0Z` = TSN `00Z`,
`6V`/`06V`).

**Since the TSN normalizer's v5 (CMP-AUD-157/045-HL, 2026-07-17)** the TSN side must be a
CURRENT normalized workbook: `_load_pair_tsn` refuses a file without the v5 "TSN Normalization"
marker sheet with a rebuild hint (a pre-v5 file merges the detached suffixed-route sections —
"07 LA 005 S" = route 005S, 317 rows statewide — into the base routes and drops asterisk-leading
printed Descriptions). The per-run schema (`_schema_with_claims`) writes the Legend AND a
**Notes** sheet exposing the normalized workbook's conserved source claims from its sidecar
(print identity, the suffixed sections, the ADT/totals dispositions + totals reconciliation
summary); absent claims get an explicit rebuild hint. The honest HL identity is
(Route, roadbed-canonical Location); the TSMIS export has no County column, so the TSN print's
district/county/route ownership rides the sidecar as a per-document CLAIM, never a key.

### 9b. Highway Log (PDF) — `compare_highway_log_pdf.py` (`"files"`, group `highway_log`)

Two file-vs-file comparisons (v0.14.0) that sidestep the buggy vendor Excel by sourcing the TSMIS
side from the **PDF** consolidation. Both reuse `compare_highway_log._load_input` (any 31-column
Highway Log workbook, per-route or consolidated) and `replace(_hl._SCHEMA, …)` to override ONLY the
two side labels + notes (engine text untouched → regression lock intact). Each carries
`file_a_label` / `file_b_label` so the GUI's two file pickers and the data sheets are named for the
actual sides (not hard-coded TSMIS/TSN).

| instance | sides | purpose |
|---|---|---|
| `TSMIS_PDF_VS_TSN` | "TSMIS (PDF)" vs "TSN (PDF)" | accurate replacement for 9a — BOTH sides from PDFs, so the PDF-vs-PDF nature is explicit and the vendor Excel bug never enters; `tsn_side_b=True` applies 9a's v5 marker gate + claims Notes to its TSN side |
| `TSMIS_PDF_VS_EXCEL` | "TSMIS (PDF)" vs "TSMIS (Excel)" | diffs PDF-parsed data against the vendor Excel of the SAME report to pinpoint the export's errors; no TSN side, so no TSN-marker gate |

**PDF-role provenance (CMP-AUD-066, 2026-07-17).** Every workbook the app writes FROM PDFs —
the five per-route converted files and every combined conversion — carries a very-hidden
versioned `TSMIS PDF Conversion` marker sheet (`pdf_table_lib.write_pdf_source_marker`;
opt-in on `write_route_workbook` because the TSN Highway Log consolidator shares that
writer and stays unmarked). The HL / HSL / HD / ID flavors enforce roles at load
(`compare_tsn_common.require_pdf_source` / `reject_pdf_source`): a "TSMIS (PDF)" side
must carry a valid marker (an unmarked or pre-marker workbook refuses with a
re-consolidate hint — re-consolidating once re-earns the role), a "TSMIS (Excel)" side
must NOT carry one (valid or malformed — `pdf_source_marker_state` fails closed both
ways), and the vs-TSN flavors' PDF sides gate identically. Ramp Detail needs no gate:
its print-only On/Off + Ramp Type columns already make the Excel shape unloadable as
the PDF side. Historical Excel-consolidated workbooks stay fully usable on the Excel
role. Pinned in `check_pdf_role_provenance`.

**Same-source projections (CMP-AUD-067, 2026-07-17).** The PDF-vs-Excel self-check
flavors no longer reuse the cross-system (vs-TSN) value projections — those crosswalks
exist to bridge TSN's encodings and were erasing the render differences the self-checks
exist to detect. Each family now separates PAIRING identity from value projection:
Highway Sequence already had its own same-source loader (CMP-AUD-199/204); Ramp Detail
was always verbatim; **Intersection Detail** projects every value cell verbatim on the
unchanged 045 physical pairing key (`_tsmis_row_with` — the control-type J→S fold and
its display rewrite no longer apply between two TSMIS renders); **Highway Detail** keeps
the canonical roadbed-aware Post Mile as the pairing key but appends the RAW printed
token as its own compared "PM (raw)" cell and compares NA (and everything else)
verbatim; **Highway Log** keeps the §7b roadbed-canonical key + ditto conventions
untouched and appends "Location (raw)" as a compared cell in the PDF-vs-Excel flavor
only. The one kept normalization outside the owner-ruled render equivalences is HD's
typed-date fold (openpyxl cell typing, value-identical). Guarded end to end by the
`check_compare_same_source` mutation matrix (every finding mutation red pre-fix,
identical-render MATCH pins everywhere).

**Direct-path freshness marker (CMP-AUD-037, 2026-07-17).** The matrix/library path
refuses a stale normalized TSN library through the D2 certificate
(`normalization_version`), but a *classic file comparison* trusted ANY workbook that
carried the normalized sheet — so a library built by an older normalizer was silently
compared, resurrecting whatever that version got wrong (an otherwise-identical row split
into two one-sided rows for "005" vs "5"). The XLSX-sourced families now stamp their
normalized workbook with an in-workbook **"TSN Normalization"** marker sheet (the shared
`compare_tsn_common.write_normalization_marker` / `normalization_marker_version` /
`require_current_normalization`; `tsn_library.build_normalized(marker_version=…)` writes
it, the write-only workbook included), and each direct loader (`_load_tsn`) refuses a
pre-current file with a rebuild hint before trusting the sheet — **Highway Detail's loader
had no freshness gate at all before this**. The version constant lives in each comparator
(`NORMALIZATION_VERSION` — Ramp Detail 5, Intersection Detail 5, Highway Detail 3; the
`tsn_load_*` loader already imports the comparator, so this direction avoids a cycle) and
the catalog `normalization_version` MIRRORS it. Each was a marker-ONLY bump: the normalized
rows are byte-identical to the prior version (proven on the real statewide corpus — an
unmarked rebuild's data rows equal the marked rebuild's exactly), so the D2 rebuild that
adds the marker moves no comparison count. This mirrors the consolidator families' own
marker (Highway Sequence v4, Highway Log v5). Pinned in `check_tsn_normalization_marker`
(helper round-trip incl. write-only + the mirror invariant + the real `build_normalized`
seam) plus each family check's refusal/acceptance flow.

**Exact header binding (CMP-AUD-033, 2026-07-17).** The same four `_load_tsn` loaders
discard the header and read cells BY POSITION, so a semantically reordered or renamed
normalized workbook silently mis-mapped every column (a reordered sheet loaded PM as a
county code). Each now calls `compare_tsn_common.require_shared_header_prefix` first: it
binds the header to the EXACT ordered `['Route'] + SHARED_HEADER` prefix (rejecting
missing / renamed / reordered / duplicated shared columns; cell whitespace tolerated) and
requires the trailing columns to be exactly the documented sidecars (Ramp Detail: TSN
District/County/PM Suffix; Intersection + Highway Detail: TSN District/County; Highway
Sequence: none). The comparator owns the sidecar list (`_NORMALIZED_SIDECARS`), gated equal
to the loader's `SIDECAR_HEADER` by `check_tsn_normalization_marker`. This runs alongside
the 037 marker gate, so a reordered header is refused with or without a marker.

### 9c. TSMIS vs TSN Ramp Detail — `compare_ramp_detail_tsn.py` (`"files"`, group `tsn`; remediation pending)

The current **v0.17.0 product comparator** was the recipe later reports followed, but its
source semantics are now superseded by the accepted Stage-8 oracle. Both sides are XLSX
in different shapes, so each side has its own loader projecting to one shared header
currently keyed on **PM**: the TSMIS side reads the **consolidated** Ramp Detail workbook
**by POSITION** (its
header row is column-shifted — the City Code / R/U / Description labels sit right of their values);
the TSN side reads the statewide raw `Sheet 1` (18 DB columns) or the library's normalized workbook,
taking the route from `LOCATION` ("01-DN-101"→"101"). Normalization: PM zero-pad → one canon,
`Date of Record` → ISO, Description drops the TSMIS leading `"<route>/"` prefix; TSN `POP` maps to
TSMIS `R/U`. `_SCHEMA` sets `key_field=PM`, `date_fields=("Date of Record",)`, and
**`context_fields=("Ramp Name","On/Off","Ramp Type","ADT")`** — the TSN-only DB columns, shown for
reference but never counted (see [§3](#3-compareschema-the-parameterization)). The TSN side is
normalized once into the canonical TSN library via `tsn_load_ramp_detail.build_into`; normalization
v3 appends District/County sidecars, but this comparator currently slices them away.

The accepted identity is **`(Route, County, norm_pm(PM))`**, not Route+PM. The exact TSN source has
81 weak Route+PM keys spanning 163 county identities. County must stay visible and participate in
identity; District is a separate asserted field. At `005/SD/72.366`, both TSMIS representations say
District 12 and both TSN representations say 11, but the current product omits District and calls
the row identical (CMP-AUD-185). Description normalization also deletes exactly 15 authoritative
numeric prefixes (CMP-AUD-135), while Ramp Detail's raw `ADT_EFF_YEAR` and `EFF_DATE` claims remain
outside the comparison/evidence projection (the RAMP remainder of CMP-AUD-133; its
`PM_SFX` identity claim was conserved 2026-07-14, and the **Highway Detail remainder
closed in v0.38.0** — its normalized library is v4 and now conserves every raw
column the projection drops).

For the bound 2026-07-09 source pull, independent Excel-vs-TSN truth is **15,212 paired, 4/198
one-sided, 14,471 identical, 741 differing rows, and 847 differing cells**. Independent
PDF-vs-TSN truth is **15,212 paired, 4/198 one-sided, 14,438 identical, 774 differing rows, and 998
differing cells**. PDF-vs-Excel pairs all 15,216 rows and differs in exactly four Description cells.
Current production instead reports 861 and 1,012 vs-TSN cells: 15 false Description differences
minus the one hidden District difference. Raw and normalized TSN product paths are semantically
identical, so this is a comparator contract defect, not a stale-library discrepancy. The permanent
source/business gate is `build/check_phase8_ramp_detail_comparison.py`; the legacy product fixture
remains useful only to reproduce the red behavior. Exact bindings are in
[comparison-canary-bindings.md](planning/comparison-perfection/comparison-canary-bindings.md).

### 9d. TSMIS vs TSN Ramp Summary — `compare_ramp_summary_tsn.py` (`"files"`, group `tsn`, **AGGREGATE**; remediation pending)

The first **AGGREGATE** vs-TSN comparator — the recipe for the two Summary reports. Unlike the
FLAT comparators (per-PM rows), each side reduces to ONE statewide `{category: count}` table, so
the comparison runs with **`has_route=False`**, `header=[Category, Count]`, `key_field=0` (the
category is the key, the count is the single field). The TSMIS loader **sums** the consolidated
Ramp Summary workbook's per-route sheet column-by-column (the same totals its live "Combined"
sheet shows); the TSN loader parses the **statewide PDF** directly (reusing
`consolidate_ramp_summary`'s geometry helpers — see [tsn-parsers.md](tsn-parsers.md)) or reads the
library's normalized `Category|Count` workbook (`tsn_load_ramp_summary.build_into`). The canonical
category list (the **16-ramp-type superset** incl. the TSN **P/V** "Dummy" classes + the grand
Total) lives in `summary_layout.RAMP_SUMMARY_SPEC`, shared with the familiar sheet. A
**"Summary by Category"** familiar-layout sheet (TSN sections/labels/order; *Category | TSMIS |
TSN | Δ*) is appended via `extra_sheet_writer=summary_layout.make_extra_sheet_writer(SPEC)`.

The accepted Stage-8 contract does **not** treat missing TSMIS Summary classifications as zero:
P/V are **Only in TSN**, while `Ramp Points w/out linework` is a display/provenance footer and is
excluded from comparison membership and verdicts. For the bound 2026-07-09 source pull, the exact
shape is **29 both, 0 only-TSMIS, 2 only-TSN, 24 differing shared, 5 identical shared; TSMIS 15,216
vs TSN 15,410**. Same-pull Ramp Detail sources contain P=2 and V=20, independently proving that
Summary absence is not factual zero. The current implementation remains product-red: it projects
P/V as TSMIS zeroes and emits no-linework as Only-in-TSMIS, producing the superseded 31/1/0 shape.
See [tsn-parsers.md](tsn-parsers.md) and the permanent
`build/check_phase8_ramp_summary_comparison.py` gate. Live in both matrices.

### 9e. TSMIS vs TSN Intersection Summary — `compare_intersection_summary_tsn.py` (AGGREGATE, ONE-SIDED divergence)

The AGGREGATE recipe applied to the intersection taxonomy. The category schema
(`summary_layout.INTERSECTION_SUMMARY_SPEC`) spans 11 blocks and 65 taxonomy rows; with
`Total Intersections`, the comparison has **66 union rows**. The spec-driven production
block-walk `summary_layout.counts_from_rows` maps a `(count, code-text)` stream to
`{slug: count}` for both consolidation and TSN projection. That shared mapping keeps the
two product paths aligned, but is not independent proof; the accepted Stage-8 oracle
parses the TSMIS Excel, TSMIS PDF, raw TSN PDF, normalized workbook, and TSNR reference
without importing the app parser.

The raw TSN side is a **three-column statewide PDF** split into left/middle/right x-bands.
TSN's six legacy signal rows **J/K/L/M/N/P project into shared `S - SIGNALIZED`**. Their
individual raw rows remain authoritative provenance and must not be mistaken for six
TSN-only comparison rows. The eight genuinely TSMIS-only rows remain structurally absent
(blank, not zero) on TSN: Intersection Type **R/C/P/+**, Control **R/O/Q**, and Left
Channelization **Y**. `Cat.sides` and `SummarySpec.categories_for(side)` drive that
one-sided membership. Keys are `(block, code-letter)` because many labels were reworded.
The Summary keeps the label `S - SIGNALIZED`; the Detail renders the per-record control
value as code `S`.

The current accepted source binding is the 2026-07-09 ARS pull: 217 Excel files and 217
PDF siblings, with the same ordered route universe, six suffix routes, and route 170
absent. All **14,322/14,322** fixed-layout Excel/PDF values match. Independent comparison
truth is **58 shared / 8 only-TSMIS / 0 only-TSN; 53 differing shared / 5 identical
shared; TSMIS 16,459 vs TSN 16,626**. TSNR plus both same-pull TSMIS formats prove
Control F means red on the mainline; the raw TSN Summary PDF erroneously prints Control
G's “red on all” text for F as well.

Current production reproduces all source-backed values, one-sided statuses/blanks,
verdict semantics, formulas/values twins, and familiar-sheet numbers exactly. Acceptance
does not excuse its open strict-count/duplicate/route-universe, raw-fold/correction-
provenance, metadata, or familiar-note defects (CMP-AUD-020/021/022/023/076/144/145/
146/183/184). See [tsn-parsers.md](tsn-parsers.md) and permanent gate
`build/check_phase8_intersection_summary_comparison.py`. Live in both matrices.

### 9f. TSMIS vs TSN Intersection Detail — `compare_intersection_detail_tsn.py` (FLAT; current product route+PM, approved physical key richer)

The Ramp Detail FLAT recipe for Intersection Detail, forward-ported in v0.18.0 to its **v0.17.8**
state (P15). TSMIS side = the consolidated workbook read **by position** (its header is column-shifted
— the "INT Type" label sits over the eff-date value). Both sides store attribute pairs in (eff_date,
type) order. The v0.17.8 policy is **compare-everything, position-aligned** — `CONTEXT_FIELDS = ()`,
so every shared column (incl. PR, Date of Record, and the 5 cross-street attrs) IS counted; nothing is
suppressed as "context" any more. The locked reconciliations: **(1)** mastarm / right-channelization /
lighting are `Y/N` on TSN but `1/0` on TSMIS — **normalized `Y≡1 / N≡0`** so only genuine changes flag;
**(2)** a **control-type crosswalk** now folds TSN's legacy signalized sub-types (J–P) and "signalized"
into TSMIS's single code **`S`** (`_norm_control_type`) — so an S-vs-P pairing no longer flags, while a
genuinely non-signalized control change (A vs B) still does; **(3)** three numeric fields (Main Line
Length / Intrte Route / Intrte Postmile) are **zero-pad normalized** (`058≡58`, `9.560≡9.56`); **(4)**
routes can carry an alpha route suffix (S/U — the report's "S" column) on TSN but not TSMIS — keyed on
the BASE route so the same intersection still pairs, with the suffix surfaced as a compared `Route
Suffix` column (renamed from the v0.18.0 misnomer "Roadbed" in v0.18.1; figures unchanged). The TSN
side is **re-normalized at compare time** (so a library cached before a normalization change can't mask
it), and a **"Report View" replica sheet** — wired through the opt-in `extra_sheet_writer` — renders
the printed two-line record with a soft/hard (red-but-not-Major vs Major) classification.

**July 2026 site update (v0.22.0):** the export reshaped to **35 columns** (the duplicated second
`ML Eff-Date` gone; `Xing P/S` + `Xing Line Lgth` at the tail) and fixed most of the old structural
classes — Date of Record + INT/Ctrl/Light eff-dates now match TSN ≥99.9% (the ~1-day offset is dead),
booleans are natively Y/N, Location carries the route suffix, the CS gap fell ~37%→~1%. The shared
header is now **33 fields ending `Xing Line Lgth`** (↔ TSN `X_CROSS_OVERRIDE`, newly compared); TSN's
`MAIN_EFF_DATE` became Report-View-only (blue, with the ADT pair). The loader's **header gate refuses
pre-update workbooks** (the old 37-col consolidated shape) with a re-export hint — reading them by the
new positions would mis-map everything from Description on. Soft (red, excluded from Major) is now the
data-driven set (user 2026-07-08): **Int St Eff-Date** (TSN's 2022 bulk stamp vs TSMIS's historical
date — ~99% differ, the one wholesale column left), **ML/CS Eff-Date** (TSN carries the later resurvey
date; ~12%/~3%), and **Route Suffix**; Date of Record + INT/Ctrl/Light differences count as Major.
The statewide real-data canary is **21,675 diff cells / 16,199 matched / 260+427 one-sided** (the 7.8
ground-truth bundle; was ≈163,310/677 pre-update). The offline lock is
`check_compare_intersection_detail_tsn.py`'s synthetic behavior fixture (the S-crosswalk, the boolean
norm, the header-gate refusal, Xing Line Lgth zero-pad matching + genuine-diff flagging, the new
soft/hard split, the numeric-0→'0' canon, the sidecar slice + one-sided "Only in TSMIS/TSN" rows).
Live in both matrices.

**Accepted current-source audit (`ID-79`, 2026-07-13):** the exact 7.9 ARS-prod
217-route Excel/PDF pair and both raw TSN forms establish the physical identity as
`(base Route, County, complete PP, numeric Post Mile)`, not the product's Route+PM.
Raw TSN has 78 Route+numeric-PM cross-county keys / 156 county identities and six real
within-county numeric-PM groups separated by complete PP. Under the strong key,
Excel-vs-TSN is **16,199 paired / 260+427 one-sided / 16,053 differing rows / 21,676
cells**; PDF-vs-TSN has the same row universe and **21,683 cells**. PDF↔Excel pairs all
16,459 rows and differs in exactly **nine** cells—eight Excel trailing-tab Description
values that PDF cannot render and one HG value where PDF plus raw/normalized TSN agree
against Excel. Raw↔normalized TSN pairs all 16,626 rows with zero asserted differences.

All five production legs in both workbook modes reproduce the current overlapping cells,
one-sided inventories, visible source sheets, and hidden snapshots exactly. That is not
semantic acceptance: Comparison omits County/District and keys Route+PM; it re-derives
explicit member Route/`S` from Location; both PDF-vs-TSN legs omit Report View; and the
normalized Report View blanks all 16,626 `MAIN_EFF_DATE`, `MAIN_ADT`, and `CROSS_ADT`
claims that the raw leg maps. These are the exact CMP-AUD-045/068/070/133 red paths.
The source result passes 24 audit invariants and the permanent gate passes 31 mutations;
`production_overlapping_comparison_cells_exact=true` while
`production_value_projection_exact=false` and
`production_comparison_semantics_exact=false`. The older 7.8 21,675-cell count above
remains version-pinned history; it does not override the current 7.9 count.

### 9f-2. TSMIS vs TSN Highway Detail — `compare_highway_detail_tsn.py` (FLAT, route + canonical PM; v0.20.0)

The Intersection Detail FLAT recipe applied to Highway Detail, reconciled against the full statewide
dev bundle (252 TSMIS routes / 51,243 rows vs the 60,083-row `TSAR - HIGHWAY DETAIL` extract). An
early weaker-key reconciliation study matched 46,847 rows; that is historical analysis, not the
acceptance canary. The canonical roadbed-aware key below produces the approved **48,644 paired**
rows. TSMIS side = the consolidated workbook read **by position**
(`Route` + the 34 export columns — labels correct as-is, per `highway_detail_columns`); TSN side = the
raw statewide `Sheet 1` (56 named DB columns) or the normalized library sheet `Highway Detail (TSN)`,
**re-normalized at compare time** (stale-library repair, like §9f). The shared header is **35 columns**:
the canonical **Post Mile** key + the derived **PS** column + the remaining 33 export columns;
`CONTEXT_FIELDS = ()` — everything shared is compared and counted. The locked reconciliations:
**(1) the canonical roadbed-aware key** — TSMIS glues `R`/`L` onto the postmile for an
independent-alignment roadbed row (`'000.080R'`) where TSN prints the bare PM and says R/L in `HG`;
the key = prefix + zero-padded mile + roadbed (from the trailing letter, else `HG∈{R,L}` on BOTH
sides), which took routes like 282/880S from 0 matched rows to row-for-row pairing; **(2) the equation
marker `E` is NOT keyed** — the systems disagree on where they print it (TSMIS `'C043.925R'` ≡ TSN
`'C 043.925 E'`+HG=R), so it is compared as the separate `PS` column (a marker difference flags there
instead of splitting the row one-sided); **(3)** TSN prints an explicit **`NON_ADD='A'`** on ordinary
add-mileage rows where TSMIS leaves `NA` blank (98.7% of matched rows) — `'A'` folds to blank;
**(4)** zero-padding (`'02'`≡`'2'`) on the 12 lane/shoulder/width columns; **(5)** Length normalizes
to the printed 3-decimal mile (TSN stores raw DB precision, 0.01098 → `'000.011'`); **(6)** TSN's
separate `M_WID`+`M_VA` glue to the TSMIS `Med V/WDA` code (`'14Z'`; `medwid_fields` forgives
zero-padding inside it); **(7) `RU Eff` is compared BY POSITION against TSN's `BEG_DATE`** — the
legacy TASAS report prints the ADT profile BEGIN date (a Jan-1 count year) in that slot where TSMIS
prints the Rural/Urban layer date, so the column differs on ~99% of rows (structural; documented in
the **Notes** sheet, "soft" in the Report View — red but out of the Major count, like §9f's dates).
The TSN-only **ADT INFORMATION block** (LK-AHD/P/LK-BACK/CHANGE-MILE/DVM — TSMIS omits it by design)
and TSN's `*`/`Y` change flags are not compared; the ADT block + the TSN district-county-route show
in blue on the **"Report View"** replica (the printed two-line TASAS record, via the opt-in
`extra_sheet_writer`, exactly the §9f treatment). `compare_highway_detail_pdf` adds
`TSMIS_PDF_VS_TSN` + `TSMIS_PDF_VS_EXCEL` (the exact §9b/§9f-PDF parallel). Offline lock:
`check_compare_highway_detail_tsn.py` + `check_highway_detail_pdf.py`. Live in both matrices.

### 9g. TSMIS vs TSN Highway Sequence — `compare_highway_sequence_tsn.py` (FLAT, route+**county**+PM)

> **Stage-8 current-source resolution (found 2026-07-13; product landed 2026-07-16;
> CMP-AUD-193 closed 2026-07-22 with a shipped-path replay on the current tip):** the
> v0.24/v0.25 counts bound the historical 7.8-Excel/first-7.9-PDF CROSS-BUNDLE fixture,
> not same-run truth. Current truth is the same-run `All Reports 7.9` pair — 60,494
> Excel / 60,493 PDF rows: route 037 `003.809` is FIXED in the same-run Excel (the
> "Excel drops a Description" story was a cross-bundle artifact — a 7.8 Excel read
> against a 7.9 print; the July-9 Excel refresh added six Descriptions + one row on
> routes 002/010/037/101), four paired PDF Description cells are blank, and one
> described Excel row is absent from PDF (five unrepresented Description claims, all
> preserved as visible differences). Installed Excel proves the four lowercase
> `_x000d_` cells are CRLF (CMP-AUD-197 decodes them). PDF↔Excel identity is Route +
> County + prefix + base PM + occurrence with **"PM Suffix" a COMPARED column**
> (CMP-AUD-199) and duplicate assignment under the CMP-AUD-220 source-identity
> objective; full printed PM remains identity for vs-TSN. The historical canaries stay
> named versioned fixtures (`HSL-78`, `HSL-PDF-79`) and are never current acceptance.

The FLAT recipe with a **county-relative key** — the direct analog of the Highway Log comparison (a
postmile-sequence listing with the same "TSN lists more segment breaks, TSMIS more realignment markers"
one-sided behavior). TSMIS side = the consolidated `Highway Locations` workbook read **by position**
(two unnamed header columns hold a postmile prefix and an equate suffix); the canonical postmile
**re-glues** prefix+PM+suffix. TSN side = a normalized workbook from `consolidate_tsn_highway_sequence`
(word-level PDF parse of the 12 district `Highway Locations` PDFs; the 2-char `G/RF` flag splits into
HG+FT; `EQUATES TO` annotation lines are emitted so they pair with TSMIS `END R REALIGNMENT` rows).
**California postmiles are county-relative** (a route restarts at `000.000` per county), so the key is
composited via `key_normalizer` → `"COUNTY POSTMILE"` (County stays its own visible column;
`pair_occurrences_by_similarity` handles landmarks still sharing a county+PM). Historical shipped
reconciliations: **(1)** County trailing-period strip (`LA.`→`LA` etc. — else whole counties go one-sided);
**(2)** Description strips the TSMIS `^\d{1,3}[A-Z]?/` route prefix + collapses whitespace; **(3)**
**HG** (TSMIS blanks it for whole counties), **City** (TSN tags it far more aggressively) and
**Distance To Next Point** (measured to each system's OWN next listed point — a listing-granularity
artifact, not a disagreement) were `context_fields` until the owner's 2026-08-10 decision made EVERY
column compared — the structural noise is now disclosed in the **Notes sheet** (`legend_writer`)
instead of suppressed; **(4)** the **equate seat** (CMP-AUD-246, 2026-09-02): the Excel export puts
the equate `E` on the realignment record about a quarter of the time where TSN puts it on the equated
postmile's own row, and with the complete glued postmile as identity both rows of such a relation went
one-sided — TSN now DECLARES each relation (`equate_relations`) and `_load_pair` seats the export's
suffix on the target row before the keys are built (`seat_equate_suffixes`, fail-open; the Summary and
Notes state the per-run counts), nothing else moving, so the annotation's by-design Description/HG/FT
cells stay counted. Current canary in [tsn-parsers.md](tsn-parsers.md) (same-run 7.9 pair + v4 TSN
library): **both 57,518 / only-TSMIS 2,976 / only-TSN 12,286; 24,063 differing rows / 30,954 cells
all-field; 60,494 vs 69,804 rows** (pre-246: 57,072 / 3,422 / 12,732 and 30,005 cells — the pre-fix
comparator still reproduces those exactly on the same inputs; the 2026-07-16 context-regime
"asserted 4,894 rows / 5,589 cells" is where the product first met the Stage-8 oracle). Live in both
matrices — completing all 6 reports + HL-PDF.
`compare_highway_sequence_pdf` (v0.25.0) adds `TSMIS_PDF_VS_TSN` + `TSMIS_PDF_VS_EXCEL` (the exact
§9f-PDF parallel, riding this module's loaders + schema) — each flavor carries its OWN Notes sheet
because the print represents EQUATES the TSN way (annotation row + `E` on the equated postmile), so
PDF-vs-TSN needed no seat rule and is untouched by 246 (canary: both **57,505**; the two editions now
pair within 13 keys of each other, where Excel used to trail by 433) while PDF-vs-Excel surfaces the two renders'
representation classes as COMPARED truth (**60,493 paired / 0 PDF-only / 1 Excel-only; asserted
1,410 rows / 3,721 cells — Description 1,133, FT 1,129, HG 910, PM Suffix 549**; the four Excel
`_x000D_` escapes decode as same-source CRLF, and the once-reported route-037 "dropped Description"
was the cross-bundle artifact — see the banner above). Historical cross-bundle figures are retired
to `HSL-PDF-79`. Parser + scripts: `ground-truth/HSL PDF + IS Bundle 7.9/_verification-scripts/`.

### 9c. Cross-environment — `compare_env.py` (the `"folders"` family)

> Group: **`env`** for ALL cross-environment comparisons — Ramp Summary/Detail, Highway
> Sequence, AND Highway Log (v0.16.1 moved HL's cross-env row out of the old `highway_log`
> group). The file-based TSMIS-vs-TSN comparisons live in group `tsn` (§9b).

The SAME report from two **run folders** (ssor-prod vs ars-prod, or one env on two dates). Per-route
files are read straight from both folders (NO consolidation step; merged in memory the way the
consolidators would — Route column prepended, header locked from the first readable file) and
compared with the environment names as the sides (`side_label` → "SSOR-PROD" style; same-env sides
get the run date appended so sheet names differ; `_side_labels` caps to fit Excel's 31-char sheet
limit and falls back to "Side A"/"Side B" on collision).

`EnvCompare` is one adapter per report type, exposing `compare_folders(dir_a, dir_b, out_path, …)`
+ `suggest_name(dir_a, dir_b)`:

| constant | report | subdir / sheet | key | notes |
|---|---|---|---|---|
| `RAMP_SUMMARY` | Ramp Summary | `ramp_summary` / PDF | route (first col) | parses PDFs via `consolidate_ramp_summary.parse_pdf`, one row per route (`has_route=False`); fields = the consolidator's `GROUPS` minus Source/Audit |
| `RAMP_DETAIL` | Ramp Detail | `ramp_detail` / "TSAR - Ramp Detail" | `PM` | per-route XLSX, consolidated shape |
| `HIGHWAY_SEQUENCE` | Highway Sequence | `highway_sequence` / "Highway Locations" | `PM` | per-route XLSX; unnamed internal columns get a stable `(col X)` label |
| `HIGHWAY_LOG` | Highway Log | `highway_log` / `_hl.SHEET_NAME` | Location | `base_schema=_HL_BASE`, `force_header=_hl.EXPECTED_HEADER` (relabels the vendor-mislabeled Excel to corrected labels by POSITION); inherits Med Wid + tooltips + Legend but `key_normalizer` is CLEARED |
| `INTERSECTION_SUMMARY` | Intersection Summary | `intersection_summary` / category sheet | route (first col) | **AGGREGATE per route** (v0.17.0): the per-route export is a CATEGORY-summary sheet, not a flat table, so a `side_loader` (`_load_intersection_summary_side`) parses each file into ONE `[route, total, *category counts]` row via the consolidator's own `parse_route` block-walk (`has_route=False`, `agg_header=IS_HEADER`) — the XLSX analog of `RAMP_SUMMARY`'s PDF path |
| `INTERSECTION_DETAIL` | Intersection Detail | `intersection_detail` / "Intersection Detail" | `Post Mile` | **flat** (v0.17.0): a normal per-route XLSX, consolidated shape, route+PM key (the export header is offset within each type/eff-date pair, but both env sides share the layout so the position-wise compare is valid) |
| `HIGHWAY_LOG_PDF` | Highway Log (PDF) | `highway_log_pdf` / "Highway Log" | Location | **flat, PDF-sourced** (v0.17.0): a `flat_pdf_loader` (`_load_highway_log_pdf_side`) converts each side's PDFs to per-route XLSX (the HL-PDF consolidator's parser) then reads them flat; reuses the Highway Log schema (`_HL_BASE`, `force_header`, Med Wid, ditto/roadbed). The PDF is the accurate HL source, so this is the preferred cross-env Highway Log |
| `INTERSECTION_DETAIL_PDF` | Intersection Detail (PDF) | `intersection_detail_pdf` / "Intersection Detail" | `Post Mile` | **flat, PDF-sourced** (v0.18.0): the exact parallel of `HIGHWAY_LOG_PDF` — a `flat_pdf_loader` (`_load_intersection_detail_pdf_side`) parses each side's PDFs to per-route XLSX (the Int-Detail-PDF consolidator's parser) then reads them flat; reuses the Intersection Detail layout |
| `HIGHWAY_DETAIL` | Highway Detail | `highway_detail` / "Highway Detail" | `Post Mile` | **flat** (v0.20.0): per-route XLSX, consolidated shape, route + glued-PM key (both env sides share the TSMIS encoding, so no roadbed canonicalization — that's a vs-TSN tool) |
| `HIGHWAY_DETAIL_PDF` | Highway Detail (PDF) | `highway_detail_pdf` / "Highway Detail" | `Post Mile` | **flat, PDF-sourced** (v0.20.0): `_load_highway_detail_pdf_side`, the `INTERSECTION_DETAIL_PDF` parallel |
| `HIGHWAY_SEQUENCE_PDF` | Highway Sequence (PDF) | `highway_sequence_pdf` / "Highway Locations" | `PM` | **flat, PDF-sourced** (v0.25.0): `_load_highway_sequence_pdf_side` parses each side's prints with the HSL-PDF consolidator, then reads them flat exactly like the Excel `HIGHWAY_SEQUENCE` row (no header pin — the converted files carry the export's own header, unnamed columns included) |
| `HIGHWAY_SUMMARY` | Highway Summary | `highway_summary` / "Highway Summary" | route (first col) | **AGGREGATE per route** (v0.37.0), the `INTERSECTION_SUMMARY` parallel but **MILES-measured**: a `side_loader` (`_load_highway_summary_side`) reads each per-route statistics sheet into ONE `[route, total miles, *95 category miles]` row through the consolidator's own reader (`has_route=False`, `agg_header=HS_HEADER == highway_summary_columns.HEADER`, so compared columns and the consolidated workbook's columns cannot drift). Applies the SAME `record_problem` gate as the consolidator (CMP-AUD-018). Its vs-TSN leg landed the SAME day (`compare_highway_summary_tsn`, off the owner's statewide print), so every integrated report now compares both ways |

`EnvCompare` has three shapes: the **flat** path (Ramp Detail / Highway Sequence / Highway Log /
Intersection Detail / Highway Detail — read the per-route sheet rows in consolidated shape); a
**flat, PDF-sourced**
variant (`flat_pdf_loader` — Highway Log (PDF), Intersection Detail (PDF), Highway Detail (PDF)
**and Highway Sequence (PDF)**, which parse each
side's PDFs to per-route XLSX first); and the **aggregate-per-route** path (a `side_loader` yielding
one row per route — Ramp Summary's PDFs, Intersection Summary's category sheets, **Highway
Summary's miles-measured statistics sheets**). Ramp Detail /
Highway Sequence / Intersection Detail lock their
layout from the files (both folders must agree, else a clear error); Highway Log (both formats) pins
`EXPECTED_HEADER` + the Med Wid rule. Verified with
planted-difference fixtures and a real-Excel COM recalc (all SELF-CHECK rows OK). GUI: folder
dropdowns list run folders (baseline defaults to newest ssor-prod) + Browse; saves default to
`output/comparisons/` (`DEFAULT_OUT_DIR`). The v0.12.0 A2 filter lists only folders that actually
contain the chosen report — see [gui.md](gui.md).

### 9j. Clean Road Highway — ArcGIS build vs TSN (`compare_clean_highway_tsn.py`, v0.29.0)

The first comparison whose "TSMIS side" is not a site export at all: side A is OUR
CA HIGHWAYS table, built from the owner's per-layer ArcGIS exports by
`consolidate_clean_highway` (the county+PM overlay — the model, measured rules, and
per-column provenance tiers live in
[planning/cleanroad-highways.md](planning/cleanroad-highways.md)); side B is the
vendor's TSN `CA HIGHWAYS` extract (raw `Sheet 1`, or the library's verbatim
normalized copy — `tsn_load_clean_road.build_into_highway`, marker v1). It lives on
the **ArcGIS tab**, not in `COMPARE_REPORTS` or the matrices.

Both sides carry the same 74 `THY_*` columns, so ONE projection (`_thy_row`) loads
either. Row identity is the roadbed-aware physical span key — route (name+suffix) ·
county · PM prefix · decimal-canonical BEGIN PM · roadbed (the R/L/X PM suffix) —
carried as the typed PhysicalKey in the `THY_BEGIN_PM_AMT` cell; the END PM is
deliberately NOT key material (a differently-cut stretch pairs on its begin and
shows the end as a field diff, instead of two one-sided rows). Role gates keep the
sides honest (the CMP-AUD-066 pattern): the ArcGIS side REQUIRES the very
`ArcGIS Build` marker sheet the consolidator writes; the TSN side REJECTS it.

Since 2026-11-18 (build version 3) the build follows the TSMIS site's file in listing
every landmark, each side of a postmile equation and each county's end as a row, a
zero-length one where no segment begins there (§9n). The TSN extract has no zero-length
row (0 of 60,083), so most of those stand alone on the ArcGIS side here: the new file's
layout, not a data difference, and the Notes say so. Measured with the build as of
2025-09-08, keyed pairing in memory: 235 more rows pair (52,927 to 53,162) and TSN-only
rows fall 7,156 to 6,921; 2,429 of the build's 59,034 rows are zero length. The
workbook itself was not rebuilt on the dev box.

`_SCHEMA`: `side_a="ArcGIS"`, `side_b="TSN"`, `key_field=14`, date fields
ISO-normalized, amount columns decimal-canonical, and **24 CONTEXT columns** — the
TSN bookkeeping (id/element/lifecycle/create/update), the TASAS change-tracking
flags, the no-TSMIS-source columns (maintenance level, federal-aid trio, national
lands, scenic freeway), `THY_EXTRACT_DATE`, and the two SYNTHESIZED offset columns
(each side's offsets are its own derived cumulative; ours diverges from TSN's line
at every segmentation sliver — the sliver already shows once on END PM/LENGTH) —
all PRESENT with both sides' values shown and never counted, and **since v0.32.0
their column HEADERS are tinted grey with a hover note** (M2-E item 10 —
`context_header_fill="808080"`, the opt-in `CompareSchema` field above; visibly
distinct from the counted columns the way one-sided ROWS are tinted, presentation
only, CRH-SW-E2 counts unchanged). **50 columns are
compared and counted** (v0.29.1, owner decisions): the ADT profile trio counts
like any other column (the Notes name the two known model-fit classes inside that
count — cross-county profile continuations, the non-latest-year overlap vintage
rule; Change-per-mile compares at 3 decimals so the extract's own 4th-decimal
arithmetic wobble never counts), and THY_CITY_CODE compares through
`city_codes.norm_city` (the 395-entry name→TASAS-code table derived from
statewide co-location at 99.92% agreement; an unmapped name passes through
verbatim so it surfaces).
The Notes sheet lists the full 74-line column→layer audit
(`clean_highway_columns.PROVENANCE`); the built workbook's `Provenance` sheet adds
each layer's FeatureServer `Data Source` from the library's `00_INDEX.xlsx`.
Pinned by `build/check_clean_road.py` (synthetic library end-to-end: role gates,
both flavors, context-never-counts).

### 9k. Highway Detail — ArcGIS build vs TSMIS (`compare_highway_detail_arcgis.py`, v0.39.0)

The first comparison where **both sides are TSMIS**. Side A is OUR Highway Detail,
rendered from the ArcGIS layer library by `arcgis_report_highway_detail`; side B is the
app's own consolidated Highway Detail export for a chosen day. It lives on the **ArcGIS
tab's "Reports vs ArcGIS" matrix** (§12d, since 2026-09-02 — called *Reports vs layers*
until v0.47.0; a single-report card before that), not in `COMPARE_REPORTS` or the
Compare-tab matrices; the build itself is refreshed on the **ArcGIS reports** tab.

**Side A has its OWN build (v0.39.2).** It shares the span engine with Clean Road but
not that build's output, because the two reproduce different things: Clean Road
reproduces the vendor's CA HIGHWAYS table, so it segments on TSN's 74 columns and dates
its blocks the way TSN's table was measured; a REPORT gets its own segmentation and its
own measured rules. Two passes — the engine over `SEGMENT_TAGS` (the 19 layers this
report prints) with `primary_eff` block dates, then the projection onto the 34 printed
columns. Tying it to Clean Road's output cost ~6,500 boundaries the report never draws
and a block-date rule that scored 56-60% where the report's own scores 79-80% (DA1).

Two rules make it a build rather than a column rename, both measured on the 2025-09-08
build (57,728 THY rows → **51,227** records, against the export's 51,327):

  * **Row boundaries are not THY row boundaries.** THY segments on all 74 of its
    columns; the report prints 34. A boundary that exists only because of a column the
    report never shows (most often the ADT/profile block) is not a record boundary, so
    adjacent spans agreeing across every printed column and touching exactly are merged
    — and the printed Length is the merged span's own end PM − begin PM. Route 001's
    first record reads `R000.129 / 000.075` only because of this; the unmerged THY row
    says `000.041`.
  * **Description is START-ANCHORED.** Landmarks are point features, so the record
    beginning at a landmark's postmile prints it and the stretch after carries none.
    Treating a following blank as a difference split that same route-001 record in two.
    A following span with a DIFFERENT non-blank description still starts a new record —
    a landmark is exactly what does.

**Deliberately unforgiving.** Both sides come from the same authority, so the vs-TSN
reconciliations (the NA `A`→blank fold, numeric/length padding, the WDA glue, the
whitespace collapse) would hide exactly what this comparison exists to find: values
compare VERBATIM, keeping only the typed-vs-text date render equivalence. The ditto
rule stays OFF (neither side emits a `+` run). Pairing is the canonical roadbed-aware
Post Mile with the raw printed token carried as its own compared cell (CMP-AUD-067), and
county-blind like every HD-Excel comparison (CMP-AUD-045).

**`RU Eff` is now sourced and counted (v0.39.1, DA2 closed) — this paragraph is the
history.** The CA HIGHWAYS table gives four attribute blocks an effective date but gives
population only a code, so the projection had nothing to print. The date was never
missing: it is `SHS Population.InventoryItemStartDate`, the same layer row the code comes
from, and its distribution matches the printed column in the same rank order. The Clean
Road build carries it as the build-only 75th column `THY_POPULATION_EFF_DATE`
(`clean_highway_columns.BUILD_ONLY_COLUMNS` — `HEADER` stays exactly the TSN 74 because
the library uses it as the raw extract's exact gate, and `ARC_HEADER` is the strict
superset our build writes). It is CONTEXT on the vs-TSN side, where TSN has no column to
compare against, and COUNTED here. **Every column Highway Detail prints now has a source;
this comparison has no context columns left.** Until v0.39.1 it was emitted empty and
declared context, because counting a by-construction blank would have measured a known gap
on every row rather than anything about the report.

**VINTAGE is the first thing to read.** The ArcGIS side is a reconstruction AS OF a
chosen date; the TSMIS side is a particular day's export. Across a gap the comparison
measures network change, not correctness — so the Notes sheet leads with both dates and
the sub-tab shows a warning-coloured line naming the fix (rebuild Clean Road with the
as-of set to the export's day, re-project, compare again). The three block effective
dates (LB/Med/RB Eff) are the lowest-agreeing counted columns and are called out in the
Notes as the composite "candidate rule" the Clean Road build flags in its own
provenance.

### 9l. Intersection Detail — ArcGIS build vs TSMIS (`compare_intersection_detail_arcgis.py`)

The second report rendered from the layers, and the one that shows the recipe generalizes:
a mapping table plus the report's own measured rules, not a second engine. Side A is OUR
Intersection Detail, built by `arcgis_report_intersection_detail`; side B is the app's own
consolidated Intersection Detail export for a chosen day (either edition — both consolidate
to the same shape, which is what each report's PDF-vs-Excel self-check proves). Same
matrix (§12d), same registry (`arcgis_reports.py`), same TSMIS-vs-TSMIS reading.

**What is structurally different: this is a POINT report.** Highway Detail is the CA
HIGHWAYS table printed, so it needs the span engine, a segmentation and a merge rule.
An intersection is a *place*, not a stretch, and `IM Intersection Detail` already holds one
row per intersection with the report's identity on it — so there is no segmentation, no
merge pass, and no boundary question. The build is three passes: the row universe, the
approach join, and a point overlay for the three columns the intersection row doesn't carry.

Every rule was scored on the real 2026-08-28 statewide export over 15,154 one-to-one paired
intersections, not fitted on a probe case (lessons.md #17):

  * **ROW UNIVERSE.** The layer holds 38,914 rows, but 22,697 are IM-managed shells with the
    whole inventory half null. The report's universe is the rows carrying a Main postmile that
    are current (`LRS_DATE_RETIRE` and `InventoryItemEndDate` both empty): **16,147**, against
    the export's 16,394.
  * **WHICH LEG IS PRINTED.** The report prints one mainline and one cross-street value for
    mast arm, channelization, flow, lanes and length; the layers carry ~4.3 approach legs per
    intersection. `LEG_TYPE` decides it — **Major is the mainline, Minor is the cross street**,
    scoring 99.4–100.0% on all twelve columns where the reverse assignment scores 61.7–95.9%.
    Legs of one type that disagree with each other print the most frequent value, so the build
    is deterministic rather than dependent on layer row order.
  * **THE OVERLAY CARRY RULE**, and it splits by column, which is the interesting part. The
    span layers do not tile a route completely, and what the report prints in a gap depends on
    the KIND of attribute: `HG` 90.7%→**94.5%** and `R/U` 84.0%→**91.3%** with carry-forward,
    but `City Code` **98.1%**→74.9% — i.e. carry-forward makes City 23 points *worse*. Highway
    Group and Rural/Urban are continuous properties that persist until something changes them;
    a city is containment, and outside the limits there is no city, so carrying one across a
    gap invents one.

**The position contract.** The consolidated export's header LABELS sit shifted against their
values (the column labelled `INT Type` holds the geometry effective date), and every
Intersection Detail comparator reads by position. This build therefore writes the export's own
positions, and its Provenance sheet carries the printed label and what the column actually
holds as separate columns — naming only the label would misdescribe half the sheet.

**No context columns.** `Int St Eff-Date` is `InventoryItemStartDate` on the intersection row —
**100.0%, exact on every paired row**. It was nearly declared sourceless, which is the DA2
mistake exactly (Highway Detail's `RU Eff` was written off the same way and was sitting in
`SHS Population.InventoryItemStartDate` all along). Search the layers before concluding a
column has no source.

**Deliberately unforgiving**, for the same reason as §9k: values compare VERBATIM, keeping only
the date render equivalence and the owner-ruled same-source render artifacts (OOXML escapes,
edge tab padding). The vs-TSN crosswalks (the control-type J–P→S fold, the boolean 1/0
reconciliation, numeric padding) are NOT applied. There is also **no Report View** — its replica
classifies Int St / ML / CS Eff-Date as "soft", which is a TSN convention; between two TSMIS
renders those dates must be identical, so carrying that classification here would excuse a real
finding (the same reasoning the PDF-vs-Excel self-check uses).

**Measured baseline** (both sides 2026-08-28, so vintage is not a factor): 15,177 paired,
950 only-ArcGIS, 1,197 only-TSMIS, **8,862 differing cells**. Thirty-three of thirty-six columns
sit at or below 1.3%, twelve of them at 0.0%. The three that carry the residual are `ML Eff-Date`
(11.8%), `R/U` (8.7%) and `HG` (5.6%) — and the ML/CS Eff-Date class is mostly the export
printing a legacy default date where the layer holds a real one, which is a finding about the
report rather than a gap in the build. That distinction is the whole reason this lane exists.

Pinned by `build/check_arcgis_report_intersection.py` (synthetic library end-to-end: the row
universe, both leg rules, the per-column carry rule, the position contract, the role gates, and
the registry's required surface for every registered report).

### 9m. The last nine editions (v0.48.0) — summary second editions + Clean Road site exports

`compare_core` is untouched; every new comparison is a schema + loaders over the engine, and
`compare_env` gained only an opt-in `discovery_glob` (an aggregate side that reads prints).

- **Summary second editions** (`compare_summary_editions`). Ramp Summary (Excel), Intersection
  Summary (PDF) and Highway Summary (PDF) consolidate to their sibling edition's exact workbook,
  so their vs-TSN flavors REUSE the family comparator's own loaders and `_SCHEMA` — only the side
  label and the role gate change (the Excel flavor refuses a PDF conversion; a print flavor
  requires one). On the 2026-10-02 delivery each flavor's verdict equals its sibling's exactly
  (Ramp 29 paired / 2 TSN-only / 23 differing; Intersection 58 / 8 TSMIS-only / 53; Highway
  92 / 4 TSMIS-only / 89 — the same numbers, because the counts are the same). The PDF-vs-Excel
  self-checks compare the two consolidations route by route, every count column a field.
- **Clean Road site exports** (`compare_clean_road_tsn`): three flavors per report — Excel vs TSN,
  PDF vs TSN, PDF vs Excel — over one profile per report (its context columns, dates, amounts,
  free text, and the TSN domain prefix on the design code). The key is the D4 physical identity
  shared with `compare_clean_highway_tsn` (route · county · PM prefix · begin PM · roadbed), the
  postmile cell carrying it. The site's unsourced columns are context. The CMP-AUD-197 rule holds
  as in Ramp Detail: the self-check decodes the Excel export's OOXML escapes and edge tabs away;
  the vs-TSN flavors read the escapes decoded and keep the character as content.
- **Cross-environment** (`compare_env_editions`): the summaries ride the aggregate `side_loader`
  path through their consolidators' own readers; the Clean Road reports key every row on the file's
  route token (the engine's identity contract), and their prints convert through the PDF
  consolidator in a scratch folder like the other print editions, with the producer's completion
  carried through (`check_compare_env_pdf_completion` covers all three). Their `*_EXTRACT_DATE`
  is a context field (v0.51.0), as in the vs-TSN and vs-ArcGIS flavors: it is the day the site
  made the file, so a vs-Baseline pair of two days otherwise differed on every row.

Pinned by `build/check_summary_editions.py`, `build/check_clean_road_print.py` and
`build/check_clean_road_compare.py`; the real-data numbers are in
[reports.md](reports.md#clean-road-site-exports--consolidate-and-compare-v0480).

---

### 9n. The Clean Road files — ArcGIS builds vs the site's export (v0.50.0)

The three Clean Road rows of the Reports vs ArcGIS matrix (§12d), both editions each.
Side A is OUR build of the file from the layer library; side B the site's own file for a
day, consolidated. TSMIS vs TSMIS, so a difference is a gap in the build or a finding
about how the site builds its file. Both sides go through the ONE Clean Road projection
and key (`compare_clean_road_tsn._row` / `_key`), so the build-vs-site and site-vs-TSN
comparisons can never key a record differently; only format reconciliations apply.

- **Highway** (`compare_clean_highway_arcgis`) reads the CA HIGHWAYS build (§9j) projected
  onto the site's 74 columns, keeps the build's unplaceable-span anchors NON-ASSERTING
  (HF-01), and uses the site-vs-TSN context set. The site cuts a segment at every event
  point of its Highway Log engine and the build at every layer breakpoint, so one-sided
  rows are mostly the two segmentations. **Segments are joined the way the file is
  defined (2026-11-17, `_join_unchanged`).** The business requirement asks for
  homogeneous segments of the inventory data items, and the site's pipeline drops an
  attribute-change boundary at which no reported field changes (the four block
  effective dates are not among them). So a build segment is joined to the one that
  ends where it begins when it carries no landmark, equation or break, no counted
  column differs across the boundary (END postmile, length and those four dates aside),
  and the site's file has no row keyed there. A boundary the site also cuts stays a
  paired row. The build workbook, vs TSN and the three-way read the build as written.
  The Notes state how many were joined. **Points are read the way the site lists them
  (2026-11-18, build version 3).** The site's file has a row for every landmark, each
  side of a postmile equation and each county's end; the build writes a zero-length row
  where no segment of that roadbed begins at such a point, and a point belongs to its
  own roadbed ([planning/cleanroad-highways.md](planning/cleanroad-highways.md) "Points,
  read the way the site lists them" has the build's rules). In the comparison a `BEGIN` / `END
  REALIGNMENT` name reads with the row's PM prefix, as the site spells it
  (`_landmark_as_site`); a zero-length row is never joined into a segment; and its
  cells agree on either of the two stretches that meet at its postmile
  (`_settle_point_rows`), because which one the site prints turns on a measure
  difference below its own 1e-5 tolerance that no layer file carries. A value that is
  neither stretch's still counts, and the Notes give both counts. One vocabulary is
  read across (v0.51.1):
  `THY_BREAK_DESC`, where the site writes only SHS Route Break's points (`Route Resume` as
  BEG, `Route Break` as END — `clean_highway.js`) and the build the TSN extract's markers.
  The build's U-BR / R-BR read as BEG / END. Its structural markers (a route's BEG / END,
  CNTY, D-C, DIST, BEGL, ENDR) have no source on the site, and TSN puts them on sliver rows
  of its own, so they read as blank. Without that, 1,232 of the column's 1,247 build-only
  cells were vocabulary.
- **Intersection** (`arcgis_report_clean_intersection`) follows the SITE's pipeline
  (`intd_queryIntersections`, 9.1 capture), not the older Intersection Detail build
  (§9l): the universe is the IM rows not retired with the geometry live at the as-of; a
  state x state intersection is listed under BOTH routes (the site's file repeats those
  INTERSECTION_IDs); legs are picked by ROUTE_ID — the leg on the file's route is the
  mainline, any other the cross street, Increasing then `_P` then the lowest
  APPROACH_ID — because LEG_TYPE is a road-class flag (every leg of a state x state
  intersection is Major). Highway Group / City / Population come from the span layers the
  way the site's AR lookup lands on them (`arcgis_clean_road_build.PointLayer`, v0.51.1):
  the layer's own span in the intersection's county + prefix space where one contains it
  (Left alignment first for a left-roadbed point), else any other span of the layer at
  the intersection's AR — never one of its own space, so a point in a gap stays blank.
  The AR comes from `clean_road_layers.PostmileToAr`, the site's PM → AR translate
  calibrated from the ends of every span read. It interpolates between the nearest ends
  on either side, the current calibration first, and the pieces a recalibration split a
  span into count as one. A whole span whose AR length is not within half to twice its
  postmile length gives no ends, because its postmiles are stale. A postmile no end reaches
  is read along its containing span. INX_MAIN_BEGIN_DATE / INX_CROSS_BEGIN_DATE are the layer's Main_Begin_Date /
  Cross_Begin_Date ON PURPOSE: the site writes the geometry begin date into both, and that
  is a finding this comparison is meant to show.
- **Ramp** (`arcgis_report_clean_ramp`) follows `clean_ramp.js`: SHS Ramp Pt rows live at
  the as-of (one per Ramp_Name), SHS Ramp attributes by inventory window only (first in
  layer order — the site's query has no calibration filter), Highway Group / City /
  Population / seg order at the ramp point's own AR measure on its RouteID
  (`MeasureOverlay`, the site's `queryRangeLayer` rule: `_S` before `_P`, ends inclusive,
  current calibration first), the direction from the Route Direction table (TO on the
  right alignment, FROM on the left). The design description is the domain name whole
  ('D- Diamond Type Ramp'), blank for a code outside the domain. RAM_BEGIN_OFFSET_AMT is
  written from ODMeasure (the business requirements ask for the odometer) and shown as
  context, since the site leaves it blank. So is RAM_CREATE_DATE (2026-11-17), from SHS
  Ramp's own InventoryItemStartDate, the source the vendor's list names for it.
- **Sources and data source (2026-11-17).** `clean_road_sources` holds the vendor's
  source list of 2026-11-16 as data. Each comparison's Notes say how the build's columns
  sit against it (Highway 29 of 29 columns from the listed layer and field, Ramp 9 of 9;
  the IM-tables Intersection build reads the tables the site's code reads, not the
  `Master Intersection` layer the list names; the build from that layer is the next
  bullet), show each layer with the
  list's number, and print the feature service the layers were pulled from beside the
  data source the export's file name records. An ARS prod export is described as the
  same data up to a day behind the layers (ARS takes up to 24 hours to catch up with
  SSOR, the owner, 2026-11-19); one from another environment is flagged as a
  different service. Since 2026-11-19 nothing in these workbooks speaks of TSN: every
  column carries the TSMIS file's own name, in its order, and
  `check_arcgis_clean_road` holds all three to that
  ([planning/cleanroad-highways.md](planning/cleanroad-highways.md)).
- **Intersection from Master Intersection (2026-11-22,
  `arcgis_report_clean_intersection_mi` / `compare_clean_intersection_mi_arcgis`).** A
  second build of the Intersection file from the one layer the vendor's list names
  (library layer 44: layer 204 of the production `csms_supporting_prod` service). It is a
  report row of its own, first on both ArcGIS sub-tabs, compared with the same exports
  as the IM-tables build (`arcgis_reports._EXPORTS_OF`; rows `clean_intersection_mi` /
  `_mi_pdf`, files `clean_intersection_mi_vs_ArcGIS …`), and both builds' rows are
  labeled by their source. The owner's call: it is the default for problems raised with
  the vendor, and the IM-tables comparison stays beside it as the check of what the
  site's code reads. Rows: the layer's rows current at the as-of date (inventory start
  and end; the layer keeps the rows a rebuild replaced) with a major route and the
  geometry in effect, listed under the major leg's route and again under a minor state
  route with the legs swapped; lanes are each leg's total, highway group and population
  the file route's leg's own, district and county the major leg's. Context beside the
  unsourced set: INX_BEGIN_DATE and both segment orders (no field in the layer) and
  INX_CITY_CODE (not attributed to the layer by the list). Its Notes hold it to the list
  (23 columns from 29 found fields, all agree) and say which source each side is. The
  build's marker records its own report key, so it never stands as an IM-tables build,
  and the layer's own service, so the data-source line names it. **Measured on the
  2026-11-19 ars-prod dev-site export** (both builds as of 2026-11-19, the 11-19 IM
  layers and the 11-22 Master Intersection export; v0.57.1): 16,256 paired, 87 / 128
  one-sided, 5,585 differing cells; the IM-tables row on the same export 16,384 paired,
  94 / 0, 3,071 cells. Of the 5,585: the two begin dates 1,991 + 700 (the site's TW4,
  as on the IM row), highway group 854 and population 588 (571 and 492 of them blank in
  the layer, 276 and 90 different codes), about a hundred per leg column (mostly a blank
  on one side), 33 crossing routes the layer leaves blank, 6 dates of record. Every
  one-sided row is explained from the raw files (the 2026-11-22 audit): of the 87 the
  build lists, 85 intersections are in no route file of the site, 1 sits at another
  postmile there and 1 on another route; of the 128 the site lists, 104 belong to
  intersections the layer does not hold at all, 20 are a second listing under a
  crossing state route the layer leaves blank, 3 are intersections the layer ended in
  2026 and 1 sits at another postmile (`check_master_intersection` holds the rules on
  synthetic rows).
- **Excel's day 0 (the 2026-11-22 audit, v0.57.1).** Three current intersections
  (24421, 9554, 16851) carry Excel's day 0, 12/30/1899, in every date field, in the IM
  tables and in Master Intersection alike; the site lists them and prints that date
  '99-12-30'. openpyxl reads such a cell as a bare `time(0, 0)`, which
  `clean_road_layers.to_serial` read as no date, so both Intersection builds left the
  three out ("geometry not in effect") and each comparison listed them as missing: they
  are the IM-tables row's 3 TSMIS-only rows on the 11-19 export (the earlier exports
  below show 3 too).
  `to_serial` reads a bare time as day 0 now, the builds write it 12/30/1899, the
  Intersection Detail build prints it 99-12-30 (it printed 00-01-01), and on a TSMIS
  file the Intersection profile reads '99-12-30' as day 0 rather than 1999
  (`compare_clean_road_tsn._ZERO_DAY`; written back, 1999-12-30 stays whole, so the
  written form stays one to one; TSN keeps the 30-year window). The three pair with
  every cell equal on both rows. A library scan found day 0 nowhere else but in the
  LRSFromDate of 9 Highway span rows, which now read as live and change no build row.
  TSN gives the same three 1970-01-01, its own epoch, so the vs-TSN cells there are
  unchanged.
- **Bound result** (the 2026-10-22 dev-site export vs the 2026-10-05 layers, after the
  2026-11-03 build audit; v0.51.0's numbers in brackets): Intersection 16,382 paired,
  93 / 3 one-sided, 3,075 differing cells [4,079], 2,548 of them the two begin dates;
  Ramp 15,214 paired, 0 / 0 one-sided, 20 cells [20], every one a layer edit made after
  the library (the 2026-10-02 export: 0 cells); Highway 47,441 paired, 9,511 / 4,194
  one-sided, 93,071 cells [47,557 · 9,590 / 4,078 · 169,817]. Through the app's matrix
  against the 2026-10-30 layers, the four export days 2026-10-02 / 10-22 / 10-30 / 11-03:
  Highway 47,658 · 9,204 / 4,077 · 85,032, 47,439 · 9,423 / 4,196 · 83,796, 47,082 ·
  9,780 / 4,056 · 83,035 and 47,644 · 9,218 / 3,992 · 87,877; Intersection 3,314 /
  3,075 / 3,071 / 3,073 cells; Ramp 20 / 0 / 0 / 18 (§12e has the three-way reading).
- **With the segment join** (measured 2026-11-17: the 2026-11-06 dev-site export against
  the 2026-10-30 layers, builds as of 2026-11-06): Highway 49,146 paired, 3,744 / 4,065
  one-sided, 41,865 cells, with 4,430 build segments joined (3,794 where nothing the file
  reports changes, 636 where only a block effective date does). The same two files
  without the join: 49,146 paired, 8,174 / 4,065, 48,204 cells, so no paired segment is
  lost and the 6,339 fewer cells are END PM and LENGTH. Intersection 16,381 paired, 94 / 3,
  3,073 cells; Ramp 15,214 paired, 0 / 1, 23 cells.
- **With the point rows** (measured 2026-11-18, the same two files, build version 3):
  Highway 51,322 paired, 3,180 / 1,889 one-sided, 45,236 cells, 4,409
  segments joined, 2,365 zero-length rows in the build, 1,532 cells on 366 of
  them reading the stretch that ends at the postmile. 2,176 more rows pair and the
  site-only rows fall by 2,176; the cells rise with the rows compared. What
  the remaining one-sided rows are, class by class with its cause, is in
  [planning/cleanroad-highways.md](planning/cleanroad-highways.md) "What is left on the
  Highway file" and roadmap TW15–TW17.
- **Same-day layers, an ARS export** (measured 2026-11-19: the 2026-11-19 ars-prod
  dev-site export against the layers the work PC refreshed that morning, 43 of 43, builds
  as of 2026-11-19, through the matrix path): Ramp 15,219 paired, 0 / 0, **0 cells**;
  Intersection 16,381 paired, 94 / 3, 3,071 cells (2,548 the two begin dates: the site
  writes the geometry date, checked on raw layer rows; 76 of the 94 build-only rows are
  roadmap TW5's route 072 LA and route 083, still left out of the site's file); Highway 51,550 paired, 2,964 /
  1,750, 43,337 cells (44,983 before the toll / forest reading below). An independent
  recount from the raw per-route files and the build agreed with every Ramp and
  Intersection count; the Highway rows add up exactly (53,300 TSMIS rows; 58,927 build
  rows less 4,413 joined). The raw-layer check: the build differs from its own layers on
  2 of 1,440,538 judged cells; of the workbook's 21,750 judgeable differences 96.2% are
  the layer agreeing with the build, and the 663 where it agrees with TSMIS are 423
  segments the two sides end at different postmiles (at the build's own midpoint the
  layer agrees with the build), 139 zero-length rows, 85 slivers and 16 cells on equal
  extents (0.04%). The ARS lag reached one stretch (036 TEH R75.146–R78.072, re-entered
  2026-11-18): 7 cells on 2 rows.
- **THY_TOLL_FOREST_CODE in the site's terms** (2026-11-19). The site writes SHS Forest
  HWY's own code, `1` on a forest highway, and reads no toll layer; the build writes the
  TSN extract's codes (toll 1, forest 2). The two-sided comparison now reads the build's
  forest 2 as 1 and its toll as none before the segment join (`_tolls_as_site`), so the
  column counts only where one side has a forest highway and the other does not (1,713 →
  75 cells on 2026-11-19). The three-way keeps the build's own codes: there the site's 1
  against TSN's and the layers' 2 is finding TW8.
- **The sheets read like the TSMIS file** (v0.54.1; the owner, 2026-11-19: the Comparison
  sheet should look close to the raw Clean Road files). Every value of both sides is
  written the way the site's Excel file writes that column (`compare_clean_road_tsn.
  rows_as_written`, the last step of every two-sided Clean Road loader): MM/DD/YYYY dates
  (the Intersection layer's YY-MM-DD for 1930–2029), Highway's three-decimal postmiles,
  offsets and lengths and two-digit lanes and widths, the period after a two-letter
  county, a blank toll / forest code for none, the Ramp's 'Z'; the key cell's visible
  text is the postmile as the file writes it. It is one to one with the compared form,
  and the pairing of a repeated location reads the compared spelling back
  (`as_compared`, `CompareSchema.likeness_text`): with the shown spelling instead, one
  Highway vs layers cell moved between two columns (THY_PM_SUFFIX_CODE to
  THY_SEG_ORDER_ID, totals equal), because the tie between two equally good pairings is
  broken on how alike the text looks. On every real cell of the 2026-11-19 TSMIS files,
  the TSN extracts and our builds (16.8 million) the round trip is exact. Held against
  the 2026-11-19 files, every Highway cell reads back as
  written; Intersection differs on 5 county cells the site wrote without its period, Ramp
  on 4 cells holding Excel's escaped line break. A context column shows the TSMIS file's
  own value (`CompareSchema.context_display_side`), never the other side's: TSN's ids
  and ADTs, the build's ADT trio and ramp odometer stay on their own data sheets. The
  lead key column keeps the route / county / postmile identity, which the Spot Check's
  find-a-row lookup needs unique. All six 2026-11-19 comparisons rebuilt through the
  matrix path to Summaries identical to v0.54.0's line for line, the vs-layers title
  aside: it named the sides twice ("ArcGIS vs TSMIS — Clean Road Ramp — ArcGIS vs TSMIS
  — Discrepancy Report"), now the report's own name as the vs-TSN titles do (Highway
  Detail and Intersection Detail ArcGIS too). A spot check of the delivered sheets
  (`_checks/spot_delivered.py` in the 11.19 corpus folder) drew differences of every
  differing column (25 per workbook, 40 for Highway), one-sided rows and agreeing cells,
  and traced each to the raw files on both sides: every one as shown. The Notes line
  naming Excel's escape code showed `('' is a carriage return)` in installed Excel,
  which decoded the code inside the note; it is written as `_x005F_x000d_` now
  (`ctc.CR_ESCAPE_TEXT`), also in the Highway Sequence and Ramp Detail print
  comparisons. Locked by `build/check_context_display_side.py`,
  `build/check_clean_road_compare.py` and `build/check_arcgis_clean_road.py`.
- **A site row with no postmile** (385 Highway rows on 001 / 003 in the 2026-10-22
  export) keys on its odometer as `no postmile @ odometer …` in every Clean Road
  comparison (`compare_clean_road_tsn.UNPLACED`) and the Notes sheet counts them by
  route; it used to stop the comparison.
- Locked by `build/check_arcgis_clean_road.py` (both builds from a synthetic library, all
  three comparisons, the segment join and the data-source line), by
  `build/check_clean_road_points.py` (the point rules: a point's roadbed, the
  zero-length rows and how they are read, several landmarks at one postmile, the names
  left out, county ends, the realignment spelling, the either-stretch rule), by
  `build/check_clean_road_sources.py` (the builds against the vendor's source list, the
  layer numbers, and a build declaring another layer or field is caught) and the
  registry contract in `check_arcgis_report_intersection`
  (a comparator's context = the build's + the export's own `EXPORT_CONTEXT_FIELDS`).

### 9o. Three-way comparisons — TSMIS vs TSN vs ArcGIS (`three_way.py`, v0.51.0)

The first comparison with THREE sides, and the first that is not a `compare_core`
workbook: one report's records from the site's export (TSMIS), the frozen TSN extract
(TSN) and our build of the report from the layers (ArcGIS), classified cell by cell. It
exists because of a coworker's reading of the TSMIS-vs-TSN comparisons: most mismatches
were expected, because the layers differed from TSN too — but in some the layers matched
TSN and the report was wrong. TSMIS replaced TSN (D5), so a TSMIS-vs-TSN difference alone
cannot tell a report defect from network change; the layers can. The three Clean Road
files are the reports it serves first — the only ones with all three sources.

**The classes** (a cell of a record present on all three sides):

| Class | Meaning | Reading |
|---|---|---|
| **report differs** | TSN = ArcGIS ≠ TSMIS | two independent sources agree and the report does not — look here first |
| ArcGIS differs | TSMIS = TSN ≠ ArcGIS | our build disagrees with both: a build gap, or the report reads another source than the traced layer |
| all differ | three values | read side by side |
| TSN differs | TSMIS = ArcGIS ≠ TSN | expected: the report follows the layers, TSN is out of date |
| agree | all three equal | |
| undecided | the ArcGIS cell is the HF-01 unavailable anchor | only TSMIS vs TSN is known; never a finding |

**One value space.** Each side goes through the report's ONE Clean Road projection
(`compare_clean_road_tsn._row`: the format-only reconciliations both two-sided comparisons
use — ISO dates, canonical amounts, the county period, TSN's design-code domain letter,
the control-type and on/off crosswalks) and the same-source render rule on all three
(`ctc.same_source_render_rows`: edge control characters fold away — the Reports-vs-ArcGIS
reading), then compare_core's TRIM. Equality is therefore transitive and the five value
classes partition every compared cell exactly. The one measured consequence: on the
2026-10-02 Ramp export the Excel-vs-TSN cell counts 4 cells more than the print's
(15,993 vs 15,989) — the four route-010 "Cactus City rest area" descriptions whose Excel
cells end in a carriage return, compared content under CMP-AUD-197 — and the three-way,
which folds the CR, agrees with the print.

**Pairing is the two comparisons' own, anchored on the report.** The report's rows pair
with TSN through `compare_core.keys_for` + `pair_occurrences_by_similarity` under the
TSMIS-vs-TSN comparison's schema, and with ArcGIS under the Reports-vs-ArcGIS comparison's
schema, independently; TSN and ArcGIS rows neither paired with a report row pair with each
other ("TSN + ArcGIS, missing from the TSMIS report" — the record-level analogue of
report differs). So a record is never keyed differently than in either two-sided
comparison, and on records present on all three, the pairwise counts reproduce theirs:
`check_three_way` asserts paired rows and differing cells against both comparisons' own
counts-only previews, and the real-data sweep below did the same statewide. One
exception since 2026-11-17: the two-sided Highway vs ArcGIS comparison joins the build's
segments that begin where nothing the file reports changes (§9n). Since 2026-11-18 the
build's zero-length point rows read either stretch that meets at their postmile in both
(`_settle_point_rows`); the TSN extract has no zero-length row, so they show as in TSMIS
and ArcGIS, not in TSN. The three-way reads
the build as written, because TSN cuts at many of those boundaries. Its paired rows
still equal the two-sided comparison's; its ArcGIS-only rows, and the END PM / LENGTH
cells of the segments before them, are higher by the joined segments.

**Compared columns** = the columns BOTH two-sided comparisons count. Intersection's
`INX_CONNECTION_ID` and Ramp's `RAM_DESIGN_DESC` are counted only against ArcGIS (TSN numbers
intersections in another id space and words its design codes its own way), so they are
shown here and counted in Reports vs ArcGIS. Highway 46 · Intersection 42 · Ramp 18.

**Layer trace — every column to its ArcGIS layer.** The workbook names, for every column,
the layer(s) and field(s) the build reads and the rule (`ThreeWaySchema.trace`, built by
`compare_clean_road_three_way` from each build's own provenance table — Highway's
`clean_highway_columns.PROVENANCE`, Intersection's / Ramp's `PROVENANCE` — so it can never
describe a column differently from the build), plus each layer's library file and feature
service from the `00_INDEX.xlsx` manifest. Building the trace corrected two stale entries in
the Highway provenance: `THY_DISTRICT_CODE` comes from the covering span's own `District`
field (the build has never read `SHS District`), and the three block effective dates follow
the PRIMARY-layer rule (DA1/DA5), not the "newest member layer" text they still carried.

**The workbook** (values only, `three_way.write_workbook`): **Summary** (the three inputs and
their dates, the vintage warning, records by presence, cells by class, a per-column table
with each column's layer), **Report differs** (one row per cell: the three values, the
ArcGIS layer and field, how the build gets it, where to look it up — route · county · PM, an
intersection's INTERSECTION_ID — and a link to its grid row), **Three-way** (every record,
every column; a compared cell leads with the TSMIS value, then whichever source disagrees:
`3 ≠ 2 (TSN & ArcGIS)`, `3 (TSN: 2)`, `3 (ArcGIS: 1)`, `3 ≠ TSN 2 ≠ ArcGIS 1`, filled by
class; per-row class counts and a Presence column to filter on), **ArcGIS differs**, **All
differ**, **Layer trace**, **Notes**. Written to a temp sibling and moved into place
(`artifact_store.atomic_save_if`), so a failed write keeps the last good one.

**Truth is the sidecar.** The counts (`ThreeWayCounts`, versioned) are published in the
workbook's mtime-coupled outcome sidecar under `three_way` (`consolidation_meta.write_outcome`
via `producer_extra`); `three_way.read_counts` returns them only while the sidecar is trusted
and still describes the file, so a rewritten workbook reads as unknown. A capped duplicate
pairing or a partial input (`ctc._merge_input_outcomes` over the three inputs) makes the
comparison `partial`.

**Role gates** come from the loaders: side 1 must be the site's consolidated export, side 2
the TSN extract or the library's normalized copy, side 3 the app's own build of the same
report. Building them exposed a hole in the site-vs-TSN loaders: they refused only the CA
HIGHWAYS build's `ArcGIS Build` marker, so a Clean Road Intersection or Ramp build (same
sheet, same header, its own `ArcGIS Clean Road Build` marker) read as the site's export —
or as TSN. `compare_clean_road_tsn` now refuses both markers (red→green in
`check_clean_road_compare`).

**Measured** (the 2026-10-22 dev-site export, the TSN extracts of 2025-09, the builds from the
2026-10-05 layers):

| | records on all three | missing from report | report differs | ArcGIS differs | all differ | TSN differs | agree |
|---|---|---|---|---|---|---|---|
| Ramp | 15,204 | 0 | 5 | 4 | 9 | 15,976 | 257,678 |
| Intersection | 16,122 | 91 | 2,867 | 1,011 | 14 | 2,688 | 670,544 |
| Highway | 46,791 | 5,862 | 69,394 | 74,923 | 17,607 | 49,787 | 1,940,514 |

After the first six build fixes of the 2026-11-03 audit (THY_BREAK_DESC read in the site's
vocabulary — §9n, [planning/cleanroad-highways.md](planning/cleanroad-highways.md)), the
same inputs read (the seventh fix, the other roadbed on independent rows, came after this
table was measured; its reading on the 2026-10-30 layers follows):

| | records on all three | missing from report | report differs | ArcGIS differs | all differ | TSN differs | agree |
|---|---|---|---|---|---|---|---|
| Ramp | 15,204 | 0 | 5 | 4 | 9 | 15,976 | 257,678 |
| Intersection | 16,122 | 91 | 2,859 | 33 | 11 | 2,699 | 671,522 |
| Highway | 46,837 | 5,891 | 76,649 | 6,555 | 7,239 | 54,178 | 2,009,701 |

ArcGIS differs is down 91% on Highway and 97% on Intersection. Report differs went UP on
Highway, by about 7,300: those are cells where the build now agrees with TSN and the
site's export does not. With the seventh fix, through the app's matrix and the builds
refreshed from the 2026-10-30 layers (delivered 2026-11-03), the same 2026-10-22 export
reads:

| | records on all three | missing from report | report differs | ArcGIS differs | all differ | TSN differs | agree |
|---|---|---|---|---|---|---|---|
| Ramp | 15,204 | 0 | 0 | 0 | 0 | 15,990 | 257,682 |
| Intersection | 16,122 | 91 | 2,859 | 33 | 11 | 2,699 | 671,522 |
| Highway | 46,836 | 5,804 | 66,307 | 6,801 | 8,290 | 63,465 | 2,009,413 |

On Highway the fix moved the other-roadbed cells the site fills and TSN blanks out of
report differs (down about 10,300) into TSN differs (up about 9,300); the Reports vs
ArcGIS comparison lost 9,000 to 9,300 differing cells on each of the four days. All
differ rose by about 1,050: other-roadbed cells where the build's value and the export's
differ, most of which the raw-layer check reads as real. ArcGIS differs rose by about
250: independent rows where the export leaves the other roadbed blank though the layer
has a span there (252 of the 286 such cells on route 101 — HUM, SBT, MON, SF, DN — the
rest on 125 SD, 260 ALA and 099 BUT); TSN blanks them by convention, so the three-way
files them as the build's, and the raw-layer check reads them as real. The four export
days read alike — Highway's ArcGIS differs 2026-10-02 6,812 · 10-22 6,801 · 10-30 6,581 ·
11-03 6,771; Intersection 267 / 33 / 33 / 33 (the 10-02 export predates October's edits
to the layers; against the 2026-10-05 layers it reads 33); Ramp 5 / 0 / 0 / 1, the build
equal to the 10-22 and 10-30 exports cell for cell. The 11-03 Highway export carries
about 5,000 more differing cells than 10-30 because the site changed between the two
exports (route 096 SIS / HUM re-inventoried on about 240 rows, 005 SIS 234 new rows, 001
and 003 re-cut), with the same build file on both days. What remains in ArcGIS differs,
and why (Highway's 6,555 after the first six fixes, each cell counted once, in this
order; the seventh fix adds the 250 above):

- **Highway's segmentation** (3,269: END PM 1,646, LENGTH 1,623): the build cuts at every
  span boundary, the site and TSN where their own engines do. Merging cuts where no value
  changes was measured and rejected (it lost rows both of them have).
- **Special Features** (488, 450 of them blank in the build where the site and TSN print
  `Z`): the layer has no span there. The site reads a span's end point as inside it (001
  LA 3.453 reads the span ending there), and TSN writes `Z` for none (roadmap TW7).
- **`THY_TOLL_FOREST_CODE`** (254): toll roads where the site writes no toll and TSN is
  out of date (TW8). **`THY_EQUATE_CODE`** (206): equations the site derives from LRS
  calibration points the library does not export (TW10). **Route 036's left roadbed**
  (345, 322 of them lanes and width blank on 162 rows): SHS Travel Way L has no span past
  HUM 20.422 in the library (TW9).
- **Retired inventory** (497): on 099 KER 22.092–28.055, 099 MAD R7.408–10.001 and 101
  SB 2.052–4.589 the export prints the inventory the library retired when a project's
  replaced it at a 2025 recalibration, and TSN, older, agrees (TW11).
- **Sliver rows** (268): rows under 0.01 mi, where one side's cut sits a few thousandths
  off the other's.
- **The rest** (1,228) is spread over 207 route-counties, none over 76 (005 SHA). It has
  not been traced cell by cell.

**What the comparison's "ArcGIS" side is, and the check that is independent of it.**
The ArcGIS side of every Reports vs ArcGIS comparison is the app's RECONSTRUCTION of the
file from the layers (§9j: span placement, the county and prefix splits, the overlay, the
AR fill), not a lookup in the layer. A misplaced span therefore shows a true layer value
at the wrong postmiles, a value that is on neither the report nor the layer at that
place, and the comparison counts it as a difference. The three-way's ArcGIS-differs class
is the only in-app measure of that, and it is a release blocker above the explained
residual, never a residual.

The check that does not go through the build is a direct read of the raw layer file:
for a row, the current span (LRSFromDate ≤ as-of < LRSToDate) of its route whose begin
and end county and prefix are both the row's, on the row's side, whose postmiles contain
the row's midpoint. It covers the 28 span-layer columns (roadbed values, median, access,
terrain, design speed, population, the four block dates); it cannot judge a cell whose
space has no plain span (a layer that files a stretch under another prefix, a crossing
span) and says so. Run on 2026-11-03 over the v0.51.0 Highway workbook for 2026-10-22,
it judged 109,648 of the 141,308 flagged cells in those columns: 59,433 (54%) false (the
layer agrees with TSMIS, the build was wrong), 42,633 real, 7,582 all three apart; of
54,370 agreeing cells sampled, 168 false. The v0.51.0 build differs from its own layers
on 5.6% of judged cells, the fixed build on 0.03% (458 of 1,455,850 on the 2026-10-30
layers; roadmap TW12 lists them); the 10-22, 10-30 and 11-03 exports on 5.0%, 5.0% and
5.4%, which is the finding the comparison is meant to carry. The fixed build's
comparisons through the app's matrix (the 2026-10-30 layers), judged the same way —
flagged cells judged, false: 2026-10-02 53,467 / 837 (1.6%), 10-22 52,490 / 846 (1.6%),
10-30 52,376 / 882 (1.7%), 11-03 56,248 / 827 (1.5%). On 11-03, 734 of the 827 are rows
paired at a span boundary: the export's row runs past the build's, whose next row
carries the layer's value, and the same row's END PM cell shows it (405 LA 26.351 runs
to 26.45 in the export and to 26.356 in the build, where SHS Travel Way R goes from 6
lanes to 7); 12 are slivers; 5 are other-roadbed cells the Left window blanks (004 CC
4.659, 005 SD 31.17); 76 (0.14% of judged) are cells where the build's value is wrong
inside the span, in no cluster larger than 12 (190 INY, 246 SB, 116 SON; 005 LA R
69.52–69.68 carries a 1991 median block where the layer's span holds 1970's). The 10-22
workbook reads 753 / 12 / 5 / 76. 160 of 60,235 agreeing cells sampled on 11-03 (0.3%)
are agreements the layer contradicts. A random
draw of 25 differing + 15 agreeing cells, each printed beside the raw layer rows
(OBJECTID, postmiles, LRS dates) and the raw per-route export row, is the spot check a
person can repeat; the delivered workbook's draw read 9 false, 7 real, 2 all-apart, 9
undeterminable and 13 of 15 agreements confirmed. Before the seventh fix the fixed
workbooks' draws read 19 real, 1 false and 17 real, 2 false, their three false cells
all independent right-roadbed rows on route 008 (SD, IMP) where the site prints the
left roadbed's value and the build blanked it — the class the seventh fix removed.
After it: 2026-10-30 (seed 2) 22 real, 1 false (the 405 LA boundary pairing above), 2
undeterminable, 13 of 15 agreements confirmed, 1 undeterminable, 1 an anchor the build
marks unavailable on both sides (036 HUM 27.435, where the layer has no Travel Way L
span; the `spot` command names that marker); 2026-11-03 (seed 3) 22 real, 0 false, 3
undeterminable, 13 of 15 confirmed, 2 undeterminable.

**v0.51.2 took the build to its layers' own values.** The 458 cells were traced to the
raw layer rows and to the site's export at each spot, and five placement rules changed
([planning/cleanroad-highways.md](planning/cleanroad-highways.md): a span's part stays
off another visit of the same postmiles; every layer's span takes the odometer the
Highway Group layer says at its AR, since odometers go stale too; a prefix change runs
through a third space of its county window by window; the Left block of a divided row
is read off the Left layers whatever the windows say; a cell read at the row's AR
translates on the other alignment where its own has no calibration). The build now
differs from its own layers on 2 cells of 1,459,913 judged (001 SB 12.504's median date,
a tie the site breaks the other way; 004 SJ 19.84's special feature L, where the site
snaps to a span 0.0007 mi away). Through the app's matrix on the same four days: paired
rows · build-only / export-only rows · differing cells 2026-10-02 47,803 · 9,517 /
3,932 · 84,366; 10-22 47,584 · 9,736 / 4,051 · 83,126; 10-30 47,230 · 10,090 / 3,908 ·
82,560; 11-03 47,789 · 9,531 / 3,847 · 87,204 — about 145 more export rows paired and
660–670 fewer differing cells per day, and about 315 more build-only rows (the
third-space rows, cut where the layers cut, and 680 SOL's ramp roadbed, whose export rows
carry prefixes the layers do not). The raw-layer check over the four workbooks reads
false 1.3 / 1.4 / 1.4 / 1.2% of judged flagged cells (702 / 713 / 755 / 692); on 11-03,
688 of the 692 are rows paired at a span boundary, 1 a sliver, 1 the build's own (004 SJ
19.84) and 2 the export's (its rows at 210U SBD 21.275–21.506 drop the U route suffix,
so the check read route 210's layer; the build's 4 is 210U's own span). The
three-way's ArcGIS differs: 11-03 6,390, 10-22 6,426, 293 of them the other-roadbed
cells the export leaves blank. On the rows keyed the same in the v0.51.1 build, the
v0.51.2 build and the 2026-11-03 export, 476 changed cells moved to the export's value
and 25 away from it, each of the 25 a layer gap the site bridges (a span's end point
read as inside it, a snap to the nearest span within 0.005 mi), a layer whose postmiles
sit off its AR (070 BUT's inner shoulder L, 0.035 mi), or a 0.001-mi sliver where two
spans' ranks tie (005 LA 16.9). Draws: 2026-11-03 (seed 5) 18 real, 1 false (015 SBD
55.642, a boundary pairing), 1 all three apart, 5 undeterminable, 15 of 15 agreements
confirmed; 2026-10-30 (seed 6) 22 real, 0 false, 2 all three apart, 1 undeterminable,
13 of 15 confirmed, 2 undeterminable.
- **Intersection** (33): 12 are the begin dates kept on purpose. 19 are Highway Group,
  City, Population and seg order lookups where the layers' own calibration disagrees
  with the site's translate. Past 8.076, 245 TUL has no span end to calibrate from;
  what covers it is the network's 0 → 33.035, kept over 7.06 AR miles, and Highway
  Group's span across the county line. The fallback prefers the whole span, so 30.01
  lands in Woodlake, where the site and TSN have no city. The last 2 are cross-route seg
  order IDs past a route's end that TSMIS and TSN leave blank.
- **Ramp** (4): edits made on the site after the 2026-10-05 library (TW9).

What the report-differs cells are, checked against the consolidated exports:

- **Intersection** (2,867): `INX_MAIN_BEGIN_DATE` (1,961) and `INX_CROSS_BEGIN_DATE` (502) —
  the site writes the geometry date where TSN and the layer both carry the leg's own date;
  `INX_SEG_ORDER_ID` (290) — blank or different in the site's file where both others agree.
  The 91 intersections missing from the report: 76 are route 072's LA part (65) and route 083
  (11), both gone from the 10-22 export (the 10-02 export misses 15).
- **Highway** (69,394), in four groups. The segmentation: `END PM` (4,488) and `LENGTH`
  (5,282) — the site cuts at every Highway Log event. **Routes 101 and 099** (about 26,000
  cells: 90% of the median block's, 67% of the right roadbed's): the export leaves the median
  columns and the right roadbed's lanes and widths blank on about 2,100 of route 101's 2,939
  rows, and on route 099 the median on 803 of 1,495 rows and the right roadbed's on 518 — on
  the 10-02 export as on the 10-22 one — where TSN and the layers both describe a divided
  highway. **The left roadbed** (19,365 cells): in about half (10,447) the site's value is
  the previous segment's TSN value — the previous segment's alone 7,426 times, the next
  one's alone 706 — as if the report applied a change one segment late. And
  `THY_DISTRICT_CODE` (101) — the previous county's district carried into
  the next county's first segment (005 MER 0.794 reads district 06, not 10) — plus the three
  format habits the Notes name (`E` 968, `005S` 257, the route suffix 78).
- **Ramp** (5): five `RAM_DESCRIPTION` cells drop "RTE 83/" from route-071 descriptions —
  route 083 again, so likely the 17-day gap between the export and the 2026-10-05 layers.

Highway's ArcGIS-differs class is the CA HIGHWAYS build's own residual (DA5/DA6), spread over
the left and right roadbed blocks. Highway reads **partial**, as its Reports vs ArcGIS cell does:
the CA HIGHWAYS build records 102 spans it could not place (HF-01), the Summary names that input
as the reason, and the 161 cells those spans cover are undecided.

**Verified for the release on both real exports** (2026-10-02 and 2026-10-22, Excel and PDF,
every comparison run through the shipped comparators' counts-only previews — 12 three-way runs):

| | PDF vs Excel | vs TSN (paired · cells), 10-02 / 10-22 | vs ArcGIS (paired · cells), 10-02 / 10-22 |
|---|---|---|---|
| Ramp | 15,214 paired, 0 cells, both days | 15,204 · 15,989 / 15,990 (PDF) | 15,214 · 0 / 20 |
| Intersection | 16,461 / 16,385, 0 cells | 16,201 · 5,599 / 16,125 · 5,587 | 16,458 · 4,092 / 16,382 · 4,079 |
| Highway | 51,735 / 51,635, 0 cells | 47,746 · 141,593 / 47,459 · 140,150 | 47,852 · 171,632 / 47,557 · 169,817 |

Every Excel edition gives its PDF edition's numbers, every result recorded before reproduces
exactly (vs TSN on both days, vs ArcGIS on 10-22: §9n, [reports.md](reports.md)), and in all 12 runs the three-way's
TSMIS-vs-TSN and TSMIS-vs-ArcGIS paired rows and differing cells equal the two comparisons' own —
the one difference the four Ramp Excel CR cells above (15,993 / 15,994 vs TSN). The day-to-day
comparison (vs Baseline, 10-02 against 10-22) found the extract date counted on every row; with
it context (v0.51.0) Ramp reads 20 differing cells and Intersection 1 plus the 76 intersections
only the 10-02 export has (route 072 LA 65, route 083 11 — the same 76 the three-way finds missing
from the report), Excel and PDF alike; Highway (Excel) 2,027 cells on 51,136 paired segments.

Locked by `build/check_three_way.py` (the classes; Ramp end to end on the shipped path —
the real build, the real consolidation, a raw TSN extract — counts, every sheet, the list's
layer and link, the grid texts and fills, the missing-from-report record, the role gates,
the sidecar binding, the pairing equal to both two-sided comparisons; every column of all
three reports traced to library layers; the matrix).

### 9p. Three-day comparisons — one report on three export days (`three_day.py`, v0.52.0)

A two-day comparison (§12c, vs Baseline) says what differs between two pulls. A third
pull turns each difference into a history, and the history is the finding. `three_day`
compares one report's records on **three exported days of the same source** and sorts
every compared cell of a record that is on all three:

| Class | Days | Reading |
|---|---|---|
| **changed on the newest day** | d1 = d2 ≠ d3 | fresh: new since the middle day |
| **changed on the middle day** | d1 ≠ d2 = d3 | an edit that stuck |
| **changed and back** | d1 = d3 ≠ d2 | the middle day stands alone: changed and put back, or that day's file had it wrong |
| **changed both times** | three values | still moving |
| same | d1 = d2 = d3 | |

and every record by the days it is on: all three, added on the middle or the newest day,
removed on either, missing on the middle day only, or only on the middle day. A record
on two days still has its two days' cells compared.

**Nothing is re-decided.** The comparison owns no loader, key, pairing or equality rule:

- **Sides.** `compare_days(adapter, folders, days, out)` takes the report's
  cross-environment adapter (`compare_env.EnvCompare`, the vs Baseline matrix's) and
  loads each day through the loader `compare_folders` itself resolves
  (`_side_loader_fn`), under the schema it builds (`_schema`). Flat adapters only
  (`is_flat`: the per-route Excel exports and the flat print editions; a
  one-row-per-route summary loads another shape and is refused). The three headers
  must be one layout.
- **Keys and pairing.** `compare_core.keys_for` + `pair_occurrences_by_similarity`
  under that schema, the later day as the comparison's first side, as on the vs
  Baseline matrix. **The middle day anchors:** day 2 pairs with day 1 exactly as
  "day 2 vs baseline day 1" pairs them, day 3 pairs with day 2 as "day 3 vs baseline
  day 2" does, and what paired with no day-2 row pairs day 3 with day 1. Records keep
  day 2's order; one with no day-2 row sits after the day-2 row its nearest preceding
  same-route row paired with.
- **Equality.** The TRIMmed text, the relation `compare_core.compared_cell` decides a
  plain cell by; a context column (the Clean Road extract date) is shown and never
  counted. Equality has to be ONE relation across three days for the classes to
  partition every cell, so `schema_problem` **refuses** a schema with non-asserting
  dittos (Highway Log), a Med Wid column, an unavailable-anchor token, or two columns
  of one name, rather than classify on faith.

**The same numbers as the two-day comparisons.** `ThreeDayCounts.pairs()` gives, for
each pair of days, what a two-day comparison of the later day against the earlier one
reports: records on both, records only each day has, records that differ, differing
cells, and the differing cells per column. The two consecutive pairs are read off the
classes (`through_middle()`), and because their pairing is the two-day comparison's
own they ARE its counts. First-vs-last is paired directly too (`first_last`), since
reading it through the middle day can pair a repeated key differently; where the two
readings part, the Summary says so (`first_last_differs`).

**Workbook** (`three_day_workbook.py`, values only, six sheets): **Summary** (the
inputs, records by the days they are on, cells by class, each pair of days, every
column's classes), **Routes** (the same per route), **Changes** (one row per changed
cell: route, location, column, its value on each day, the change, a link to its grid
row), **Added & removed** (one row per record not on all three days), **Three days**
(the record grid: every record and column; a changed cell shows its history
`2 → 3 → 3` in its class's colour, `—` for a day the record is not on, `(blank)` for
an empty cell; a shown-only column shows the newest day's value) and **Notes**. Every
value shown is the text the classes were decided on.

**The live-formulas copy** (`three_day_formulas.py`, v0.52.1;
`run(..., also_formulas=True)`). The same six sheets with every number an Excel
formula, then **As built**: the Summary as the app computed it. It is written beside
the values workbook as `<name> (formulas).xlsx`, the name every matrix gives that
copy, from the SAME computed comparison: no second load, no second pairing. It never
decides a result. The values workbook and its sidecar are committed first, and a skip,
a writer failure or a cancel leaves them standing. A copy that this build did not
refresh is removed, so one never sits beside a newer values workbook looking current;
one that Excel still holds open cannot be removed, and the log says so.

- **Where the days are.** On the grid sheet itself, to the right of the grid: one
  block of columns per day (`On <day>`: `yes` or `—`, then every column as exported),
  then the working columns: the record's number, the days it is on as a code (4 for the
  first day + 2 for the middle + 1 for the newest), one **state letter per column**
  (the letters `compute` gives: `=` `N` `M` `B` `X`; `E` / `D` for a record on two
  days; `.` `-` `k`), how many of each letter, and the cells that differ for each pair
  of days. Each row holds one record's three days. Excel's outline folds everything
  right of the grid away.
- **Why one sheet.** Every formula on the grid sheet reads its OWN ROW ONLY, so each
  column's formula is written once and filled down as an OOXML **shared formula**, the
  form Excel itself saves a filled-down column in. Excel has no shared form for a
  formula that reaches another sheet: it writes such a column as one formula text per
  cell, and it refuses to open a file that shares one (measured on this PC's Excel).
  Day sheets of their own would therefore have meant about five million formula texts
  on the statewide Highway report. Reading its own row also means the grid can be
  filtered or sorted without a formula losing its record. openpyxl has no shared
  formula of its own; `SharedFormula` subclasses its `ArrayFormula`, whose attributes
  the writer puts on the cell's `<f>` element, and the check reads every column back
  from the file to hold that.
- **The formulas.** A state letter is `EXACT(TRIM(a),TRIM(b))`, nested the way
  `classify` branches and chosen by the days code. The letters are built in runs of
  columns short enough for one formula (`_plan_state`: under Excel's 8,192 characters
  and its 255-character text literal). A grid cell shows the three days in order where
  its letter is a change, else the newest day the record is on. The Summary counts the
  letters (`COUNTIF`, `SUM` and `SUMPRODUCT` over the working columns), Routes totals
  each route's run of grid rows (the grid sorts by route first), and the two lists
  read the grid sheet cell by cell. Colours are conditional formatting on the letters.
- **What is not a formula.** Which rows are one record (the pairing is the engine's);
  which cells the Changes sheet lists and which records Added & removed lists (settled
  when the workbook is built, their contents read live); and the first-day-vs-last-day
  row of the Summary when a repeated key pairs differently once the middle day is
  skipped (`first_last_differs`). The grid holds the pairing through the middle day,
  so that row carries the numbers the app computed by pairing the two days directly.
- **Its own checks**, at the foot of the Summary: every number equals the As built
  sheet's; the grid sheet is in the order it was built in (Routes and the lists read
  its rows by position); the Changes sheet lists every changed cell; Added & removed
  lists every record that is not on all three days. Change a day's value in Excel and
  everything recalculates, and the first check then reads DIFFERS, because the
  workbook no longer describes the exports.
- **Text Excel would not read back as written** (each measured on this PC's Excel).
  It decodes `_xHHHH_` in a stored string as the character with that code, left to
  right, so two tokens that share an underscore decode as one and a half. It reads a
  bare carriage return as a line feed. And a string that is nothing but line feeds,
  tabs and spaces arrives empty. The Clean Road exports carry such text (`_x000d_`),
  so a day block stores it escaped (`excel_text`: `_x005F_` in place of an underscore
  that would start a token, and `_x000D_`, `_x000A_`, `_x0009_` for the three
  characters) and a formula sees exactly the text the app compared. 392 compositions
  of tokens, underscores and white space read back whole.

Measured on the three Clean Road reports (10-30 → 11-03 → 11-06, this PC):

| Report | Records × columns | Formulas | The copy | Written in | Excel opens it in |
|---|---|---|---|---|---|
| Ramp | 15,215 × 34 | 775,965 | 6.6 MB | 17 s | 4 s |
| Intersection | 16,384 × 55 | 1,212,416 | 12.2 MB | 31 s | 6 s |
| Highway | 53,822 × 74 | 5,059,268 | 52.6 MB | 2 min 3 s | 30 s |

A full recalculation takes under 3 seconds on each, so the copy opens in automatic
calculation with nothing to press. Excel (64-bit) holds the Highway copy in about
1.2 GB of memory. Saved again from Excel the formulas stay shared (the Ramp copy
becomes 10.6 MB, with Excel's cached values in it). Past `FORMULAS_MAX_CELLS`
(8 million) the copy is skipped and the log says so; the values workbook holds every
value regardless.

Each copy was recalculated in Excel and every cell of the six shared sheets held
against the values workbook (`tools/three_day_formulas_check.py`): 608,680 /
999,546 / 4,305,920 grid cells, the Changes sheet's 385,041 on Highway, the Routes
sheets and every Summary count, all equal, and every check line OK. The refactor that
lets both writers share one set of sheet headings left the values workbooks cell for
cell what v0.52.0 wrote (4,721,401 Highway cells compared).

**Publication.** The counts ride the outcome sidecar beside the workbook (key
`three_day`, `read_counts`), bound to it the way every consolidation outcome is: a
workbook rewritten after publication reads as unknown. `ThreeDayCounts.from_dict`
checks every field, so a damaged record reads as unknown too and never raises into a
snapshot.

**What a reader cannot be misled by.** The grid writes a changed cell as `a → b → c`,
an empty cell as `(blank)` and a day a record is not on as `—`. An export value that
already reads like one of those marks is still compared as the text it is, and
`compute` lists such values (`Compared.lookalikes`) so the Summary names them in red
instead of leaving a cell ambiguous. Formula-looking text stays text, each row of the
lists gets its own cell for it, and a value Excel cannot store at all (a control
character) or a destination that cannot be written (the workbook open in Excel) ends
the build with a result that says so, with the unsaved workbook discarded cleanly.
`compare_days` refuses three folders that are not three datasets (the same resolved
folder or the same discovered files, the two-day comparison's guard across all three).

**Measured (2026-11-09), the three Clean Road reports, dev-site exports of 10-30 →
11-03 → 11-06**, built through the matrix worker:

| Report | Records d1 · d2 · d3 | On all three | Added · removed · 11-03 only | Changed 11-06 | Changed 11-03, kept | Changed and back | Changed twice |
|---|---|---|---|---|---|---|---|
| Highway | 51,138 · 51,636 · 53,211 | 50,492 | 2,543 · 470 · 317 | 41,355 | 1,354 | 4,896 | 68 |
| Intersection | 16,384 · 16,384 · 16,384 | 16,384 | 0 · 0 · 0 | 0 | 4 | 0 | 0 |
| Ramp | 15,214 · 15,215 · 15,215 | 15,214 | 1 · 0 · 0 | 5 | 18 | 0 | 0 |

Each pair, as records on both · only earlier / only later · differing cells:

| Report | 10-30 vs 11-03 | 11-03 vs 11-06 | 10-30 vs 11-06 |
|---|---|---|---|
| Highway | 50,739 · 399 / 897 · 6,407 | 51,248 · 388 / 1,963 · 46,601 | 50,668 · 470 / 2,543 · 42,862 |
| Intersection | 16,384 · 0 / 0 · 4 | 16,384 · 0 / 0 · 0 | 16,384 · 0 / 0 · 4 |
| Ramp | 15,214 · 0 / 1 · 18 | 15,215 · 0 / 0 · 5 | 15,214 · 0 / 1 · 23 |

Two things back those numbers:

1. **Every pair equals the app's own two-day comparison** of the same two folders
   (`compare_folders`, counts only): records on both, one-sided each way, records that
   differ, differing cells and every column's count, in both orientations (later day
   first, as the matrix runs it, and earlier day first) — 18 comparisons, 18 equal.
   A second set of days, 10-02 → 10-22 → 11-06, equals its nine too, and its
   10-02 vs 10-22 pairs reproduce the two-day results recorded for v0.51.0 (§9o):
   Highway 2,027 cells on 51,136 paired segments, Ramp 20 cells, Intersection 1 cell
   and the 76 intersections only 10-02 has. The print edition was held the same way
   on real prints (Ramp, 10-22 → 10-30 → 11-03: three pairs, three equal).
2. **`tools/three_day_check.py`**, which shares none of the comparison's code, reads
   the raw per-route files and the workbook's own sheets: every raw row of each day is
   in the grid exactly once with its values unaltered (155,985 Highway rows, 49,152
   Intersection, 45,644 Ramp); a location on one row a day is one grid record (52,910
   of Highway's 53,822 records; the other 912 are at a location that repeats within a
   day, whose twins pair by likeness); the Summary's classes, per-column counts,
   record counts and all three pairs of days re-derive from the grid's own values;
   the Routes sheet and the grid's tallies agree with them; and the Changes sheet
   lists exactly the changed cells (48,129 on Highway).

What the Highway numbers say: the cells changed on 11-06 are routes 101 (31,065) and
099 (9,735) going from blank to a value in the median and right-roadbed columns. The
blanks the three-way comparison found on those two routes (§9o; roadmap TW1) are gone
from the 11-06 export: route 101 had the median blank on 2,277 of 2,931 rows and the
right roadbed's lanes on 2,100 on both earlier days and has neither blank on any of
its 4,124 rows on 11-06; route 099 went from 901 and 518 of 1,495 to none of 1,800.
The cells that changed and went back are route 096 (4,649 of 4,896): the 11-03 export
alone leaves its median and most of its right-roadbed columns blank on every row, and
has 273 rows where the other two days have 323.

Locked by `build/check_three_day.py` (the classes; a hand fixture with every class
and presence — counts, every sheet, both lists, the grid's texts, tallies, order and
links, formula-looking text kept as text, the sidecar binding; **120 random datasets,
with and without repeated keys, where all three pairs equal
`compare_core.run_compare`'s counts and every cell's class agrees with
`compared_cell`**; the gate; the edges above — a formula-looking location with
several changed cells, a mark look-alike, fourteen damaged counts records, a control
character, a locked destination, a day that is a link to another day; Clean Road Ramp
end to end through the matrix with each pair equal to `compare_folders` on the same
folders; the raw-file tool passing on that workbook and going red on a tampered file
and on a look-alike value; the bridge and the worker). Twelve ways of breaking the
engine each turn the check red. The live-formulas copy is locked by
`build/check_three_day_formulas.py`: where Excel is installed it recalculates the
copy of the fixture, of 20 random datasets and of a 62-column report and holds every
cell against the values workbook and each day's block, as Excel reads it, against
the exports; changes a value in Excel and requires a fresh comparison's numbers;
sorts the grid sheet from a header; and reads the class colours. Everywhere it holds
what the file contains (one shared formula per column, none reaching another sheet,
the days as exported, the formula and literal limits) and that the copy never
decides a result. Thirty-one ways of breaking the writer or its hand-off each turn
it red. An independent review of the change found the escape missing a token that
shares its underscore with the one before it, a stale copy surviving a failed
counts publication, and the Excel check passing a sheet with extra rows; all three
are fixed and held by that check.

## 10. Internal mechanics (quick reference)

- **`union_keys(keys_t, keys_n)`** — union in DOCUMENT order, grouped by route: side-A routes in
  side-A order (B-only routes appended in B order), and within each route a `difflib.SequenceMatcher`
  diff-style alignment of the two row sequences. Common keys appear exactly once (first position
  wins — a key can fall outside the aligner's "equal" blocks when one file lists it out of sequence;
  seen in the field: TSMIS printed 059.739 after 059.759 while TSN kept it in order). The Excel MATCH
  lookups pair each union row with both files regardless of position. Per-route alignment keeps the
  matcher fast on consolidated inputs (50k+ rows).
- **Duplicate-key pairing by SOURCE IDENTITY, not file order** (v0.13.1; the objective upgraded
  2026-07-16 per CMP-AUD-220's owner-approved assignment/verdict split) —
  `pair_occurrences_by_similarity(sc, rows_t, rows_n, keys_t, keys_n, has_route, events)`, run after
  `keys_for`, before `union_keys`. When a key legitimately repeats (two segments at the same
  postmile), the occurrence # used to be assigned in file order, so a row that matched the other
  side's SECOND instance was flagged as a difference against its FIRST. This re-numbers the
  occurrence component of duplicate keys WITHIN each `(route, key)` group present on BOTH sides.
  The assignment minimizes the lexicographic **(all-compared-field diff count, summed character
  edit distance, |within-group position gap|)** tuple — context and ditto cells help decide WHICH
  physical occurrences correspond (they distinguish rows), while VERDICTS and every count stay
  asserted-only (`_row_diff_count`; identity may legitimately pair rows that cost MORE asserting
  cells than file order — the count follows the identity, never the reverse). Values ride the SAME
  `_xl_trim`/`_medwid_norm` normalization as `count_diffs`, computed in one `compared_cell` pass
  per candidate (`_pair_cost_components`; `_char_distance` is the Stage-8 oracle's Levenshtein with
  a per-group symmetric memo). The larger side's leftovers get higher, side-unique occurrence
  numbers (stay one-sided). At or below
  `_PAIR_GROUP_CAP=100,000` matrix cells, `_min_cost_pairs` runs a genuinely rectangular Hungarian
  solver and is exact for every group: the objective tuple is encoded order-preservingly into one
  exact integer, then the lexicographically smallest smaller-side assignment vector breaks ties;
  side A owns the tie when dimensions are equal. Above the cap, only deterministic positional
  diagnostics are produced: pairing quality
  is `capped`, completion is partial, and neither a match nor certified differences can be claimed.
  Every duplicate group carries a strict typed trace of original indices, assignment vector,
  selected pairs/costs, dimensions, algorithm, quality, and positional comparison — v2
  (`SOURCE_PAIRING_ALGORITHM`) traces additionally persist per-pair and group objective triples,
  with monotonicity bound to the objective; v1 payloads keep their own invariants, stay readable,
  and serialize byte-identically (None fields omitted). Cancellation is
  polled through matrix construction, Hungarian scans, capped fallback, trace materialization, and
  counting; cancellation returns unknown/empty truth and writes nothing. Workbook lookups use
  injective opaque ordinal tokens rather than flattened route/key text. Locked by
  `check_compare_dupmatch.py`, `check_compare_pairing_policy.py` (incl. the source-identity and
  context-mutation fixtures), and `check_compare_cancellation.py`.
- **`count_diffs`** — the Python mirror: overall totals, per-field diff counts, per-route aggregates
  (consolidated), and the FIRST matched-with-differences row (Spot Check default). The same numbers
  back the run summary AND become the literal cells of the values workbook. Uses `_xl_trim` (Excel
  TRIM semantics) + `_medwid_norm` + the ditto skip.
- **Row links / trust aids (v0.9.0)** — the TSMIS/TSN Row numbers on the Comparison + Only-in sheets
  are HYPERLINK jumps targeting a WHOLE-ROW reference (`"57:57"`) so Excel SELECTS the entire row on
  arrival (temporary highlight, clears on next click) WITHOUT scrolling; a bounded range (`A57:AH57`)
  made Excel scroll to the range's RIGHT edge (COM-measured) — don't regress. `_row_link` computes the
  MATCH THREE times (range start/end + display) so the cell value stays NUMERIC (the COUNT SELF-CHECK
  depends on it). Each data-sheet row carries a "Comparison row" link back in its LEADING column (A).
  GOTCHA: a naive Python/openpyxl reader sees these HYPERLINK columns as BLANK (Excel caches no
  numeric result for HYPERLINK) — they are correct in real Excel (COM-verified). Don't flag them as
  broken when auditing a workbook programmatically.
- **SELF-CHECK** — each Summary headline number recomputed a second independent way (status totals vs
  union count, MATCH-hit counts, Only-in tab row counts, per-field diff sums, Routes-sheet row sums);
  every row must read OK after F9. Typed Detail schemas also check
  `SUM(Report View!Diffs) = 2 × SUM(Comparison!Diffs)`. A CHECK means formulas no longer point at
  the right rows or the Report View's aggregate count is stale. Report View itself remains a
  build-time view until Phase 7; the E2 source/helper snapshots now ensure that even a same-count
  value/field edit invalidates certification and forces `REGENERATE REQUIRED`. SELF-CHECK stays
  live in both flavors.

---

## 11. Constants / symbols cheat-sheet

| Symbol | Value / meaning |
|---|---|
| `_DIFF_MARK` | `" ≠ "` — presentation separator only; never owns equality/count truth |
| `_STATE_MASK_VERSION` | `"CMP_E1_STATE_V1"` — hidden `E`/`D`/`N`/`U` field-state chunks |
| `_MEDWID_HELPER_VERSION` | `"CMP_E1_MW_V1"` — hidden TRIM/CORE/VALID/MASK/CANON formula twin |
| `_EXCEL_FORMULA_LIMIT` | `8_192` — every generated helper/state/display formula is checked |
| `_DITTO_FILL` | `"E4DFEC"` (lavender) — dittoed roadbed cell tint on data sheets |
| `_FORMULA_LEAD` | `("=", "+", "-", "@")` — injection-guard lead chars |
| `_PROGRESS_EVERY` | `2_500` — progress and bounded cancellation cadence on large scans |
| `XL_MAX_ROWS` / `XL_MAX_COLS` | `1_048_576` / `16_384` |
| `_PAIR_GROUP_CAP` | `100_000` — exact rectangular assignment through this product; above it is explicit partial/capped positional diagnosis |
| `_HELPER_KEY_VERSION` | `CMP_E2_KEY_V1` — opaque injective workbook lookup identity |
| `_BUILD_SNAPSHOT_VERSION` | `CMP_E2_SNAPSHOT_V1` — very-hidden source/helper certification snapshot |
| `_DARK` | `"1F3864"` — header band / banner color |

Extending: a new comparison is one `COMPARE_REPORTS` row + module; build a `CompareSchema` and call
`run_compare` — never hand-roll workbook output. See [reports.md](reports.md) ("New comparison
type") for the full recipe.

---

## 12. The comparison matrix (`scripts/matrix.py`) — orchestration ON TOP of cross-env

The **Everything ▸ Comparison matrix** sub-tab (one of two sub-tabs on the Everything pane — the
other is *Refresh & export*) holds the **report × environment comparison matrix**, a thin
orchestration layer over the cross-environment family
([§9c](#9c-cross-environment--compare_envpy-the-folders-family)).
Selecting it goes **full-width** (`body.matrix-wide`: the right activity column shrinks via animated
`flex-grow` to a slim-but-present log + the matrix **config zone**, so the grid fills the screen). The
full-width CSS is written once against shared classes (`.mx-host`/`.mx-pane`/`.mx-gridsection`) and the
by-day matrix (§12b) carries the same classes, so both matrices get identical layout. It remains
**orchestration-only for comparison semantics**: `matrix.py` calls the same manual adapters and
supplies their target-aware output lease; it does not maintain a forked equality model. The
foundation it sits on was audited cell-accurate over the full 6-env batch (2026-06-18; see
[roadmap.md](roadmap.md) closed findings).

- **Rows** = `reports.matrix_rows()` — **all 12 comparable report editions**: Ramp Summary; Ramp
  Detail Excel/PDF; Highway Sequence Excel/PDF; Highway Log Excel/PDF; Intersection Summary;
  Intersection Detail Excel/PDF; and Highway Detail Excel/PDF. **Every cell of
  the matrix is coded — nothing is greyed**: both Intersection reports gained a cross-env adapter
  (`compare_env.INTERSECTION_SUMMARY` AGGREGATE-per-route + `INTERSECTION_DETAIL` flat) in v0.17.0, the
  **HL-PDF** row's cross-env mode is `compare_env.HIGHWAY_LOG_PDF`, and v0.18.0 added the **Intersection
  Detail (PDF)** row with `compare_env.INTERSECTION_DETAIL_PDF` (both PDF rows parse both sides from the
  PDF export). `reports.tsn_matrix_extra_rows()` is empty (every report is a full row).
- **Per-row comparison MODE** (`matrix._row_modes`, picked via a dropdown under each row's name,
  persisted in `settings.matrix_row_modes`):
  - `env` — cross-environment (env vs baseline; `compare_env.<adapter>.compare_folders`). **All 22 rows** (Highway Summary joined in v0.37.0; the last nine editions in v0.48.0).
  - `tsn` — vs TSN, for **every** report (`matrix.tsn_comparator_for(row_key)`): the FLAT/AGGREGATE
    family-specific comparators for all eleven TSN datasets and their second editions. Each
    second edition **shares its sibling's TSN subdir**, so one TSN dataset serves both editions.
  - `vs_excel` — eleven PDF-to-Excel self-comparators (Highway Log, Intersection Detail, Highway
    Detail, Highway Sequence, Ramp Detail, and since v0.48.0 Ramp Summary, Intersection Summary,
    Highway Summary and the three Clean Road reports), one on every PDF row — Ramp Summary's sits
    on its native-PDF base row. Highway Log Excel also exposes the inverse `vs_pdf` placement.
    That brings the Matrix total to 56 (22 env + 22 vs TSN + 11 vs Excel + 1 vs PDF).
  A global "set all comparisons to…" (env|tsn) lives in the config zone.
- **build_comparison** dispatches by mode: env → `build_cell_comparison`; tsn/self → consolidate the env's
  store folder(s) on the fly (`consolidate_highway_log` / `consolidate_tsmis_highway_log_pdf` — the PDF
  one gained an **additive** `input_dir`/`out_path`/`converted_dir` override, no-arg behavior unchanged)
  then call the file-vs-file adapter. The **tsn** branch delegates to the shared
  `matrix.consolidate_and_compare_tsn(tsmis_store_dir, tsn_path, out_path, fmt, …)` (v0.16.0) — the SAME
  helper the by-day matrix uses (§12b), so the two matrices differ only by source folder + output path
  (proven byte-identical: same consolidate-to-temp → same compare → same out_path). TSN/self sheets →
  `<dest>/comparisons/tsn/<cell>_<row>_<mode>.xlsx` (cross-env stays
  `<dest>/comparisons/<baseline>/<cell>_<row>.xlsx`) — both **stable, dateless** names.
- **Cells** carry a unified `cmp` state (env mode also keeps a `comparison` alias). Each shows the
  **typed discrepancy count** (diff cells + one-sided), color-coded; plus greyed (mode not coded),
  needs-export, needs-TSN / "consolidate N PDFs", and stale states. Verdict/counts/completion come
  only from a trusted/current comparison sidecar. The cache additionally must have the expected
  output identity, workbook mtime, matching generation ID, and current input fingerprint; absent,
  malformed, foreign, partial, or mismatched records are stale/rebuildable. `matrix_snapshot()` is
  offline and read-only, but strict validation deliberately re-hashes workbook members—it is not a
  pure-stat trust check. Cache files live at `comparisons/<baseline>/_state/_results.json` for env
  and `comparisons/tsn/_state/_tsn_results.json` for tsn/self.
- **Toggles + refresh:** report and **environment-column** show/hide (`matrix_hidden_reports` /
  `matrix_hidden_envs`); refresh per-cell, **per-row**, **per-column**, or all (`cells_to_rebuild(scope,
  row=, env=)`); **cancel** between cells (`MatrixCompareWorker`) + idempotent resume (re-run stale).
  TSN actions: pick a file, or **consolidate dropped PDFs** (`MatrixTsnConsolidateWorker`).
- **Output authority:** Everything comparison jobs acquire a create-only `comparisons` lease. TSN/self
  cells additionally bind the already app-created environment `store` lease; cross-env cells read
  stores without claiming them. Exact target-aware guards route comparison/cache/evidence writes to
  the comparisons lease and persistent consolidation/PDF/outcome/fingerprint writes to the store
  lease, rejecting any linked/replaced descendant. `_tsn_input` remains explicit user-managed input.
  Day and baseline outputs are app-private and never claim the batch destination.
- **Workers** (`gui_worker`): `MatrixCompareWorker` (loops `build_comparison` over `(row, cell, mode)`),
  `MatrixBatchExportWorker` (v0.16.0; loops `_run_matrix_export_step` over `[(spec, src, env)]` for a cell,
  row or column — manifest-free, `workers=N` ⇒ fast; replaced the single-cell `MatrixExportWorker`),
  `MatrixTsnConsolidateWorker`.
- **The matrix job queue (v0.16.0):** matrix actions ENQUEUE Jobs instead of claiming the gate; the
  queue runs one at a time + auto-advances (see [gui.md](gui.md) for the gate/race details). Bridge
  (`gui_api`): `matrix_info` / `set_matrix_baseline` / `set_matrix_report` / `set_matrix_env` /
  `set_matrix_row_mode` / `set_all_matrix_modes` / `set_matrix_tsn_file` / `pick_matrix_tsn_file` /
  `consolidate_matrix_tsn` / `refresh_cell_export` / **`refresh_row_export`** / **`refresh_column_export`** /
  `refresh_cell_comparison` / `recompute_matrix` / `open_cell_comparison` / `open_comparisons_folder` /
  **`set_matrix_fast`** / **`matrix_queue_remove|move|clear`** / **`matrix_stop_all`**.
- **Locked by** `build/check_matrix.py` (enumeration, mtime staleness, stable paths, real env
  orchestration with a planted diff), `build/check_matrix_tsn.py` (mode registry, TSN source detection,
  greyed cells, scoped rebuilds, build guards) and `build/check_matrix_bridge.py` (every bridge method,
  the **queue** — enqueue/auto-advance/reorder/remove/clear/stop-all/no-work-drop/auth-clear/fast — and
  the "a cell export leaves a paused batch intact" invariant), plus
  `build/check_matrix_ownership.py` for dual-lease/link/replacement/evidence routing. **Owed on the work PC:** a LIVE per-cell
  export, queue auto-advance + fast mode under real exports, a full baseline recompute, and the live HL
  TSN / PDF-vs-Excel comparisons over a real store (the underlying compare adapters are already
  golden-locked; the consolidate→compare glue is what's owed).

### 12b. The Compare-tab "vs TSN Matrix" (`scripts/day_matrix.py`, v0.16.0; generalized v0.16.1)

> **0.17.0 plug-in (GENERALIZED):** the matrix lists EVERY report and the dispatch is now
> report-agnostic. To light a report up, the ONLY required step is adding it to
> **`matrix.tsn_comparator_for(row_key)`** (and, for a FLAT report, its consolidator to
> `reports._CONSOLIDATOR_BY_SUBDIR`) — `tsn_supported()` then flips it on in BOTH matrices
> automatically (`_row_modes` + `day_matrix._day_rows` + `available_days` all gate on it).
> `day_matrix.TSN_SUBDIR` is GONE → per-row `tsn_subdir`; `consolidate_and_compare_tsn` is
> keyed on `(row_key, subdir)` and consolidates via `reports.consolidator_for_subdir`. **Live
> today: **all 12 comparable report editions**. Each PDF row shares its family's TSN dataset key
> with its Excel sibling; nothing is greyed.

A **second, manual** matrix under the **Compare** tab — a sibling of the Everything matrix but
day-keyed instead of env-keyed: **rows = report types, columns = exported days you add, each cell =
(report, day) vs TSN**. ONE data source for the whole matrix (default `ssor-prod`); **no
cross-environment, no live re-export** (it compares specific historical exports). **All 12
comparable report editions are live**; nothing is greyed. (Highway Summary joined the CROSS-ENV matrix in v0.37.0 and gained its vs-TSN comparator in v0.37.0, so its cells are live too. It is not a PDF-vs-Excel matrix
row.) Like `matrix.py`, it NEVER edits the manual compare code — it only orchestrates.

- **Shared engine:** `day_matrix.build_day_cell` delegates to `matrix.consolidate_and_compare_tsn`
  (the same path `build_comparison`'s tsn branch uses, now keyed on `(row_key, subdir)`) over the
  day's run folder `output/<run>/<subdir>/` — the folder `paths.day_source_dir` picks for the TSMIS site the
  source points at now (v0.49.0: that site's own `<date> <src-env> <host>-site` folder, else one from before
  the site was recorded; never another site's). The TSN dataset resolves per row's `tsn_subdir`
  via `matrix.tsn_source` → `tsn_library.resolve`. Automatic mode uses the canonical library and
  legacy `<batch_dest>/_tsn_input/<subdir>/` fallbacks. A `settings.matrix_tsn_files` pick is a
  versioned explicit selection: a missing, replaced, or legacy path-only pick blocks the cell until
  it is re-picked or cleared; it never silently falls through to another dataset — with ONE narrow
  exception (field fix 2026-07-22): a pick whose file is GONE and whose path provably named the
  app's OWN generated consolidated workbook in a previous install (`…/_tsn_input/<report>/<the
  canonical consolidated filename>` or `…/tsn_library/<report>/consolidated/<name>`) resolves to
  the current canonical library, the picker shows "(old pick ignored)" + the old path, and Clear
  makes it permanent (`tsn_library._heal_stale_app_owned`; resolve stays side-effect-free — the
  persisted record is never rewritten on a read). A file that still EXISTS, a foreign path, or a
  changed/unreadable pick keeps failing closed exactly as before
  (`check_matrix_tsn.test_stale_app_owned_selection_heals`). The
  by-day matrix shows a PER-ROW TSN picker (named by its report, like the Everything matrix);
  each cell resolves its own report's TSN.
- **Store:** `output/comparisons/tsn-by-day/<run>/<row>_vs_tsn <run>.xlsx`, `<run>` the column's run-folder
  name (`paths.day_run_label`, site tag included since v0.49.0; stable per cell); typed truth is read from the strict generation and cached in that tree's `_state/_results.json`
  under output identity `tsn-by-day`, generation ID, mtime, and input fingerprint. Snapshot
  (`day_matrix_snapshot`) is offline/read-only rather than pure-stat; missing or mismatched trust
  data is stale. `cells_to_rebuild(scope, row=, date=)` skips greyed rows + missing sides.
- **One queue, both matrices:** day compare Jobs carry `which:"day"` and route to
  `DayMatrixCompareWorker` (mirrors `MatrixCompareWorker`); they share the Everything matrix's queue,
  gate, Cancel and queue panel. Bridge: `day_matrix_info` / `set_day_matrix_source` /
  `add_day_matrix_day` / `remove_day_matrix_day` / `set_day_matrix_report` / **`set_day_matrix_formulas`** /
  `build_day_cell` / `rebuild_day_matrix` / `open_day_cell_comparison` / `open_day_comparisons_folder`.
  Settings (all persist across sessions): `day_matrix_source` / `day_matrix_days` / `day_matrix_hidden` /
  **`day_matrix_formulas`** (its OWN live-formulas toggle, independent of the Everything matrix's
  `matrix_formulas`; the TSN file reuses `matrix_tsn_files`).
- **Large-report formulas-twin cap (v0.18.2):** even with a formulas toggle ON, both matrices
  SKIP the live-formulas twin for very large comparisons — over `matrix._FORMULAS_TWIN_MAX_ROWS`
  (12,000) Comparison rows, e.g. Intersection Detail's ~17k. The twin there is millions of live
  formulas and minutes of work on top of the values workbook, which already holds every value. The
  skip is announced (events log + file log) and applies only to the bulk matrix paths (all three
  funnel through `matrix._try_formulas`, which probes the just-written values workbook via
  `_comparison_row_count`); the manual Compare tab still honors its checkboxes, so a single
  explicitly-requested live-formulas comparison is never dropped.
- **Full-width + own config corner (v0.16.x):** selecting the sub-tab calls `applyMatrixWide()` so the
  by-day matrix fills the screen like the Everything matrix; its corner controls (queue, add-day,
  live-formulas, report toggles) live in a mirrored corner `#dayMatrixConfig` (shown via
  `body.matrix-wide.mw-day`), keeping the grid area lean — the per-report TSN pickers sit in the
  row headers (v0.17.0), not the corner. See [gui.md](gui.md).
- **The add-day picker tags each day with what it holds (2026-09-02):** `available_day_reports(source)`
  (here, in `baseline_matrix` and in `pdf_excel_matrix`) returns `{date: [short code, …]}` over the one
  shared walk `artifact_store.exported_subdirs_by_day` — the same real-export-file test as
  `available_days`, so the two readers agree day for day — and the snapshot carries it as
  `available_day_reports`. The picker renders `2026-08-31 · HL HSL RD`; the PDF-vs-Excel variant
  marks a one-edition family `HL:xlsx`. Locked by the three matrix checks' pins.
- **Boundary guard:** `build_day_cell` rejects any `date`/`source` whose combined folder name doesn't
  parse as a real run folder, so neither can traverse out of `output/`.
- **Locked by** `build/check_day_matrix.py` (rows/sources, available-day detection, snapshot + greyed
  cells, scoped rebuild list, build guards, and the gui_api bridge incl. the shared queue). **Owed on
  the work PC:** building two real days vs TSN end-to-end.

### 12c. The Compare-tab "vs Baseline Matrix" (`scripts/baseline_matrix.py`, v0.26.0)

A **third** matrix, a sibling of the vs TSN Matrix with the same day-column mechanics but a
different other side: **rows = the 12 report types, columns = exported days you add, each cell =
(report, day) vs a picked BASELINE copy of the SAME report** — an earlier day's run folder, or the
Export-Everything store (`<batch_dest>/<source>/`) for the same source. It answers "did this report
change since an earlier pull?" — same source, same report, same FORMAT by construction (each row's
`compare_env` adapter reads the report's own subdir on both sides: Excel rows read the Excel
per-route files, PDF rows parse the PDF exports), so an Excel edition can never be diffed against a
PDF baseline.

- **Engine: `compare_folders`, matrix-ified.** No consolidation and NO TSN dataset — each cell is
  `adapter.compare_folders(<day run folder>, <baseline dir>, …, mode="values",
  labels=("<SRC-ENV> <date>", "<SRC-ENV> <bl-date>|(store)"))`, the classic Compare tab's "export
  folders" path (per-route files read straight from both folders), committed atomically by that
  public adapter's `artifact_store.commit_workbook` transaction. The additive
  `labels=` override on `EnvCompare.compare_folders` (v0.26.0; default None = derived labels,
  regression-locked by `check_compare_env_sidelabel`) exists because the store's folder shape
  derives a side label confusingly close to the run-folder one.
- **Baseline identity:** `"day:<date>"` or `"store"` (`parse_baseline`); the picker
  (`baseline_options`) lists the store + every exported day **with how many of the 22 reports each
  holds** — the "which days have an old copy" answer per option; the grid's per-cell
  `missing_side: "baseline"` state answers it per report. The baseline's own day column renders
  `is_baseline` (skipped by `cells_to_rebuild`; building it is rejected).
- **Store:** `output/comparisons/baseline-by-day/<run>/<row>_vs_<token> <run>.xlsx` (`<run>` the day
  column's run-folder name, TSMIS site tag included since v0.49.0) — the
  baseline token (`store` / the baseline date) is PART of the name, so each baseline's comparisons
  are distinct artifacts and switching baselines never clobbers the other's. Strict typed truth is
  cached in that tree's `_state/_results.json` under `"<run>|<row>|<baseline-id>"`, with output
  identity `baseline-by-day`, generation ID, mtime, and the **two-folder input fingerprint**
  (`fp_folders=(day, baseline)`). BOTH sides are multi-file folders, so a route deleted on either
  one reads the cell stale; missing or untrusted generation/cache data is stale too.
- **One queue, all three matrices:** baseline compare Jobs carry `which:"baseline"` and route to
  `BaselineMatrixCompareWorker` (compare-only mirror of `DayMatrixCompareWorker`). Bridge:
  `baseline_matrix_info` / `set_baseline_matrix_source` / `set_baseline_matrix_baseline` /
  `add_/remove_baseline_matrix_day` / `set_baseline_matrix_report` / `set_baseline_matrix_row_order` /
  `set_baseline_matrix_formulas` / `build_baseline_matrix_cell` / `rebuild_baseline_matrix` /
  `open_baseline_cell_comparison` / `open_baseline_comparisons_folder`. Settings:
  `baseline_matrix_source/days/baseline/hidden/row_order/formulas` (all its OWN, incl. the
  live-formulas toggle; the `set_baseline_matrix_baseline` endpoint validates the id against the
  CURRENT picker options so a stale/hand-edited id can't aim at a non-existent folder).
- **UI:** the "vs Baseline Matrix" sub-tab under Compare (appended beside "vs TSN Matrix");
  full-width via `body.matrix-wide.mw-bl` with its own corner `#baselineMatrixConfig` (queue,
  add-day, live-formulas, report toggles); Source + Baseline selects live in the section head.
  Compare-only: no export actions, no TSN pickers, no consolidated badges, no evidence cameras.
- **Boundary guards:** `build_baseline_cell` rejects a `date`/`source` that doesn't parse as a real
  run folder AND a baseline id that doesn't parse / points at the cell's own day; the id's date
  shape is regex-pinned so a hand-edited settings file can't traverse out of `output/`.
- **Locked by** `build/check_baseline_matrix.py` (identity parsing, picker options, snapshot states
  incl. `is_baseline` + the two-folder fingerprint staleness, scoped rebuilds, guard paths, **one
  REAL `compare_folders` build per baseline kind** — side labels + counts verified off the produced
  workbook — and the gui_api bridge incl. the shared queue). **Owed on the work PC:** two real days
  vs a real baseline end-to-end.

### 12d. The ArcGIS-tab "Reports vs ArcGIS" matrix (`scripts/arcgis_matrix.py`, 2026-09-02; editions + rename v0.47.0)

The **fifth** matrix — the other four live under Compare and Everything. Called
*Reports vs layers* until v0.47.0. **Rows = every EXPORT EDITION of every report in the
`arcgis_reports` registry** — the Excel export and the print (PDF) edition are separate
rows (`arcgis_reports.editions()`, derived from `report_catalog.EXPORT`: a print
edition's key is its family's plus `_pdf`, Ramp Summary's Excel sibling `_excel`; the
report's own key leads), in the site's report order, the reports still waiting on a
build listed greyed with the reason, and the three Clean Road files (owner decision
2026-09-02; comparable since v0.50.0, §9n). **Columns = exported days you add; each cell = that day's export of the
row's edition, consolidated from its run folder through the shared
`matrix._ensure_consolidated`, vs the report's ONE ArcGIS build.** Both sides are TSMIS,
so they should agree. Until v0.47.0 a row was a report and its cell read whichever
edition a day had (Excel preferred), so a day with both compared only the Excel; now
both editions compare against the same build — the shape the owner set on 2026-10-05
("all the ArcGIS builds will be Excel; both PDF and Excel exports compare with that one
version"). An edition is comparable when its report has a build and a comparator AND
the app consolidates that edition (both editions consolidate to the same shape — each
report's PDF-vs-Excel self-check proves it — so one comparator per report serves both).

- **One build per report, refreshed in place** (owner decisions 2026-09-02 /
  2026-10-05). The builds live on the **ArcGIS ▸ ArcGIS reports** tab (v0.47.0): every
  row of a report — both editions, every day — compares against `arcgis_side(report)`,
  the newest (and only) build of that report, so nothing on the matrix picks or builds
  it (`build_mod.OUT_PATH`; HD and ID under `output/arcgis_reports/`, Clean Road
  Highway under `output/arcgis_cleanroad/`). `build_report(report)` builds it — gating
  on the report's OWN `REQUIRED_LAYERS`, with the as-of defaulting to the OLDEST export
  date among those layers (`arcgis_layers.consistent_asof`; v0.46.0 — a partly
  refreshed library records each layer's own export time) and never the TSN extract's —
  and the build stamps the drop it came from into its marker sheet and sidecar
  (`layer_drop: {fingerprint, exported}` under the module's `SIDECAR_KEY`). The tab's
  refresh is ONE `kind:"arcgis_build"` job over several reports (`rows`), and a refresh
  that did not land (failed / cancelled) is recorded per report in the shared attempts
  overlay under `output/arcgis_reports/_state/` (`record_build_attempt`; a refresh
  that lands clears it) so the tab can say why.
- **Rebuilding a past date from newer layers is close, not exact.** The as-of
  reconstruction reads each layer's LRS dates, but the server edits its own history:
  between the 2026-08-19 and 2026-10-05 drops it removed retired rows from the SHS
  layers and 5,560 blank intersections created in one load on 2026-07-24, and some
  edits were back-dated. CA HIGHWAYS as of 2026-08-17 built from the two drops agrees
  on 57,047 of 57,747 rows; the rest differ on 17 routes — mostly median values (type,
  width, barrier, effective date) edited after 8/19 but dated earlier — and the newer
  drop yields 88 more rows (route 125 alone +51). A same-date comparison is best made
  from layers exported that day.
- **The drop's identity** (`arcgis_layers.drop_info`): a content fingerprint over the
  `.xlsx` files in `arcgis_layers/` (names + `artifact_store.content_digest`, memoized
  per file in process — the 350 MB drop hashes once per session; since v0.46.0 the
  README, the app's `_refresh/` and `_previous/` folders and in-flight temps never
  count, so the fingerprint changed shape once and every build read stale once) plus
  the export date: the OLDEST layer's *Exported At* when the manifest records it (the
  in-app refresh writes it per layer; `mixed`/`newest_at` say when layers span days), a
  manual manifest's own `created` timestamp (openpyxl stamps it in UTC; shown as the
  local date) otherwise, and the newest file date as the last fallback, saying so.
- **`build_state` / `library_snapshot` / `reports_snapshot`**: per REPORT — available
  (a build module exists), built, trusted (the outcome sidecar is current),
  `comparable_now` (trusted AND `outcome.comparable`), the as-of, the record count, the
  layers it reads, its editions (with whether each compares), the last refresh that did
  not land, and `drop_current` (the recorded fingerprint equals the staged drop's). A
  build from another drop reads `stale` (`drop_changed`) — *built from older layers —
  refresh it* — but stays comparable; a build with no trusted outcome record is not
  comparable and its rows' cells read *needs ArcGIS*. The matrix snapshot carries
  `row_family` (which report's build each row compares against) beside the library.
- **Cell state** rides the shared `matrix._cmp_state` with two sources: `layers` (the
  report's ArcGIS build — present only when comparable_now, its mtime, and its content
  identity via `artifact_store.content_digest`) and `export` (the day's folder of the
  row's edition, fingerprinted like every other matrix). A refreshed build therefore
  reads every cell of that report stale, both editions (`layers_newer` /
  `source_identity_changed`); `missing_side` gains the value **`layers`** ("needs
  ArcGIS"), and a row the lane cannot compare yet renders `supported: False` with its
  `why`. (The source keeps its pre-rename name so the caches recorded before v0.47.0
  still match.)
- **Store:** `output/comparisons/arcgis-by-day/<run>/<row>_vs_ArcGIS <run>.xlsx` (`<run>` the
  day column's run-folder name, TSMIS site tag included since v0.49.0; the row is the edition
  key). Until v0.55.0 the file was `<row>_vs_layers <run>.xlsx`: a cell built under that
  name still shows and opens it (`built_out_path`) until it is rebuilt, and the rebuild
  removes the old-name file and its formulas / lite copies (`_retire_legacy_name`). Counts cached in that tree's `_state/_results.json`
  (identity `arcgis-by-day`, per-cell input fingerprint, generation id, producer
  versions, and `source_identities.layers`), the attempts overlay beside it.
- **One queue, five matrices:** compare Jobs carry `which:"arcgis"` →
  `ArcgisMatrixCompareWorker`; a report refresh is ONE `kind:"arcgis_build"` Job (its
  `rows` and `asof` on the job) → `ArcgisReportBuildWorker` (`gui_worker_arcgis.py`), so
  builds line up with the comparisons that read them and are cancellable the same way.
  Bridge: `arcgis_reports_info` / `refresh_arcgis_reports` / `build_arcgis_report` (one
  report; a matrix row's edition key maps to its report) / `open_arcgis_report` /
  `open_arcgis_reports_folder` for the reports tab, and `arcgis_matrix_info` /
  `set_arcgis_matrix_source` / `add_/remove_arcgis_matrix_day` /
  `set_arcgis_matrix_report` / `set_arcgis_matrix_row_order` /
  `set_arcgis_matrix_day_order` / `set_arcgis_matrix_formulas` /
  `build_arcgis_matrix_cell` / `rebuild_arcgis_matrix` / `open_arcgis_cell_comparison` /
  `open_arcgis_comparisons_folder` for the matrix. Settings:
  `arcgis_matrix_source/days/hidden/row_order/formulas` — edition keys; a report's own
  key is still its established row, so lists saved before v0.47.0 keep applying. The
  single-report card that preceded the matrix (`arcgis_report_status` /
  `start_arcgis_report_build` / `start_arcgis_report_compare`) is gone.
- **Vintage** is still the first thing to read: the build is as-of the drop's export
  date, the column is an export day, and across a gap the comparison measures network
  change on top of any real difference. The Notes state both dates; nothing blocks on it.
- **Locked by** `build/check_arcgis_matrix.py` (the edition rows — both editions, the
  report's own key first, an unconsolidated edition of a comparable report saying so —
  the drop identity on a synthetic library incl. the fingerprint changing with a layer's
  bytes, the build states incl. the last-attempt record, the needs-ArcGIS / needs-export
  / buildable / stale cell states for both editions, the scoped rebuild list,
  `build_cell` end to end over the shared primitives with a stub comparator for the
  Excel AND the PDF edition against the same build — cache record, identity, the cell
  reading stale after a rebuilt build, zero evidence artifacts — `build_report`'s guards
  + as-of default, and the reports endpoints + the multi-report worker).

### 12e. The ArcGIS-tab "Three-way" matrix (`scripts/three_way_matrix.py`, v0.51.0)

The **sixth** matrix, on the ArcGIS tab between Reports vs ArcGIS and Clean Road vs TSN.
**Rows = every consolidated export edition of a report with a three-way adapter**
(`compare_clean_road_three_way.REPORTS` — the six Clean Road editions), **columns = exported
days**, **each cell = that day's export vs the report's TSN dataset vs its ArcGIS build**
(§9o). Every side is the one the two-sided matrices already use: the TSN dataset is the
by-day vs-TSN matrix's (`matrix.tsn_source`, healed by `tsn_library.ensure_current` before a
build, the user's `matrix_tsn_files` pick honoured), the ArcGIS build is
`arcgis_matrix.arcgis_side(family)`, and the export consolidates through the shared
`matrix._ensure_consolidated`.

- **Cell state** rides the shared `matrix._staleness` with three sources — `export` (the
  day's folder, fingerprinted), `tsn` (its identity token, required) and `layers` (the
  build's content identity) — so a moved export, a rebuilt TSN library or a refreshed
  ArcGIS build reads the cell stale. The COUNTS never come from the cache: `cell_state`
  reads them from the workbook's own sidecar (`three_way.read_counts`), and a built
  workbook without a trusted sidecar reads `outcome_missing`. Several missing sides are all
  named (`missing_sides`); `missing_side` is the first, in export / tsn / layers order.
- **The cell** headlines **report ≠** (TSN = ArcGIS ≠ TSMIS) and colours by report findings —
  report-differs cells plus records missing from the report — green at zero, amber below
  `MX_HI`, red above; the sub-line adds `missing`, `expected` (TSN differs) and `ArcGIS ≠`;
  the tooltip carries every class and the record counts.
- **Store:** `output/comparisons/three-way-by-day/<run>/<row>_three_way <run>.xlsx`, the
  freshness cache in `_state/_results.json` (identity `three-way-by-day`: built-at mtime,
  completion, input fingerprint, `source_identities` {tsn, layers}, producer version) and the
  attempts overlay beside it.
- **Queue:** compare Jobs carry `which:"three_way"` → `ThreeWayMatrixCompareWorker`.
  Bridge (`gui_three_way_api`): `three_way_matrix_info`, `set_three_way_matrix_source`,
  `add_/remove_three_way_matrix_day`, `set_three_way_matrix_report`,
  `set_three_way_matrix_row_order`, `set_three_way_matrix_day_order`,
  `build_three_way_matrix_cell`, `rebuild_three_way_matrix`,
  `open_three_way_cell_comparison`, `open_three_way_comparisons_folder`. Settings:
  `three_way_matrix_source/days/hidden/row_order`. Values workbooks only, so no formulas
  toggle.
- **Locked by** `build/check_three_way.py::test_matrix` (the six rows, the missing-side
  states, `build_cell` through the real consolidation and comparison, a fresh cell with the
  published counts, staleness on a moved TSN token / a refreshed build / a new export route,
  the scoped rebuild list, the refusal of an edition not exported that day).

### 12f. The Compare-tab "Three Days" matrix (`scripts/three_day_matrix.py`, v0.52.0)

The **seventh** matrix, on the Compare tab after PDF vs Excel. **Rows = the report
editions whose three-day comparison has been held against their two-day comparison on
real exports** (`ROW_KEYS` — the six Clean Road editions; the engine reads any flat
cross-environment adapter, and a report joins the list once it has had the §9p pass),
**columns = the sets of three exported days the user adds**, **each cell = that
report's three exports classified by `three_day`** (§9p). Each day loads through the
row's own `compare_env` adapter from its run folder (`day_source_dir`), so there is no
consolidation, no TSN dataset and no baseline to pick.

- **A set** is three different real dates, oldest first: `make_set` sorts any three,
  `set_id` is `<d1>_<d2>_<d3>`, `parse_set` refuses anything else, and `clean_sets`
  keeps the saved list valid and in date order.
- **Cell state** rides the shared `matrix._staleness` with three sources (`day1`,
  `day2`, `day3`: each day's export folder) and one fingerprint over the three folders,
  so a route added to, removed from or re-exported on ANY of the three days reads the
  cell stale. It is stricter than the shared reader in one place: a built workbook
  whose results-cache record is gone or is another build's reads
  `cache_missing_or_mismatched`, never fresh. The counts come only from the workbook's
  sidecar (`three_day.read_counts`); `missing_days` names the days with no export.
- **Store:** `output/comparisons/three-days/<d3>/<row>_three_days <d1> <d2> <d3>
  <source>.xlsx`, filed under the newest day. The name carries all three days and the
  matrix source in its explicit site form (`ssor-prod dev-site`), so two sets sharing a
  newest day never overwrite each other, and neither do the same days read as two
  sources (which a folder from before the site was recorded can serve to both). The
  folder is the bare date to keep the path short: the sidecar beside the workbook is
  the longest path a cell writes, and it is no longer than the Three-way matrix's. The
  freshness cache is `_state/_results.json` (identity `three-days`: built-at mtime,
  completion, input fingerprint, producer version), keyed
  `<d1>|<d2>|<d3>|<source>|<row>`, with the attempts overlay beside it. The grid, Add
  and Build all read ONE source (`GuiThreeDayMixin._three_day_source`: the saved one
  while it is still offered, else the default), and `build_cell` takes a source in
  either form and refuses anything that is not one.
- **Queue:** compare Jobs carry `which:"three_day"` (their `env` is the set id) →
  `ThreeDayMatrixCompareWorker`. Bridge (`gui_three_day_api`):
  `three_day_matrix_info`, `set_three_day_matrix_source`,
  `add_/remove_three_day_matrix_set`, `set_three_day_matrix_report`,
  `set_three_day_matrix_row_order`, `build_three_day_matrix_cell`,
  `rebuild_three_day_matrix`, `open_three_day_cell_comparison`,
  `open_three_day_comparisons_folder`, `set_three_day_matrix_formulas`. Settings:
  `three_day_matrix_source/sets/hidden/row_order/formulas`. A Highway cell takes
  about two minutes.
- **The live-formulas option** is the matrix's own (`three_day_matrix_formulas`,
  default off), like every matrix's. With it on, `build_cell(..., also_formulas=True)`
  also writes `… (formulas).xlsx` beside the cell's workbook (§9p), about two more
  minutes on Highway; a build without it removes a copy left from an earlier build.
  The option applies to the cells built from then on, and a cell's freshness is read
  from the values workbook alone, as on the other matrices. Unlike their copy it is not
  capped at 12,000 rows (`matrix._FORMULAS_TWIN_MAX_ROWS`, which leaves every Clean
  Road report without one): filled-down formulas keep the statewide Highway copy to
  53 MB.
- **Locked by** `build/check_three_day.py` (the rows, the set helpers, the buildable
  and missing-day states, `build_cell` into the store, the published counts, staleness
  for each of the three days, a deleted route, a lost cache and a rewritten workbook,
  the scoped rebuild list, the refusals, the two-source and bare-source cases, the
  sidecar path's length; the bridge's set validation, source fallback, queued job and
  dispatch; the worker run to completion and cancelled).

## 13. Visual evidence (`scripts/visual_evidence.py` + the per-report adapters, v0.21.0; Intersection Detail joined in v0.22.0, Highway Log in v0.24.0, Highway Sequence in v0.25.0, Ramp Detail in v0.26.0; the exact-source rebuild + the cross-environment lane in RB-4/HF-05+HF-10)

The manual "screenshot the cell in both sources and circle it" workflow, automated, as a
**decoration of a finished comparison** — it never changes the comparison's
status/completion/counts, and any evidence failure only logs + adds a summary note.

**The print-crop rule (owner amendment 2026-08-05, superseding the
PCOA-FINAL-004 workbook-panel remedy):** evidence is an INDEPENDENT spot check
— a human holds the actual prints against the comparison sheet — so both sides
of every evidence image are highlighted CROPS of source prints, and evidence
exists ONLY for the `_pdf`-edition report families (`capable()` names exactly
`highway_detail_pdf` / `highway_log_pdf` / `highway_sequence_pdf` /
`intersection_detail_pdf` / `ramp_detail_pdf` — **Highway Detail (PDF) JOINED in
v0.37.0**, when the vendor's official release lifted the pre-release freeze the
registry was waiting on, and gained its `env_*` hooks in **v0.38.3**, so all
five families now carry BOTH lanes). On a vs-TSN cell the TSMIS side crops the per-route PDF export the
compared consolidated workbook was built from and the TSN side crops the TSN
library print; each crop's value is read back through the adapter's LOCKSTEP
walk, and a print that DISAGREES with the compared value renders WITH a
disclosure note (image note line + the Summary's Note column), never a silent
drop — disagreement is the parser-bug signal the spot check exists to catch.
The TSMIS-vs-TSMIS PDF-vs-PDF cells (`FLAVOR_ENV`, HF-10 as amended — Ramp
Summary's cell was removed by the report-type rule) crop both folders' own
per-route prints, the folders resolved from the comparison's own
`.provenance.json`, never a caller's guess. **`FLAVOR_ENV` is one lane serving
TWO matrices** (v0.38.3): the Everything matrix picks its two folders by
ENVIRONMENT, the vs-Baseline matrix picks them by exported DAY, and the
generator cannot tell the difference — it reads two recorded folder-kind inputs
with their per-file censuses and crops the prints they name. Nothing in the
render is environment-specific, which is why the vs-Baseline lane needed no new
evidence engine, only `baseline_matrix.build_baseline_cell(evidence=)` and its
camera `run_baseline_evidence_only`. Everything else REFUSES at the
engine boundary: the Excel rows' vs-TSN cells and every PDF-vs-Excel self cell
produce no artifact of any kind (`FLAVOR_SELF` is not in `FLAVORS`;
`self_capable()` is always False), and the workbook-panel renderer
(`_workbook_side`/`_excel_strip`) stays in code, reachable from nothing.
`generate` still binds the COMPARISON first: the compared workbooks digest
against the recorded per-side sha256 (vs-TSN) or the run folders against the
recorded census (env); a pair that cannot bind retires any prior evidence set
and raises `EvidenceSourceBindingError` with NOTHING published — no workbook,
no images, no manifest. The manifest read set lists the prints actually read
(plus the two compared workbooks on the vs-TSN lane), the Summary declares the
print folders beside the compared selections, and a target with no cell
rectangle inside the record's own printed lines REFUSES instead of guessing
(PCOA-FINAL-005 — `_box_within_record`, both axes, engine-enforced on every
print lane).
Four live adapters over the shared engine — `evidence_intersection_detail` and
`evidence_ramp_detail` (each ONE statewide TSN print), `evidence_highway_log`
and `evidence_highway_sequence` (district TSN prints, with the per-print
routing — below) — plus two dormant ones kept per the ruling:
`evidence_highway_detail` (the reserved fifth family) and
`evidence_ramp_summary` (env-only, unregistered).
The HD-specific bullets below apply to the others analogously; the ID/HL/HSL/RD
differences are called out inline. **Ramp Detail's wrinkle is DUAL-ROW discipline**
(v0.26.0): its two rows ride DIFFERENT compared sets — the PDF row's comparison
compares the print-only On/Off + Ramp Type columns the Excel export lacks — so
`erd.load_sides` detects which consolidated workbook it was handed (the
PDF-consolidated carries the "On/Off" header) and `enumerate_diffs` only samples the
columns THAT row's comparison counts (pinned in `check_visual_evidence`).

**Clean Road Highway (PDF) is on the env lane only** (`evidence_clean_highway`,
2026-12-11). Its vs-TSN side is the CA HIGHWAYS Excel extract, which has no print to
crop, so `capable()` leaves it out; `_ENV_ADAPTER_MODULES` carries it, which covers the
vs-Baseline matrix's day-against-day cells and the Everything matrix's
between-environment cells. The vs-TSN pages list it under *No evidence*
(`gui_api._evidence_view`'s `env_only`) and show no camera badge for it. The print is one
52-column table scaled to the sheet (1.4–3.1 pt text), so a page-width strip is
unreadable. The adapter therefore adds `env_zoom(rec, field)`, a CLOSE-UP plan that the
engine validates (`_zoom_plan_problem`: the red box inside exactly one window and the
record inside the rendered rows; windows left to right with a gap between them; scale
and pixel bounds) and renders region by region with pypdfium2 (`_zoom_strip`, about
22 px to the em). The close-up holds:

- the column labels;
- the record's line with the lines above and below it;
- the location columns (county through PM suffix), so a reader can see which row is
  boxed;
- the compared cell's neighbours.

A light gray band with a dashed line marks every place the close-up skips part of the
page, and the legend says so. The site has printed a landmark list 190 characters long
(route 5's Yolo record, 2026-11-03), and the image title names both compared values in
full. A title block wider than its panels therefore widens the picture only up to
`_TITLE_WRAP_W` (1,900 px), then wraps at its spaces (`_header_layout`). Nothing is cut,
and a block that fits lays out exactly as before. This holds for every report's images,
though only a value that long reaches it. Locating rides
`clean_road_print.read_print(geometry=True)`, the conversion's own walk, which now also
returns each record's page, line and cell extents. A record's key is the env
comparison's own (`CLEAN_HIGHWAY_PDF._schema` → `published_key_text`), and the route is
the one the cover confirms (CMP-AUD-049). Locked by `build/check_evidence_clean_highway.py`
(real Chromium prints of two synthetic days at the site's scales, and the vs-Baseline
cell built through `build_baseline_cell`).

- **What it produces**, next to the comparison workbook (the `(formulas).xlsx` sibling family):
  `<comparison> (evidence).xlsx` (a Summary sheet + BOTH image layouts embedded, each on its
  own tab — "Evidence (stacked)" for reading, "Evidence (side-by-side)" for pasting; v0.22.1,
  previously stacked-only) and `<comparison> (evidence images)/` with the same examples as
  loose files in both layouts (`*_stacked.png`, `*_pair.png`). Keep-last-good: the images
  render into a temp folder and swap in only after the workbook wrote; a locked-open previous
  set diverts to `.new` with a note instead of failing.
- **Each strip is a FULL-WIDTH page band** (`_crop_window`, v0.26.0): the engine crops the
  record's band (± the vertical context, stretched over the red cell box) across the page's
  whole width. It previously cropped to the adapter's `xspan` — the record's own word extent —
  which CLIPPED whatever printed beyond it: a blank cell's red box (drawn where the value
  WOULD print, e.g. an HSL blank-Description diff) and the neighbor rows' longer text both
  fell outside the image. The gray record box still uses `xspan`; only the crop widened.
  Pinned in `check_visual_evidence`; re-verified on 99 regenerated examples (HSL Excel/PDF +
  RD Excel/PDF — both page orientations, district + statewide TSN prints).
- **Quote-characters clarifier** (`_quote_note`, v0.26.1): when a sampled pair's two values differ
  ONLY in quote characters (`''` doubled apostrophes vs `"` a quotation mark vs `'`), they
  print near-identically and the pair header reads as a false positive. The header gains a
  third, dark-red line naming both sides' characters in words ("TSMIS prints '' (two
  apostrophes) where TSN prints \" (a quotation mark)"), and the workbook caption carries the
  same note — the difference is REAL (the systems store different characters); the tool now
  says so instead of looking broken. Censused trigger: Intersection Detail KER 046 @ 50.904,
  the single statewide instance (both systems otherwise share the `''X''` convention — TSN 62
  rows / TSMIS 61, near-identical contexts). Every other pair renders without the line. Pinned
  in `check_visual_evidence`; the ID Notes sheet documents that quotes compare literally.
- **The differences come from the PUBLISHED comparison** (v0.28.0, CMP-AUD-208/209/108).
  `published_comparison.read()` opens the committed VALUES workbook and decodes its own cells:
  the hidden versioned `__CMP_E1_STATE_V1_C###_P####_P####` chunks (one `E`/`D`/`N`/`U` per
  displayed column, in display order), the anchored `Status`/`Diffs` pair located by unique
  exact label, and the injective `__CMP_E2_KEY_V1_TOKEN`. It authenticates before reporting —
  mask length, `Diffs` == the row's own `D` count, matched rows carry no `U`, one-sided rows are
  all-`U` with no `Diffs`, unique tokens, contiguous single-version chunks — and REFUSES rather
  than guessing (`PublishedComparisonError`; the caller treats it as a skipped decoration). State
  is read from the masks only; the visible ` ≠ ` separator is never scanned.
  - The adapters' `enumerate_diffs` is now a **proposer**, not the source of truth: it nominates
    rows that can be photographed, and `_reconcile` requires the published cell to agree — one
    row at that identity, state `D` at that column, published text equal to the engine's own
    composition — before any image is rendered. Refusals are counted by reason.
  - Rows are addressed with `compare_core.published_key_text`, which routes through `keys_for`'s
    own single-row derivation (`_row_key_token`), so a schema key normalizer (the Highway Log
    roadbed key) can never make evidence address a different row than the workbook did.
  - Each rendered item names `Comparison!<row> · occurrence N · state D` and BOTH persisted
    source rows, resolved through the row token against each side's literal "Key (helper)"
    column — Comparison's own hyperlinks carry no cached value in a values workbook and read as
    blank.
- **The Ledger sheet — the exhaustive accounting, built before any sample** (CMP-AUD-209).
  `PublishedComparison.ledger()` counts, per displayed column: counted differences split into
  unique-row (photographable) and repeated-key, context cells, identical cells and one-sided
  cells; plus the row universe, the matched/one-sided partition named per side, and the
  repeated-key group inventory. It is hash-bound (`digest()`), written to the evidence
  workbook's **Ledger** sheet with the reader version, and returned to the caller. A column with
  published differences but no renderable candidate gets a NAMED reason there — so a
  duplicate-only difference reads as "all N published difference(s) sit in repeated-key groups",
  never as "no differing columns" (CMP-AUD-108).
- **Sampling** happens strictly AFTER the ledger: for every differing column, up to N (user
  setting, 1–10, default 2) random example rows across random routes, keys restricted to
  UNIQUE-per-route on both sides so a highlight is THE row. Each run logs its sample seed.
- **The trust contract** (three independent agreements since v0.28.0): the value parsed back OUT
  of each PDF — normalized with the comparator's OWN projections — equals the value the
  comparison compared, AND the published cell says that cell is a counted difference, AND its
  published text equals the engine's composition of the two values. Under unchanged source
  files, each rendered pair therefore doubles as an end-to-end spot-check of the comparison at
  that cell. Failed candidates are skipped with a per-column reason (recorded in the workbook),
  e.g. the TSMIS PDF/Excel site-build skew or a TSN reference-date skew.
  - **Acceptance** is `build/check_evidence_oracle.py`: one raw corpus covering every class
    (identical, counted difference, context-only, both one-sided shapes, an equal- and an
    unequal-multiplicity duplicate group) runs through BOTH `build/phase3_independent_oracle.py`
    (stdlib only — it touches no product comparator, loader, normalizer, or workbook) and
    `compare_core.run_compare`, and the published workbook must agree cell for cell, column for
    column, class for class. The check proves it can detect disagreement (downgrading one `D`
    breaks it). Statewide on the HSL corpus the oracle recomputed 342,432 cell states with 0
    disagreements and all 439,356 published cells classified.
  - **Not claimed:** the loaders' per-field projections against the raw PDFs. That is the
    separately-tracked direct-source acceptance. The verified layer is comparison + publication
    (keying, pairing, equality, context, counting, classification, accounting).
- **Each side is drawn from the source THAT SIDE was read from** (CMP-AUD-210, 2026-07-22).
  `visual_evidence.tsmis_source_role(row_key)` is `pdf` for a `…_pdf` row and `excel` for the
  other. An **Excel** row is illustrated from the consolidated workbook it was compared from —
  `_excel_rows_at` addresses the row, and the compared column is resolved through the
  **comparator's own column resolution** (v0.32.0, the M2-D fix): each adapter's
  `excel_column_for(field, excel_header)` delegates to its loader's exact-header gate + value
  position table, because the compared labels are the COMPARISON's shared names while the
  workbook carries the SITE's labels — Intersection Detail compares `PM`/`PR`/`HG` where the
  workbook says `Post Mile`/`PP`/`H/G` (the old exact-label lookup silently dropped 26 of its 35
  columns' Excel-side evidence), and Ramp Detail's export labels sit shifted one RIGHT of the
  City Code/R/U/Description values (exact-label could box the neighbouring blank cell). A
  derived column with no single workbook cell (ID's Location-derived Route Suffix/District/
  County, RD's TSN-only context columns) refuses honestly; an adapter without the hook keeps
  the exact-label default. Verified per family against real 7.9/7.17 consolidated workbooks
  (26,320 sampled projected-value round-trips, 0 mismatches; HD's real leg stays
  vendor-blocked) and pinned by `build/check_evidence_excel_columns.py`.
  `_excel_strip` renders a boxed cell strip labelled `TSMIS (Excel) — <workbook> ·
  <sheet>!<cell>`. The cell renders only once its own workbook value, through the adapter's
  `project`, equals the compared value: the Excel counterpart of the PDF side's parse-back
  check. Before CMP-AUD-210, BOTH rows were drawn from the PDF edition and a candidate was
  dropped whenever that print disagreed — so a value the Excel export holds and the print does
  not could never be shown. `generate(flavor=…)` also serves the **PDF-vs-Excel self check**
  (`FLAVOR_SELF`): side A the print, side B the Excel cell, loaded through each adapter's
  `load_sides_self`, which delegates to the SELF comparator's own loader pair and schema.
  `enumerate_diffs` walks the SCHEMA's header, never a hardcoded copy — a self schema can carry
  a column the vs-TSN header lacks (Highway Sequence's `PM Suffix`) and a parallel list shifted
  every later field index. *Convenience gap:* the per-cell on-demand camera stays TSN-only; a
  self comparison gets evidence when it is built with the toggle on.
- **The set is ONE published generation** (CMP-AUD-098/106/109). `scripts/evidence_manifest.py`
  writes `<comparison folder>/_state/<comparison stem> (evidence).json`. The basename is
  deliberately the same length as the `.xlsx` sibling, and the `_state` component is included
  in the field MAX_PATH budget. It records the comparison's
  CONTENT digest + the published ledger digest, the **read set** (path/size/SHA-256), and a
  digest per published member. `describe()` returns
  absent / current / stale / incomplete / unreadable holding no in-memory state.
  - **Read-set snapshot:** the candidate PDFs and any compared workbook are COPIED into a
    private directory and the COPIES digested; every locate and render reads that copy. A
    start/end digest of a live file cannot see an A→B→A swap (digest A, parse B, restore A,
    check passes); reading a private copy means the swap never reaches the render. The
    commit-boundary check keeps the narrower job of proving the live sources still equal what
    was copied.
  - **Two-phase publication:** every canonical member is quarantined before anything replaces
    it, which makes the workbook commit undoable. If the image folder is separately locked the
    workbook is withdrawn to a `.new` sibling and the prior generation — workbook, images AND
    manifest — is restored whole, so the canonical set is never a new workbook beside old
    images and the restored manifest still describes the restored set exactly.
  - **No-artifact states are states:** `no_differences` and `no_examples` retire the prior set
    and record what the run found, so a restart, a rebuild with the toggle off, a torn set and
    "evidence never ran" are all distinguishable.
  - Gate: `build/check_evidence_manifest.py` + `build/check_evidence_source_role.py`.
- **Sources (post-RB-4):** vs-TSN and self flavors read ONLY the two compared
  workbooks — side A the consolidated edition the row compared (Excel or PDF
  edition, addressed through `excel_column_for` / `pdf_excel_column_for`),
  side B the normalized TSN workbook (`tsn_excel_column_for`/`tsn_project`) or
  the sibling consolidated edition on a self check. The manifest read set is
  exactly those two documents, named by their DURABLE selections from the
  comparison's provenance (a private TSN capture path never appears —
  PCOA-FINAL-003 discipline). The env flavor reads the needed per-route prints
  of BOTH run folders (snapshot buckets `side_a`/`side_b`; each rendered file
  must be a member of that side's recorded folder census). The TSN-library
  print folders (`tsn_library/<report>/pdf/` + the HL/HSL `raw/` prints) are no
  longer an evidence input on any lane; they remain the TSN LIBRARY's own
  sources/drop zones (`tsn_library.ensure_layout` still creates + hints them),
  and `availability()` keeps reporting their counts as library facts while
  `ready` is the imaging deps alone. The **normalized TSN library's sidecar
  columns** (`tsn_load_*.SIDECAR_HEADER`) still ride behind the shared width
  for the adapters' load paths; a pre-sidecar library is refused with a rebuild
  hint, and the D2 version bump rebuilds it automatically.
- **Locators:** each TSMIS locator mirrors its PDF consolidator's parse step for step while
  capturing positions — **keep them in LOCKSTEP** (HD: per-page windows, row groups, the
  postmile test, the date-token guard, cross-page carry, fallback-grid/straddling records
  rejected; ID: the document grids from both band shapes, the padded-postmile rowA test, the
  integer-column-1 rowB pairing, page-straddling records rejected; HL: the zebra-rect per-page
  windows with carry-forward — carried-geometry records rejected as approximate — the
  header-bottom cutoff, the col0-right data test, and Description captured from its own
  follow-on lines, page-split descriptions rejected; HSL: the header-anchored per-page
  boundaries, the trailer hard-stop, the PM / PM-less data tests, and wrapped-Description
  fragments attached + hyphen-aware-joined exactly like its consolidator — the evidence
  classifier is the word-object-keeping TWIN of `chslp._classify_words`, pinned identical
  in `check_visual_evidence`; RD: the same header-anchored per-page boundaries as ITS
  consolidator, re-using `rdpdf._page_header`/`_classify_words` directly with a
  word-capturing window loop alongside). The TSN locators differ by
  print style: HD parses the TASAS district print line-anchored with the two-line REGEXES
  (word positions kept; an optional group that didn't print boxes the gap between neighbors;
  cross-checked ≥99.9% against the statewide extract); ID rides the statewide print's FIXED
  monospace column template — per-field x-windows with MAX-OVERLAP word assignment (a
  `Y`-flagged date leaning into its neighbor stays in its date window; the flag is stripped
  from the value), LOCATION as one token-split window, and a BLANK cell boxes its template
  window. The ID print is indexed ONCE per file (cached on size+mtime) inside
  `district_index`, so the engine's per-district `locate_tsn` calls are dictionary lookups —
  the engine stayed untouched. Validated statewide: 16,584/16,584 records, 30/32 fields 100.00%
  parse-back vs the raw extract (the rest are print truncations the verifier skips). RD's TSN
  locator is the same statewide-print pattern one size smaller: single-line records on a fixed
  template (header anchors pixel-identical across the 500 pages; windows censused on 415
  order-assignable full rows, 400/400 sampled records value-identical to the raw extract;
  long Descriptions TRUNCATE — the known skip-class), indexed once per file. HL's TSN
  locator rides the OTM52010 print's fixed document-wide column windows
  (`consolidate_tsn_highway_log.COLUMN_WINDOWS`), LOCKSTEP with that parser's walk (district/
  group headers, totals close, the description x-band + totals-pattern guards, `', '` joins).
- **Per-print routing (Highway Log v0.24.0; Highway Sequence v0.25.0):** those comparisons'
  columns carry NO
  county/district, so a diff row can't be mapped to one district print up front (HD's sidecar
  trick doesn't apply, and the comparator/library shapes stay untouched). The adapter owns the
  fan-out instead: every example carries the SENTINEL district `""`, `district_index` returns
  one `{"": <folder>}` entry, and `locate_tsn` receives the FOLDER — scanning every district
  print route-filtered, tagging each record with its source path + the district/county it was
  printed under (HL: the print's district/group headers; HSL: the "DIST NN RTE NNN" group
  headers + the county carried from the data lines). `_try_example` prefers a record's own
  `src`/`dist`/`cnty` over the district
  index (additive; HD/ID records don't carry them and behave exactly as before), and the
  engine's own uniqueness gate turns any cross-print key collision into a skipped example —
  ambiguity can only cost an example, never mislabel one. Diffs are judged by
  `compare_core.compared_cell` itself, so the `+`-run **ditto** cells (non-asserting by
  schema, HL), the **context fields** (HG/City/Distance, HSL) and the Med Wid normalization
  can never enumerate as examples. Costs a full
  route-filtered scan of the district prints per run (minutes, like the TSN consolidation) —
  the district-parse cache stays on the roadmap alongside HD's.
- **Evidence UX (v0.24.0; re-truthed in RB-4):** the toggle on both matrix pages
  states what evidence renders FROM — one ✓ line for the vs-TSN/self lanes (each
  side's own compared workbook), one ✓ line for the five cross-environment
  PDF-vs-PDF cells (both environments' own prints, checked per cell against the
  comparison's recorded read set), and one line naming the rows with **no
  evidence support** (`_evidence_view` derives them from `reports.matrix_rows()`
  × `visual_evidence.capable` OR `env_capable`, one entry per report family,
  pushed as `evidence.unsupported`). Supported rows carry a small camera badge
  on their row header — always lit when the imaging deps are present, since no
  lane needs TSN prints anymore. Since 2026-12-11 the badge follows the lane
  the page's cells use (`evidenceRowBadge(rowKey, mode)`: the vs-TSN page
  `tsn`, the vs-Baseline page `baseline`, the Everything page the row's
  selected mode). So Clean Road Highway (PDF), an env-only row
  (`evidence.env_only`), has no badge on the vs-TSN page, and a row in a
  self-check mode, whose cells carry no images, has none either.
- **Wiring:** ONE hook in `matrix.consolidate_and_compare_tsn(evidence_opts=)` covers both
  matrices' vs-TSN lanes; the self lane decorates through `_run_self_evidence`, and the env
  lane through `matrix.build_cell_comparison(evidence=)` → `_run_env_evidence` (HF-10) and,
  since v0.38.3, `baseline_matrix.build_baseline_cell(evidence=)` → the SAME
  `_run_env_evidence` (re-exported on the `matrix` facade), with
  the on-demand cameras `matrix.evidence_for_cell(mode_id=…)` /
  `matrix.run_env_evidence_only` / `day_matrix.evidence_for_day_cell` /
  `baseline_matrix.run_baseline_evidence_only`. The user toggle is ONE
  persisted triple (`evidence_images` + `evidence_examples` + `evidence_layout`) surfaced
  under *Comparison output* on all THREE matrix pages (the vs-Baseline page passes
  `lane="env"` to `syncEvidenceControls`, so it states what its own lane needs
  instead of the vs-TSN print inventory, which it never reads); `visual_evidence.availability()` rides the
  state push (`ready` = deps only; `env_rows` names the six env placements, Clean Road
  Highway's included; `row_labels` names each row's report; the per-report
  print counts remain as TSN-library facts). The render stack (Pillow + pypdfium2) SHIPS
  since v0.21.0 — see [build-and-release.md](build-and-release.md).
- **On-demand per-cell evidence (v0.23.0):** a camera action on every BUILT, FRESH vs-TSN cell
  of an evidence-capable row (both matrices) runs `matrix.run_evidence_only` — images for the
  EXISTING comparison, no consolidation, no compare, toggle-independent (endpoints
  `matrix_evidence_cell` / `day_matrix_evidence_cell` → an `evidence` queue job →
  `MatrixEvidenceWorker`; resolvers `matrix.evidence_for_cell` /
  `day_matrix.evidence_for_day_cell` mirror the build paths' path resolution but do NOT heal
  the TSN library — a heal would rebuild it newer than the comparison and the gate below would
  then rightly refuse). Before rendering, the gate requires a trusted, complete published
  comparison generation and current consolidated/TSN freshness. After rendering it re-reads the
  comparison and requires the same generation ID, refusing success if it changed.
  **Since v0.28.0 it also binds every source byte and publishes as one set**: the
  candidate sources are copied into a private snapshot whose COPIES are digested
  (CMP-AUD-098), the workbook + images + manifest promote or roll back together
  (CMP-AUD-109), and a run that publishes nothing still records its state so a stale
  set can't look current (CMP-AUD-106). The JS side hides the camera on stale cells and
  on rows whose report has no TSN prints (`evidenceActionInfo`) — and the per-cell
  camera is still TSN-only, so a PDF-vs-Excel self check gets its evidence when it is
  BUILT with the toggle on rather than on demand.
- **Publication safety:** evidence source/caption cells use `set_safe_literal_cell`, including
  formula leads and every Excel error token. Workbook/image sets use unpredictable identity-bound
  temps, quarantines, and fallbacks; source aliases and target-aware Everything leases are checked
  before writes, swaps, rollback, and cleanup. Uncertain replacements are retained, never removed.
- **Locked by** `build/check_visual_evidence.py` (all five evidence families, source routing,
  transaction/lease rollback, the
  caller gate + the on-demand freshness gate (every refusal message + the pass-through),
  the LOCKSTEP pins, the HD TSN print regexes + the ID fixed-window/max-overlap/
  flag-strip/LOC-tokenizer behavior, span→box math, verification projections, unique-key diff
  enumeration — the ID one mirroring compare_core's cell trim so whitespace-only differences
  never enumerate — and the TSN loaders' sidecar contracts (`tsn_rows_with_dcr` row-identical
  to the locked raw loaders), `build/check_evidence_literal_cells.py`, and
  `build/check_matrix_ownership.py`; the frozen self-test proves the render stack itself.
