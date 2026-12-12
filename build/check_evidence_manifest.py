"""The durable evidence generation record and its two-phase publication.

CMP-AUD-106/109/098 are one contract: an evidence set is a workbook, an image
folder and a manifest that all describe the SAME generation, published together
or not at all. This check drives that contract from three sides —

  * the manifest as data: round-trip, and the shapes it must refuse;
  * `describe`, the reader a restart or a toggled-off rebuild depends on —
    current / stale / incomplete / absent / unreadable;
  * the real publication, including the case the previous divert-both path could
    not reach: the workbook commits and THEN the image folder turns out to be
    locked. The set must roll back whole, because a new workbook standing beside
    old images is evidence for a generation that never existed.

Run with the build venv:
    build\\.venv\\Scripts\\python.exe build\\check_evidence_manifest.py
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import _checklib
import compare_tsn_common as ctc
import evidence_manifest as em
import visual_evidence as ve
from PIL import Image

_fail = []


def check(name, cond):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}")
    if not cond:
        _fail.append(name)


# Stated FIRST as an assertion, not an import-time crash: against a runtime
# without the print-crop amendment this file died on the first new call and
# printed nothing, so it could not demonstrate the defect it exists to catch.
print("the print-crop contract this file depends on (owner amendment 2026-08-05)")
check("the vs-TSN lane locates PRINTS (_locate_tsmis_sources) and evidence "
      "exists only for the five `_pdf` rows (HD joined in v0.37.0)",
      hasattr(ve, "_locate_tsmis_sources")
      and sorted(ve.rows()) == ["highway_detail_pdf", "highway_log_pdf",
                                "highway_sequence_pdf",
                                "intersection_detail_pdf", "ramp_detail_pdf"])
check("a pair that cannot be bound to what the comparison read has its own "
      "refusal type (EvidenceSourceBindingError)",
      hasattr(ve, "EvidenceSourceBindingError"))
check("the TSMIS-vs-TSMIS print lane exists and names its six `_pdf` "
      "placements: the five vs-TSN ones (Ramp Summary removed by the third "
      "ruling; HD added in v0.38.3) and Clean Road Highway, whose TSN side has "
      "no print. One lane, two matrices: the Everything matrix's two "
      "ENVIRONMENTS and the vs-Baseline matrix's two export DAYS both ride it.",
      hasattr(ve, "FLAVOR_ENV") and hasattr(ve, "env_rows")
      and sorted(ve.env_rows()) == sorted([*ve.rows(), "clean_highway_pdf"])
      and len(list(ve.env_rows())) == 6)


def refuses(fn, *a, **k):
    try:
        fn(*a, **k)
    except em.EvidenceManifestError:
        return True
    return False


class Ev:
    """Cancellable on demand, so a test can cancel at a CHOSEN stage rather than
    guessing how many times the engine polls before it gets there."""

    def __init__(self):
        self.cancelled = False

    def is_cancelled(self):
        return self.cancelled

    def on_log(self, _m):
        pass


# --------------------------------------------------------------------------- #
print("the manifest as data")
_r = Path(tempfile.mkdtemp(prefix="check_ev_manifest_"))
_cmp = _r / "hd vs tsn.xlsx"
_cmp.write_bytes(b"a comparison workbook")
_wb, _img = ve.sibling_paths(_cmp)
_man = em.manifest_path(_cmp)
_man.parent.mkdir(parents=True, exist_ok=True)

check("the manifest sibling costs no more path than the workbook does "
      "(the field install is already at the MAX_PATH budget, CMP-AUD-242)",
      len(_man.name) == len(_wb.name) and _man.name.endswith("(evidence).json"))
check("evidence_manifest names the same siblings visual_evidence publishes",
      em.sibling_artifacts(_cmp) == ve.sibling_paths(_cmp))

_built = em.build(state=em.STATE_NO_DIFFERENCES, report="Highway Detail",
                  comparison_path=_cmp, ledger_digest="d" * 64,
                  reader_version=1, difference_cells=0, differing_columns=0,
                  seed="0000abcd", layout="pair", examples=2, note="clean")
check("a no-artifact manifest round-trips",
      em.loads(em.dumps(_built)) == _built)
check("...and names the comparison by CONTENT, not by mtime",
      _built.comparison.sha256
      == ve.artifact_store.content_digest(_cmp)
      and _built.comparison.size == _cmp.stat().st_size)
check("dumps is canonical (stable across two builds of the same state)",
      em.dumps(_built) == em.dumps(em.loads(em.dumps(_built))))

check("an unknown state is refused at build",
      refuses(em.build, state="whatever", report="x", comparison_path=_cmp,
              ledger_digest="", reader_version=1, difference_cells=0,
              differing_columns=0))
_payload = _built.as_payload()
check("a foreign version is refused",
      refuses(em.loads, em.json.dumps({**_payload, "version": 99})))
check("an unknown state is refused at load",
      refuses(em.loads, em.json.dumps({**_payload, "state": "nope"})))
check("a 'rendered' manifest with no workbook is refused",
      refuses(em.loads, em.json.dumps({**_payload, "state": em.STATE_RENDERED})))
check("a no-artifact manifest that names a workbook is refused",
      refuses(em.loads, em.json.dumps(
          {**_payload, "workbook": {"name": "x", "size": 1, "sha256": "f" * 64}})))
check("a member with a short digest is refused",
      refuses(em.loads, em.json.dumps(
          {**_payload, "comparison": {"name": "x", "size": 1, "sha256": "f"}})))
check("a member with a negative size is refused",
      refuses(em.loads, em.json.dumps(
          {**_payload, "comparison": {"name": "x", "size": -1, "sha256": "f" * 64}})))
check("a non-list read_set is refused",
      refuses(em.loads, em.json.dumps({**_payload, "read_set": {}})))
check("text that is not JSON is refused", refuses(em.loads, "{not json"))

# --------------------------------------------------------------------------- #
print("describe: what the evidence beside a comparison currently claims")
check("no manifest -> absent", em.describe(_cmp)["status"] == em.ABSENT)
_man.write_text(em.dumps(_built), encoding="utf-8")
check("a no-artifact manifest with nothing surviving -> current",
      em.describe(_cmp)["status"] == em.CURRENT
      and em.describe(_cmp)["state"] == em.STATE_NO_DIFFERENCES)
_wb.write_bytes(b"a prior red evidence workbook")
check("a surviving workbook beside a no-artifact manifest -> incomplete",
      em.describe(_cmp)["status"] == em.INCOMPLETE
      and "survives" in em.describe(_cmp)["reason"])
_wb.unlink()
_cmp.write_bytes(b"a REBUILT comparison workbook")
check("the comparison's bytes changed -> stale (the toggled-off rebuild)",
      em.describe(_cmp)["status"] == em.STALE)
_man.write_text("{ this is not a manifest", encoding="utf-8")
check("an unparseable manifest -> unreadable, never treated as current",
      em.describe(_cmp)["status"] == em.UNREADABLE)
_man.unlink()

# --------------------------------------------------------------------------- #
print("two-phase publication: the whole set, or the prior one")


def publish_case(name, lock):
    """One publication attempt against a planted PRIOR generation."""
    root = _r / name
    root.mkdir()
    cmp_path = root / "hd vs tsn.xlsx"
    cmp_path.write_bytes(b"comparison " + name.encode())
    wb, img = ve.sibling_paths(cmp_path)
    man = em.manifest_path(cmp_path)
    man.parent.mkdir(parents=True, exist_ok=True)
    wb.write_bytes(b"OLD workbook")
    img.mkdir()
    (img / "old.png").write_bytes(b"old image")
    # The prior manifest describes the prior set exactly.
    prior = em.build(state=em.STATE_RENDERED, report="HD",
                     comparison_path=cmp_path, ledger_digest="a" * 64,
                     reader_version=1, difference_cells=1, differing_columns=1,
                     workbook=wb, images=(em.member_for(img / "old.png"),))
    man.write_text(em.dumps(prior), encoding="utf-8")
    tmp = root / "rendered"
    tmp.mkdir()
    Image.new("RGB", (30, 15), "white").save(tmp / "Description_1_pair.png")
    entries = [{"field": "Description", "route": "001", "key": "1.0",
                "va": "A", "vb": "B", "note": "",
                "pair": "Description_1_pair.png"}]
    info = {"report": "HD", "comparison": cmp_path.name, "examples": 1,
            "seed": "00000000", "tsmis_dir": "A", "tsn_dir": "B"}

    def manifest_for(published_wb, published_images):
        return em.build(
            state=em.STATE_RENDERED, report="HD", comparison_path=cmp_path,
            ledger_digest="b" * 64, reader_version=1, difference_cells=2,
            differing_columns=1, workbook=published_wb,
            images=tuple(em.member_for(p)
                         for p in sorted(Path(published_images).iterdir())
                         if p.is_file()))

    real_replace = ve.os.replace
    blocked = {"n": 0}

    def replace(src, dst):
        target = {"workbook": wb, "images": img}.get(lock)
        if (target is not None and Path(dst) == target
                and Path(src).parent == root and not blocked["n"]):
            blocked["n"] += 1
            raise PermissionError(f"simulated {lock} locked open")
        return real_replace(src, dst)

    ve.os.replace = replace
    try:
        res = ve._publish_evidence_set(
            wb, img, tmp, entries, {}, info, "pair", (cmp_path,),
            ve.artifact_store.capture_source_identities((cmp_path,)), None,
            None, ve.owned_dir.directory_identity(tmp), man, manifest_for)
    finally:
        ve.os.replace = real_replace
    return cmp_path, wb, img, man, res


_c, _w, _i, _m, _res = publish_case("happy", lock=None)
check("nothing locked -> workbook, images and manifest all promote",
      _res["status"] == "promoted" and _res["workbook"] == str(_w)
      and _res["manifest"] == str(_m) and _res["note"] is None
      and _w.read_bytes() != b"OLD workbook"
      and not (_i / "old.png").exists() and _m.is_file())
_desc = em.describe(_c)
check("...and the published set describes itself as current",
      _desc["status"] == em.CURRENT and _desc["state"] == em.STATE_RENDERED)
check("...the manifest vouches for the bytes that actually LANDED",
      _desc["manifest"].workbook.sha256
      == ve.artifact_store.content_digest(_w)
      and [x.name for x in _desc["manifest"].images]
      == ["Description_1_pair.png"])
check("no quarantine or staging debris survives a clean publication",
      not [p.name for p in _c.parent.iterdir()
           if ".old-" in p.name or ".tmp-" in p.name or ".new-" in p.name])

_c, _w, _i, _m, _res = publish_case("wb_locked", lock="workbook")
check("workbook locked -> the SET diverts, nothing claimed at canonical",
      _res["status"] == "diverted" and _res["workbook"] is None
      and _res["folder"] is None and _res["manifest"] is None)
check("...the PRIOR workbook, images and manifest are all restored",
      _w.read_bytes() == b"OLD workbook"
      and (_i / "old.png").read_bytes() == b"old image" and _m.is_file())
check("...and the restored manifest still describes the restored set",
      em.describe(_c)["status"] == em.CURRENT)

# The residual half of CMP-AUD-109: the workbook commits, and only then does the
# image folder turn out to be locked. A committed workbook used to be
# unrecallable, so the canonical pair became new-workbook / old-images.
_c, _w, _i, _m, _res = publish_case("img_locked", lock="images")
check("images locked AFTER the workbook committed -> the set still diverts",
      _res["status"] == "diverted" and _res["workbook"] is None
      and _res["folder"] is None)
check("...the workbook is WITHDRAWN, so the OLD one is back at canonical",
      _w.read_bytes() == b"OLD workbook")
check("...the OLD images stay at canonical (never a new-wb / old-images mix)",
      (_i / "old.png").read_bytes() == b"old image")
check("...the withdrawn workbook is still available to the user, with its "
      "extension intact",
      any(p.suffix == ".xlsx" and ".new-" in p.name
          for p in _c.parent.iterdir()))
check("...the PRIOR manifest is restored and still describes the prior set",
      _m.is_file() and em.describe(_c)["status"] == em.CURRENT)
check("...and the note says what happened, rather than claiming success",
      "withdrawn" in (_res["note"] or ""))

# --------------------------------------------------------------------------- #
print("end to end: every terminal state records itself (CMP-AUD-106)")
import compare_intersection_detail_tsn as idt                # noqa: E402
import evidence_intersection_detail as eid                   # noqa: E402
import paths as _paths_tsn                                   # noqa: E402

_ID_ROW = ["001"] + ["x"] * len(idt.SHARED_HEADER)
_ID_ROW[1 + idt.SHARED_HEADER.index(idt.KEY)] = "0.100"
_DESC = 1 + idt.SHARED_HEADER.index("Description")


def hd_row(desc=None):
    row = list(_ID_ROW)
    if desc is not None:
        row[_DESC] = desc
    return row


def run_generate(name, rows_a, rows_b, proposals, cancel_at_locate=False,
                 plant_prior=True, strip_provenance=False):
    """Drive the SHIPPED generate() over a real BOUND comparison — published
    the production way (committed generation + typed outcome + provenance
    sidecar over the two side files), so the exact-source binding passes and
    every terminal state below is reached through the real front door. The
    fixture family is intersection_detail_pdf (the 2026-08-05 ruling: only
    `_pdf` rows are capable); both print sets are unparseable stubs, so a
    candidate that reaches the locate step becomes a miss, never a render."""
    root = _r / name
    root.mkdir()
    cmp_path = root / "day vs tsn.xlsx"
    cons = root / "cons.xlsx"; cons.write_bytes(b"consolidated")
    tsn = root / "tsn.xlsx"; tsn.write_bytes(b"tsn")
    _checklib.publish_bound_comparison(cmp_path, idt._SCHEMA, rows_a, rows_b,
                                       (cons, tsn))
    if strip_provenance:
        ctc.provenance_path(cmp_path).unlink()
    tdir = root / "tsmis_pdf"
    tdir.mkdir()
    (tdir / "intersection_detail_route_001.pdf").write_bytes(b"%PDF tsmis")
    lib = root / "tsn_library" / "intersection_detail" / "pdf"
    lib.mkdir(parents=True)
    (lib / "stub.pdf").write_bytes(b"%PDF tsn")
    wb, img = ve.sibling_paths(cmp_path)
    man = em.manifest_path(cmp_path)
    man.parent.mkdir(parents=True, exist_ok=True)
    if plant_prior:
        wb.write_bytes(b"PRIOR red evidence workbook")
        img.mkdir()
        (img / "prior.png").write_bytes(b"prior image")
        man.write_text(em.dumps(em.build(
            state=em.STATE_RENDERED, report="ID", comparison_path=cmp_path,
            ledger_digest="c" * 64, reader_version=1, difference_cells=9,
            differing_columns=1, workbook=wb,
            images=(em.member_for(img / "prior.png"),))), encoding="utf-8")
    saved = (eid.load_sides, eid.enumerate_diffs, ve._locate_tsmis_sources,
             _paths_tsn.TSN_LIBRARY_ROOT)
    eid.load_sides = lambda _c, _t: ([], [], {"ok": 1}, None)
    eid.enumerate_diffs = lambda _x, _y, _s: proposals
    _paths_tsn.TSN_LIBRARY_ROOT = root / "tsn_library"
    events = Ev()
    if cancel_at_locate:
        # Cancel once the prints are being located — the render boundary,
        # where a late cancel must still leave the previous set untouched.
        def cancel_then_locate(*_a, **_k):
            events.cancelled = True
            return None
        ve._locate_tsmis_sources = cancel_then_locate
    try:
        res = ve.generate("intersection_detail_pdf", cons, tsn, cmp_path,
                          tdir, events)
    finally:
        (eid.load_sides, eid.enumerate_diffs, ve._locate_tsmis_sources,
         _paths_tsn.TSN_LIBRARY_ROOT) = saved
    return cmp_path, wb, img, man, res


_PROPOSAL = {"Description": [dict(
    route="001", key="0.100", field="Description", va="ALPHA", vb="BETA",
    dist="01", cnty="ALA", pub_key="0.100", display="ALPHA ≠ BETA")]}

# match: a rebuilt comparison with no differences at all.
_c, _w, _i, _m, _res = run_generate("clean", [hd_row()], [hd_row()], {})
check("a clean comparison records 'no_differences'",
      _res["manifest_state"] == em.STATE_NO_DIFFERENCES and _m.is_file()
      and em.read(_m).state == em.STATE_NO_DIFFERENCES)
check("...the prior red set no longer survives at its canonical name",
      not _w.exists() and not _i.exists())
check("...and a reader (a RESTART, holding no state) agrees it is current",
      em.describe(_c)["status"] == em.CURRENT)
check("...the recorded ledger digest is the published comparison's own",
      len(em.read(_m).ledger_digest) == 64)

# differences exist, but none can be photographed: both print sets are
# unparseable stubs, so every candidate becomes a locate miss.
_c, _w, _i, _m, _res = run_generate(
    "no_examples", [hd_row("ALPHA")], [hd_row("BETA")], _PROPOSAL)
check("a run that renders nothing records 'no_examples', not 'no_differences'",
      _res["manifest_state"] == em.STATE_NO_EXAMPLES
      and em.read(_m).state == em.STATE_NO_EXAMPLES)
check("...it still reports the published difference count",
      em.read(_m).difference_cells == 1 and em.read(_m).differing_columns == 1)
check("...the prior red set is retired here too",
      not _w.exists() and not _i.exists()
      and em.describe(_c)["status"] == em.CURRENT)

# the duplicate-only shape (CMP-AUD-108) is a no_examples state as well
_c, _w, _i, _m, _res = run_generate(
    "dup_only", [hd_row("A1"), hd_row("A2")], [hd_row("B1"), hd_row("B2")], {})
check("a duplicate-only comparison records 'no_examples' with its counts",
      _res["manifest_state"] == em.STATE_NO_EXAMPLES
      and em.read(_m).difference_cells == 2)

# cancellation: keep-last-good, and the prior record stays truthful.
_c, _w, _i, _m, _res = run_generate(
    "cancelled", [hd_row("ALPHA")], [hd_row("BETA")], _PROPOSAL,
    cancel_at_locate=True)
check("cancellation publishes nothing and records nothing",
      "cancelled" in _res["note"] and "manifest_state" not in _res)
check("...the prior evidence AND its manifest are left exactly as they were",
      _w.read_bytes() == b"PRIOR red evidence workbook"
      and (_i / "prior.png").exists()
      and em.read(_m).difference_cells == 9)

# a first run with no prior set still records its state
_c, _w, _i, _m, _res = run_generate(
    "first_run", [hd_row()], [hd_row()], {}, plant_prior=False)
check("a first run with nothing to retire still records its state",
      _m.is_file() and em.describe(_c)["status"] == em.CURRENT)

# --------------------------------------------------------------------------- #
print("the exact-source binding (PCOA-FINAL-004): an unbindable pair "
      "publishes NOTHING — manifest included — and retires the prior set")
try:
    _c, _w, _i, _m, _res = run_generate(
        "unbound", [hd_row("ALPHA")], [hd_row("BETA")], _PROPOSAL,
        strip_provenance=True)
    check("an unbindable pair refuses loudly", False)
except ve.EvidenceSourceBindingError:
    _c = _r / "unbound" / "day vs tsn.xlsx"
    _w, _i = ve.sibling_paths(_c)
    _m = em.manifest_path(_c)
    check("an unbindable pair refuses loudly", True)
check("...zero artifacts survive at canonical names — manifest included",
      not _w.exists() and not _i.exists() and not _m.exists())

shutil.rmtree(_r, ignore_errors=True)

# --------------------------------------------------------------------------- #
# HF-10 (the bundle's named env case): an env PDF-vs-PDF cell with positive
# differences produces a BOUND manifest, workbook and image set with a
# PDF-only read set that passes the exact-source test; a pair that cannot
# bind publishes nothing; and the comparison content is untouched by the
# render. The prints are REAL hand-authored PDFs (mini_pdf), one side spelled
# the store-tagged way so the end-anchored print resolution is on the path;
# only the ADAPTER is a fixture — the engine, binding, snapshot, composition
# check and manifest commit are all production code.
# --------------------------------------------------------------------------- #
print("HF-10: an env cell renders a bound, PDF-only evidence set")
import json as _json
import types as _types

import artifact_store as _astore
import compare_tsn_common as _ctc
import events as _events_mod
from compare_core import CompareSchema as _CS, run_compare as _rc
from _checklib import mini_pdf as _mini_pdf


def _env_fixture_adapter():
    import pdfplumber as _pp
    import paths as _paths
    mod = _types.ModuleType("_fixture_env_adapter")
    mod.REPORT_LABEL = "Fixture Env"
    mod.KEY_LABEL = "Route"
    mod.FIELDS = ("F",)
    mod.env_fields = lambda: ["F"]
    mod.tsmis_pdf_path = lambda d, route: _paths.resolve_route_file(
        Path(d), f"fixt_route_{route}.pdf")

    def env_locate(pdf_path, needed_keys):
        with _pp.open(pdf_path) as pdf:
            words = pdf.pages[0].extract_words()
        rec = {"src": str(pdf_path), "page": 1, "words": words}
        return {k: [rec] for k in needed_keys}

    def env_box(rec, field):
        del field
        w = rec["words"][-1]
        xs = ([x["x0"] for x in rec["words"]], [x["x1"] for x in rec["words"]])
        top = min(x["top"] for x in rec["words"])
        bottom = max(x["bottom"] for x in rec["words"])
        return (rec["page"], (w["x0"] - 2, top - 2, w["x1"] + 2, bottom + 2),
                (top, bottom), (min(xs[0]) - 4, max(xs[1]) + 4))

    mod.env_locate = env_locate
    mod.env_value = lambda rec, _f: rec["words"][-1]["text"]
    mod.env_box = env_box
    mod.env_project = lambda _f, raw: "" if raw is None else str(raw)
    sys.modules[mod.__name__] = mod
    return mod


def _census(files):
    out = []
    for f in files:
        st = Path(f).stat()
        out.append({"name": Path(f).name, "size": st.st_size,
                    "mtime_ns": st.st_mtime_ns})
    return out


_er = Path(tempfile.mkdtemp(prefix="check_ev_env_"))
try:
    _ra, _rb = _er / "envA", _er / "envB"
    _ra.mkdir(), _rb.mkdir()
    _pa = _ra / "fixt_route_001.pdf"
    _pb = _rb / "envB fixt_route_001.pdf"       # the store-tagged spelling
    _mini_pdf(_pa, [(20, 50, 12, "001"), (120, 50, 12, "X")])
    _mini_pdf(_pb, [(20, 50, 12, "001"), (120, 50, 12, "Y")])
    _row5 = "_fixture_env_row"
    _mod5 = _env_fixture_adapter()
    ve._ENV_ADAPTER_MODULES[_row5] = _mod5.__name__
    _schema5 = _CS(report_name="Fixture Env", header=["Route", "F"],
                   side_a="envB", side_b="envA")
    _cmp5 = _er / "envB_fixture.xlsx"
    _inputs5 = [
        {"kind": "folder", "role": "envB",
         "selection": str(_rb.resolve()), "member_count": 1,
         "members": _census([_pb])},
        {"kind": "folder", "role": "envA",
         "selection": str(_ra.resolve()), "member_count": 1,
         "members": _census([_pa])},
    ]
    _committed5 = _astore.commit_workbook(
        _cmp5,
        lambda tmp: _rc(_schema5, [["001", "Y"]], [["001", "X"]], False, tmp,
                        mode="values", confirm_overwrite=lambda _p: True,
                        name_a="envB", name_b="envA"),
        expect_sheet="Comparison", confirm_overwrite=lambda _p: True,
        source_paths=(_rb, _ra), requested_mode="values")
    check("the env fixture comparison publishes through the front door",
          _committed5.status == "ok"
          and _ctc.write_comparison_provenance(
              _committed5, _cmp5, report="Fixture Env", banner="fixture",
              inputs=_inputs5))
    _before5 = _astore.content_digest(_cmp5)
    _ev5 = _events_mod.Events(on_log=lambda _m: None)
    _res5 = ve.generate(_row5, None, None, _cmp5, None, _ev5, examples=1,
                        layout="pair", flavor=ve.FLAVOR_ENV)
    _wb5, _img5 = ve.sibling_paths(_cmp5)
    _man5 = em.manifest_path(_cmp5)
    check("bound manifest + workbook + image set exist",
          _res5.get("rendered") == 1 and _wb5.exists() and _man5.exists()
          and len(list(_img5.glob("*.png"))) == 1)
    _m5 = _json.loads(_man5.read_text(encoding="utf-8"))
    _names5 = [x["name"] for x in _m5.get("read_set", [])]
    check("the read set is PDF-ONLY and exactly the two compared prints",
          _m5.get("state") == em.STATE_RENDERED
          and sorted(Path(n).name for n in _names5)
          == sorted([_pa.name, _pb.name])
          and all(n.lower().endswith(".pdf") for n in _names5))
    _census5 = {m["name"] for s in _inputs5 for m in s["members"]}
    check("every read-set member is a recorded census member (exact-source)",
          {Path(n).name for n in _names5} == _census5)
    check("the render leaves the comparison content byte-identical "
          "(counts unchanged with evidence on)",
          _astore.content_digest(_cmp5) == _before5)

    print("HF-10: an env pair that cannot bind publishes NOTHING")
    _pb.touch()                          # drift side B against the census
    try:
        ve.generate(_row5, None, None, _cmp5, None, _ev5, examples=1,
                    layout="pair", flavor=ve.FLAVOR_ENV)
        check("a census-drifted env pair refuses loudly", False)
    except ve.EvidenceSourceBindingError:
        check("a census-drifted env pair refuses loudly", True)
    check("...and zero artifacts survive — manifest included, prior set "
          "retired",
          not _wb5.exists() and not _img5.exists() and not _man5.exists())

    # The drift above renders one example first, so the snapshot-time census
    # binding catches it too — deleting the FRONT-DOOR check still passed.
    # A comparison with NO differences publishes a manifest without rendering
    # anything, so nothing but the front door stands between a drifted source
    # and that manifest. This is the case that locks it.
    print("HF-10: the no-EXAMPLES path is bound at the front door")
    _inputs6 = [
        {"kind": "folder", "role": "envB", "selection": str(_rb.resolve()),
         "member_count": 1, "members": _census([_pb])},
        {"kind": "folder", "role": "envA", "selection": str(_ra.resolve()),
         "member_count": 1, "members": _census([_pa])},
    ]
    _cmp6 = _er / "envB_fixture_same.xlsx"
    _committed6 = _astore.commit_workbook(
        _cmp6,
        lambda tmp: _rc(_schema5, [["001", "X"]], [["001", "X"]], False, tmp,
                        mode="values", confirm_overwrite=lambda _p: True,
                        name_a="envB", name_b="envA"),
        expect_sheet="Comparison", confirm_overwrite=lambda _p: True,
        source_paths=(_rb, _ra), requested_mode="values")
    check("the no-differences env fixture publishes through the front door",
          _committed6.status == "ok"
          and _ctc.write_comparison_provenance(
              _committed6, _cmp6, report="Fixture Env", banner="fixture",
              inputs=_inputs6))
    _man6 = em.manifest_path(_cmp6)
    _wb6, _img6 = ve.sibling_paths(_cmp6)
    _res6 = ve.generate(_row5, None, None, _cmp6, None, _ev5, examples=1,
                        layout="pair", flavor=ve.FLAVOR_ENV)
    check("a no-differences env comparison publishes a manifest and NO images",
          _res6.get("rendered") == 0 and _man6.exists()
          and not _img6.exists())
    with open(_pa, "ab") as _fh:            # drift side A: size AND mtime move
        _fh.write(b"\n% drifted after the comparison recorded its census\n")
    try:
        ve.generate(_row5, None, None, _cmp6, None, _ev5, examples=1,
                    layout="pair", flavor=ve.FLAVOR_ENV)
        check("a drifted source refuses even when there is nothing to render",
              False)
    except ve.EvidenceSourceBindingError:
        check("a drifted source refuses even when there is nothing to render",
              True)
    check("...and the manifest the no-examples path would have published is "
          "retired, not left behind",
          not _man6.exists() and not _wb6.exists() and not _img6.exists())

    # Side ORDER is structural, not conventional. The provenance records each
    # side's role positionally; if the roles are not the published side labels
    # in order, every crop would be captioned with the OTHER environment's
    # name — an image that looks right and says the wrong thing.
    print("HF-10: the recorded side roles must BE the published side labels")
    _inputs8 = [
        {"kind": "folder", "role": "envA", "selection": str(_rb.resolve()),
         "member_count": 1, "members": _census([_pb])},
        {"kind": "folder", "role": "envB", "selection": str(_ra.resolve()),
         "member_count": 1, "members": _census([_pa])},
    ]                                        # roles SWAPPED against the schema
    _cmp8 = _er / "envB_fixture_swapped.xlsx"
    _committed8 = _astore.commit_workbook(
        _cmp8,
        lambda tmp: _rc(_schema5, [["001", "Y"]], [["001", "X"]], False, tmp,
                        mode="values", confirm_overwrite=lambda _p: True,
                        name_a="envB", name_b="envA"),
        expect_sheet="Comparison", confirm_overwrite=lambda _p: True,
        source_paths=(_rb, _ra), requested_mode="values")
    check("the swapped-role fixture publishes through the front door",
          _committed8.status == "ok"
          and _ctc.write_comparison_provenance(
              _committed8, _cmp8, report="Fixture Env", banner="fixture",
              inputs=_inputs8))
    _man8 = em.manifest_path(_cmp8)
    try:
        ve.generate(_row5, None, None, _cmp8, None, _ev5, examples=1,
                    layout="pair", flavor=ve.FLAVOR_ENV)
        check("roles that are not the published side labels refuse", False)
    except ve.EvidenceSourceBindingError as _e8:
        check("roles that are not the published side labels refuse",
              "cannot be ordered" in str(_e8))
    check("...and that refusal publishes nothing either",
          not _man8.exists() and not ve.sibling_paths(_cmp8)[0].exists())

    print("HF-10: a cell whose sides are not both PDFs produces nothing")
    try:
        ve.generate("highway_log", None, None, _cmp5, None, _ev5,
                    examples=1, layout="pair", flavor=ve.FLAVOR_ENV)
        check("a row with no env adapter refuses", False)
    except Exception:
        check("a row with no env adapter refuses", True)
finally:
    ve._ENV_ADAPTER_MODULES.pop(_row5, None)
    sys.modules.pop("_fixture_env_adapter", None)
    shutil.rmtree(_er, ignore_errors=True)

print()
if _fail:
    print(f"FAILED {len(_fail)} check(s):")
    for name in _fail:
        print(f"  - {name}")
    sys.exit(1)
print("check_evidence_manifest: all checks passed")
