"""build/check_clean_road_print.py — the Clean Road print reader (v0.48.0).

`clean_road_print.read_print` reads the site's `*_printAll` PDF back into the
Excel export's rows from the print's VECTOR structure (header cell rectangles,
glyph baselines, glyph gaps) with pypdfium2. This drives the shipped reader over
REAL Chromium prints of a synthetic Clean Road Ramp table — the same producer
(Chromium's Skia PDF backend) the site's prints come from — at two scales,
including the dense scale where neighbouring rows sit closer than pdfplumber's
3-pt default would separate:

  * every printed column is named back to its key by the site's label rule,
    and the unprinted columns come back blank;
  * every cell reads back exactly (multi-word text, dates, decimals), on every
    page (the header repeats), and the cover's ROUTE claim is returned;
  * a print with a column label the report doesn't have REFUSES by name;
  * a row carrying a cell beyond the header's columns (the site adding a body
    column without its header) refuses instead of shifting values;
  * a PDF that isn't a Clean Road print (no table), or a cover with no data
    page, refuses;
  * the site's closing line since the 2026-12-16 export ("Generated on
    12/16/2026, 9:13:25 PM", right-aligned under the table, its tail past the
    table's right edge) is not a record, and neither is a last page holding
    only that line or no text at all; the line before the end, another line in
    its place, and a text-less page before the last still refuse.

No corpus files: everything is generated here. Run with the build venv:
    build\\.venv\\Scripts\\python.exe build\\check_clean_road_print.py
"""
import html
import sys

from _checklib import Checker, scripts_path, temp_dir

scripts_path()

import clean_road_columns as crc  # noqa: E402
import clean_road_print as crp  # noqa: E402

c = Checker()

# A subset of the Ramp print's columns, in the site's order (the reader must
# not need every column printed — the site prints only what it sources).
COLUMNS = ["RAM_NETWORK_ID", "RAM_PRIMARY_DIRECTION_CODE", "RAM_DESIGN_CODE",
           "RAM_DESIGN_DESC", "RAM_BEGIN_DATE", "RAM_COUNTY_CODE", "RAM_ROUTE_NAME",
           "RAM_PM_PREFIX_CODE", "RAM_PM_LOC_AMT", "RAM_ON_OFF_CODE",
           "RAM_DESCRIPTION", "RAM_EXTRACT_DATE"]


def _rows(n):
    out = []
    for i in range(n):
        out.append({
            "RAM_NETWORK_ID": "2",
            "RAM_PRIMARY_DIRECTION_CODE": "N" if i % 2 else "S",
            "RAM_DESIGN_CODE": "DFLG"[i % 4],
            "RAM_DESIGN_DESC": ["D- Diamond Type Ramp", "F- Direct or Semi-Direct Connector (Right)",
                                "L- Loop-w/o Left Turn", "G- Loop w/ Left Turn"][i % 4],
            "RAM_BEGIN_DATE": f"0{1 + i % 9}/2{i % 9}/19{70 + i % 30}",
            "RAM_COUNTY_CODE": "LA." if i % 3 == 0 else "ORA",
            "RAM_ROUTE_NAME": "005",
            "RAM_PM_PREFIX_CODE": "R" if i % 5 == 0 else "",
            "RAM_PM_LOC_AMT": f"{i * 0.137:.3f}".rstrip("0").rstrip(".") or "0",
            "RAM_ON_OFF_CODE": ["ON", "OFF", "Z"][i % 3],
            "RAM_DESCRIPTION": f"005/NB OFF TO {['MAIN ST', 'EL CAMINO REAL', '7TH AVE RT'][i % 3]} {i}",
            "RAM_EXTRACT_DATE": "10/02/2026",
        })
    return out


def _header_html(key, label=None):
    text = label if label is not None else crc.printed_label(key, "RAM_")
    return "<br>".join(html.escape(part) for part in text.split("\n"))


def _table(columns, rows, *, bad_label=None, stray=False):
    head = "".join(
        f"<th>{_header_html(k, bad_label if (bad_label and i == 3) else None)}</th>"
        for i, k in enumerate(columns))
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(r[k])}</td>" for k in columns)
        + ("<td>STRAY</td>" if stray and n == 0 else "") + "</tr>"
        for n, r in enumerate(rows))
    return f'<table class="clh-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


# The site's closing line since the 2026-12-16 export, right-aligned under the
# table; on its own page when the table fills the last one. A last page with
# table lines and no text (route 099, 2026-12-15) is drawn the same way.
STAMP = "Generated on 12/16/2026, 9:13:25 PM"
TAIL_STAMP = f'<div style="text-align:right;font-size:9px">{STAMP}</div>'
TAIL_STAMP_PAGE = ('<div style="page-break-before:always;text-align:right;font-size:9px">'
                   f"{STAMP}</div>")
TAIL_EMPTY_PAGE = ('<div style="page-break-before:always;height:6px;'
                   'border-top:1px solid #e5e7eb;border-bottom:1px solid #e5e7eb"></div>')


def _page(columns, rows, *, font_px, route="005S", bad_label=None, stray=False,
          tail="", then=None):
    """`tail` = markup printed after the table; `then` = more rows printed
    after the tail as a second table on a new page (the header repeated)."""
    # The site's own print CSS (styles.css .clh-table + its @media print rules,
    # 9.1 capture) and the clh_printAll structure: a cover page, then the table
    # inside .clh-print-body scaled by `zoom` (the site scales to the sheet width).
    zoom = font_px / 11.2                 # .clh-table is 0.7rem = 11.2 px
    second = ("" if then is None else
              f'<div class="clh-print-body" style="zoom:{zoom:.4f};page-break-before:always">'
              f'<div class="clh-table-wrap">{_table(columns, then)}</div></div>')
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
<div>Clean Road File &mdash; Ramp</div><div>LOCATION CRITERIA:</div>
<table><tr><td>ROUTE</td><td></td><td>{route}</td></tr></table></div>
<div class="clh-print-body" style="zoom:{zoom:.4f}"><div class="clh-table-wrap">
{_table(columns, rows, bad_label=bad_label, stray=stray)}
</div></div>{tail}{second}</div></body></html>"""


def _print(page, markup, path):
    page.set_content(markup)
    page.pdf(path=str(path), format="Letter", landscape=True, print_background=True,
             margin={"top": "0.35in", "bottom": "0.35in", "left": "0.35in",
                     "right": "0.35in"})


def _read(pdf, **kw):
    """(PrintRead, None) or (None, the refusal's text)."""
    try:
        return crp.read_print(pdf, crc.RAMP, **kw), None
    except ValueError as e:
        return None, str(e)


def _last_page(pdf):
    """The last page's text lines, its rectangle count, and whether its last
    line reaches past the table's right edge (None when it has no table)."""
    import statistics

    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(str(pdf))
    try:
        page = doc[len(doc) - 1]
        try:
            glyphs, rects = crp._page_parts(page)
        finally:
            page.close()
    finally:
        doc.close()
    if not glyphs:
        return [], len(rects), None
    tol = crp.ROW_TOLERANCE_EM * (statistics.median(g[5] for g in glyphs) or 1.0)
    lines = crp._lines(glyphs, tol)
    try:
        edges, _keys, band, _top = crp._header(rects, glyphs, tol,
                                               crc.printed_columns(crc.RAMP), 0, pdf.name)
    except ValueError:
        return [crp._text(x) for x in lines], len(rects), None
    past = max((g[1] + g[2]) / 2 for g in lines[-1]) >= edges[-1][1]
    return [crp._text(x) for x in lines], len(rects), past


def _hyphen_marks(pdf):
    """How many characters pdfium marks as line-end hyphens on the last page."""
    import pypdfium2 as pdfium
    import pypdfium2.raw as pdfium_c
    doc = pdfium.PdfDocument(str(pdf))
    try:
        tp = doc[len(doc) - 1].get_textpage()
        try:
            return sum(1 for i in range(tp.count_chars())
                       if pdfium_c.FPDFText_IsHyphen(tp.raw, i))
        finally:
            tp.close()
    finally:
        doc.close()


def _launch(p):
    for channel in ("chromium", "msedge", "chrome"):
        try:
            return p.chromium.launch(headless=True, channel=channel)
        except Exception as e:  # noqa: BLE001
            print(f"  (channel {channel} unavailable: {type(e).__name__})")
    return None


def main():
    from playwright.sync_api import sync_playwright
    rows = _rows(240)
    with temp_dir("tsmis_crprint_") as tmp, sync_playwright() as p:
        browser = _launch(p)
        if browser is None:
            print("no drivable Chromium-based browser — cannot print the fixtures")
            return 1
        try:
            page = browser.new_context().new_page()
            hyphen_marks = 0
            for font_px in (7, 2.2):
                pdf = tmp / f"ramp_{font_px}.pdf"
                _print(page, _page(COLUMNS, rows, font_px=font_px), pdf)
                read = crp.read_print(pdf, crc.RAMP)
                c.check(f"[{font_px}px] the print spans several data pages (header repeats)",
                        read.pages >= 3, f"pages={read.pages}")
                c.check(f"[{font_px}px] every printed column is named back to its key",
                        list(read.printed) == COLUMNS, f"printed={read.printed}")
                c.check(f"[{font_px}px] every record reads back (none merged or lost)",
                        len(read.rows) == len(rows), f"{len(read.rows)} of {len(rows)}")
                idx = {k: i for i, k in enumerate(crc.RAMP.header)}
                bad = [(n, k, r[idx[k]], want[k]) for n, (r, want) in enumerate(zip(read.rows, rows))
                       for k in COLUMNS if r[idx[k]] != want[k]]
                c.check(f"[{font_px}px] every cell reads back exactly", not bad, f"first: {bad[:3]}")
                blank = all(r[idx[k]] == "" for r in read.rows
                            for k in crc.RAMP.header if k not in COLUMNS)
                c.check(f"[{font_px}px] the columns the print leaves out come back blank", blank)
                c.check(f"[{font_px}px] the cover's ROUTE claim is returned",
                        read.route_claim == "005S", repr(read.route_claim))
                # The closing line under the table, as every 2026-12-16 print ends.
                pdf = tmp / f"ramp_{font_px}_stamp.pdf"
                _print(page, _page(COLUMNS, rows, font_px=font_px, tail=TAIL_STAMP), pdf)
                lines, _n, past = _last_page(pdf)
                c.check(f"[{font_px}px] the fixture's closing line is the last page's last line "
                        "and reaches past the table's right edge (as on 12/16)",
                        bool(lines) and lines[-1] == STAMP and past is True,
                        f"last line {lines[-1:]!r}, past the edge: {past}")
                stamped, why = _read(pdf)
                c.check(f"[{font_px}px] the closing line under the table is not a record",
                        stamped is not None and stamped.rows == read.rows
                        and stamped.printed == read.printed, why or
                        f"{len(stamped.rows)} rows of {len(read.rows)}")
                stamped_geo, why = _read(pdf, geometry=True)
                c.check(f"[{font_px}px] ... nor a record's place for the evidence images",
                        stamped_geo is not None and stamped_geo.rows == read.rows
                        and len(stamped_geo.geometry) == len(read.rows), why)
                marked = _hyphen_marks(pdf)
                hyphen_marks += marked
                c.check(f"[{font_px}px] every '-' reads back as '-' on the closing line's page "
                        f"({marked} of them marked by pdfium as line-end hyphens)",
                        stamped is not None and stamped.rows == read.rows
                        and not any("\ufffe" in v for r in stamped.rows for v in r))
            if not hyphen_marks:
                print("  note: pdfium marked no '-' as a line-end hyphen in these fixtures, "
                      "so the reader's '-' mapping went unexercised")
            # refusals
            pdf = tmp / "bad_label.pdf"
            _print(page, _page(COLUMNS, rows[:20], font_px=7, bad_label="BOGUS\nCOLUMN"), pdf)
            try:
                crp.read_print(pdf, crc.RAMP)
                c.check("an unknown printed column refuses", False, "no error raised")
            except ValueError as e:
                c.check("an unknown printed column refuses, naming the label",
                        "BOGUS" in str(e), str(e))
            pdf = tmp / "stray_cell.pdf"
            _print(page, _page(COLUMNS, rows[:20], font_px=7, stray=True), pdf)
            try:
                crp.read_print(pdf, crc.RAMP)
                c.check("a cell beyond the header's columns refuses", False, "no error raised")
            except ValueError as e:
                c.check("a cell beyond the header's columns refuses (text outside every column)",
                        "outside every column" in str(e), str(e))
            pdf = tmp / "cover_only.pdf"
            page.set_content("<p>LOCATION CRITERIA: ROUTE 005</p>")
            page.pdf(path=str(pdf), format="Letter", landscape=True)
            try:
                crp.read_print(pdf, crc.RAMP)
                c.check("a cover with no data page refuses", False, "no error raised")
            except ValueError as e:
                c.check("a cover with no data page refuses", "no data pages" in str(e), str(e))
            pdf = tmp / "not_a_print.pdf"
            page.set_content("<p>cover</p><div style='page-break-before:always'>"
                             "just some text, no table</div>")
            page.pdf(path=str(pdf), format="Letter", landscape=True)
            try:
                crp.read_print(pdf, crc.RAMP)
                c.check("a PDF without the print's table refuses", False, "no error raised")
            except ValueError as e:
                c.check("a PDF without the print's table refuses", "no table" in str(e), str(e))
            # The last page that is not a data page (2026-12-15 and -16 prints).
            pdf = tmp / "short.pdf"
            _print(page, _page(COLUMNS, rows[:20], font_px=7), pdf)
            short, why = _read(pdf)
            c.check("a 20-row print reads (the baseline for the cases below)",
                    short is not None and len(short.rows) == 20, why)
            pdf = tmp / "stamp_own_page.pdf"
            _print(page, _page(COLUMNS, rows[:20], font_px=7, tail=TAIL_STAMP_PAGE), pdf)
            lines, _n, past = _last_page(pdf)
            c.check("the fixture's last page holds the closing line alone, no table",
                    lines == [STAMP] and past is None, f"{lines!r}")
            got, why = _read(pdf)
            c.check("a last page holding only the closing line is skipped",
                    got is not None and got.rows == short.rows and got.pages == short.pages + 1,
                    why or f"{len(got.rows)} rows, {got.pages} pages")
            pdf = tmp / "empty_last_page.pdf"
            _print(page, _page(COLUMNS, rows[:20], font_px=7, tail=TAIL_EMPTY_PAGE), pdf)
            lines, n_rects, _past = _last_page(pdf)
            c.check("the fixture's last page has lines drawn and no text (route 099, 12/15)",
                    lines == [] and n_rects > 0, f"{lines!r}, {n_rects} rectangles")
            got, why = _read(pdf)
            c.check("a last page with no text is skipped",
                    got is not None and got.rows == short.rows and got.pages == short.pages + 1,
                    why or f"{len(got.rows)} rows, {got.pages} pages")
            # ... and everything else around it still refuses.
            for name, kw, want, what in (
                    ("stamp_mid.pdf", dict(tail=TAIL_STAMP, then=rows[20:40]),
                     "'Generated on' line before the end",
                     "the closing line before the last page refuses"),
                    ("other_line.pdf",
                     dict(tail=TAIL_STAMP.replace("Generated on", "Printed on")),
                     "outside every column",
                     "another line in the closing line's place refuses"),
                    ("empty_mid.pdf", dict(tail=TAIL_EMPTY_PAGE, then=rows[20:40]),
                     "carries no text",
                     "a page with no text before the last refuses")):
                pdf = tmp / name
                _print(page, _page(COLUMNS, rows[:20], font_px=7, **kw), pdf)
                got, why = _read(pdf)
                c.check(what, got is None and want in why,
                        why or f"read {len(got.rows)} rows, no error")
        finally:
            browser.close()
    # The label rule is the site's: spot-check the abbreviations + the balanced split.
    c.check("label rule: PREFIX/SUFFIX abbreviate and split at the balanced cut",
            crc.printed_label("RAM_PM_PREFIX_CODE", "RAM_") == "PM_PFX\nCODE"
            and crc.printed_label("THY_LT_O_SHD_TOT_WIDTH_AMT", "THY_") == "LT_O_SHD_TOT\nWIDTH_AMT"
            and crc.printed_label("RAM_DESCRIPTION", "RAM_") == "DESCRIPTION",
            [crc.printed_label("RAM_PM_PREFIX_CODE", "RAM_"),
             crc.printed_label("THY_LT_O_SHD_TOT_WIDTH_AMT", "THY_")])
    return c.summary()


if __name__ == "__main__":
    sys.exit(main())
