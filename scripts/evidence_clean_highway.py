"""Clean Road Highway adapter for the visual-evidence generator (visual_evidence),
the TSMIS-vs-TSMIS lane only.

Clean Road Highway (PDF) is compared against two things: TSN, whose side is
the CA HIGHWAYS Excel extract (no print to crop, so that lane carries no
evidence), and another TSMIS print of itself, either an earlier export day
(the vs-Baseline matrix) or another environment (the Everything matrix). Both
sides of that second kind are the site's own per-route prints, so each panel
is a crop of a print, as the 2026-08-05 rule requires.

The print is one wide HTML table scaled to fit a landscape page: 52 columns
of 1.4 to 3.1 pt text. A full-width strip like the other reports' would be
unreadable, so this adapter also plans a CLOSE-UP (`env_zoom`): the engine
renders only the planned regions at a scale that makes the text about 22
pixels to the em, and joins them with a marked cut where the close-up skips
part of the page. The close-up holds the column labels, the record's
location columns (county through PM suffix, so a reader can see WHICH row
is boxed) and the compared cell with its neighbours.

Where things are comes from `clean_road_print.read_print(geometry=True)`, the
same walk the comparison's conversion reads the values with, so a box can
never land on a different row than the one compared. A record is keyed the
way the comparison publishes it: the env comparison's own schema derives the
key from the same loaded row the comparison built, and the route is the one
the conversion confirmed (the cover page's claim, corroborated by the file
name; CMP-AUD-049).

Console-free; pypdfium2 is gated by the reader and the engine.
"""
import logging
from collections import defaultdict
from pathlib import Path

import clean_road_columns as crc
import clean_road_consolidate as crcon
import clean_road_print as crp
import compare_env as ce
import paths
from compare_core import _xl_trim, published_key_text
from compare_tsn_common import row_has_data
from pdf_table_lib import norm_route, require_document_route

log = logging.getLogger("tsmis.evidence")

SPEC = crc.HIGHWAY
REPORT_LABEL = SPEC.label
KEY_LABEL = SPEC.pm_col
_INDEX = {k: i for i, k in enumerate(SPEC.header)}

# The record's location columns, in print order: county, route, route suffix,
# PM prefix, begin PM, end PM, PM suffix. Every close-up shows them.
IDENTITY_COLUMNS = (SPEC.county_col, SPEC.pm_suffix_col)

# The close-up: the em size in pixels the text is rendered at, and the width
# in pixels one panel may take (the side-by-side layout's panel width, so
# neither layout has to shrink the strip).
EM_PX = 22.0
PANEL_PX = 1300.0
_SCALE_MIN, _SCALE_MAX = 4.0, 24.0
_CUT_PT_EM = 1.2           # a cut between two windows costs about this many ems
_JOIN_EM = 4.5             # rows this close under the labels show, uncut (about two lines)


# --------------------------------------------------------------------------- #
# keys — the env comparison's own derivation
# --------------------------------------------------------------------------- #
_SCHEMA = None


def _env_schema():
    """The schema the cross-environment comparison builds for this report
    (`compare_env_editions.CLEAN_HIGHWAY_PDF`): its key column and its
    physical-key normalizer, so a record's key text is derived exactly the
    way the Comparison sheet's key cell was."""
    global _SCHEMA
    if _SCHEMA is None:
        import compare_env_editions as cee
        _SCHEMA = cee.CLEAN_HIGHWAY_PDF._schema(list(SPEC.header), "A", "B")
    return _SCHEMA


def _loaded_row(route, row):
    """The row as the comparison loaded it: the conversion writes blank cells
    as empty, the loader reads them back as None, the route leads."""
    return [route] + [v if v else None for v in row]


def env_fields():
    """The env comparison's columns minus the key (the begin PM)."""
    return [f for f in SPEC.header if f != KEY_LABEL]


def tsmis_pdf_path(pdf_dir, route):
    """The route's print in a run folder (dated names first, legacy second)."""
    return paths.resolve_route_file(pdf_dir, f"{SPEC.key}_route_{route}.pdf")


# --------------------------------------------------------------------------- #
# locate
# --------------------------------------------------------------------------- #
def env_locate(pdf_path, needed_keys):
    """{published key text: [record]} in one per-route print. A record
    carries the read row, its geometry, its neighbours' lines on the same
    page and the source path.

    CMP-AUD-049: raises pdf_table_lib.RouteIdentityError when the cover's
    route claim doesn't confirm the route the file name gives."""
    read = crp.read_print(pdf_path, SPEC, geometry=True)
    name = Path(pdf_path).name
    m = crcon._ROUTE_FROM_NAME.search(Path(pdf_path).stem)
    file_route = norm_route(m.group(1)) if m else None
    claims = [norm_route(read.route_claim)] if read.route_claim else []
    require_document_route(name, file_route, claims,
                           claim_desc="the cover page's \"ROUTE <r>\" line")
    route = ce._norm_route_key(claims[0])
    sc = _env_schema()
    wanted = set(needed_keys)
    found = defaultdict(list)
    geo = read.geometry
    for i, (row, g) in enumerate(zip(read.rows, geo)):
        loaded = _loaded_row(route, row)
        if not row_has_data(loaded[1:]):
            continue
        try:
            key = published_key_text(sc, loaded)
        except ValueError:   # silent-ok: a row the comparison could not key is no example; a key never found is reported as a miss
            continue
        if key not in wanted:
            continue
        prev = geo[i - 1] if i and geo[i - 1]["page"] is g["page"] else None
        nxt = (geo[i + 1] if i + 1 < len(geo) and geo[i + 1]["page"] is g["page"]
               else None)
        found[key].append({
            "row": row, "geo": g, "src": str(pdf_path),
            "prev": (prev["top"], prev["bottom"]) if prev else None,
            "next": (nxt["top"], nxt["bottom"]) if nxt else None})
    return found


def env_value(rec, field):
    """The value this print record carries for a column, in the form the
    comparison compared (the loader's text, Excel-trimmed)."""
    return _xl_trim(rec["row"][_INDEX[field]] or "")


# --------------------------------------------------------------------------- #
# geometry
# --------------------------------------------------------------------------- #
def _column(rec, field):
    """The column's index in this page's printed order, or None when the
    print doesn't carry it."""
    keys = rec["geo"]["page"]["keys"]
    return keys.index(field) if field in keys else None


def env_box(rec, field):
    """(page_no, cell_box, record_yspan, table_xspan) for one column's cell.
    The cell box is the column's own printed range across the record's line,
    so a blank cell is boxed where its value would print."""
    t = _column(rec, field)
    if t is None:
        return None
    g = rec["geo"]
    page = g["page"]
    edges = page["edges"]
    size = page["size"]
    x0, x1 = edges[t]
    pad = 0.25 * size
    return (page["page"],
            (x0 + 0.3, g["top"] - pad, x1 - 0.3, g["bottom"] + pad),
            (g["top"], g["bottom"]),
            (edges[0][0], edges[-1][1]))


def _width(edges, lo, hi):
    return edges[hi][1] - edges[lo][0]


def _grow(edges, lo, hi, budget, floor, ceiling):
    """Widen the window [lo, hi] one whole column at a time, right then
    left, while it fits `budget` and stays inside [floor, ceiling]."""
    while True:
        grew = False
        for side in (1, -1):
            nlo, nhi = (lo, hi + 1) if side == 1 else (lo - 1, hi)
            if nlo < floor or nhi > ceiling:
                continue
            if _width(edges, nlo, nhi) <= budget:
                lo, hi, grew = nlo, nhi, True
        if not grew:
            return lo, hi


def env_zoom(rec, field):
    """The close-up plan the engine renders this record's cell with:

      scale    pixels per PDF point (the text at about EM_PX to the em);
      windows  the page's x ranges to show, left to right — the location
               columns and the compared cell's neighbourhood, one window
               when they fit together, two with a marked cut otherwise;
      header   the column labels' band; band = the record's line with half a
               neighbouring line above and below;
      pad      the record box's margin.

    None when this record can't be planned (the column isn't printed)."""
    t = _column(rec, field)
    if t is None:
        return None
    g = rec["geo"]
    page = g["page"]
    edges, keys, size = page["edges"], page["keys"], page["size"]
    n = len(edges)
    scale = min(_SCALE_MAX, max(_SCALE_MIN, EM_PX / size))
    budget = PANEL_PX / scale
    cut = _CUT_PT_EM * size
    a = keys.index(IDENTITY_COLUMNS[0]) if IDENTITY_COLUMNS[0] in keys else None
    b = keys.index(IDENTITY_COLUMNS[1]) if IDENTITY_COLUMNS[1] in keys else None
    if a is None or b is None or b < a:
        spans = [_grow(edges, t, t, budget, 0, n - 1)]
    elif (a - 1 <= t <= b + 1
          or _width(edges, min(a, t), max(b, t)) <= budget):
        # Together they fit, or the cell touches the location columns (a cut
        # with nothing skipped would only mislead): one window.
        spans = [_grow(edges, min(a, t), max(b, t), budget, 0, n - 1)]
    else:
        room = budget - _width(edges, a, b) - cut
        if t > b:
            lo, hi = _grow(edges, t, t, room, b + 2, n - 1)
            spans = [(a, b), (lo, hi)]
        else:
            lo, hi = _grow(edges, t, t, room, 0, a - 2)
            spans = [(lo, hi), (a, b)]
    windows = [(edges[lo][0] - 0.6, edges[hi][1] + 0.6) for lo, hi in spans]
    head_top, head_bottom = page["header"]
    margin = 0.4 * size
    top = rec["prev"][0] - margin if rec["prev"] else head_bottom
    if top - head_bottom < _JOIN_EM * size:
        top = head_bottom          # a line or two under the labels: show them, no cut
    bottom = (rec["next"][1] + margin if rec["next"]
              else g["bottom"] + 1.2 * size)
    bottom = min(bottom, page["height"])
    return {"scale": scale, "windows": windows,
            "header": (max(0.0, head_top - margin), head_bottom),
            "band": (top, bottom),
            "pad": 0.35 * size}
