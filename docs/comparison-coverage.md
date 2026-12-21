# Comparison coverage and remaining work

**All 11 reports support the standard comparisons.** The biggest gap is building
six more reports from ArcGIS layers. Two reports already have the inputs needed
for a Three-way comparison. Eight more editions can start Three Days testing.

This inventory describes what the code can run. A particular comparison also
needs the right files, dates and permissions. [Work-PC acceptance and release
tasks](roadmap.md) are tracked separately.

## What works today

**Both** means the Excel and PDF editions each have their own comparison.
**PDF vs Excel** compares the two editions of one report. A dash means the
app offers no comparison or evidence in that column.

<!-- comparison-coverage -->
**11 reports · 22 editions · 55 registered comparisons**

6 ArcGIS builds cover 5 reports.

| Report | Environments | Baseline | TSN | PDF vs Excel | ArcGIS rows | Three-way | Three Days | PDF evidence |
|---|---|---|---|---|---|---|---|---|
| Ramp Summary | Both | Both | Both | Yes | — | — | — | — |
| Ramp Detail | Both | Both | Both | Yes | — | — | — | TSN + Days / env |
| Highway Sequence Listing | Both | Both | Both | Yes | — | — | — | TSN + Days / env |
| Highway Log | Both | Both | Both | Yes | — | — | — | TSN + Days / env |
| Intersection Summary | Both | Both | Both | Yes | — | — | — | — |
| Intersection Detail | Both | Both | Both | Yes | 2 | — | — | TSN + Days / env |
| Highway Detail | Both | Both | Both | Yes | 2 | — | — | TSN + Days / env |
| Highway Summary | Both | Both | Both | Yes | — | — | — | — |
| Clean Road Highway | Both | Both | Both | Yes | 2 | Both | Both | Days / env |
| Clean Road Intersection | Both | Both | Both | Yes | 4 | Both | Both | — |
| Clean Road Ramp | Both | Both | Both | Yes | 2 | Both | Both | — |
| **Total** | 22 | 22 | 22 | 11 | 12 of 24 | 6 | 6 | 5 TSN, 6 days / env |
<!-- /comparison-coverage -->

- **55** counts the [registered comparisons](../scripts/report_catalog.py) once.
  The [baseline matrix](../scripts/baseline_matrix.py) reuses the 22 environment
  comparisons. The other 33 comprise 22 comparisons with 11 TSN datasets and
  11 PDF vs Excel checks. Everything offers 56 choices because Highway Log
  exposes the same PDF vs Excel check from both rows. Route History has no
  export and stays outside the count.
- **ArcGIS rows** count editions for each layer source. Clean Road Intersection
  has four rows because the IM tables and Master Intersection each supply a
  build for both editions. Three-way uses the IM tables. The separate
  [ArcGIS build vs TSN comparison](../scripts/compare_clean_highway_tsn.py)
  covers Clean Road Highway only.
- **Three-way** compares an export, TSN and a layer build. **Three Days** follows
  the same report and edition across three dates from one source. Neither
  contributes to the 55.
- **Days / env** means images of the two original prints in the vs Baseline and
  cross-environment matrices. These images do not appear in Three Days.
  [PDF evidence](../scripts/visual_evidence.py) needs two independent prints.
  The Excel editions, PDF vs Excel checks and aggregate summaries have none.
  The Clean Road TSN sources are spreadsheets.

## Recommended order

| Priority | Work | What would make it ready |
|---|---|---|
| 1 | Verify the current Clean Road results on the work PC | Refresh the layers, rebuild both Intersection sources, rerun the affected December Highway cells and check the raw files against the delivered workbooks. See B0g, B0h and B1 in the [roadmap](roadmap.md). |
| 2 | Extend Three Days to four more reports | Check all three pairs of days for each of the eight candidate editions below. Enable each proven row separately. |
| 3 | Add Three-way for Highway Detail and Intersection Detail | Each already has a TSN comparison and an ArcGIS builder. Confirm the fields all three sources can assert and test each adapter on both editions. |
| 4 | Build the six missing ArcGIS reports | Each needs a layer builder and a report comparison. One verified pair of modules enables two matrix rows. |

These priorities are recommendations. The roadmap records accepted work and
the decisions that still need an owner.

### Three Days

[`three_day_matrix.ROW_KEYS`](../scripts/three_day_matrix.py) limits the matrix to
the six verified Clean Road editions. [`three_day.is_flat` and
`schema_problem`](../scripts/three_day.py) check data shape and comparison rules.
Passing those checks alone cannot prove that real exports compare correctly.

| Editions left | Work before enabling them |
|---|---|
| Ramp Detail, Highway Sequence Listing, Highway Detail and Intersection Detail, both formats (8) | Test same-layout exports. Verify actual physical keys, repeated keys, print parsing and missing rows. Ramp Detail and Intersection Detail also need tests across layout changes. Three Days currently requires one common layout. |
| Highway Log (2) | Define how to classify a day whose ditto marker makes no assertion and how to handle the median-width comparison rule. The current five classes need consistent equality across all days. |
| Ramp Summary, Intersection Summary and Highway Summary (6) | Add aggregate support for category counts and miles. Preserve the difference between absent categories and observed zeroes. |

For each candidate, compare every pair with the existing vs Baseline result
including counts by field and one-sided records. Test repeated keys where matching
the outer dates directly differs from matching through the middle day. Extend
[the independent raw-file check](../tools/three_day_check.py), which currently
reads Clean Road Excel exports, and verify PDFs against their own prints.
Run [the matrix check](../build/check_three_day.py) and
[the Excel recalculation check](../build/check_three_day_formulas.py).

### Three-way

Highway Detail and Intersection Detail can add **four edition rows** without
building new layer reports. Follow [the existing adapters](../scripts/compare_clean_road_three_way.py)
and [`ThreeWaySchema`](../scripts/three_way.py). Register the adapters in
[`three_way_matrix._adapters` and `_families`](../scripts/three_way_matrix.py).
Retain the two existing pairing rules, trace each counted field back to its
source and show fields unavailable to one side as context. Compare aligned
records and counts against both two-sided results and extend
[the Three-way check](../build/check_three_way.py). The six other reports
first need ArcGIS builds. Using Master Intersection as a second Three-way
source would be a separate scope decision.

### Reports vs ArcGIS

Each of these [registry entries](../scripts/arcgis_reports.py) lacks both
modules. The questions below guide investigation before writing the comparison.

| Report | Registry key | First check |
|---|---|---|
| Ramp Detail | `ramp_detail` | Map ramp identity and location to the existing Clean Road Ramp fields. Check the On/Off and Ramp Type columns by export layout. |
| Ramp Summary | `ramp_summary` | Establish which ramps contribute to each category and reconcile the total against the report. |
| Highway Sequence Listing | `highway_sequence` | Reproduce county, postmile and equation placement before comparing descriptions. |
| Highway Log | `highway_log` | Check both roadbeds, ditto markers and median widths against the printed report. |
| Intersection Summary | `intersection_summary` | Identify the source population and category rules. Reconcile per-route counts before comparing totals. |
| Highway Summary | `highway_summary` | Establish mileage, exclusions and rounding by category. Test totals independently of the frozen TSN print. |

Use [`arcgis_matrix.build_report`](../scripts/arcgis_matrix.py) for the build.
The [Intersection Detail builder](../scripts/arcgis_report_intersection_detail.py)
and [its comparator](../scripts/compare_intersection_detail_arcgis.py) show the
interface. Declare required layers, record their dates, refuse the wrong input
role and test both editions against same-date data. Extend
[the registry check](../build/check_arcgis_report.py) and
[matrix checks](../build/check_arcgis_matrix.py).

## What still needs evidence or a decision

- **Clean Road Highway, TW10 and TW18.** [Refresh](../scripts/arcgis_refresh.py)
  already exports Calibration Point for `NetworkId = 2`. Test whether its paired
  points explain missing equations before changing [the Highway build](../scripts/consolidate_clean_highway.py).
  Compare both approaches against the raw layers with [the layer check](../tools/clean_road_layer_check.py).
- **Highway Detail, DA6.** Measure effective dates and landmarks at unmatched
  boundaries before changing segmentation. **Intersection Detail, DA7 and DA8.**
  Check default dates, rural or urban classification, highway group and
  intersections with no Minor approach legs against the actual source layers.
- **Scope choices.** Direct ArcGIS build vs TSN checks for Clean Road Ramp and
  Intersection are optional. Print evidence for those two reports between
  environments or days would need new print locators. Keep the current
  one-sided handling of 0.001-mile boundary differences until the owner
  chooses a tolerance policy (E4).
- **Interpreting results.** TSN is frozen at the September 2025 cutover.
  Later exports include real network changes. A high difference count alone
  cannot show which source is wrong.

## Keeping this page current

From the repository root, run `build\.venv\Scripts\python.exe build\check_comparison_coverage.py`.
The check reads the registries and compares the table with this page.
`--table` prints the current Markdown and `--json` prints the edition keys and totals.
It uses no live exports. See [the report catalog](reports.md) for input formats
and [the comparison engine](comparison-engine.md) for counting, publication
and freshness rules.
