"""build/check_evidence_clean_highway.py — evidence images for Clean Road
Highway (PDF), day against day.

Clean Road Highway (PDF) carries evidence on the TSMIS-vs-TSMIS lane only: its
vs-TSN side is the CA HIGHWAYS Excel extract, which has no print to crop. The
print is one wide table of 1.4-3.1 pt text, so its adapter plans a CLOSE-UP
(`evidence_clean_highway.env_zoom`) that the engine renders region by region
and joins with marked cuts (`visual_evidence._zoom_strip`). This drives the
shipped code over REAL Chromium prints of two synthetic export days, printed
the way the site prints (a cover page, the table scaled to the sheet's width,
the header repeated on every page), and proves:

  * the geometry walk returns exactly the rows the plain read returns;
  * for every record and every printed column, the value's glyphs sit inside
    the box drawn for its cell, the box sits on the record's own line, and the
    engine accepts the close-up planned for it; a column beside the location
    columns gets one window, a far one two;
  * the vs-Baseline cell built through `baseline_matrix.build_baseline_cell`
    with evidence on renders one example for each changed column (beside the
    location columns, left of them, far from them, a blank against a value on
    a later page, a page's first line) and none for the context column — so
    each record was found by the key the comparison published;
  * each image is a bounded close-up with the red box drawn, and a two-window
    close-up carries the cut band while a one-window one does not;
  * a compared value hundreds of characters long (the site has printed a
    landmark list that long) wraps its title instead of stretching the
    picture past what the workbook can show readably, and loses no character;
  * bad plans, a rotated page and a print whose cover names another route are
    refused.

No corpus files: everything is generated here. Run with the build venv:
    build\\.venv\\Scripts\\python.exe build\\check_evidence_clean_highway.py
"""
import html
import shutil
import sys

from _checklib import Checker, patch, pinned_site, scripts_path, temp_dir

scripts_path()

import baseline_matrix  # noqa: E402
import clean_road_columns as crc  # noqa: E402
import clean_road_print as crp  # noqa: E402
import evidence_clean_highway as ech  # noqa: E402
import paths  # noqa: E402
import settings  # noqa: E402
import visual_evidence as ve  # noqa: E402
from compare_core import published_key_text  # noqa: E402
from events import Events  # noqa: E402
from pdf_table_lib import RouteIdentityError  # noqa: E402

c = Checker()

SPEC = crc.HIGHWAY
PRINTED = [k for k in SPEC.header if k not in set(SPEC.unsourced)]
SOURCE = "ssor-prod dev-site"
DAY_A, DAY_B = "2026-10-30", "2026-11-03"     # the baseline, the day under test
ROW = "clean_highway_pdf"
ROUTE = "005"
# Two routes, printed at the two ends of the real prints' range: 005 at the
# common scale, 010 denser (its long landmark texts widen the table, so the
# site's fit-to-width scaling shrinks it further, as on the busiest routes).
N_ROWS = {"005": 400, "010": 300}
DROPPED = ("005", 390)                         # in the baseline only
# A landmark list as long as the one the site printed for route 5's Yolo record
# on 2026-11-03 (every county's PM-0 landmark, joined).
LONG_LANDMARK = " / ".join(f"BEGIN OF COUNTY {c}" for c in (
    "ORA", "LA", "SD", "RIV", "SBD", "KER", "FRE", "MER", "STA", "SJ", "SAC"))
# (route, record) -> (column, the day under test's value). At most three per
# column, so the 3-example cell below renders every one of them.
CHANGES = {
    ("005", 0): ("THY_TERRAIN_CODE", "R"),                      # page 1, first line
    ("005", 3): ("THY_LENGTH_MILES_AMT", "0.240"),              # beside the location
    ("005", 6): ("THY_BEGIN_OFFSET_AMT", "12.345"),             # left of the location
    ("005", 40): ("THY_LANDMARK_SHORT_DESC", "MAIN ST OC 40 REBUILT"),     # far right
    ("005", 330): ("THY_BREAK_DESC", "BREAK"),                  # blank vs value, later page
    ("010", 60): ("THY_LANDMARK_SHORT_DESC", LONG_LANDMARK),    # a title too long for one line
    ("010", 120): ("THY_MEDIAN_WIDTH_AMT", "30"),               # the dense print
    ("010", 250): ("THY_RECORD_DATE", "11/01/2026"),            # dense, far right, later page
}
RED = (220, 20, 20)
# Printed columns given a value on every record, so the table is as wide as
# the site's (the fit-to-width scale then prints it as small).
_FILLED = {"_DATE": "01/01/1990", "_AMT": "12", "_IND": "N", "_CODE": "A"}
_LEFT_BLANK = {"THY_ROUTE_SUFFIX_CODE", "THY_PM_SUFFIX_CODE", "THY_BREAK_DESC",
               "THY_EQUATE_CODE", "THY_TOLL_FOREST_CODE"}


def _record(route, i, extract_date):
    county = "ORA" if i < N_ROWS[route] // 2 else "LA"
    begin = i * 0.25
    r = dict.fromkeys(PRINTED, "")
    for k in PRINTED:
        if k not in _LEFT_BLANK:
            r[k] = next((v for end, v in _FILLED.items() if k.endswith(end)), "X")
    landmark = (f"MAIN ST OVERCROSSING {i}" if route == "005" else
                f"ORANGE COUNTY LINE AND SANTA ANA FREEWAY UNDERCROSSING NO {i}")
    r.update({
        "THY_BEGIN_OFFSET_AMT": f"{begin + 10:.3f}",
        "THY_END_OFFSET_AMT": f"{begin + 10.25:.3f}",
        "THY_SEG_ORDER_ID": str(i + 1),
        "THY_DISTRICT_CODE": "12" if county == "ORA" else "07",
        "THY_COUNTY_CODE": county,
        "THY_ROUTE_NAME": route,
        "THY_PM_PREFIX_CODE": "R" if i % 9 == 4 else "",
        "THY_BEGIN_PM_AMT": f"{begin:.3f}",
        "THY_END_PM_AMT": f"{begin + 0.25:.3f}",
        "THY_LENGTH_MILES_AMT": "0.250",
        "THY_LT_SURF_TYPE_CODE": "C",
        "THY_LT_LANES_AMT": "2",
        "THY_LT_TRAV_WAY_WIDTH_AMT": "24",
        "THY_MEDIAN_TYPE_CODE": "A",
        "THY_MEDIAN_WIDTH_AMT": "22",
        "THY_RT_LANES_AMT": "2",
        "THY_CITY_CODE": "SNA" if i % 4 == 0 else "",
        "THY_TERRAIN_CODE": "F",
        "THY_DESIGN_SPEED_AMT": "70",
        "THY_LANDMARK_SHORT_DESC": landmark,
        "THY_RECORD_DATE": "07/15/2015",
        "THY_EXTRACT_DATE": extract_date,
    })
    if i == 7:
        # A note widens its column for the whole table, so the site's
        # fit-to-width scale prints it smaller: 005 at the common size, 010 (a
        # long note) at the densest.
        r["THY_BREAK_DESC"] = " ".join(["ROUTE BREAK: TRAFFIC USES LOCAL STREETS"]
                                       * (8 if route == "010" else 1))
    return r


def _day_records(day, route):
    if day == DAY_A:
        return [_record(route, i, "10/30/2026") for i in range(N_ROWS[route])]
    out = []
    for i in range(N_ROWS[route]):
        if (route, i) == DROPPED:
            continue
        r = _record(route, i, "11/03/2026")
        if (route, i) in CHANGES:
            col, value = CHANGES[(route, i)]
            r[col] = value
        out.append(r)
    return out


def _header_html(key):
    return "<br>".join(html.escape(p)
                       for p in crc.printed_label(key, SPEC.prefix).split("\n"))


def _markup(records, route):
    head = "".join(f"<th>{_header_html(k)}</th>" for k in PRINTED)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(r[k])}</td>" for k in PRINTED)
                   + "</tr>" for r in records)
    # The site's print CSS and clh_printAll structure (as check_clean_road_print
    # prints them): a cover page, then the table scaled to the sheet's width.
    return f"""<!doctype html><html><head><style>
html, body {{ margin: 0; background: #fff; font-family: "Segoe UI", Arial, sans-serif; }}
.rs-cover {{ page-break-after: always; font-size: 12px; }}
.clh-table {{ border-collapse: collapse; font-size: 0.7rem; white-space: nowrap; }}
.clh-table th {{ font-size: 0.58rem; text-align: center; font-weight: 700; color: #9ca3af;
  text-transform: uppercase; letter-spacing: 0.02em; padding: 0.2rem 0.4rem;
  border-bottom: 1px solid #e5e7eb; background: #fff; }}
.clh-table td {{ padding: 0.15rem 0.4rem; text-align: center; border-bottom: 1px solid #f3f4f6; }}
.clh-print-body .clh-table thead {{ display: table-header-group; }}
.clh-print-body .clh-table tbody tr {{ break-inside: avoid; }}
.clh-print-body .clh-table tbody tr:nth-child(even) {{ background: #eef0f2;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
</style></head><body><div class="clh-print-root">
<div class="rs-cover"><div>California Department of Transportation</div>
<div>Clean Road File &mdash; Highway</div><div>LOCATION CRITERIA:</div>
<table><tr><td>ROUTE</td><td></td><td>{route}</td></tr></table></div>
<div class="clh-print-body"><div class="clh-table-wrap">
<table class="clh-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>
</div></div></div></body></html>"""


def _print(page, records, path, route=ROUTE):
    page.set_content(_markup(records, route))
    # Letter landscape less the 0.35 in margins is 988 CSS px: fit the table.
    page.evaluate("""() => {
        const body = document.querySelector('.clh-print-body');
        body.style.zoom = Math.min(1, 980 / body.querySelector('table').scrollWidth);
    }""")
    path.parent.mkdir(parents=True, exist_ok=True)
    page.pdf(path=str(path), format="Letter", landscape=True, print_background=True,
             margin=dict.fromkeys(("top", "bottom", "left", "right"), "0.35in"))


def _launch(p):
    for channel in ("chromium", "msedge", "chrome"):
        try:
            return p.chromium.launch(headless=True, channel=channel)
        except Exception as e:  # noqa: BLE001
            print(f"  (channel {channel} unavailable: {type(e).__name__})")
    return None


def _run_folder(out, day):
    return out / f"{day} ssor-prod dev-site"


def _print_path(out, day, route=ROUTE):
    folder = _run_folder(out, day)
    return folder / ROW / f"{folder.name} clean_highway_route_{route}.pdf"


def _red_pixels(img):
    """Pixels of the red box's colour (with a margin for the composer's
    downscaling)."""
    data = img.convert("RGB").tobytes()
    return sum(1 for r, g, b in zip(data[0::3], data[1::3], data[2::3])
               if r >= RED[0] - 40 and g <= RED[1] + 50 and b <= RED[2] + 50)


def _has_cut_column(img):
    """A full-height column of the cut band's fill (a horizontal join)."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    return any(all(px[x, y] == ve._CUT_FILL for y in range(0, h, max(1, h // 40)))
               for x in range(w))


# --------------------------------------------------------------------------- #
def check_reader_and_adapter(pdf_b, route):
    print(f"route {route}: the print's geometry, every record and printed column:")
    rows = N_ROWS[route] - (DROPPED[0] == route)
    plain = crp.read_print(pdf_b, SPEC)
    read = crp.read_print(pdf_b, SPEC, geometry=True)
    c.check(f"[{route}] geometry=True reads exactly the rows the plain read does",
            read.rows == plain.rows and plain.geometry is None
            and len(read.geometry) == len(read.rows) == rows)
    c.check(f"[{route}] the print spans several data pages",
            len({g["page"]["page"] for g in read.geometry}) >= 2,
            f"pages={read.pages}")
    sc = ech._env_schema()
    keys = {published_key_text(sc, ech._loaded_row(route, row)) for row in read.rows}
    loc = ech.env_locate(pdf_b, keys)
    recs = [r for rs in loc.values() for r in rs]
    c.check(f"[{route}] every record is located once, by its own key",
            len(recs) == rows and all(len(rs) == 1 for rs in loc.values()))
    size = read.geometry[0]["page"]["size"]
    print(f"      text size {size:.2f} pt")
    bad_box, bad_plan, windows = [], [], {}
    for key, (rec,) in loc.items():
        printed = rec["geo"]["page"]["keys"]
        for field in ech.env_fields():
            box = ech.env_box(rec, field)
            if field not in printed:
                if box is not None:
                    bad_box.append((key, field, "a box for an unprinted column"))
                continue
            _page, cell, yspan, xspan = box
            glyphs = rec["geo"]["cells"].get(field)
            if glyphs and not (cell[0] <= glyphs[0] and glyphs[1] <= cell[2]):
                bad_box.append((key, field, f"glyphs {glyphs} outside {cell}"))
            if not (cell[1] <= yspan[0] and yspan[1] <= cell[3]):
                bad_box.append((key, field, "the box misses the record's line"))
            contain = ve._box_within_record(cell, yspan, xspan)
            if contain is not None:
                bad_box.append((key, field, contain))
            plan = ech.env_zoom(rec, field)
            problem = ve._zoom_plan_problem(plan, cell, yspan)
            if problem is not None:
                bad_plan.append((key, field, problem))
            else:
                windows.setdefault(len(plan["windows"]), set()).add(field)
    c.check(f"[{route}] every printed value's glyphs sit inside its box, on its own line",
            not bad_box, f"{len(bad_box)} bad, first: {bad_box[:3]}")
    c.check(f"[{route}] the engine accepts the close-up planned for every record "
            "and column", not bad_plan, f"{len(bad_plan)} refused, first: {bad_plan[:3]}")
    c.check(f"[{route}] a column beside the location columns gets one window, "
            "a far one two",
            "THY_LENGTH_MILES_AMT" in windows.get(1, ())
            and "THY_LANDMARK_SHORT_DESC" in windows.get(2, ())
            and set(windows) <= {1, 2}, f"windows={ {k: len(v) for k, v in windows.items()} }")
    return loc, size


def check_strips(pdf_b, loc):
    print("the close-up render:")
    by_pm = {rec["row"][ech._INDEX[SPEC.pm_col]]: rec for (rec,) in loc.values()}
    near = by_pm[f"{3 * 0.25:.3f}"]
    far = by_pm[f"{40 * 0.25:.3f}"]
    first = by_pm[f"{0:.3f}"]
    shots = {}
    for name, rec, field in (("near", near, "THY_LENGTH_MILES_AMT"),
                             ("far", far, "THY_LANDMARK_SHORT_DESC"),
                             ("first", first, "THY_TERRAIN_CODE")):
        page_no, cell, yspan, xspan = ech.env_box(rec, field)
        plan = ech.env_zoom(rec, field)
        img = ve._zoom_strip(pdf_b, page_no, cell, yspan, xspan, plan)
        shots[name] = (img, plan, rec)
    for name, (img, plan, rec) in shots.items():
        size = rec["geo"]["page"]["size"]
        c.check(f"[{name}] a bounded close-up with the red box drawn",
                img is not None and img.width <= ech.PANEL_PX + 2 * ve._CUT_PX + 40
                and img.height <= 900 and _red_pixels(img) > 50,
                f"size={img.size if img else None}")
        c.check(f"[{name}] the text renders at about {ech.EM_PX:.0f} px to the em",
                abs(plan["scale"] * size - ech.EM_PX) < 0.5
                or plan["scale"] in (ech._SCALE_MIN, ech._SCALE_MAX),
                f"scale={plan['scale']:.2f} size={size:.2f}")
    c.check("a two-window close-up carries the cut band, a one-window one does not",
            _has_cut_column(shots["far"][0]) and not _has_cut_column(shots["near"][0]))
    c.check("a page's first line shows joined to the column labels (one band)",
            len(ve._zoom_rows(shots["first"][1])) == 1
            and len(ve._zoom_rows(shots["far"][1])) == 2)


def check_refusals(pdf_b, loc, tmp):
    print("refusals:")
    rec = next(iter(loc.values()))[0]
    page_no, cell, yspan, xspan = ech.env_box(rec, "THY_LENGTH_MILES_AMT")
    good = ech.env_zoom(rec, "THY_LENGTH_MILES_AMT")
    x0, x1 = cell[0], cell[2]

    def plan(**kw):
        return {**good, **kw}

    cases = {
        "no plan": None,
        "a plan with no windows": plan(windows=[]),
        "a scale out of range": plan(scale=ve._ZOOM_SCALE_MAX + 1),
        "overlapping windows": plan(windows=[(x0 - 20, x1 + 5), (x1, x1 + 40)]),
        "windows out of order": plan(windows=[(x1 + 30, x1 + 60), (x0 - 20, x1 + 5)]),
        "the cell outside every window": plan(windows=[(x1 + 10, x1 + 60)]),
        "the cell split across two windows": plan(windows=[(x0 - 30, (x0 + x1) / 2),
                                                           ((x0 + x1) / 2 + 0.01, x1 + 30)]),
        "a band that misses the record": plan(band=(yspan[1] + 5, yspan[1] + 20)),
        "a render too large": plan(windows=[(0, 792)], header=None, band=(0, 612),
                                   scale=ve._ZOOM_SCALE_MAX),
    }
    for name, bad in cases.items():
        c.check(f"refused: {name}", ve._zoom_plan_problem(bad, cell, yspan) is not None)
    c.check("the planned close-up itself passes",
            ve._zoom_plan_problem(good, cell, yspan) is None)

    import pypdfium2 as pdfium
    rotated = tmp / "rotated.pdf"
    doc = pdfium.PdfDocument(str(pdf_b))
    try:
        doc[page_no - 1].set_rotation(90)
        doc.save(str(rotated))
    finally:
        doc.close()
    c.check("a rotated page renders no close-up",
            ve._zoom_strip(rotated, page_no, cell, yspan, xspan, good) is None)

    wrong = tmp / f"{_run_folder(tmp, DAY_B).name} clean_highway_route_010.pdf"
    shutil.copyfile(pdf_b, wrong)
    try:
        ech.env_locate(wrong, set())
        c.check("a print whose cover names another route refuses", False,
                "no error raised")
    except RouteIdentityError as e:
        c.check("a print whose cover names another route refuses (CMP-AUD-049)",
                "010" in str(e), str(e))


def _summary_rows(ev_path):
    from openpyxl import load_workbook
    wb = load_workbook(ev_path, read_only=True)
    try:
        ws = wb["Summary"]
        rows = [tuple("" if v is None else str(v) for v in r)
                for r in ws.iter_rows(values_only=True)]
        sheets = list(wb.sheetnames)
    finally:
        wb.close()
    head = next(i for i, r in enumerate(rows) if r[:2] == ("Column", "Route @ Post Mile"))
    entries = [r for r in rows[head + 1:] if r and r[0]
               and not r[1].startswith("no verifiable example")]
    misses = [r for r in rows[head + 1:] if r and r[0]
              and r[1].startswith("no verifiable example")]
    return entries, misses, sheets


def check_matrix_cell(out, cfg):
    print("the vs-Baseline cell, built through the app's path with evidence on:")
    lines = []
    res = baseline_matrix.build_baseline_cell(
        SOURCE, DAY_B, ROW, f"day:{DAY_A}", str(cfg / "store"),
        Events(on_log=lines.append),
        evidence={"enabled": True, "examples": 3, "layout": "both"})
    c.check("the cell builds", res.status == "ok", res.message)
    cmp_path = baseline_matrix.out_path(DAY_B, SOURCE, ROW, f"day:{DAY_A}")
    ev_path, img_dir = ve.sibling_paths(cmp_path)
    c.check("the evidence workbook and its image folder are written",
            ev_path.is_file() and img_dir.is_dir(),
            "\n      ".join([str(ev_path), *lines[-8:]]))
    if not ev_path.is_file():
        return
    entries, misses, sheets = _summary_rows(ev_path)
    want = {(col, new, _record(route, i, "")[col])
            for (route, i), (col, new) in CHANGES.items()}
    got = {(e[0], e[2], e[3]) for e in entries}
    c.check("an example for each change, none for the context column",
            {g[0] for g in got} == {w[0] for w in want}
            and len(entries) == len(CHANGES) and "THY_EXTRACT_DATE" not in str(got),
            f"got={sorted(g[0] for g in got)} misses={misses}")
    c.check("no changed column is left without an example", not misses, str(misses))
    c.check("each example shows the day under test's value against the baseline's",
            got == want, f"unexpected={sorted(got - want)[:2]} missing={sorted(want - got)[:2]}")
    legends = _legend_cells(ev_path, sheets)
    c.check("every image sheet's legend explains the close-up",
            legends and all("close-up" in text for text in legends), str(legends[:1]))
    from PIL import Image
    imgs = sorted(img_dir.glob("*.png"))
    c.check("both layouts rendered for every example",
            len(imgs) == 2 * len(want), f"{len(imgs)} images")
    bad = []
    for p in imgs:
        with Image.open(p) as im:
            limit = ve._STACK_W + 40 if p.name.endswith("_stacked.png") else 2 * ve._PAIR_SIDE_W + 200
            if im.width > limit or _red_pixels(im) < 100:
                bad.append((p.name, im.size))
    c.check("every image is within its layout's width and carries both red boxes "
            "(the long landmark's too)", not bad, str(bad[:3]))


def check_long_titles(tmp):
    print("a title too long for one line:")
    from PIL import Image
    title = (f"THY_LANDMARK_SHORT_DESC — SSOR-PROD {DAY_B} '{LONG_LANDMARK}'  vs  "
             f"SSOR-PROD {DAY_A} 'ORANGE COUNTY LINE AND SANTA ANA FREEWAY "
             "UNDERCROSSING NO 60'")
    sub = ("Route 010 @ 010 / ORA / 15 — the side-A print and the side-B print "
           "re-read and verified against the compared values")
    draw, start = ve._header_layout(title, sub, "", ve._TITLE_WRAP_W)
    lines = [text for _y, text, _f, fill in draw if fill == (20, 20, 20)]
    font = ve._font(26, True)
    c.check("the title wraps onto several lines, each within the picture",
            len(lines) >= 2
            and all(ve._text_w(t, font) <= ve._TITLE_WRAP_W - 32 for t in lines),
            f"{len(lines)} line(s)")
    c.check("...breaking only at spaces, so no character is lost",
            "".join(lines).replace(" ", "") == title.replace(" ", "")
            and all(t == t.strip() for t in lines))
    c.check("...and the content starts below the longer block", start > 84, str(start))
    short = ve._header_layout("T", "s", "", 1000)
    noted = ve._header_layout("T", "s", "n", 1000)
    c.check("a title block that fits lays out exactly as before (12 / 50 / 80; "
            "content from 84, or 114 with a note)",
            [y for y, *_ in short[0]] == [12, 50] and short[1] == 84
            and [y for y, *_ in noted[0]] == [12, 50, 80] and noted[1] == 114)
    tiny = Image.new("RGB", (120, 40), (255, 255, 255))
    widths = {}
    for name, compose in (("stacked", ve._compose_stacked), ("pair", ve._compose_pair)):
        for case, text in (("long", title), ("unbreakable", "X" * 400)):
            out = tmp / f"title_{name}_{case}.png"
            compose(text, sub, "A", tiny, "B", tiny, out)
            with Image.open(out) as im:
                widths[(name, case)] = im.width
    word = 32 + ve._text_w("X" * 400, font)
    c.check("a long title no longer widens the picture past the wrap width",
            widths[("stacked", "long")] == widths[("pair", "long")] == ve._TITLE_WRAP_W,
            str(widths))
    c.check("a single word wider than that widens it to fit, never cut",
            widths[("stacked", "unbreakable")] == widths[("pair", "unbreakable")] == word,
            f"{widths} word={word}")


def _legend_cells(ev_path, sheets):
    """The legend line (A2) of every per-column image sheet."""
    from openpyxl import load_workbook
    wb = load_workbook(ev_path, read_only=True)
    try:
        return [str(row[0] or "")
                for name in sheets if name not in ("Summary", "Ledger")
                for row in wb[name].iter_rows(min_row=2, max_row=2, values_only=True)]
    finally:
        wb.close()


def main():
    from playwright.sync_api import sync_playwright
    with temp_dir("tsmis_evch_out_") as out, temp_dir("tsmis_evch_cfg_") as cfg, \
            patch(paths, "OUTPUT_ROOT", out), patch(baseline_matrix, "OUTPUT_ROOT", out), \
            patch(settings, "CONFIG_FILE", cfg / "config.json"), pinned_site("main"):
        settings._cache = settings._cache_mtime = None
        with sync_playwright() as p:
            browser = _launch(p)
            if browser is None:
                print("no drivable Chromium-based browser — cannot print the fixtures")
                return 1
            try:
                page = browser.new_context().new_page()
                for day in (DAY_A, DAY_B):
                    for route in N_ROWS:
                        _print(page, _day_records(day, route),
                               _print_path(out, day, route), route)
            finally:
                browser.close()
        found = {route: check_reader_and_adapter(_print_path(out, DAY_B, route), route)
                 for route in N_ROWS}
        sizes = {route: size for route, (_loc, size) in found.items()}
        c.check("both prints are as small as the site's, 010 the denser (under 3 pt "
                "and under 2 pt)", sizes["005"] < 3.0 and sizes["010"] < 2.0,
                f"sizes={sizes}")
        pdf_b = _print_path(out, DAY_B)
        loc = found[ROUTE][0]
        check_strips(pdf_b, loc)
        check_refusals(pdf_b, loc, cfg)
        check_long_titles(cfg)
        check_matrix_cell(out, cfg)
    return c.summary()


if __name__ == "__main__":
    sys.exit(main())
