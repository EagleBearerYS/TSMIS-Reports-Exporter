"""build/check_clean_road_layouts.py — the Clean Road Highway layout of 2026-12-15 (v0.58.2).

From the 2026-12-15 export the site's Clean Road Highway Excel file carries 56
columns, not 74: eighteen are gone, three of which held values
(THY_MEDIAN_EFF_DATE, THY_FUNCTIONAL_CLASS_CODE, THY_BREAK_DESC), and its print
no longer prints those three. Drives the SHIPPED paths on synthetic files (no
corpus files):

  * the layouts: both recognized by name, an unknown header refused, a print's
    printed columns mapped to its layout;
  * vs Baseline (Excel): 74 vs 74 exactly as before (the extract date the only
    grey column, the old Notes line); 56 vs 56 and 56 vs 74 compare, the
    eighteen columns are grey and never counted while a kept column's change
    still counts, and the Notes name the three; an unknown layout is refused;
  * three days 74 -> 56 -> 56: one comparison, the eighteen never counted;
  * the print conversion writes a route in its print's layout and refuses
    printed columns no layout has;
  * vs TSN, PDF vs Excel and vs ArcGIS over a 56-column consolidated file: the
    three columns TSN and the build still carry never count, and the Notes name
    them; a consolidated file in an unknown layout is refused.

Run with the build venv:
    build\\.venv\\Scripts\\python.exe build\\check_clean_road_layouts.py
"""
import sys
from datetime import datetime
from pathlib import Path

from _checklib import Checker, scripts_path, temp_dir

scripts_path()

from openpyxl import Workbook, load_workbook  # noqa: E402

import clean_highway_columns as chc  # noqa: E402
import clean_road_columns as crc  # noqa: E402
import clean_road_consolidate as crcon  # noqa: E402
import clean_road_print as crp  # noqa: E402
import compare_clean_highway_arcgis as cmp_hwy  # noqa: E402
import compare_clean_road_three_way as t3  # noqa: E402
import compare_clean_road_tsn as crt  # noqa: E402
import compare_env_editions as cee  # noqa: E402
import consolidate_clean_road_highway as con_hwy  # noqa: E402
import three_day  # noqa: E402
from events import Events  # noqa: E402
from pdf_table_lib import write_pdf_source_marker  # noqa: E402

c = Checker()

SPEC = crc.HIGHWAY
FULL = list(SPEC.header)
NEW = list(crc.excel_layouts(SPEC)[1][1])
THREE = ("THY_MEDIAN_EFF_DATE", "THY_FUNCTIONAL_CLASS_CODE", "THY_BREAK_DESC")
OLD_NOTE = ("CONTEXT, shown and never counted: THY_EXTRACT_DATE — the day the site "
            "made the file, so two pulls made on different days differ there on "
            "every row. Every other column is compared.")
ASOF = "2026-10-05"


class _Quiet(Events):
    def on_log(self, msg):
        pass


def _q(mode="preview"):
    return dict(events=_Quiet(), confirm_overwrite=lambda p: True, mode=mode)


def _counts(result):
    co = getattr(result, "comparison_outcome", None)
    k = co.counts if co else None
    return {f: getattr(k, f, None) for f in ("paired_rows", "side_a_only_rows",
                                             "side_b_only_rows", "differing_cells")}


def _thy(begin, end, **kw):
    base = {"THY_SEG_ORDER_ID": "150", "THY_DISTRICT_CODE": "11", "THY_COUNTY_CODE": "SD.",
            "THY_ROUTE_NAME": "005", "THY_BEGIN_PM_AMT": begin, "THY_END_PM_AMT": end,
            "THY_LENGTH_MILES_AMT": f"{float(end) - float(begin):.3f}",
            "THY_LT_LANES_AMT": "2", "THY_LEFT_ROAD_EFF_DATE": "07/13/1973",
            "THY_HIGHWAY_GROUP_CODE": "D", "THY_EXTRACT_DATE": "12/11/2026"}
    base.update(kw)
    return base


def _write(path, sheet, header, rows, blank_as_none=True):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet
    ws.append(list(header))
    for r in rows:
        ws.append([(r.get(h) or None) if blank_as_none else r.get(h) for h in header])
    wb.save(path)


def _run(root, day, header, rows):
    """One run folder of per-route Clean Road Highway exports in `header`'s layout."""
    run = root / f"{day} ars-prod dev-site" / SPEC.key
    run.mkdir(parents=True)
    _write(run / f"{day} ars-prod dev-site {SPEC.key}_route_005.xlsx", SPEC.sheet,
           header, rows)
    return run.parent


def _notes_text(path):
    wb = load_workbook(path, read_only=True)
    try:
        return [str(v) for row in wb["Notes"].iter_rows(values_only=True)
                for v in row if v]
    finally:
        wb.close()


def _grey_columns(path):
    """The Comparison sheet's columns whose header carries the grey context fill."""
    wb = load_workbook(path)
    try:
        ws = wb["Comparison"]
        for row in ws.iter_rows(max_row=12):
            labels = [c.value for c in row]
            if "THY_LT_LANES_AMT" in labels:
                return {c.value for c in row
                        if c.fill is not None and c.fill.fill_type == "solid"
                        and str(c.fill.start_color.rgb).upper().endswith("808080")}
        return None
    finally:
        wb.close()


# --------------------------------------------------------------------------- #
def test_layouts():
    print("The layouts:")
    c.check("two Highway layouts: the full 74 columns and 2026-12-15's 56",
            [(n, len(h)) for n, h, _a in crc.excel_layouts(SPEC)]
            == [("full", 74), ("2026-12-15", 56)])
    c.check("each header is recognized by name; a column more or less is not",
            crc.absent_columns(SPEC, FULL) == ()
            and crc.absent_columns(SPEC, NEW) == crc.HIGHWAY_REMOVED_2026_12_15
            and crc.absent_columns(SPEC, NEW[:-1]) is None
            and crc.absent_columns(SPEC, list(reversed(NEW))) is None)
    c.check("Intersection and Ramp keep their one layout",
            len(crc.excel_layouts(crc.INTERSECTION)) == 1
            and len(crc.excel_layouts(crc.RAMP)) == 1)
    sourced_new = [c_ for c_ in NEW if c_ not in SPEC.unsourced]
    sourced_full = [c_ for c_ in FULL if c_ not in SPEC.unsourced]
    c.check("a print's 49 printed columns are the 56-column layout's, its 52 the full one's",
            len(sourced_new) == 49 and len(sourced_full) == 52
            and crc.layout_for_printed(SPEC, sourced_new)[0] == tuple(NEW)
            and crc.layout_for_printed(SPEC, sourced_full)[0] == tuple(FULL)
            and crc.layout_for_printed(SPEC, sourced_new[1:]) is None)
    note = crc.absent_note(SPEC, crc.HIGHWAY_REMOVED_2026_12_15)
    c.check("the Notes line names the three columns that held values and the day",
            all(n in note for n in THREE) and "2026-12-15" in note
            and "never counted" in note, note)


def test_env(tmp):
    print("vs Baseline (Excel) across the two layouts:")
    root = tmp / "env"
    old = [_thy("0", "0.305", THY_MEDIAN_EFF_DATE="01/01/2000",
                THY_FUNCTIONAL_CLASS_CODE="3", THY_BREAK_DESC="BEG"),
           _thy("0.305", "0.9")]
    new = [_thy("0", "0.305", THY_EXTRACT_DATE="12/16/2026"),
           _thy("0.305", "0.9", THY_LT_LANES_AMT="3", THY_EXTRACT_DATE="12/16/2026")]
    d11 = _run(root, "2026-12-11", FULL, old)
    d10 = _run(root, "2026-12-10", FULL,
               [_thy("0", "0.305", THY_MEDIAN_EFF_DATE="02/02/2002",
                     THY_FUNCTIONAL_CLASS_CODE="3", THY_BREAK_DESC="BEG"),
                _thy("0.305", "0.9", THY_LT_LANES_AMT="3")])
    d15 = _run(root, "2026-12-15", NEW, [_thy("0", "0.305"), _thy("0.305", "0.9")])
    d16 = _run(root, "2026-12-16", NEW, new)
    cmp = cee.CLEAN_HIGHWAY

    out = tmp / "full_full.xlsx"
    res = cmp.compare_folders(str(d11), str(d10), str(out), **_q("values"))
    got = _counts(res)
    c.check("74 vs 74: a Median Eff Date and a lane change both count, as before",
            res.status == "ok" and got == {"paired_rows": 2, "side_a_only_rows": 0,
                                           "side_b_only_rows": 0, "differing_cells": 2},
            (res.status, res.message, got))
    c.check("74 vs 74: the extract date is the only grey column and the Notes are "
            "the old line, word for word",
            _grey_columns(out) == {"THY_EXTRACT_DATE"}
            and OLD_NOTE in _notes_text(out) and not any(
                "LAYOUT" in n for n in _notes_text(out)), _notes_text(out))

    out = tmp / "new_new.xlsx"
    res = cmp.compare_folders(str(d16), str(d15), str(out), **_q("values"))
    got = _counts(res)
    c.check("56 vs 56 compares; the lane change counts",
            res.status == "ok" and got == {"paired_rows": 2, "side_a_only_rows": 0,
                                           "side_b_only_rows": 0, "differing_cells": 1},
            (res.status, res.message, got))
    grey = _grey_columns(out)
    c.check("56 vs 56: the eighteen columns the files lack are grey with the extract date",
            grey == set(crc.HIGHWAY_REMOVED_2026_12_15) | {"THY_EXTRACT_DATE"}, grey)
    notes = _notes_text(out)
    c.check("56 vs 56: the Notes name the three columns and say they never count",
            any(n.startswith("LAYOUT:") and all(t in n for t in THREE) for n in notes)
            and "Every other column is compared." in notes, notes)

    out = tmp / "new_full.xlsx"
    res = cmp.compare_folders(str(d16), str(d11), str(out), **_q("values"))
    got = _counts(res)
    c.check("56 vs 74: pairs; the lane change counts and the old file's Median Eff "
            "Date, Functional Class and Break Desc do not",
            res.status == "ok" and got == {"paired_rows": 2, "side_a_only_rows": 0,
                                           "side_b_only_rows": 0, "differing_cells": 1},
            (res.status, res.message, got))
    c.check("56 vs 74: the same eighteen columns are grey",
            _grey_columns(out) == set(crc.HIGHWAY_REMOVED_2026_12_15) | {"THY_EXTRACT_DATE"})
    res = cmp.compare_folders(str(d11), str(d16), str(tmp / "full_new.xlsx"), **_q())
    c.check("74 vs 56 (the sides swapped): the same one difference",
            _counts(res)["differing_cells"] == 1, _counts(res))

    odd = _run(root, "2026-12-17", NEW[:-1], new)
    res = cmp.compare_folders(str(odd), str(d15), str(tmp / "odd.xlsx"), **_q())
    c.check("a 55-column file (an unknown layout) is refused, never compared",
            res.status == "error", (res.status, res.message))
    return d11, d15, d16


def test_three_days(tmp, d11, d15, d16):
    print("Three days 74 -> 56 -> 56:")
    out = tmp / "three.xlsx"
    res = three_day.compare_days(cee.CLEAN_HIGHWAY, [d11, d15, d16],
                                 ["2026-12-11", "2026-12-15", "2026-12-16"], out,
                                 events=_Quiet())
    counts = three_day.read_counts(out) if res.status == "ok" else None
    cols = set(counts.columns) if counts else set()
    c.check("the three days compare as one", res.status == "ok"
            and counts is not None, (res.status, res.message))
    lanes = counts.columns.get("THY_LT_LANES_AMT", {}) if counts else {}
    c.check("none of the eighteen columns is counted; the lane change is, on the newest day",
            not cols & set(crc.HIGHWAY_REMOVED_2026_12_15)
            and lanes.get("newest") == 1 and lanes.get("same") == 1
            and len(cols) == len(FULL) - len(crc.HIGHWAY_REMOVED_2026_12_15) - 2,
            (sorted(cols & set(crc.HIGHWAY_REMOVED_2026_12_15)), lanes, len(cols)))
    notes = _notes_text(out) if res.status == "ok" else []
    c.check("the Notes carry the layout line once",
            sum(n.startswith("LAYOUT:") for n in notes) == 1, notes)


def test_print_conversion(tmp):
    print("The print conversion writes each route in its print's layout:")
    sourced = [c_ for c_ in NEW if c_ not in SPEC.unsourced]
    row = [""] * len(FULL)
    for i, col in enumerate(FULL):
        if col in sourced:
            row[i] = f"v{i}"
    read = crp.PrintRead("005", tuple(sourced), [row], 3)
    got = crcon._in_layout(SPEC, read, "route_005.pdf")
    c.check("a print of the 49 columns becomes a 56-column route",
            list(got.header) == NEW and len(got[0]) == 56
            and got[0][NEW.index("THY_LT_LANES_AMT")] == row[FULL.index("THY_LT_LANES_AMT")])
    out = tmp / "route_005.xlsx"
    crcon._write_route(SPEC)(got, out)
    wb = load_workbook(out, read_only=True)
    head = [v for v in next(wb[SPEC.sheet].iter_rows(values_only=True))]
    wb.close()
    c.check("the route workbook carries the 56-column header", head == NEW, len(head))
    full_read = crp.PrintRead("005", tuple(c_ for c_ in FULL if c_ not in SPEC.unsourced),
                              [row], 3)
    c.check("a print of all 52 sourced columns stays in the 74-column layout",
            list(crcon._in_layout(SPEC, full_read, "x.pdf").header) == FULL)
    try:
        crcon._in_layout(SPEC, crp.PrintRead("005", tuple(sourced[1:]), [row], 3), "y.pdf")
        refused = ""
    except ValueError as e:
        refused = str(e)
    c.check("a print whose columns match no layout is refused",
            "match no Clean Road Highway layout" in refused, refused)


def _tsn_thy(begin, end, **kw):
    base = {"THY_ID": 7, "THY_ELEMENT_ID": 1, "THY_SEG_ORDER_ID": 150,
            "THY_DISTRICT_CODE": "11", "THY_COUNTY_CODE": "SD", "THY_ROUTE_NAME": "005",
            "THY_BEGIN_PM_AMT": float(begin), "THY_END_PM_AMT": float(end),
            "THY_LENGTH_MILES_AMT": float(end) - float(begin), "THY_LT_LANES_AMT": 2,
            "THY_LEFT_ROAD_EFF_DATE": datetime(1973, 7, 13), "THY_TOLL_FOREST_CODE": 0,
            "THY_HIGHWAY_GROUP_CODE": "D", "THY_EXTRACT_DATE": datetime(2025, 9, 8),
            "THY_MEDIAN_EFF_DATE": datetime(2000, 1, 1), "THY_FUNCTIONAL_CLASS_CODE": "3",
            "THY_BREAK_DESC": "BEG"}
    base.update(kw)
    return base


def _consolidated(tmp, name, header, rows):
    run = tmp / name / SPEC.key
    run.mkdir(parents=True)
    _write(run / f"{SPEC.key}_route_005.xlsx", SPEC.sheet, header, rows)
    out = tmp / f"{name}.xlsx"
    res = con_hwy.consolidate(events=_Quiet(), confirm_overwrite=lambda p: True,
                              input_dir=run, out_path=out)
    c.check(f"{name}: the per-route exports consolidate", res.status == "ok", res.message)
    return out


def _arc_build(path, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = chc.ARC_SHEET
    ws.append(list(chc.ARC_HEADER))
    for r in rows:
        ws.append([r.get(h) for h in chc.ARC_HEADER])
    mk = wb.create_sheet(chc.ARC_MARKER_SHEET)
    mk.append(["As-of date", ASOF])
    mk.append(["Skipped source spans", 0])
    mk.append(["Marked anchor cells", 0])
    wb.save(path)


def test_file_comparisons(tmp):
    print("vs TSN, PDF vs Excel and vs ArcGIS over a 56-column file:")
    rows = [_thy("0", "0.305"), _thy("0.305", "0.9")]
    full_xl = _consolidated(tmp, "site_full", FULL, rows)
    new_xl = _consolidated(tmp, "site_new", NEW, rows)
    raw = tmp / "CA HIGHWAYS.xlsx"
    _write(raw, crc.TSN_RAW_SHEET, SPEC.tsn_header,
           [_tsn_thy("0", "0.305"), _tsn_thy("0.305", "0.9")], blank_as_none=False)
    full = _counts(crt.HIGHWAY_VS_TSN.compare(str(full_xl), str(raw),
                                              str(tmp / "t1.xlsx"), **_q()))
    out = tmp / "t2.xlsx"
    res = crt.HIGHWAY_VS_TSN.compare(str(new_xl), str(raw), str(out), **_q("values"))
    new = _counts(res)
    c.check("vs TSN: the Median Eff Date and Break Desc TSN fills count against a "
            "74-column file that leaves them blank (Functional Class is context there "
            "already), and nothing counts against a 56-column file",
            res.status == "ok" and full["paired_rows"] == new["paired_rows"] == 2
            and full["differing_cells"] == 4 and new["differing_cells"] == 0,
            (res.status, res.message, full, new))
    notes = _notes_text(out) if res.status == "ok" else []
    c.check("vs TSN: the Notes name them and the columns are grey",
            any(n.startswith("LAYOUT:") for n in notes)
            and set(THREE) <= (_grey_columns(out) or set()), notes)

    rows_a, absent = crt.load_site(new_xl, crt.profile_for("clean_highway"), pdf=False)
    c.check("the loader reads a 56-column file onto the full header",
            len(rows_a) == 2 and len(rows_a[0]) == 1 + len(FULL)
            and absent == crc.HIGHWAY_REMOVED_2026_12_15, (len(rows_a[0]), absent))

    pdf_xl = tmp / "site_new_pdf.xlsx"
    wb = load_workbook(new_xl)
    write_pdf_source_marker(wb)
    wb.save(pdf_xl)
    out = tmp / "pe.xlsx"
    res = crt.HIGHWAY_PDF_VS_EXCEL.compare(str(pdf_xl), str(new_xl), str(out), **_q("values"))
    c.check("PDF vs Excel, both 56 columns: they match, and the Notes carry the layout line",
            res.status == "ok" and _counts(res)["differing_cells"] == 0
            and any(n.startswith("LAYOUT:") for n in _notes_text(out)),
            (res.status, res.message, _counts(res)))

    odd = tmp / "site_odd.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = SPEC.sheet
    ws.append(["Route"] + NEW[:-1])
    ws.append(["005"] + ["x"] * (len(NEW) - 1))
    wb.save(odd)
    res = crt.HIGHWAY_VS_TSN.compare(str(odd), str(raw), str(tmp / "t3.xlsx"), **_q())
    c.check("vs TSN: a consolidated file in an unknown layout is refused",
            res.status == "error" and "column layout" in (res.message or ""),
            (res.status, res.message))

    build = tmp / "clean_highway_built.xlsx"
    _arc_build(build, [_thy("0", "0.305", THY_BREAK_DESC="BEG",
                            THY_MEDIAN_EFF_DATE="2000-01-01"),
                       _thy("0.305", "0.9", THY_BREAK_DESC="R-BR",
                            THY_MEDIAN_EFF_DATE="2000-01-01")])
    full = _counts(cmp_hwy.compare(str(build), str(full_xl), str(tmp / "a1.xlsx"), **_q()))
    out = tmp / "a2.xlsx"
    res = cmp_hwy.compare(str(build), str(new_xl), str(out), **_q("values"))
    new = _counts(res)
    c.check("vs ArcGIS: the build's break and median date count against a 74-column "
            "file that leaves them blank, and not against a 56-column file",
            res.status == "ok" and full["differing_cells"] > new["differing_cells"]
            and new["differing_cells"] == 0, (res.status, res.message, full, new))
    c.check("vs ArcGIS: the Notes carry the layout line",
            any(n.startswith("LAYOUT:") for n in _notes_text(out)) if res.status == "ok"
            else False)
    c.check("the three-way counts none of the eighteen when the export lacks them",
            not t3.HIGHWAY.counted(False, crc.HIGHWAY_REMOVED_2026_12_15)
            & set(crc.HIGHWAY_REMOVED_2026_12_15)
            and "THY_MEDIAN_EFF_DATE" in t3.HIGHWAY.counted(False))


def main():
    with temp_dir("tsmis_crlayout_") as tmp:
        tmp = Path(tmp)
        test_layouts()
        d11, d15, d16 = test_env(tmp)
        test_three_days(tmp, d11, d15, d16)
        test_print_conversion(tmp)
        test_file_comparisons(tmp)
    return c.summary()


if __name__ == "__main__":
    sys.exit(main())
