"""Trust the published Three Days and Three-way counts only for their own build.

Exercises both shipped writers and both matrix readers with small synthetic
workbooks. No external files, browser or Excel required.
"""
import json
import os
import sys

from _checklib import Checker, patch, scripts_path, temp_dir

scripts_path()

import consolidation_meta as cm  # noqa: E402
import matrix  # noqa: E402
import three_day as td  # noqa: E402
import three_day_matrix as tdm  # noqa: E402
import three_way as tw  # noqa: E402
import three_way_matrix as twm  # noqa: E402
from compare_core import CompareSchema  # noqa: E402

c = Checker()
HEADER = ["PM", "Width"]
SC = CompareSchema(report_name="Demo", header=HEADER, key_field=0)
TW = tw.ThreeWaySchema(
    "Demo", "segment", "segments", tuple(HEADER), 0, frozenset({"Width"}),
    SC, SC, {}, lambda route, key, sides: f"{route} / {key}")
ROWS = ([["001", "0.0", "3"]], [["001", "0.0", "2"]], [["001", "0.0", "2"]])


def _build(engine, path, **kwargs):
    if engine is td:
        return td.run(SC, ROWS, ("2026-01-01", "2026-01-02", "2026-01-03"), path,
                      **kwargs)
    return tw.run(TW, *ROWS, path, **kwargs)


def _damaged_counts(counts):
    data = counts.to_dict()
    broken = {
        "boolean version": {"version": True},
        "unhashable completion": {"completion": []},
        "failed completion": {"completion": "failed"},
        "missing counted columns": {"counted_columns": None},
        "invalid counted columns": {"counted_columns": "oops"},
        "negative counted columns": {"counted_columns": -1},
        "column lost": {"columns": {}},
        "corrupt breakdown": {"columns": {"Width": {"match": "oops"}}},
        "inconsistent totals": {"cells": dict.fromkeys(data["cells"], 0)},
        "unknown pairing": {"pairing_quality": "unknown"},
        "capped complete": {"pairing_quality": "capped"},
    }
    if isinstance(counts, td.ThreeDayCounts):
        broken["inconsistent pair totals"] = {"pairs": {}}
        pairs = data["pairs"]
        broken["boolean pair count"] = {
            "pairs": {**pairs, "1-2": {**pairs["1-2"], "differing_cells": True}}}
        broken["too many differing records"] = {
            "differing_records": {**data["differing_records"], "1-3": 2}}
    else:
        broken["impossible two-side total"] = {
            "two_side": {**data["two_side"], "tsn_arcgis": 1}}
    bad = []
    for label, edits in broken.items():
        try:
            if type(counts).from_dict({**data, **edits}) is not None:
                bad.append(f"{label} accepted")
        except Exception as e:  # noqa: BLE001 - report all failures at once
            bad.append(f"{label} raised {type(e).__name__}")
    c.check("damaged counts fail closed without raising", not bad, bad)
    partial = {**data, "pairing_quality": "capped", "completion": "partial"}
    c.check("a correctly flagged partial still has counts",
            type(counts).from_dict(partial) is not None)


def test_publication(tmp, engine, grid):
    key = engine.SIDECAR_KEY
    print(f"{key} publication:")
    path = tmp / f"{key}.xlsx"
    result = _build(engine, path)
    counts = engine.read_counts(path)
    c.check("writer and reader agree on a complete workbook",
            result.status == "ok" and result.sidecar_published and counts is not None
            and counts.completion == "complete", result.message)
    if counts is None:
        return
    _damaged_counts(counts)

    sidecar = cm.meta_path(path)
    original = json.loads(sidecar.read_text(encoding="utf-8"))
    partial = {**original, "completion": "partial", "skipped_inputs": 1}
    sentinel = sidecar.with_name(sidecar.name + ".tmp")
    sentinel.write_text(json.dumps(partial), encoding="utf-8")
    c.check("a current partial sentinel prevents old counts reading as complete",
            cm.read_outcome(path).source == "sentinel" and engine.read_counts(path) is None)
    sentinel.unlink()
    sidecar.write_text(json.dumps(partial), encoding="utf-8")
    c.check("completion and counts must agree in one sidecar",
            engine.read_counts(path) is None)
    changed = {**original[key], "completion": "partial"}
    sidecar.write_text(json.dumps({**partial, key: changed}), encoding="utf-8")
    c.check("a valid-looking edit to both completion claims loses its binding",
            engine.read_counts(path) is None)
    sidecar.write_text(json.dumps(original), encoding="utf-8")
    c.check("restored metadata is readable", engine.read_counts(path) == counts)

    stamp = path.stat().st_mtime_ns
    data = path.read_bytes()
    path.write_bytes(bytes([data[0] ^ 1]) + data[1:])
    os.utime(path, ns=(stamp, stamp))
    c.check("a same-size rewrite with restored timestamp loses its counts",
            engine.read_counts(path) is None)
    path.write_bytes(data)
    os.utime(path, ns=(stamp, stamp))
    c.check("restored workbook is readable", engine.read_counts(path) == counts)

    source = tmp / key
    source.mkdir()
    rec = {"built_at_mtime": path.stat().st_mtime, "completion": "complete",
           "input_fingerprint": matrix._cell_input_fingerprint(source),
           "producer_versions": matrix.producer_identity(),
           "counts_generation": original.get("counts_generation")}
    fresh = grid.cell_state(path, [], rec, (source,))
    c.check("a matching cache reads fresh", not fresh["stale"] and key in fresh, fresh)
    for label, older in (("absent", None),
                         ("from a previous build", {**rec, "counts_generation": "old"}),
                         ("with a conflicting completion", {**rec, "completion": "partial"})):
        stale = grid.cell_state(path, [], older, (source,))
        c.check(f"an input cache {label} cannot certify a fresh workbook",
                stale["stale"] and key not in stale, stale)

    # Complete consolidations can legitimately return True when metadata could
    # not be written. These comparisons require the metadata, even on a rerun
    # with identical counts and a sidecar from just a fraction of a second ago.
    with patch(cm, "write_outcome", lambda *_a, **_kw: True):
        result = _build(engine, path)
    c.check("losing publication without a write error fails the build",
            result.status == "error" and not result.sidecar_published, result.message)

    result = _build(engine, path, input_completion="partial")
    rec.update(built_at_mtime=path.stat().st_mtime, completion="partial",
               counts_generation=(result.producer_extra or {}).get("counts_generation"))
    observed = grid.cell_state(path, [], rec, (source,))
    c.check("published partial counts remain visible and retryable",
            result.status == "ok" and observed["stale"] and key in observed
            and observed["completion"] == "partial", observed)


def main():
    with temp_dir("tsmis_counts_") as tmp:
        test_publication(tmp, td, tdm)
        test_publication(tmp, tw, twm)
    return c.summary()


if __name__ == "__main__":
    sys.exit(main())
