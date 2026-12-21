"""Golden check for the TSN library normalization-version freshness (D2).

The library stores ALREADY-NORMALIZED values, so a normalizer fix shipped
without a rebuild silently "looks unfixed" — it happened twice in the field
(v0.17.6, v0.18.3: 43 phantom Intrte-Postmile diffs until a manual Settings
rebuild). D2 stamps every build with the catalog's `normalization_version` and
folds it into `status()["current"]` (fail-safe: an absent/mismatched stamp is
STALE), and `ensure_current()` — called by the matrix/by-day compare paths —
auto-rebuilds a stale library from its retained raw before the comparison
reads it.

Locks:
  * an UNSTAMPED consolidated workbook reads stale (the pre-D2 upgrade case);
  * a WRONG-version stamp reads stale; the matching version reads current;
  * ensure_current rebuilds a stale library through the real build path
    (stamping it), then no-ops once current;
  * a copied library keeps complete producer claims through an actual private
    comparison capture only when both the original and copied files are fresh;
  * a stale consolidated workbook with deleted, unreadable, or ambiguous raw
    returns a typed ERROR and is never compared;
  * the registered not-built/no-raw state retains its existing None/UX contract;
  * the matrix + by-day compare paths consume that error and stop before their
    shared comparison boundary.

Run with the build venv:
    build\\.venv\\Scripts\\python.exe build\\check_tsn_freshness.py
"""
import json
import os
import shutil
import sys
import tempfile
import time
import types
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import consolidation_meta
import day_matrix
import matrix
import matrix_build
import outcome
import paths
import tsn_library
from events import ConsolidateResult, Events
from openpyxl import Workbook

_fail = []
REPORT = "ramp_detail"          # a real registered key (statewide xlsx raw)


def check(name, cond, detail=""):
    if cond:
        print(f"  ok: {name}")
    else:
        print(f"FAIL: {name}" + (f"\n      {detail}" if detail else ""))
        _fail.append(name)


def _wb(path):
    wb = Workbook()
    wb.active.title = "x"
    wb.active.append(["h"])
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def _copied_library(tmp):
    """Copy a synthetic library between two data roots. No consumer may rewrite it."""
    original, copy = tmp / "first", tmp / "second"
    claims = {"report_date": "2025-09-15"}
    version = tsn_library.get(REPORT).normalization_version
    with patch.object(paths, "TSN_LIBRARY_ROOT", original):
        raw = tsn_library.raw_dir(REPORT) / "sample.xlsx"
        cons = tsn_library.consolidated_path(REPORT)
        _wb(raw)
        _wb(cons)
        built = cons.stat().st_mtime
        os.utime(raw, (built - 100, built - 100))
        manifest = tsn_library._raw_manifest(REPORT)
        identity = tsn_library.normalized_workbook_identity(cons)
        token = tsn_library.canonical_normalized_identity_token(REPORT, manifest, identity)
        extra = {"tsn_normalization_version": version, "tsn_raw_manifest": manifest,
                 "tsn_normalized_workbook_identity": identity,
                 "tsn_artifact_identity_token": token, "tsn_source_claims": claims}
        assert consolidation_meta.write_outcome(cons, ConsolidateResult(status="ok"),
                                                extra=extra)
        assert tsn_library.status(REPORT)["current"]
    shutil.copytree(original, copy)
    with patch.object(paths, "TSN_LIBRARY_ROOT", copy), patch.object(tempfile, "tempdir", str(tmp)):
        raw = tsn_library.raw_dir(REPORT) / raw.name
        cons = tsn_library.consolidated_path(REPORT)
        meta = consolidation_meta.meta_path(cons)
        before = meta.read_bytes()
        payload = json.loads(before)
        moved = built + 60
        os.utime(cons, (moved, moved))
        copied_stamp = cons.stat().st_mtime_ns
        source = tsn_library.resolve(REPORT)
        check("an identical copy keeps its content token and complete outcome",
              source["identity_token"] == token and source["completion"] == outcome.COMPLETE)
        _, still_current = matrix_build.tsn_identity_check_for(REPORT, source)
        with patch.object(tsn_library, "build_consolidated") as rebuild:
            check("the copy is reused without an auto-rebuild",
                  tsn_library.ensure_current(REPORT, source=source) is None
                  and not rebuild.called)
        with matrix_build.captured_tsn_workbook(cons, identity) as captured:
            origin = consolidation_meta.read_extra(captured, matrix_build.TSN_CAPTURE_ORIGIN_KEY)
            check("the private capture retains the original claims and provenance",
                  consolidation_meta.read_completion(captured) == outcome.COMPLETE
                  and all(consolidation_meta.read_extra(captured, k) == v
                          for k, v in extra.items())
                  and origin["identity"] == identity
                  and Path(origin["selection"]) == cons.resolve())
        check("no stamp or source data was rewritten",
              meta.read_bytes() == before and cons.stat().st_mtime_ns == copied_stamp
              and tsn_library.normalized_workbook_identity(cons) == identity)

        def rejected(label):
            state = tsn_library.status(REPORT)
            check(label, not state["current"] and state["identity_token"] is None
                  and not still_current()
                  and consolidation_meta.read_completion(cons) != outcome.COMPLETE)

        for path, label in ((raw, "raw"), (cons, "normalized")):
            data = path.read_bytes()
            stamp = path.stat().st_mtime_ns
            path.write_bytes(bytes([data[0] ^ 1]) + data[1:])
            os.utime(path, ns=(stamp, stamp))
            rejected(f"a same-size {label} edit with the same timestamp is rejected")
            path.write_bytes(data)
            os.utime(path, ns=(stamp, stamp))
        os.utime(raw, (built + 5, built + 5))
        rejected("the copy cannot hide raw newer than the original build")
        os.utime(raw, (built - 100, built - 100))
        os.utime(cons, (built - 10, built - 10))
        check("a copy timestamp rounded down but still fresh is reusable", still_current())
        os.utime(cons, (built - 200, built - 200))
        rejected("the copy itself must also be at least as new as the raw")
        os.utime(cons, (moved, moved))
        for key, value in (("tsn_normalization_version", version - 1),
                           ("tsn_artifact_identity_token", "wrong"),
                           ("tsn_raw_manifest", None),
                           ("tsn_normalized_workbook_identity", None),
                           ("built_at_mtime", True), ("completion", "partial"),
                           ("skipped_inputs", 1), ("untrusted", True)):
            meta.write_text(json.dumps({**payload, key: value}), encoding="utf-8")
            rejected(f"copy: invalid {key} is rejected")
        meta.write_bytes(before)
        sentinel = meta.with_name(meta.name + ".tmp")
        sentinel.write_bytes(before)
        rejected("an unfinished publication cannot certify a copied library")
        sentinel.unlink()
        foreign = tmp / "foreign" / cons.name
        foreign.parent.mkdir()
        shutil.copy2(cons, foreign)
        foreign_meta = consolidation_meta.meta_path(foreign)
        foreign_meta.parent.mkdir(exist_ok=True)
        shutil.copy2(meta, foreign_meta)
        check("the mtime exception never applies outside the canonical library",
              consolidation_meta.read_outcome(foreign) is None
              and tsn_library.ensure_current(REPORT, source={
                  "kind": "consolidated", "path": str(foreign)}).status == "error")
        selection = tsn_library.create_explicit_selection(foreign)
        os.utime(foreign, (moved + 10, moved + 10))
        check("a changed explicit pick still needs to be picked again",
              tsn_library.resolve(REPORT, selected_file=selection)["kind"] == "missing_explicit")
        check("the restored canonical copy is current again", still_current())

        # A deterministic rebuild can produce the same bytes. An old sidecar
        # must not stand in for the new publication if its write was lost.
        result = ConsolidateResult(status="ok", output_path=str(cons))
        result.tsn_raw_manifest = manifest
        builder = types.SimpleNamespace(build_into=lambda *_a, **_kw: result)
        with patch.object(tsn_library.importlib, "import_module", return_value=builder), \
                patch.object(consolidation_meta, "write_outcome", return_value=True):
            rebuilt = tsn_library.build_consolidated(REPORT, force=True)
        check("a fresh build must still verify its own exact publication",
              rebuilt.status == "error" and not rebuilt.sidecar_published)


def main():
    with tempfile.TemporaryDirectory(prefix="tsmis_tsncopy_") as folder:
        _copied_library(Path(folder))
    tmp = Path(tempfile.mkdtemp(prefix="tsmis_tsnfresh_"))
    rawd = tmp / "raw"
    cons = tmp / "consolidated" / "tsn_ramp_detail_normalized.xlsx"
    saved = (tsn_library.raw_dir, tsn_library.consolidated_path,
             tsn_library.importlib.import_module)
    tsn_library.raw_dir = lambda r: rawd
    tsn_library.consolidated_path = lambda r: cons
    spec_version = tsn_library.get(REPORT).normalization_version
    builds = []

    def _stub_build_into(raw_dir, out_path, events=None, confirm_overwrite=None):
        builds.append(str(out_path))
        _wb(Path(out_path))
        result = ConsolidateResult(status="ok", message="stub built",
                                   output_path=str(out_path))
        # Production TSN builders must bind the exact raw member names + bytes.
        # The freshness stub models that same mandatory certificate; a bare
        # success result is intentionally non-reusable.
        result.tsn_raw_manifest = tsn_library._raw_manifest(REPORT)
        return result

    stub_mod = types.SimpleNamespace(build_into=_stub_build_into)
    tsn_library.importlib = types.SimpleNamespace(
        import_module=lambda name: stub_mod)
    try:
        # raw present + consolidated FRESHER by mtime, but NO stamp -> stale
        rawd.mkdir(parents=True)
        raw = rawd / "TSN export.xlsx"
        _wb(raw)
        t = time.time()
        os.utime(raw, (t - 100, t - 100))
        _wb(cons)
        os.utime(cons, (t, t))
        st = tsn_library.status(REPORT)
        check("unstamped library reads STALE (fail-safe pre-D2 upgrade)",
              st["current"] is False and st["normalization_current"] is False)

        # a WRONG version stamp -> still stale
        ok_result = ConsolidateResult(status="ok", message="x",
                                      output_path=str(cons))
        assert consolidation_meta.write_outcome(
            cons, ok_result, extra={"tsn_normalization_version": spec_version - 1})
        check("wrong-version stamp reads STALE",
              tsn_library.status(REPORT)["current"] is False)

        # ensure_current: rebuilds through the real path, stamps, then no-ops
        logs = []
        res = tsn_library.ensure_current(REPORT, events=Events(on_log=logs.append))
        check("stale library auto-rebuilds (announced)",
              res is not None and res.status == "ok" and len(builds) == 1
              and any("rebuilding" in m for m in logs), f"logs={logs}")
        check("...the rebuild is STAMPED with the current version",
              consolidation_meta.read_extra(
                  cons, "tsn_normalization_version") == spec_version)
        check("...status now current",
              tsn_library.status(REPORT)["current"] is True)
        check("...ensure_current no-ops once current",
              tsn_library.ensure_current(REPORT) is None and len(builds) == 1)

        # CMP-AUD-081: a canonical library that ensure_current WOULD rebuild must
        # read the dependent Matrix cell STALE in the snapshot — not only heal at
        # build time. The mechanism is deliberate: status() nulls the CONSUMER
        # identity token when the library is not current (`identity_token if current
        # else None`), so resolve() hands the snapshot identity=None and a cell built
        # against the prior current token reads stale via the identity gate — even
        # though the consolidated BYTES/mtime are unchanged. This closes the finding's
        # exact "resolve returns the consolidated mtime and the snapshot reports
        # fresh" case, now that consolidated resolution carries an identity token
        # (CMP-AUD-105). The normalizer-version cause reaches the SAME
        # current=False -> None-token path (the wrong-version stamp above already
        # proves a version bump reads not-current).
        cons_m = cons.stat().st_mtime
        src_ok = tsn_library.resolve(REPORT)
        token = src_ok.get("identity_token")
        check("resolve() on a CURRENT library returns a bound (non-null) identity token",
              token is not None)

        def _tsn_sources(src):
            return [{"name": "cell", "present": True, "mtime": cons_m - 50},
                    {"name": "tsn",
                     "present": src.get("kind") in ("file", "consolidated"),
                     "mtime": src.get("mtime"),
                     "identity": src.get("identity_token"),
                     "identity_required": True}]

        # A cell built against the current library records that exact token.
        rec = {"verdict": "match", "diff_cells": 0, "one_sided": 0,
               "built_at_mtime": cons_m, "completion": "complete",
               "producer_versions": matrix.producer_identity(),
               "source_identities": {"tsn": token}}
        check("a current library reads the cell fresh",
              matrix._staleness(cons_m, _tsn_sources(src_ok), rec, (), None)["stale"]
              is False)

        # Drift: make the RAW newer than the consolidated -> the library is stale
        # (ensure_current would rebuild), but the consolidated bytes/mtime are
        # untouched.
        os.utime(raw, (cons_m + 200, cons_m + 200))
        src_stale = tsn_library.resolve(REPORT)
        check("a would-rebuild library reads not-current + nulls the consumer token"
              " (bytes/mtime unchanged)",
              tsn_library.status(REPORT)["current"] is False
              and src_stale.get("identity_token") is None
              and src_stale.get("mtime") == src_ok.get("mtime"))
        st_stale = matrix._staleness(cons_m, _tsn_sources(src_stale), rec, (), None)
        check("...so the dependent cell reads STALE (source_identity_changed)",
              st_stale["stale"] is True
              and st_stale["reason"] == "source_identity_changed", st_stale["reason"])
        # RED: were the token RETAINED despite the stale library (no nulling), every
        # signal would match and the cell would read FRESH — the finding's defect.
        red = matrix._staleness(
            cons_m, _tsn_sources(dict(src_stale, identity_token=token)), rec, (), None)
        check("...(red) a retained token would have read FRESH", red["stale"] is False)
        os.utime(raw, (cons_m - 100, cons_m - 100))   # restore -> library current again

        raw_bytes = raw.read_bytes()

        # A deleted raw source invalidates even a previously current workbook.
        # This used to return None (the same result as "already current"), after
        # which both matrices proceeded with the stale consolidated bytes.
        for f in rawd.glob("*"):
            f.unlink()
        stale_bytes = cons.read_bytes()
        missing = tsn_library.ensure_current(REPORT)
        check("stale consolidated with DELETED raw -> typed error",
              missing is not None and missing.status == "error"
              and missing.completion == outcome.FAILED
              and missing.failed_inputs == 1
              and "comparison was stopped" in missing.message.lower(),
              getattr(missing, "message", ""))
        check("...never rebuilds from nothing and preserves consolidated bytes",
              len(builds) == 1 and cons.read_bytes() == stale_bytes)

        # Prove both production consumers stop at the typed freshness result;
        # their shared comparator is a tripwire that must remain untouched.
        compares = []
        source = {"kind": "consolidated", "path": str(cons),
                  "mtime": cons.stat().st_mtime}
        saved_matrix_source = matrix.tsn_source
        saved_build_source = matrix_build.tsn_source
        saved_compare = matrix.consolidate_and_compare_tsn
        matrix.tsn_source = lambda *a, **k: dict(source)
        matrix_build.tsn_source = lambda *a, **k: dict(source)
        matrix.consolidate_and_compare_tsn = (
            lambda *a, **k: compares.append("called"))
        try:
            matrix_error = ""
            try:
                matrix_build.build_comparison(
                    tmp / "store", "highway_log", "ssor-prod", "tsn",
                    "ars-prod", Events(), row_defs={
                        "highway_log": (
                            "Highway Log", "highway_log", 0, object(), True)})
            except ValueError as e:
                matrix_error = str(e)
            day_error = ""
            try:
                day_matrix.build_day_cell(
                    "ssor-prod", "2026-07-12", "highway_log",
                    tmp / "store", Events())
            except ValueError as e:
                day_error = str(e)

            legacy = tmp / "legacy-tsn.xlsx"
            _wb(legacy)
            source.clear()
            source.update({"kind": "consolidated", "path": str(legacy),
                           "mtime": legacy.stat().st_mtime, "legacy": True})
            legacy_matrix_error = ""
            try:
                matrix_build.build_comparison(
                    tmp / "store", "highway_log", "ssor-prod", "tsn",
                    "ars-prod", Events(), row_defs={
                        "highway_log": (
                            "Highway Log", "highway_log", 0, object(), True)})
            except ValueError as e:
                legacy_matrix_error = str(e)
            legacy_day_error = ""
            try:
                day_matrix.build_day_cell(
                    "ssor-prod", "2026-07-12", "highway_log",
                    tmp / "store", Events())
            except ValueError as e:
                legacy_day_error = str(e)
        finally:
            matrix.tsn_source = saved_matrix_source
            matrix_build.tsn_source = saved_build_source
            matrix.consolidate_and_compare_tsn = saved_compare
        check("Everything matrix blocks stale consolidated before compare",
              "comparison was stopped" in matrix_error.lower()
              and not compares, matrix_error)
        check("by-day matrix blocks stale consolidated before compare",
              "comparison was stopped" in day_error.lower()
              and not compares, day_error)
        check("Everything matrix blocks legacy/foreign uncertified consolidated",
              "legacy or foreign" in legacy_matrix_error.lower()
              and "comparison was stopped" in legacy_matrix_error.lower()
              and not compares, legacy_matrix_error)
        check("by-day matrix blocks legacy/foreign uncertified consolidated",
              "legacy or foreign" in legacy_day_error.lower()
              and "comparison was stopped" in legacy_day_error.lower()
              and not compares, legacy_day_error)

        # An I/O failure must remain distinguishable from an empty folder.
        saved_probe = tsn_library._raw_probe
        tsn_library._raw_probe = (
            lambda _report: ([], "PermissionError: access is denied"))
        try:
            unreadable = tsn_library.ensure_current(REPORT)
        finally:
            tsn_library._raw_probe = saved_probe
        check("stale consolidated with UNREADABLE raw -> typed error naming I/O",
              unreadable is not None and unreadable.status == "error"
              and "could not be read" in unreadable.message.lower()
              and "permissionerror" in unreadable.message.lower()
              and len(builds) == 1, getattr(unreadable, "message", ""))

        # Exact-one statewide admission: two viable raw workbooks are ambiguous,
        # so no source is selected by name or mtime and the stale artifact is blocked.
        raw.write_bytes(raw_bytes)
        (rawd / "TSN second export.xlsx").write_bytes(raw_bytes)
        ambiguous = tsn_library.ensure_current(REPORT)
        check("stale consolidated with AMBIGUOUS raw -> typed exact-one error",
              ambiguous is not None and ambiguous.status == "error"
              and "found 2" in ambiguous.message.lower()
              and "exactly 1" in ambiguous.message.lower()
              and len(builds) == 1, getattr(ambiguous, "message", ""))

        # Preserve the established first-use experience: without any generated
        # artifact there are no stale bytes to guard, so Settings owns the normal
        # import-and-build guidance and ensure_current remains a no-op.
        for f in rawd.glob("*"):
            f.unlink()
        cons.unlink()
        check("registered NOT-BUILT/no-raw keeps the existing None UX",
              tsn_library.ensure_current(REPORT) is None)
        check("unregistered report -> None",
              tsn_library.ensure_current("nope") is None)
    finally:
        (tsn_library.raw_dir, tsn_library.consolidated_path,
         tsn_library.importlib) = (saved[0], saved[1],
                                   types.SimpleNamespace(import_module=saved[2]))
        import importlib as _imp
        tsn_library.importlib = _imp

    # Keep a small source tripwire in addition to the executable consumer checks.
    for mod in ("matrix_build.py", "day_matrix.py"):   # S4: the compare site moved to the build side
        src = (Path(__file__).resolve().parent.parent / "scripts" / mod
               ).read_text(encoding="utf-8")
        check(f"{mod} calls tsn_library.ensure_current before the TSN compare",
              "ensure_current(" in src)


if __name__ == "__main__":
    print("TSN library normalization-version freshness (D2):")
    main()
    if _fail:
        print(f"\n{len(_fail)} check(s) FAILED")
        sys.exit(1)
    print("\nall good")
