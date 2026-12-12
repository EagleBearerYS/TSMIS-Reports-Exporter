"""Visual evidence: an INDEPENDENT spot check made of print crops (the owner's
2026-08-05 amendment to the PCOA-FINAL-004 ruling).

Evidence exists so a human can hold the actual PRINTS against the comparison
sheet — the manual screenshot-and-circle workflow, automated. That independence
is the entire value: a panel rendered from a compared workbook shares the
comparison's own read and can never catch a bad parse, so no workbook-rendered
panel appears anywhere. Evidence collection exists ONLY for the `_pdf`-edition
report families, in exactly two flavors:

- vs-TSN: the TSMIS side is a highlighted crop of the per-route PDF export the
  compared consolidated workbook was built from; the TSN side is a crop of the
  TSN library print the normalized TSN workbook was built from. Each crop's
  value is read back through the adapter's LOCKSTEP walk; where a print
  DISAGREES with the compared value, the image is rendered WITH a disclosure
  note, never silently dropped — disagreement is exactly the parser-bug signal
  this spot check exists to catch.
- cross-environment ENV comparisons compare the per-route PDF exports the two
  environments' folders hold (through the report's own per-route conversion),
  so both panels are highlighted crops of those census-bound prints, each value
  read back through the adapter's LOCKSTEP walk and required to COMPOSE to the
  published cell before anything renders.

Everything else is REFUSED at this engine boundary: the Excel-edition rows'
vs-TSN cells and every PDF-vs-Excel SELF cell produce no artifact of any kind
(`capable()` names only the `_pdf` rows; `generate()` refuses FLAVOR_SELF).
The workbook-panel renderer (`_workbook_side` / `_excel_strip` and friends) is
kept in code but reachable from nothing.

Before anything renders, the COMPARISON is bound to its own recorded provenance
(`.provenance.json`): each compared workbook's bytes must equal the sha256 the
comparison recorded reading (vs-TSN), or the run folders' prints must sit
inside the recorded per-side census (env). A pair that cannot bind retires any
prior evidence set and refuses — no workbook, no images, no manifest. The
prints the crops come from are declared honestly: captions name the exact
print and page, and the manifest read set lists every print actually read.

Trust contract: each example's value is read back OUT of the print through the
comparator's own projections and checked against the value the comparison
compared — agreement makes the image an end-to-end check of the comparison at
that cell; disagreement is DISCLOSED on the image. Candidates that cannot be
located at all (a print missing for the route, a key that resolves
ambiguously, geometry that is not evidence-grade) are skipped with a recorded
reason, never shown.

Outputs, next to the comparison workbook (the "(formulas).xlsx" sibling
convention): `<comparison> (evidence).xlsx` — a Summary sheet + one tab PER
COMPARISON COLUMN for the chosen layout — and `<comparison> (evidence images)/`
holding the same examples as loose files. The user picks the layout in Settings
(side-by-side for pasting into docs, stacked for reading, or both — 'both' gives
each column two tabs and writes both PNGs); only the selected layout(s) are
rendered. Both writes are keep-last-good: a failed/cancelled run leaves the
previous set untouched; files locked open in Excel divert to an unpredictable
".new-<token>" sibling with a note.

Report-agnostic: everything report-specific comes from an adapter module
(evidence_highway_detail — district TSN prints; evidence_intersection_detail —
the statewide TSN print; each covers its report's Excel + PDF rows). Engine is
console-free (Events sink, cancellation honored between steps) and never
affects the comparison result it decorates.
"""
import collections
import hashlib
import logging
import os
import random
import re
import secrets
import shutil
import tempfile
from pathlib import Path

try:
    import pdfplumber
    import pypdfium2 as pdfium
    from PIL import Image, ImageDraw, ImageFont
    from openpyxl import Workbook, load_workbook
    from openpyxl.drawing.image import Image as XLImage
    from openpyxl.styles import Font
    _DEPS_OK = True
except ImportError:
    _DEPS_OK = False

import artifact_store
import consolidation_meta
import evidence_ledger
import evidence_manifest
import owned_dir
import output_state
import paths
from compare_core import set_safe_literal_cell
from pdf_table_lib import RouteIdentityError

log = logging.getLogger("tsmis.evidence")

DEPS_MSG = "Required components are missing (pdfplumber/Pillow/openpyxl)."

# row_key -> adapter module name (lazy import). The 2026-08-05 owner amendment:
# evidence collection exists ONLY for the `_pdf`-edition report families — the
# rows whose compared export genuinely comes from a per-route print set. The
# Excel rows are absent ON PURPOSE (their vs-TSN cells emit nothing; the
# engine refuses them through this one registry). Highway Detail (PDF) JOINED
# as the fifth family in v0.37.0, when the vendor's official release lifted the
# 2026-07-21 pre-release freeze this registry was waiting on, and gained its
# env hooks in v0.38.3 — so `_ENV_ADAPTER_MODULES` below now names all five.
_ADAPTER_MODULES = {
    "intersection_detail_pdf": "evidence_intersection_detail",
    "highway_log_pdf": "evidence_highway_log",
    "highway_sequence_pdf": "evidence_highway_sequence",
    "ramp_detail_pdf": "evidence_ramp_detail",
    "highway_detail_pdf": "evidence_highway_detail",          # v0.37.0
}
# Where each row's TSMIS-side PDFs live (the per-route export subdir) and which
# TSN library report holds the TSN prints (per-district files for Highway Log /
# Highway Sequence; the single statewide TASAS print for Intersection Detail /
# Ramp Detail — the adapters read district/county per record, so filenames
# never matter).
TSMIS_PDF_SUBDIR = {"intersection_detail_pdf": "intersection_detail_pdf",
                    "highway_log_pdf": "highway_log_pdf",
                    "highway_sequence_pdf": "highway_sequence_pdf",
                    "ramp_detail_pdf": "ramp_detail_pdf",
                    "highway_detail_pdf": "highway_detail_pdf"}
TSN_PDF_REPORT = {"intersection_detail_pdf": "intersection_detail",
                  "highway_log_pdf": "highway_log",
                  "highway_sequence_pdf": "highway_sequence",
                  "ramp_detail_pdf": "ramp_detail",
                  "highway_detail_pdf": "highway_detail"}
# Report labels for the availability probe (static so the probe never has to
# import an adapter — a state push must stay cheap; check_visual_evidence pins
# these maps against report_catalog so they can't drift).
_TSN_PDF_LABELS = {"intersection_detail": "Intersection Detail",
                   "highway_log": "Highway Log",
                   "highway_sequence": "Highway Sequence",
                   "ramp_detail": "Ramp Detail",
                   "highway_detail": "Highway Detail"}
# Reports whose TSN prints ARE the library's raw inputs (district-PDF-sourced
# TSN libraries — Highway Log and Highway Sequence): evidence reads the SAME
# files from raw/, so a user with a working vs-TSN comparison already has the
# prints in place. The statewide-XLSX-sourced reports keep the separate
# OPTIONAL pdf/ drop folder.
_TSN_PDFS_IN_RAW = frozenset({"highway_log", "highway_sequence"})

MIN_EXAMPLES, MAX_EXAMPLES, DEFAULT_EXAMPLES = 1, 10, 2
_RES = 180                     # render DPI (points * _RES/72 = pixels)
_SC = _RES / 72.0
_STACK_W = 1900                # stacked strip width (px)
_PAIR_SIDE_W = 1300            # side-by-side per-side width (px)
_CTX_PT = 27                   # vertical context around the record (points)
_PAGE_CACHE_MAX = 16
_EMBED_W = 1500                # embedded stacked-image display width in the workbook
_EMBED_W_PAIR = 2000           # side-by-side embeds are twice as wide — give them more
_PX_PER_ROW = 20               # Excel's default row height in pixels

# The workbook image layout the user picks (Settings): 'pair' (side-by-side, the
# default), 'stacked', or 'both'. Only the selected layout(s) are rendered — the
# workbook tabs AND the loose PNGs — so "side-by-side only" leaves no stacked
# clutter. Each selected layout becomes one tab PER COMPARISON COLUMN.
LAYOUTS = ("pair", "stacked", "both")
DEFAULT_LAYOUT = "pair"
# img_key -> (embedded display width, human label, per-column-tab suffix used
# ONLY when both layouts are present, so the two tabs for a column stay distinct).
_LAYOUT_SPEC = {"stacked": (_EMBED_W, "stacked", " (stacked)"),
                "pair": (_EMBED_W_PAIR, "side-by-side", " (side-by-side)")}


def normalize_layout(layout):
    """The chosen workbook image layout, defaulting anything unknown to 'pair'."""
    return layout if layout in LAYOUTS else DEFAULT_LAYOUT


def _layout_keys(layout):
    """The img_key(s) to render/embed for `layout`, in reading order (stacked
    before side-by-side when both are selected)."""
    layout = normalize_layout(layout)
    if layout == "stacked":
        return ("stacked",)
    if layout == "both":
        return ("stacked", "pair")
    return ("pair",)


FLAVOR_TSN = "tsn"        # a TSMIS export against the normalized TSN library
FLAVOR_SELF = "self"      # RETIRED 2026-08-05 (owner): the self checks carry
                          # no evidence — the constant stays for identity
                          # checks, but generate() refuses it (not in FLAVORS)
FLAVOR_ENV = "env"        # cross-environment: both sides are per-route prints
FLAVORS = (FLAVOR_TSN, FLAVOR_ENV)

# The ENV cells that carry evidence: the same `_pdf` report families as the
# vs-TSN lane (the 2026-08-05 amendment — the rule is by REPORT TYPE, not
# source format, so Ramp Summary's env cell is out even though its export is
# PDF-native; its adapter module stays on disk, dormant). "ENV" here means any
# TSMIS-vs-TSMIS folder pair: the Everything matrix's two ENVIRONMENTS and the
# vs-Baseline matrix's two export DAYS render through this same lane, because
# both sides are per-route prints either way. Highway Detail (PDF) joined in
# v0.38.3 (roadmap D1), closing the last `_pdf` family with no env adapter.
# Clean Road Highway (PDF) is on THIS lane only: its vs-TSN side is the TSN
# Excel extract, which has no print to crop, but day against day (or one
# environment against another) both sides are the site's own prints. Its
# print is too small to read at page width, so its adapter also plans a
# close-up (`env_zoom`, rendered by `_zoom_strip`).
_ENV_ADAPTER_MODULES = {
    "ramp_detail_pdf": "evidence_ramp_detail",
    "intersection_detail_pdf": "evidence_intersection_detail",
    "highway_log_pdf": "evidence_highway_log",
    "highway_sequence_pdf": "evidence_highway_sequence",
    "highway_detail_pdf": "evidence_highway_detail",          # v0.38.3 (D1)
    "clean_highway_pdf": "evidence_clean_highway",
}
# Report names for the rows the vs-TSN labels above don't cover, so the UI can
# name every row the env lane renders — the matrix row's own name without its
# "(PDF)", like the labels above.
_ENV_ROW_LABELS = {"clean_highway_pdf": "Clean Road: Highway"}


def env_capable(row_key):
    """Whether the cross-environment PDF-vs-PDF comparison of `row_key` can be
    illustrated: the row is one of the `_pdf`-family ENV placements and its
    adapter exposes the env hooks (`env_locate` + `env_fields`)."""
    if row_key not in _ENV_ADAPTER_MODULES:
        return False
    adapter = env_adapter_for(row_key)
    return hasattr(adapter, "env_locate") and hasattr(adapter, "env_fields")


def env_rows():
    return sorted(_ENV_ADAPTER_MODULES)


def env_adapter_for(row_key):
    import importlib
    return importlib.import_module(_ENV_ADAPTER_MODULES[row_key])


def self_capable(row_key):
    """RETIRED 2026-08-05 (owner ruling): the PDF-vs-Excel SELF checks carry
    no evidence — a panel rendered from a compared workbook is circular, and
    the self lane has no independent print to crop. Always False; `generate()`
    refuses FLAVOR_SELF at the engine boundary too, so evidence for a self
    cell is not possible from any path."""
    return False


def tsmis_source_role(row_key):
    """Which TSMIS consolidated EDITION a row's comparison actually read.
    Every `capable()` row is a `_pdf` edition under the 2026-08-05 amendment,
    so this returns 'pdf' for all of them — kept as a function because the
    checks pin the registry through it."""
    return "pdf" if str(row_key).endswith("_pdf") else "excel"


def capable(row_key):
    return row_key in _ADAPTER_MODULES


def rows():
    return sorted(_ADAPTER_MODULES)


def adapter_for(row_key):
    import importlib
    return importlib.import_module(_ADAPTER_MODULES[row_key])


def pdf_subdir_for(row_key):
    """The TSMIS export subdir whose per-route PDFs illustrate this row."""
    return TSMIS_PDF_SUBDIR[row_key]


def tsn_pdf_dir(row_key):
    report = TSN_PDF_REPORT[row_key]
    if report in _TSN_PDFS_IN_RAW:
        return paths.tsn_library_raw_dir(report)
    return paths.tsn_library_pdf_dir(report)


def clamp_examples(n):
    try:
        return max(MIN_EXAMPLES, min(MAX_EXAMPLES, int(n)))
    except (TypeError, ValueError):
        return DEFAULT_EXAMPLES


def availability():
    """Cheap probe for the GUI toggle.

    Evidence is print crops (the 2026-08-05 amendment). `ready` = the imaging
    dependencies alone: the env cells carry their own per-route prints in each
    run folder, and a vs-TSN cell whose TSN library prints are not dropped yet
    reports that per cell as a skip note rather than disabling the whole
    toggle. The per-report TSN print counts feed the Settings panel;
    `env_rows` names the cross-environment PDF-vs-PDF placements and
    `row_labels` the report each row of either lane belongs to."""
    reports = []
    total = 0
    for key, label in sorted(_TSN_PDF_LABELS.items()):
        d = (paths.tsn_library_raw_dir(key) if key in _TSN_PDFS_IN_RAW
             else paths.tsn_library_pdf_dir(key))
        try:
            n = sum(1 for _ in Path(d).glob("*.pdf"))
        except OSError:          # silent-ok: a pure probe; unreadable = zero
            n = 0
        total += n
        reports.append({"key": key, "label": label, "tsn_pdfs": n, "dir": str(d),
                        "source": "raw" if key in _TSN_PDFS_IN_RAW else "pdf"})
    row_labels = {rk: _TSN_PDF_LABELS[rep] for rk, rep in TSN_PDF_REPORT.items()}
    row_labels.update(_ENV_ROW_LABELS)
    return {"rows": rows(), "tsn_pdfs": total,
            "ready": _DEPS_OK and bool(_ADAPTER_MODULES),
            "dir": next((r["dir"] for r in reports if not r["tsn_pdfs"]),
                        reports[0]["dir"] if reports else ""),
            "reports": reports, "row_reports": dict(TSN_PDF_REPORT),
            "row_labels": row_labels,
            "env_rows": env_rows(), "deps_ok": _DEPS_OK}


# The temporary folder images render into before the swap. It sits beside the
# final image folder and holds every image while it renders, so it is the DEEPEST
# path an evidence run writes. Named after the image folder, it put the
# comparison's whole name in the path twice; a short fixed prefix (mkdtemp adds
# the uniqueness; '.tmp-' keeps it an in-flight temp to artifact_store) keeps it
# inside the work PC's 260-character limit now that run-folder names carry the
# TSMIS site (v0.49.0). build/check_run_folder_site pins the budget.
IMAGE_TMP_PREFIX = ".evidence.tmp-"


def sibling_paths(comparison_path):
    """(workbook, image folder) next to a comparison workbook — the same
    naming family as its '(formulas).xlsx' sibling."""
    p = Path(comparison_path)
    return (p.with_name(f"{p.stem} (evidence){p.suffix}"),
            p.with_name(f"{p.stem} (evidence images)"))


def _pdf_source_files(tsmis_pdf_dir, tsn_dir):
    """The exact PDF paths evidence discovery can consume, in stable order."""
    return (tuple(sorted(Path(tsmis_pdf_dir).glob("*.pdf"))),
            tuple(sorted(Path(tsn_dir).glob("*.pdf"))))


def _ensure_pdf_source_set(tsmis_pdf_dir, tsn_dir, expected):
    """Fail when a PDF is added/removed while the evidence generation runs."""
    current = _pdf_source_files(tsmis_pdf_dir, tsn_dir)
    if artifact_store.canonical_path_identities((*current[0], *current[1])) != expected:
        raise ValueError(
            "Refusing to publish evidence: the discovered PDF source set "
            "changed while evidence was rendering. Re-run after the PDF "
            "folders are stable.")


_DIGEST_CHUNK = 1 << 20


def _pdf_content_digests(paths):
    """{resolved_path: sha256} for the existing PDFs among `paths`."""
    out = {}
    for p in paths:
        p = Path(p)
        try:
            if not p.is_file():
                continue
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(_DIGEST_CHUNK), b""):
                    h.update(chunk)
            out[str(p.resolve())] = h.hexdigest()
        except OSError:              # unreadable now -> treat as changed at check
            out[str(p.resolve())] = None
    return out


class _ReadSet:
    """The private copy of every source one evidence generation will read.

    CMP-AUD-098: digesting the live file before parsing and again at the commit
    boundary cannot see an A→B→A swap — digest A, parse B, restore A, and the
    check passes on bytes nobody rendered from. So the bytes are copied ONCE into
    a directory only this run knows about, the COPIES are digested, and every
    later locate/render call reads the copy. Correctness stops depending on what
    the live path does next.

    The commit-boundary check keeps a narrower, honest job: prove the live
    sources still equal what we copied, so the published manifest describes the
    files the user actually has (a source that changed mid-run makes the evidence
    a picture of superseded bytes, which is a refusal, not a render fault).

    Basenames are preserved — the adapters look their PDFs up by name. Buckets
    are labelled per SIDE ('tsmis'/'tsn'/'compared' for the workbook flavors;
    'side_a'/'side_b' for the env flavor, whose two run folders may hold
    same-named per-route files).
    """

    def __init__(self, root, digests, members, identity, fs_identity,
                 extra=(), stats=()):
        self.root = root
        self.tsmis_dir = root / "tsmis"
        self.tsn_dir = root / "tsn"
        # {original path -> its snapshot copy} for sources addressed by path
        # rather than discovered in a folder (the compared workbooks).
        self.extra = dict(extra)
        self.digests = digests          # {resolved ORIGINAL path: sha256 of copy}
        self.members = members          # manifest read set, stable order
        # {resolved ORIGINAL path: (size, mtime_ns)} statted BEFORE the copy —
        # what the env census binding compares against.
        self.stats = dict(stats)
        self._identity = identity
        self._fs_identity = fs_identity

    def dir_for(self, label):
        return self.root / label

    def snapshot_of(self, path):
        """The private copy of a by-path source, or the original when it was
        not copied (a caller that asks for one it did not snapshot)."""
        return self.extra.get(str(path), path)

    def rename_member(self, original_path, durable_name):
        """Publish a member under its DURABLE selection name (PCOA-FINAL-003:
        a %TEMP% capture path in the manifest would name a directory the reader
        can never open). The digest/size stay those of the bytes read."""
        original = str(original_path)
        renamed = []
        for m in self.members:
            if m.name == original:
                m = evidence_manifest.Member(name=str(durable_name),
                                             size=m.size, sha256=m.sha256)
            renamed.append(m)
        self.members = tuple(sorted(renamed, key=lambda m: m.name))

    def ensure_sources_unchanged(self):
        """Refuse when a live source no longer matches the bytes we copied."""
        current = _pdf_content_digests(self.digests.keys())
        for path, digest in self.digests.items():
            if digest is None or current.get(path) != digest:
                raise ValueError(
                    "Refusing to publish evidence: a source file's contents "
                    "changed while evidence was rendering (the images would "
                    "illustrate superseded bytes). Re-run after the sources "
                    "are stable.")

    def discard(self):
        """Remove the private copy, never a path that replaced it."""
        if not os.path.lexists(self.root):
            return
        try:
            _ensure_captured_current(self._identity)
            if not owned_dir.is_plain_directory_tree(self.root, self._fs_identity):
                raise ValueError("the evidence read-set snapshot was replaced")
        except (ValueError, owned_dir.OwnershipError) as e:
            log.error("evidence: retained replaced read-set snapshot %s (%s: %s)",
                      self.root, type(e).__name__, e)
            return
        shutil.rmtree(self.root, ignore_errors=True)


def _snapshot_read_set(tsmis_paths, tsn_paths, extra=(), buckets=None):
    """Copy the sources this generation will READ into a private snapshot and
    digest the COPIES (CMP-AUD-098). Returns a `_ReadSet`; the caller must
    `discard()` it. A missing source is simply absent from the snapshot — the
    locate step already treats an unreadable route PDF as a miss. `extra` holds
    sources addressed by path rather than found in a folder (the compared
    workbooks, CMP-AUD-210). `buckets` replaces the default
    tsmis/tsn/compared layout with explicit (label, sources) pairs (the env
    flavor's two same-named run folders)."""
    root = Path(tempfile.mkdtemp(prefix=".tsmis-evidence-readset-"))
    fs_identity = owned_dir.directory_identity(root)
    if fs_identity is None:
        shutil.rmtree(root, ignore_errors=True)
        raise owned_dir.OwnershipError(
            "The evidence read-set snapshot has no stable local identity; it "
            "was not used.")
    identity = artifact_store.capture_source_identities((root,))
    if buckets is None:
        buckets = (("tsmis", tsmis_paths), ("tsn", tsn_paths),
                   ("compared", extra))
    digests, members, extra_map, stats = {}, [], {}, {}
    try:
        for label, sources in buckets:
            side = root / label
            side.mkdir()
            for src in sources:
                src = Path(src)
                try:
                    st = src.stat()
                except OSError:   # silent-ok: a missing source is absent from the snapshot (the locate step reports the miss)
                    continue
                if not src.is_file():
                    continue
                copy = side / src.name
                if copy.exists():
                    # Two same-named sources in one bucket would silently
                    # overwrite — the digests dict would then vouch for bytes
                    # the panel never reads (RB-4 audit: the exact-source
                    # rule must not rest on a naming coincidence).
                    raise EvidenceSourceBindingError(
                        f"two evidence sources share the name {src.name!r} — "
                        "the read set cannot hold both apart")
                shutil.copyfile(src, copy)
                digest = artifact_store.content_digest(copy)
                resolved = str(src.resolve())
                digests[resolved] = digest
                stats[resolved] = (st.st_size, st.st_mtime_ns)
                members.append(evidence_manifest.Member(
                    name=str(src), size=copy.stat().st_size, sha256=digest))
                if label == "compared":
                    extra_map[str(src)] = copy
    except BaseException:
        shutil.rmtree(root, ignore_errors=True)
        raise
    members.sort(key=lambda m: m.name)
    return _ReadSet(root, digests, tuple(members), identity, fs_identity,
                    extra_map, stats)


class EvidenceSourceBindingError(ValueError):
    """The evidence sources could not be bound to the comparison's own recorded
    read set — the exact-source test failed. No artifact of any kind is
    published for such a pair (PCOA-FINAL-004), and a prior set is retired so
    it cannot survive looking current."""


def _bound_provenance(comparison_path, flavor):
    """The comparison's own recorded read set, bound to its committed
    generation — the authority every evidence source must match.

    Returns (side_a_record, side_b_record). Refuses (raises
    EvidenceSourceBindingError) when the sidecar is absent/typed wrong, the
    strict outcome sidecar does not vouch for a committed current generation,
    or the two records disagree with the flavor's expected input kinds."""
    import compare_tsn_common as ctc
    prov = ctc.read_comparison_provenance(comparison_path)
    if not isinstance(prov, dict):
        raise EvidenceSourceBindingError(
            "the comparison records no input provenance, so evidence sources "
            "cannot be bound to what it compared — rebuild the comparison")
    inputs = prov.get("inputs")
    if not (isinstance(inputs, list) and len(inputs) == 2
            and all(isinstance(s, dict) for s in inputs)):
        raise EvidenceSourceBindingError(
            "the comparison's recorded provenance does not carry exactly two "
            "input records — rebuild the comparison")
    record = consolidation_meta.read_comparison_outcome(comparison_path)
    generation = getattr(record, "artifact_generation", None)
    if (record is None or not record.trusted or not record.current
            or generation is None
            or generation.generation_id != prov.get("generation_id")):
        raise EvidenceSourceBindingError(
            "the comparison's provenance does not match its committed "
            "generation — rebuild the comparison before generating evidence")
    want_kind = "folder" if flavor == FLAVOR_ENV else "file"
    for side in inputs:
        if side.get("kind") != want_kind:
            raise EvidenceSourceBindingError(
                f"the comparison read a {side.get('kind') or 'unknown'}-kind "
                f"input where this evidence flavor illustrates a {want_kind} "
                "input — the pair cannot be bound")
    return inputs[0], inputs[1]


def _require_workbook_binding(read_set, side_record, workbook_path, role):
    """One compared workbook's snapshot bytes must equal the sha256 the
    comparison recorded reading for that side."""
    digest = read_set.digests.get(str(Path(workbook_path).resolve()))
    recorded = side_record.get("sha256")
    if not digest or not recorded or digest != recorded:
        raise EvidenceSourceBindingError(
            f"the {role} workbook's bytes do not equal what the comparison "
            "recorded reading for that side — the evidence source is not the "
            "compared document")


def _require_live_census(side_record, live_dir, role):
    """FRONT-DOOR half of the env binding (RB-4 audit): every per-file census
    member the comparison recorded for this side must still exist in the LIVE
    resolved folder with the same size+mtime_ns, BEFORE any exit — including
    the no-differences/no-examples paths, which publish a manifest — can run.
    The snapshot-time `_require_census_binding` then re-holds the rendered
    subset to the same census."""
    members = side_record.get("members")
    if not isinstance(members, list) or not members:
        raise EvidenceSourceBindingError(
            f"the {role} side's comparison recorded no folder census — the "
            "evidence sources cannot be bound")
    live_dir = Path(live_dir)
    for m in members:
        if not isinstance(m, dict):
            continue
        name = str(m.get("name") or "")
        try:
            st = (live_dir / name).stat()
        except OSError:
            raise EvidenceSourceBindingError(
                f"{name} from the {role} side's recorded read set is no longer "
                "in the compared folder — the evidence sources cannot be bound")
        if (st.st_size, st.st_mtime_ns) != (m.get("size"), m.get("mtime_ns")):
            raise EvidenceSourceBindingError(
                f"{name} changed since the {role} side's comparison read it — "
                "the evidence source is not the compared document")


def _require_census_binding(read_set, side_record, side_paths, role):
    """Every per-route print rendered for one env side must be a member of the
    folder census that side's comparison recorded: same basename, same size,
    same mtime — plus the end-to-end value verification every example gets."""
    members = side_record.get("members")
    if not isinstance(members, list):
        raise EvidenceSourceBindingError(
            f"the {role} side's comparison recorded no folder census — the "
            "evidence sources cannot be bound")
    census = {m.get("name"): (m.get("size"), m.get("mtime_ns"))
              for m in members if isinstance(m, dict)}
    for p in side_paths:
        resolved = str(Path(p).resolve())
        stat = read_set.stats.get(resolved)
        want = census.get(Path(p).name)
        if stat is None or want is None or stat != tuple(want):
            raise EvidenceSourceBindingError(
                f"{Path(p).name} is not a member of the {role} side's recorded "
                "read set (or changed since the comparison read it) — the "
                "evidence source is not the compared document")


def _safe_sibling_paths(comparison_path, source_paths, captured_sources=(),
                        source_set_check=None, commit_guard=None):
    """Return evidence siblings only after guarding every derived write path.

    Runtime temp/quarantine/fallback names are allocated unpredictably and are
    guarded when created; only the two deterministic public outputs exist here.
    """
    if source_set_check is not None:
        source_set_check()
    wb_path, img_dir = sibling_paths(comparison_path)
    man_path = evidence_manifest.manifest_path(comparison_path)
    _require_output_guard(commit_guard, wb_path, "evidence workbook selection")
    _require_output_guard(commit_guard, img_dir, "evidence image-folder selection")
    _require_output_guard(commit_guard, man_path, "evidence manifest selection")
    artifact_store.ensure_outputs_do_not_alias_sources(
        (wb_path, img_dir, man_path), source_paths,
        directory_destinations=(img_dir,),
        captured_sources=captured_sources, require_sources_current=True)
    return wb_path, img_dir, man_path


def retire_unsupported(comparison_path, events=None, commit_guard=None):
    """Retire a prior evidence set beside a comparison whose lane can no longer
    produce one, and return a short note (or "" when there was nothing).

    The 2026-08-05 amendment retired WHOLE LANES — the Excel rows' vs-TSN
    cells, every PDF-vs-Excel self cell, ramp_summary's env cell. Those cells
    are refused before `generate()` is ever entered, so `generate()`'s own
    retirement never runs for them, and a set produced by a PRE-amendment
    build would sit beside its rebuilt comparison looking current forever.
    The bundle's own rule is the opposite: a cell that no longer generates
    must have its prior set PROVED RETIRED, not left looking current. So each
    gate that refuses a lane calls this on its way out.

    Safe by construction: it only ever touches the three canonical sibling
    names beside the comparison, through the same guarded, quarantine-then-
    delete path every other evidence retirement uses — a locked, foreign or
    source-aliased artifact is left in place with a note rather than forced.
    Never raises: a decoration gate must not fail a comparison."""
    try:
        if not os.path.lexists(comparison_path):
            return ""
        sources = (Path(comparison_path),)
        captured = artifact_store.capture_source_identities(sources)
        wb_path, img_dir, man_path = _safe_sibling_paths(
            comparison_path, sources, captured, None,
            commit_guard=commit_guard)
        if not any(os.path.lexists(p) for p in (wb_path, img_dir, man_path)):
            return ""
        note = _retire_stale_evidence(wb_path, img_dir, sources, captured,
                                      None, commit_guard, man_path)
    except Exception as e:                       # noqa: BLE001 — never a gate
        log.warning("evidence: could not sweep the unsupported set beside "
                    "%s: %s: %s", comparison_path, type(e).__name__, e)
        return ""
    if note and events is not None:
        events.on_log(f"  evidence: {note} — this report no longer collects "
                      "evidence")
    return note or ""


def _ensure_captured_current(captured):
    """Verify an exclusively-created temp/quarantine still names our object."""
    artifact_store.ensure_outputs_do_not_alias_sources(
        (), (), captured_sources=captured, require_sources_current=True)


def _require_output_guard(commit_guard, path=None, action="evidence write", **kwargs):
    """Require the caller's exact output lease at a mutation boundary.

    Target-aware guards accept ``path`` plus the same descendant-binding keyword
    arguments as :meth:`owned_dir.OwnershipLease.guard`.  A legacy zero-argument
    guard remains usable only when no identity binding is requested; silently
    dropping an anchor/directory identity would reopen the replacement race this
    guard exists to close.
    """
    if commit_guard is None:
        return
    try:
        if path is None:
            allowed = bool(commit_guard())
        elif kwargs:
            allowed = bool(commit_guard(Path(path), **kwargs))
        else:
            try:
                allowed = bool(commit_guard(Path(path)))
            except TypeError:
                allowed = bool(commit_guard())
    except Exception as e:                       # noqa: BLE001 - fail closed
        raise owned_dir.OwnershipError(
            f"The evidence output guard failed before the {action}; no output "
            "was intentionally changed.") from e
    if not allowed:
        raise owned_dir.OwnershipError(
            f"The app-owned comparison destination changed before the {action}. "
            "The current path was left untouched; retry the comparison.")


def _unique_dir_sibling(path, tag, keep_suffix=False):
    """Choose an unpredictable, currently absent sibling; never delete a collision.

    `keep_suffix` puts the token before a file's extension so a diverted or
    quarantined workbook still opens by double-click.
    """
    path = Path(path)
    stem, suffix = (path.stem, path.suffix) if keep_suffix else (path.name, "")
    for _ in range(32):
        candidate = path.with_name(f"{stem}.{tag}-{secrets.token_hex(8)}{suffix}")
        if not os.path.lexists(candidate):
            return candidate
    raise FileExistsError(
        f"Could not allocate a collision-free evidence {tag} directory beside {path}.")


def _retire_stale_evidence(wb_path, img_dir, source_paths, captured_sources,
                           source_set_check, commit_guard, man_path=None):
    """Remove a now-stale prior evidence set (workbook + image folder + manifest)
    so it can't survive at its canonical name beside a comparison it no longer
    describes (CMP-AUD-106: this generation produced no artifacts, so any prior
    red evidence belongs to a previous one). Guarded like every other evidence
    mutation and quarantined (atomic move) before delete; a locked/foreign/
    aliased artifact is left in place with a logged note rather than
    force-removed. Returns a short note naming what was retired (or couldn't
    be), or None when nothing existed."""
    retired, failed = [], []
    members = [(wb_path, False, "workbook"), (img_dir, True, "image folder")]
    if man_path is not None:
        members.append((man_path, False, "manifest"))
    for path, is_dir, label in members:
        if not os.path.lexists(path):
            continue
        try:
            if source_set_check is not None:
                source_set_check()
            artifact_store.ensure_outputs_do_not_alias_sources(
                (path,), source_paths,
                directory_destinations=(path,) if is_dir else (),
                captured_sources=captured_sources, require_sources_current=True)
            _require_output_guard(
                commit_guard, path, f"stale evidence {label} retirement")
            quarantine = _unique_dir_sibling(path, "retired")
            os.replace(path, quarantine)          # atomic move out of the way
            if is_dir:
                shutil.rmtree(quarantine, ignore_errors=True)
            else:
                Path(quarantine).unlink(missing_ok=True)
            retired.append(label)
        except (OSError, ValueError, owned_dir.OwnershipError) as e:
            log.warning("evidence: could not retire stale %s %s: %s: %s",
                        label, path, type(e).__name__, e)
            failed.append(label)
    parts = []
    if retired:
        parts.append("retired the now-stale evidence " + " + ".join(retired))
    if failed:
        parts.append("could not remove the stale evidence "
                     + " + ".join(failed) + " (locked open?)")
    return "; ".join(parts) if parts else None


# --------------------------------------------------------------------------- #
# generation
# --------------------------------------------------------------------------- #
def _env_candidates(published, fields_with_diffs, ledger):
    """Candidate examples for the env flavor, drawn from the published
    comparison itself: solo matched rows whose state at the column is a counted
    difference. The side values are NOT read from the workbook cell (a
    differing cell displays both sides composed) — each side's value is read
    back from its own environment's print at locate time, and the composed
    display must then equal the published cell before anything renders."""
    import published_comparison as pc
    cand, misses = {}, {}
    for f in fields_with_diffs:
        pos = published.position_of(f)
        pool = []
        for row in published.rows:
            if not row.matched or not published.is_solo(row):
                continue
            if row.state(pos) != pc.STATE_DIFFERENT:
                continue
            # A route-keyed comparison (Ramp Summary) publishes no separate
            # route column — the key IS the route token the per-route print
            # files carry, so it serves as the route for print resolution too.
            pool.append({"field": f, "route": row.route or row.key,
                         "key": row.key,
                         "display": row.value(pos),
                         "published_row": row.excel_row,
                         "published_occurrence": row.occurrence,
                         "published_state": pc.STATE_DIFFERENT,
                         "published_token": row.token})
        if pool:
            cand[f] = pool
        else:
            why = evidence_ledger.unrenderable_reason(ledger.for_field(f), None)
            misses[f] = why or ("every published difference in this column "
                                "sits on a repeated or one-sided row")
    return cand, misses


def find_route_print(dir_path, adapter, route, files=None):
    """The route's print inside `dir_path`: the adapter's own resolution when
    that exact file exists (run folders — honors the dated/legacy filename
    preference), else the ONE file honoring the end-anchored
    `…_route_<token>.<ext>` contract. The fallback is what makes the env lane
    live outside a run folder (the RB-4 audit): an Export Everything store
    tags each name with its env (`ssor-prod tsar_…_route_001.pdf`), and the
    read-set buckets keep the source's original basename — both spell the
    bare name only as a suffix. Absent or ambiguous -> None (never a guess)."""
    exact = Path(adapter.tsmis_pdf_path(Path(dir_path), route))
    if exact.is_file():
        return exact
    spec = exact.name
    pool = (files if files is not None
            else [p for p in Path(dir_path).iterdir() if p.is_file()])
    hits = [p for p in pool if p.name.endswith(spec)]
    if len(hits) > 1:
        log.warning("evidence: %d files end with %r in %s — ambiguous, "
                    "refusing to pick one", len(hits), spec, dir_path)
        return None
    return hits[0] if hits else None


def _locate_env_sides(adapter, need_routes, read_set, events):
    """Locate every needed record in BOTH environments' per-route prints.
    Returns ((loc_a, loc_b), missing_routes) — each loc maps
    route -> {published_key_text: [record]} — or None when cancelled.

    CMP-AUD-049 (evidence half): a PDF whose own route claims fail to confirm
    the expected route (the adapter raises pdf_table_lib.RouteIdentityError)
    is EXCLUDED — its examples become misses — never captioned as that route;
    a merely unreadable PDF keeps its separate unreadable path."""
    locs = ({}, {})
    missing = set()
    for si, side in enumerate(("side_a", "side_b")):
        base = read_set.dir_for(side)
        pool = [p for p in base.iterdir() if p.is_file()]
        for ri, (route, keys) in enumerate(sorted(need_routes.items()), 1):
            if events.is_cancelled():
                return None
            if ri % 10 == 0:
                events.on_log(f"    …{side} prints {ri}/{len(need_routes)}")
            p = find_route_print(base, adapter, route, files=pool)
            if p is None:
                missing.add(route)
                continue
            try:
                locs[si][route] = adapter.env_locate(p, keys)
            except RouteIdentityError as e:
                log.warning("evidence: %s excluded: %s", p.name, e)
                events.on_log(f"    ⚠ {e} — excluded from evidence")
                missing.add(route)
            except Exception as e:                        # a corrupt route PDF
                log.warning("evidence: %s unparseable: %s: %s",
                            p.name, type(e).__name__, e)
                missing.add(route)
    return locs, missing


def _locate_tsmis_sources(adapter, need_tsmis, tsmis_dir, events):
    """Locate every needed TSMIS row, one parse per route PDF. Returns
    (tsmis_loc, tsmis_pdf_by_route, missing_routes), or None when cancelled.
    Prints resolve through `find_route_print` (the snapshot keeps original
    basenames, so dated/legacy/store-tagged names all resolve).

    CMP-AUD-049 (evidence half): a PDF whose own route claims fail to confirm
    the expected route (the adapter raises pdf_table_lib.RouteIdentityError)
    is EXCLUDED — its examples become misses — never captioned as that route;
    a merely unreadable PDF keeps its separate unreadable path."""
    tsmis_loc, tsmis_pdf, missing_routes = {}, {}, set()
    pool = [p for p in Path(tsmis_dir).iterdir() if p.is_file()]
    for ri, (route, keys) in enumerate(sorted(need_tsmis.items()), 1):
        if events.is_cancelled():
            return None
        if ri % 10 == 0:
            events.on_log(f"    …TSMIS PDFs {ri}/{len(need_tsmis)}")
        p = find_route_print(tsmis_dir, adapter, route, files=pool)
        if p is None or not p.is_file():
            missing_routes.add(route)
            continue
        try:
            tsmis_loc[route] = adapter.locate_tsmis(p, keys)
            tsmis_pdf[route] = p
        except RouteIdentityError as e:
            log.warning("evidence: %s excluded: %s", p.name, e)
            events.on_log(f"    ⚠ {e} — excluded from evidence")
            missing_routes.add(route)
        except Exception as e:                            # a corrupt route PDF
            log.warning("evidence: %s unparseable: %s: %s",
                        p.name, type(e).__name__, e)
            missing_routes.add(route)
    return tsmis_loc, tsmis_pdf, missing_routes


def _box_within_record(cell_box, yspan, xspan):
    """The PCOA-FINAL-005 engine backstop, both axes, for every print render:
    the reason a target rectangle is refused, or None when it is contained.
    The vertical check catches a target that left the record's own lines; the
    horizontal one (RB-4 audit — the previous backstop was vertical-only,
    which is exactly how a mis-anchored blank-cell guess slipped through)
    catches a target outside the record's printed width. The x tolerance is
    wider because adapters legitimately pad blank-cell windows a few points
    past the line's glyph extent at the row's edges."""
    if cell_box[1] < yspan[0] - 3 or cell_box[3] > yspan[1] + 3:
        return ("the target rectangle falls outside the record's own "
                "printed lines — not evidence-grade")
    if cell_box[0] < xspan[0] - 8 or cell_box[2] > xspan[1] + 8:
        return ("the target rectangle falls outside the record's own "
                "printed width — not evidence-grade")
    return None


def _adapter_sheet(adapter, kind):
    """The sheet the compared workbook of `kind` ('excel'/'pdf'/'tsn') carries
    its data on, or None for the first sheet. Adapters expose `workbook_sheet`
    when a kind's data sheet is not the workbook's first."""
    hook = getattr(adapter, "workbook_sheet", None)
    return hook(kind) if hook is not None else None


_ZOOM_LEGEND = (" This report prints too small to read at page width, so each "
                "panel is a close-up of its print: the column labels on top, "
                "then the record's row with the row above and below it, "
                "showing the record's location columns and the compared "
                "cell's neighbours. A light gray band with a dashed line marks "
                "each place the close-up skips part of the page (columns "
                "between the location and the compared cell, or rows between "
                "the labels and the record).")


def _legend_for(flavor, adapter=None):
    """The image-sheet legend — it must assert only what was actually read.

    Every panel is a CROP of a print: its glyphs are the document's own, never
    a drawn restatement. A normalizing comparison (dates, padding, case) can
    compare two forms the prints spell differently, so the boxed text may
    differ in FORM from the compared value named in the title; and a print
    whose parsed value DISAGREES with the compared value is still rendered,
    with a note line disclosing it (the 2026-08-05 amendment: disagreement is
    the parser-bug signal this spot check exists to catch). An adapter that
    plans close-ups (`env_zoom`) gets the sentence saying how to read them."""
    if flavor == FLAVOR_ENV:
        return ("Red box = the compared cell in each environment's printed "
                "export; gray box = the record (its printed lines). Each box "
                "is a CROP of the print itself, so it shows that print's own "
                "rendering — separators, padding and date form may differ "
                "from the compared value the title names, which is the form "
                "the comparison compared."
                + (_ZOOM_LEGEND if hasattr(adapter, "env_zoom") else ""))
    return ("Red box = the compared cell in each source print — the TSMIS "
            "per-route PDF export and the TSN print the library was built "
            "from; gray box = the record (its printed lines). Each box is a "
            "CROP of the print itself, so it shows that print's own rendering "
            "— and where a print's text disagrees with the compared value the "
            "title names, the image carries a note line saying so.")


class _FieldsView:
    """A minimal adapter view for `published_universe` when the compared field
    list is flavor-specific (the env flavor's schema differs from vs-TSN)."""

    def __init__(self, fields):
        self.FIELDS = tuple(fields)


def generate(row_key, consolidated, tsn_path, comparison_path, tsmis_pdf_dir,
             events, examples=DEFAULT_EXAMPLES, layout=DEFAULT_LAYOUT,
             commit_guard=None, flavor=FLAVOR_TSN):
    """Generate the evidence set for one finished comparison. Returns a result
    dict {note, rendered, fields_ok, fields_with_diffs, misses, workbook,
    folder} — `note` is the one summary line for the run log. `layout` selects
    which image layout(s) to render (Settings: 'pair'/'stacked'/'both').

    `flavor` picks which comparison is being illustrated. Both supported
    flavors render PRINT CROPS on both sides (the 2026-08-05 owner amendment
    — evidence is an independent spot check, so no side ever renders from a
    compared workbook):

    - 'tsn' (default): a `_pdf`-edition consolidated export against the
      normalized TSN library. The TSMIS side crops the per-route PDF export
      in `tsmis_pdf_dir` (the prints the compared workbook was built from);
      the TSN side crops the TSN library print. Each crop's value is read
      back through the adapter's LOCKSTEP walk; a print that DISAGREES with
      the compared value renders with a disclosure note, never a silent drop.
    - 'env': a cross-environment PDF-vs-PDF cell. Both run folders come from
      the comparison's OWN recorded provenance — never a caller's guess — and
      both panels are highlighted crops of the census-bound per-route prints
      those folders hold (every rendered value re-reads the print and must
      compose to the published cell). `consolidated`/`tsn_path`/
      `tsmis_pdf_dir` are ignored.

    'self' is REFUSED here at the engine boundary (the amendment: the
    PDF-vs-Excel self checks carry no evidence; `FLAVOR_SELF` is not in
    `FLAVORS`), as is every row `capable()`/`env_capable()` does not name.

    Every flavor binds the COMPARISON to its own recorded provenance before
    rendering; a pair that cannot bind retires any prior evidence set and
    raises EvidenceSourceBindingError with NOTHING published — no workbook,
    no images, no manifest.

    Raises ValueError for a not-runnable setup; the caller treats any failure
    as a skipped decoration, never a failed comparison."""
    if not _DEPS_OK:
        raise ValueError(DEPS_MSG)
    if flavor not in FLAVORS:
        raise ValueError(f"unknown evidence flavor: {flavor!r}")
    if flavor == FLAVOR_ENV:
        if not env_capable(row_key):
            raise ValueError(f"no cross-environment evidence support for {row_key}")
        adapter = env_adapter_for(row_key)
    else:
        if not capable(row_key):
            raise ValueError(f"no visual-evidence support for {row_key}")
        adapter = adapter_for(row_key)
    examples = clamp_examples(examples)
    layout = normalize_layout(layout)
    render_keys = _layout_keys(layout)

    # Bind FIRST: the comparison's own recorded read set decides what this
    # generation may read at all. The sibling paths derive from the comparison
    # alone, so a binding refusal can retire a prior set before any source
    # discovery happens.
    pre_sources = (comparison_path,)
    pre_captured = artifact_store.capture_source_identities(pre_sources)
    wb_path, img_dir, man_path = _safe_sibling_paths(
        comparison_path, pre_sources, pre_captured, None,
        commit_guard=commit_guard)

    def refuse_binding(exc):
        """A pair that fails the exact-source test publishes NOTHING, and a
        prior set is retired so it cannot survive looking current."""
        retire_note = _retire_stale_evidence(
            wb_path, img_dir, pre_sources, pre_captured, None, commit_guard,
            man_path)
        if retire_note:
            events.on_log(f"  evidence: {retire_note}")
        events.on_log(f"  evidence: {exc}")
        raise exc

    try:
        side_rec_a, side_rec_b = _bound_provenance(comparison_path, flavor)
    except EvidenceSourceBindingError as e:
        refuse_binding(e)

    if flavor == FLAVOR_ENV:
        # The provenance records each side's run-folder ROOT; the per-route
        # prints live in the report's subdir beneath it, resolved the ENV
        # COMPARISON'S OWN way (compare_env._find_input_dir — the same legacy-
        # layout probing), so evidence can never discover a different set than
        # the comparison did. The per-file census binding then holds each
        # rendered print to the recorded members.
        import compare_env
        roots = (Path(str(side_rec_a.get("selection") or "")),
                 Path(str(side_rec_b.get("selection") or "")))
        if not roots[0].is_dir() or not roots[1].is_dir():
            refuse_binding(EvidenceSourceBindingError(
                "a compared environment folder the comparison recorded reading "
                "no longer exists — the evidence sources cannot be bound"))
        try:
            dir_a, pdfs_a = compare_env._find_input_dir(roots[0], row_key,
                                                        "*.pdf")
            dir_b, pdfs_b = compare_env._find_input_dir(roots[1], row_key,
                                                        "*.pdf")
        except ValueError as e:
            refuse_binding(EvidenceSourceBindingError(
                f"the compared environment folders cannot be resolved the "
                f"comparison's way: {e}"))
        pdfs_a = tuple(sorted(Path(p) for p in pdfs_a))
        pdfs_b = tuple(sorted(Path(p) for p in pdfs_b))
        if not pdfs_a or not pdfs_b:
            refuse_binding(EvidenceSourceBindingError(
                f"a compared environment folder holds no {adapter.REPORT_LABEL} "
                "per-route PDFs anymore — the evidence sources cannot be bound"))
        # FRONT DOOR (RB-4 audit): the live folders must still hold every
        # per-file census member the comparison recorded BEFORE anything can
        # publish — the file flavors' byte check has this, and without it a
        # drifted pair could exit through the no-differences/no-examples
        # paths with a fresh manifest.
        for rec_side, live_dir in ((side_rec_a, dir_a), (side_rec_b, dir_b)):
            try:
                _require_live_census(rec_side, live_dir,
                                     rec_side.get("role") or "a compared side")
            except EvidenceSourceBindingError as e:
                refuse_binding(e)      # retire the prior set, publish nothing
        source_paths = (comparison_path, dir_a, dir_b, *pdfs_a, *pdfs_b)
        initial_pdf_set = artifact_store.canonical_path_identities(
            (*pdfs_a, *pdfs_b))

        def source_set_check():
            current = (tuple(sorted(dir_a.glob("*.pdf")))
                       + tuple(sorted(dir_b.glob("*.pdf"))))
            if artifact_store.canonical_path_identities(current) != initial_pdf_set:
                raise ValueError(
                    "Refusing to publish evidence: the discovered PDF source "
                    "set changed while evidence was rendering. Re-run after "
                    "the export folders are stable.")
    else:
        consolidated = Path(consolidated)
        tsn_path = Path(tsn_path)
        # The live bytes must equal what the comparison recorded reading BEFORE
        # anything else runs — a failing pair must not exit through the
        # no-examples path with a fresh manifest (the snapshot re-verifies the
        # copies later; this closes the front door).
        for book, rec in ((consolidated, side_rec_a), (tsn_path, side_rec_b)):
            try:
                digest = artifact_store.content_digest(book)
            except OSError:   # silent-ok: unreadable -> the binding refusal below
                digest = None
            if not digest or digest != rec.get("sha256"):
                refuse_binding(EvidenceSourceBindingError(
                    f"{Path(book).name} does not equal what the comparison "
                    "recorded reading for its side — the evidence source is "
                    "not the compared document"))
        # The prints both crops come from (the 2026-08-05 amendment): the
        # per-route TSMIS PDF export the compared workbook was built from,
        # and the TSN library print the normalized TSN workbook was built
        # from. Under the amendment a print IS a required source, so an absent
        # print set is a BINDING REFUSAL like any other unbindable side: the
        # prior set is retired and nothing is published.
        #
        # This reverses the first implementation's keep-last-good exits
        # (RB4-R2-001). Their rationale — "a temporarily un-dropped TSN print
        # set must not retire a valid prior evidence set" — does not hold,
        # because generate() runs as decoration AFTER a comparison is built:
        # the surviving set is evidence for a PREVIOUS generation, left
        # sitting at its canonical name beside the comparison it no longer
        # illustrates. That is precisely the stale-looking-current artifact
        # `refuse_binding` exists to prevent, and a plain ValueError here
        # skipped it. Re-drop the prints and re-run the camera to get the
        # images back.
        if not tsmis_pdf_dir:
            refuse_binding(EvidenceSourceBindingError(
                f"no {adapter.REPORT_LABEL} (PDF) per-route export folder was "
                "supplied for this cell — the evidence sources cannot be "
                "bound"))
        tsmis_pdf_dir = Path(tsmis_pdf_dir)
        tsn_dir = tsn_pdf_dir(row_key)
        tsmis_pdf_files, tsn_pdf_files = _pdf_source_files(tsmis_pdf_dir,
                                                           tsn_dir)
        if not tsmis_pdf_files:
            refuse_binding(EvidenceSourceBindingError(
                f"no {adapter.REPORT_LABEL} (PDF) export found in "
                f"{tsmis_pdf_dir} — run that export first"))
        if not tsn_pdf_files:
            refuse_binding(EvidenceSourceBindingError(
                f"no TSN {adapter.REPORT_LABEL} PDFs in {tsn_dir} — drop that "
                "district print set first"))
        source_paths = (consolidated, tsn_path, comparison_path,
                        tsmis_pdf_dir, tsn_dir,
                        *tsmis_pdf_files, *tsn_pdf_files)
        initial_pdf_set = artifact_store.canonical_path_identities(
            (*tsmis_pdf_files, *tsn_pdf_files))

        def source_set_check():
            _ensure_pdf_source_set(tsmis_pdf_dir, tsn_dir, initial_pdf_set)

    captured_sources = artifact_store.capture_source_identities(source_paths)
    wb_path, img_dir, man_path = _safe_sibling_paths(
        comparison_path, source_paths, captured_sources, source_set_check,
        commit_guard=commit_guard)

    seed = int.from_bytes(os.urandom(4), "big")
    rng = random.Random(seed)
    log.info("evidence: %s flavor=%s seed=%08x examples=%d layout=%s",
             row_key, flavor, seed, examples, layout)
    events.on_log(f"  evidence: sampling up to {examples} example(s) per column "
                  f"(seed {seed:08x})…")

    fields_view = (_FieldsView(adapter.env_fields()) if flavor == FLAVOR_ENV
                   else adapter)
    published, ledger, ledger_digest, fields_with_diffs = (
        evidence_ledger.published_universe(comparison_path, fields_view, events))

    def record_no_artifacts(state, note, misses=None):
        """CMP-AUD-106: a generation that publishes no images is still a CURRENT
        state. Retire the prior set so it can't survive looking current, then
        record what this generation found — so a reader, a restart, or a later
        run with the evidence toggle OFF can tell 'nothing to illustrate' apart
        from 'evidence never ran'."""
        retire_note = _retire_stale_evidence(
            wb_path, img_dir, source_paths, captured_sources,
            source_set_check, commit_guard, man_path)
        if retire_note:
            note += f" — {retire_note}"
        manifest_note = _commit_manifest(
            man_path, evidence_manifest.build(
                state=state, report=adapter.REPORT_LABEL,
                comparison_path=comparison_path, ledger_digest=ledger_digest,
                reader_version=ledger.reader_version,
                difference_cells=ledger.difference_cells,
                differing_columns=len(fields_with_diffs),
                seed=f"{seed:08x}", layout=layout, examples=examples,
                note=note),
            source_paths, captured_sources, source_set_check, commit_guard)
        if manifest_note:
            note += f"; {manifest_note}"
        events.on_log("  " + note)
        return {"note": note, "rendered": 0, "fields_ok": 0,
                "fields_with_diffs": len(fields_with_diffs),
                "misses": misses or {}, "workbook": None, "folder": None,
                "manifest_state": state, "ledger": ledger,
                "ledger_digest": ledger_digest}

    if not fields_with_diffs:
        return record_no_artifacts(
            evidence_manifest.STATE_NO_DIFFERENCES,
            "evidence: the published comparison counts no differing columns "
            "to illustrate")

    rejected = {}
    if flavor == FLAVOR_ENV:
        # The env candidates come from the published comparison itself: solo
        # matched rows whose state at the column is a counted difference. The
        # side values are NOT taken from the workbook cell (a differing cell
        # displays both sides composed) — each is read back from its own
        # environment's print and the composed display is then required to
        # equal the published cell before anything renders.
        renderable, env_misses = _env_candidates(published, fields_with_diffs,
                                                 ledger)
    else:
        rows_a, rows_b, sidecar, note = adapter.load_sides(consolidated,
                                                           tsn_path)
        if sidecar is None:
            raise ValueError(note or "the TSN workbook carries no district info")
        if events.is_cancelled():
            return _cancelled()
        # The adapter PROPOSES rows that can be photographed; every one of them
        # is then checked against the published cell it claims to illustrate
        # (CMP-AUD-107: never a second equality engine).
        proposed = adapter.enumerate_diffs(rows_a, rows_b, sidecar)
        renderable, rejected = evidence_ledger.reconcile(published, proposed)
        env_misses = {}
        refused = sum(sum(why.values()) for why in rejected.values())
        if refused:
            events.on_log(f"  evidence: {refused:,} proposed example(s) did not "
                          "match the published cell and were not rendered")

    # pick candidates, then group the lookups by source file so each PDF is
    # parsed exactly once
    cand = {}
    misses = {}
    for f in fields_with_diffs:
        pool = renderable.get(f) or []
        if not pool:
            why = (env_misses.get(f)
                   or evidence_ledger.unrenderable_reason(ledger.for_field(f),
                                                          rejected.get(f)))
            if why:
                misses[f] = why
                log.info("evidence: %s — %s", f, why)
            continue
        cand[f] = rng.sample(pool, min(len(pool),
                                       max(examples * 4, examples + 6)))
    if not cand:
        # Every differing column is unrenderable (CMP-AUD-108's duplicate-only
        # shape, or the published cells refused every proposal). Report the
        # published differences and their reasons WITHOUT parsing a single PDF
        # — there is nothing left to locate.
        return record_no_artifacts(
            evidence_manifest.STATE_NO_EXAMPLES,
            f"evidence: {ledger.difference_cells:,} published difference(s) "
            f"across {len(fields_with_diffs)} column(s), none of them with a "
            "row that can be illustrated on its own (reasons in the log)",
            misses)
    need_routes = {}
    for f in cand:
        for ex in cand[f]:
            need_routes.setdefault(ex["route"], set()).add(ex["key"])

    # CMP-AUD-098/112: copy every source this generation will READ into a
    # private snapshot NOW and digest the COPIES. Every locate and render below
    # reads that snapshot, so what the images illustrate cannot be changed by
    # anything that happens to the live files afterwards.
    if flavor == FLAVOR_ENV:
        # Resolve each needed route's print by the end-anchored contract (a
        # store env dir tags names with its env; RB-4 audit) — a route with no
        # single resolvable print is dropped here and becomes a locate miss.
        files_a = [p for p in (find_route_print(dir_a, adapter, r,
                                                files=pdfs_a)
                               for r in need_routes) if p is not None]
        files_b = [p for p in (find_route_print(dir_b, adapter, r,
                                                files=pdfs_b)
                               for r in need_routes) if p is not None]
        read_set = _snapshot_read_set(
            (), (), buckets=(("side_a", files_a), ("side_b", files_b)))
    else:
        # The prints the crops come from: the needed routes' TSMIS exports
        # (resolved by the end-anchored contract — dated, legacy, and
        # store-tagged names all resolve) and the TSN library prints; the two
        # compared workbooks ride along for the enumerate/candidate binding.
        need_tsn_routes, need_tsn_keys = {}, {}
        for f in cand:
            for ex in cand[f]:
                need_tsn_routes.setdefault(ex["dist"], set()).add(ex["route"])
                need_tsn_keys.setdefault(ex["dist"], set()).add(
                    (ex["cnty"], ex["route"], ex["key"]))
        tsmis_files = [p for p in (find_route_print(tsmis_pdf_dir, adapter, r,
                                                    files=tsmis_pdf_files)
                                   for r in need_routes) if p is not None]
        read_set = _snapshot_read_set(tsmis_files, tsn_pdf_files,
                                      extra=[consolidated, tsn_path])
    try:
        # The exact-source test (PCOA-FINAL-004): the snapshot bytes must BE the
        # documents the comparison's own provenance records reading. A pair that
        # cannot bind publishes nothing and retires any prior set.
        try:
            if flavor == FLAVOR_ENV:
                # Non-vacuous by construction (RB-4 audit): every resolved
                # print must have made it into the snapshot — a file vanishing
                # between resolution and snapshot refuses instead of shrinking
                # the bound set.
                snap_a = [p for p in files_a
                          if str(Path(p).resolve()) in read_set.stats]
                snap_b = [p for p in files_b
                          if str(Path(p).resolve()) in read_set.stats]
                if len(snap_a) != len(files_a) or len(snap_b) != len(files_b):
                    raise EvidenceSourceBindingError(
                        "a per-route print vanished while the evidence "
                        "snapshot was being taken — the evidence sources "
                        "cannot be bound")
                _require_census_binding(read_set, side_rec_a, snap_a,
                                        side_rec_a.get("role") or "side A")
                _require_census_binding(read_set, side_rec_b, snap_b,
                                        side_rec_b.get("role") or "side B")
            else:
                _require_workbook_binding(read_set, side_rec_a, consolidated,
                                          side_rec_a.get("role") or "side A")
                _require_workbook_binding(read_set, side_rec_b, tsn_path,
                                          side_rec_b.get("role") or "side B")
                # Manifest members carry the DURABLE selections the comparison
                # recorded (PCOA-FINAL-003: never a private capture path).
                for book, rec in ((consolidated, side_rec_a),
                                  (tsn_path, side_rec_b)):
                    sel = rec.get("selection")
                    if sel and str(book) != str(sel):
                        read_set.rename_member(book, sel)
        except EvidenceSourceBindingError as e:
            refuse_binding(e)

        side_labels = tuple(published.side_labels)
        env_loc = ({}, {})
        tsn_ctx = None
        missing_routes = set()
        if flavor == FLAVOR_ENV:
            # STRUCTURAL side-order guarantee (RB-4 audit): the provenance
            # roles must BE the published side labels, in order — until now
            # the alignment held only by compare_env's construction, and a
            # swap would caption each side's crop with the other's label.
            roles = (str(side_rec_a.get("role") or ""),
                     str(side_rec_b.get("role") or ""))
            if roles != tuple(str(s) for s in side_labels):
                refuse_binding(EvidenceSourceBindingError(
                    f"the comparison's recorded side roles {roles!r} do not "
                    f"match its published side labels {tuple(side_labels)!r} "
                    "— the evidence sides cannot be ordered"))
            events.on_log(f"  evidence: locating candidates in {len(need_routes)}"
                          " per-route print(s) on each side…")
            located = _locate_env_sides(adapter, need_routes, read_set, events)
            if located is None:
                return _cancelled()
            env_loc, missing_routes = located
            if missing_routes:
                events.on_log("    note: no single readable/confirmable print "
                              "on at least one side for route(s) "
                              f"{', '.join(sorted(missing_routes))}"
                              " — sampling around them")
        else:
            # Locate the compared cells in the PRINTS (the 2026-08-05
            # amendment): each needed route's TSMIS export and each needed
            # district's TSN library print, all read from the snapshot.
            events.on_log(f"  evidence: locating candidates in "
                          f"{len(need_routes)} TSMIS PDF(s)…")
            located = _locate_tsmis_sources(adapter, need_routes,
                                            read_set.tsmis_dir, events)
            if located is None:
                return _cancelled()
            tsmis_loc, tsmis_pdf_by_route, missing_routes = located
            if missing_routes:
                events.on_log("    note: no readable/confirmable TSMIS PDF "
                              "for route(s) "
                              f"{', '.join(sorted(missing_routes))} — "
                              "sampling around them")
            events.on_log(f"  evidence: reading {len(need_tsn_keys)} TSN "
                          "district print(s)…")
            dist_index = adapter.district_index(read_set.tsn_dir, events)
            tsn_loc = {}
            # The district prints are the slow half (word extraction on every
            # page), so narrate each one — a stalled run must name where it
            # stalled.
            for di, dist in enumerate(sorted(need_tsn_keys), 1):
                if events.is_cancelled():
                    return _cancelled()
                p = dist_index.get(dist)
                if p is None:
                    continue
                try:
                    tsn_loc[dist] = adapter.locate_tsn(
                        p, need_tsn_routes[dist], need_tsn_keys[dist])
                    events.on_log(
                        f"    …TSN district {dist}: "
                        f"{sum(len(v) for v in tsn_loc[dist].values())} "
                        f"candidate row(s) ({di}/{len(need_tsn_keys)})")
                except Exception as e:
                    log.warning("evidence: %s unparseable: %s: %s",
                                p.name, type(e).__name__, e)
            tsn_ctx = {"tsmis_loc": tsmis_loc, "tsn_loc": tsn_loc,
                       "dist_index": dist_index,
                       "tsmis_pdf": tsmis_pdf_by_route}

        # render into a temp folder; swap in only on success (keep-last-good)
        if source_set_check is not None:
            source_set_check()
        _require_output_guard(commit_guard, img_dir.parent,
                              "evidence output-folder creation")
        img_dir.parent.mkdir(parents=True, exist_ok=True)
        _require_output_guard(commit_guard, img_dir.parent,
                              "evidence output-folder creation")
        tmp_dir = Path(tempfile.mkdtemp(prefix=IMAGE_TMP_PREFIX, dir=img_dir.parent))
        tmp_dir_fs_identity = owned_dir.directory_identity(tmp_dir)
        if tmp_dir_fs_identity is None:
            raise owned_dir.OwnershipError(
                "The temporary evidence image folder has no stable local identity; "
                "it was not used.")
        tmp_dir_identity = artifact_store.capture_source_identities((tmp_dir,))
        _require_output_guard(
            commit_guard, tmp_dir, "temporary evidence-folder creation",
            directory_identity=tmp_dir_fs_identity)
        page_cache = {}
        entries = []
        rendered = 0
        try:
            for fi, f in enumerate(cand, 1):
                if events.is_cancelled():
                    return _cancelled()
                got, reasons = 0, []
                for ex in cand[f]:
                    if got >= examples:
                        break
                    _require_output_guard(
                        commit_guard, tmp_dir, "evidence image write",
                        directory_identity=tmp_dir_fs_identity)
                    ok, reason = _try_example(
                        adapter, ex, f, tmp_dir, got + 1, page_cache,
                        render_keys, flavor=flavor, side_labels=side_labels,
                        tsn_ctx=tsn_ctx, env_loc=env_loc,
                        commit_guard=commit_guard,
                        out_dir_identity=tmp_dir_fs_identity)
                    if ok:
                        got += 1
                        rendered += 1
                        entries.append(ok)
                    else:
                        reasons.append(reason)
                if not got:
                    misses[f] = _summarize_reasons(reasons)
                    log.info("evidence: %s — no verifiable example (%s)",
                             f, misses[f])
                if fi % 8 == 0:
                    events.on_log(f"  evidence: {fi}/{len(cand)} columns done…")
            if events.is_cancelled():
                return _cancelled()
            if not rendered:
                # CMP-AUD-108: the published differences are still REPORTED — the
                # columns and their reasons, never a silent zero. CMP-AUD-106: and
                # the prior set is retired, with the state recorded.
                return record_no_artifacts(
                    evidence_manifest.STATE_NO_EXAMPLES,
                    f"evidence: {ledger.difference_cells:,} published "
                    f"difference(s) across {len(fields_with_diffs)} column(s), "
                    "none of them with a verifiable example to render "
                    "(reasons in the log)", misses)
            # CMP-AUD-109 + 112: recheck at the commit boundary — cancellation and
            # the source PDFs — immediately before publishing the SET. A late
            # cancel leaves the previous evidence untouched (keep-last-good); a
            # source that no longer matches the snapshot the images were rendered
            # from aborts, so evidence never illustrates superseded bytes.
            if events.is_cancelled():
                return _cancelled()
            read_set.ensure_sources_unchanged()
            # CMP-AUD-208: every published item names the two SOURCE rows it was
            # taken from, resolved through the comparison's own opaque row token.
            evidence_ledger.attach_source_rows(published, entries)
            sampled = collections.Counter(e["field"] for e in entries)

            def manifest_for(published_wb, published_images):
                """Measure what actually landed at the canonical names — the
                manifest vouches for the committed bytes, not for the staged
                ones it hoped to commit."""
                return evidence_manifest.build(
                    state=evidence_manifest.STATE_RENDERED,
                    report=adapter.REPORT_LABEL,
                    comparison_path=comparison_path,
                    ledger_digest=ledger_digest,
                    reader_version=ledger.reader_version,
                    difference_cells=ledger.difference_cells,
                    differing_columns=len(fields_with_diffs),
                    read_set=read_set.members, workbook=published_wb,
                    images=tuple(sorted(
                        (evidence_manifest.member_for(p)
                         for p in Path(published_images).iterdir() if p.is_file()),
                        key=lambda m: m.name)),
                    seed=f"{seed:08x}", layout=layout, examples=examples)

            publication = _publish_evidence_set(
                wb_path, img_dir, tmp_dir, entries, misses, dict(
                    comparison=Path(comparison_path).name,
                    report=adapter.REPORT_LABEL, seed=f"{seed:08x}",
                    examples=examples,
                    # The truthful source declaration: each side's recorded
                    # selection from the comparison's own provenance — never a
                    # directory this generation did not read (PCOA-FINAL-004)
                    # — plus, on the vs-TSN lane, the print folders the crops
                    # were actually read from (the 2026-08-05 amendment).
                    source_lines=[
                        (side_labels[0], str(side_rec_a.get("selection") or "")),
                        (side_labels[1], str(side_rec_b.get("selection") or ""))],
                    read_lines=([] if flavor == FLAVOR_ENV else
                                [("TSMIS PDFs (read)", str(tsmis_pdf_dir)),
                                 ("TSN PDFs (read)", str(tsn_dir))]),
                    legend=_legend_for(flavor, adapter),
                    sides=published.side_labels,
                    reader_version=ledger.reader_version,
                    ledger_digest=ledger_digest,
                    ledger=evidence_ledger.ledger_rows(ledger, fields_view.FIELDS,
                                                       sampled),
                    ledger_totals=ledger),
                layout, source_paths, captured_sources, source_set_check,
                commit_guard, tmp_dir_fs_identity, man_path, manifest_for)
        finally:
            if os.path.lexists(tmp_dir):
                try:
                    _ensure_captured_current(tmp_dir_identity)
                    artifact_store.ensure_outputs_do_not_alias_sources(
                        (tmp_dir,), source_paths, directory_destinations=(tmp_dir,),
                        captured_sources=captured_sources,
                        require_sources_current=True)
                    _require_output_guard(
                        commit_guard, tmp_dir, "temporary evidence-folder cleanup",
                        directory_identity=tmp_dir_fs_identity)
                except (ValueError, owned_dir.OwnershipError):
                    log.error("evidence: retained replaced/unsafe temp path instead of "
                              "deleting foreign or source content: %s", tmp_dir)
                else:
                    shutil.rmtree(tmp_dir, ignore_errors=True)

        fields_ok = len({e["field"] for e in entries})
        promoted = publication["status"] == "promoted"
        note = (f"evidence: {rendered} example(s) across {fields_ok}/"
                f"{len(fields_with_diffs)} differing column(s)"
                + (f" → {wb_path.name}" if promoted else ""))
        if misses:
            note += (f" — {len(misses)} column(s) had no verifiable example "
                     "(reasons in the workbook)")
        if publication.get("note"):
            note += f"; {publication['note']}"
        events.on_log("  " + note)
        # CMP-AUD-109: the returned workbook/folder are the ACTUAL committed
        # canonical paths (None when the set diverted to .new), not an unconditional
        # success claim; `status` names promoted vs diverted.
        return {"note": note, "rendered": rendered, "fields_ok": fields_ok,
                "fields_with_diffs": len(fields_with_diffs), "misses": misses,
                "workbook": publication["workbook"], "folder": publication["folder"],
                "status": publication["status"],
                "manifest_state": (evidence_manifest.STATE_RENDERED if promoted
                                   else evidence_manifest.STATE_DIVERTED),
                "ledger": ledger, "ledger_digest": ledger_digest}
    finally:
        read_set.discard()




def _cancelled():
    return {"note": "evidence: cancelled — previous evidence files left as-is",
            "rendered": 0, "fields_ok": 0, "fields_with_diffs": 0,
            "misses": {}, "workbook": None, "folder": None}




def _summarize_reasons(reasons):
    if not reasons:
        return "no candidates"
    uniq = []
    for r in reasons:
        if r not in uniq:
            uniq.append(r)
    return "; ".join(uniq[:3])


_QUOTE_TOKEN_RE = re.compile(r"''|[\"']")
_QUOTE_NAMES = {"''": "'' (two apostrophes)", '"': '" (a quotation mark)',
                "'": "' (one apostrophe)"}


def _quote_note(va, vb, b_label="TSN"):
    """The one invisible diff class: two values that differ ONLY in quote
    characters ('' vs " vs ') print near-identically, so a verified-real
    difference reads as a false positive (the censused case: Intersection
    Detail KER 046 @ 50.904 — TSMIS ''F'' ST vs TSN "F" ST, the single
    statewide instance). Returns the header line naming both sides'
    characters, or "" for every other pair."""
    a, b = str(va or ""), str(vb or "")
    if a == b or _QUOTE_TOKEN_RE.sub("'", a) != _QUOTE_TOKEN_RE.sub("'", b):
        return ""
    pair = next(((x, y) for x, y in zip(_QUOTE_TOKEN_RE.findall(a),
                                        _QUOTE_TOKEN_RE.findall(b)) if x != y),
                None)
    if pair is None:                    # unreachable when a != b; kept safe
        return ""
    return ("REAL difference, in the quote characters only: TSMIS prints "
            f"{_QUOTE_NAMES[pair[0]]} where {b_label} prints "
            f"{_QUOTE_NAMES[pair[1]]}")


def _display_header(adapter, header, resolve):
    """The POSITION-AUTHORITATIVE display header for a workbook strip.

    Some consolidated editions carry header LABELS that sit beside their own
    values — the Intersection Detail PDF workbook labels value position 9
    ('73-10-19', the INT Type Eff-Date) as 'INT Type' and position 10 ('T') as
    'INT Eff-Date', the same label-shift class `compare_env._RD_ENV_HEADER`
    corrects for the classic Ramp Detail export. The comparator resolves the
    compared cell by POSITION (so the red box always lands on the right
    value), but a strip that drew the workbook's own labels put the boxed date
    under 'INT Type' — the image then reads as landing on the wrong column.

    Each position a compared field resolves to is therefore labelled with THAT
    FIELD'S name (the comparison's own label, the one the title uses); every
    other position keeps the workbook's label as context. Where the labels are
    already correct this is a no-op — the field name and the workbook label
    agree."""
    if resolve is None:
        return header
    out = list(header)
    placed = {}
    for f in getattr(adapter, "FIELDS", ()) or ():
        try:
            at = resolve(f, header)
        except Exception as e:
            # Only this ONE context label goes uncorrected — the compared
            # column resolves through the same hook in `_workbook_side`, which
            # does not guard it, so a hook that really is broken still refuses
            # the panel there rather than being hidden here.
            log.warning("evidence: %s could not place the context label %r: "
                        "%s: %s", getattr(adapter, "__name__", adapter), f,
                        type(e).__name__, str(e).splitlines()[:1])
            continue
        if at is not None and 0 <= at < len(out):
            out[at] = f
            placed[f] = at
    # A shifted layout leaves the workbook's own copy of a placed name on an
    # UNCLAIMED position (the classic RD export labels position 11
    # 'Description' while the Description VALUE sits at 10) — showing both
    # would put two identical headers in one strip (RB-4 audit). The stale
    # duplicate is blanked; a correctly-labelled layout has no such position.
    for i, label in enumerate(out):
        if i not in placed.values() and placed.get(str(label), i) != i:
            out[i] = ""
    return out


def _workbook_side(adapter, ex, field, ctx):
    """Render one side from the WORKBOOK the comparison read (CMP-AUD-210 →
    the PCOA-FINAL-004 exact-source rule).

    Returns (image, label, address, None) or (None, None, None, reason). The
    cell is only rendered once its own workbook value, put through the
    adapter's projection for THIS side, equals the value the comparison
    compared — the panel counterpart of the print side's parse-back check.

    The compared column is resolved through the COMPARATOR'S OWN column
    resolution for this side's workbook edition (`ctx["resolve"]` names the
    adapter hook: excel_column_for / pdf_excel_column_for /
    tsn_excel_column_for — each the same position map that side's loader reads
    the workbook with, under the loader's own header gate), because the
    compared labels are the COMPARISON's shared names while the workbook
    carries its own. Adapters without the Excel hook keep the exact-label
    default; a None from a hook is the honest refusal (a derived column with
    no single workbook cell, or a workbook the comparison would refuse)."""
    index = ex.get(ctx["index_key"])
    located = ctx["rows"].get(index) if index is not None else None
    if located is None:
        return None, None, None, "row not found in the compared workbook", None
    sheet, excel_row, values = located
    header = ctx["header"]
    resolve = getattr(adapter, ctx["resolve"], None)
    if resolve is not None:
        col = resolve(field, header)
        if col is None:
            return None, None, None, (
                "the compared column has no single cell in this workbook "
                "(a derived column, or a header the comparison would refuse)"), None
    elif ctx["resolve"] == "excel_column_for" and field in header:
        col = header.index(field)
    else:
        return None, None, None, (
            "the compared column cannot be resolved in this workbook edition"), None
    if col >= len(values):
        return None, None, None, ("the workbook row is short of the compared "
                                  "column"), None
    project = getattr(adapter, ctx["project"], None) or adapter.project
    # A ROUTE-AWARE projection (HSL: the comparator strips a Description's
    # leading route label only when it names the row's OWN route, CMP-AUD-204)
    # gets the example's route — the RB-4 audit caught this call passing none,
    # which refused every prefixed-row Description with a false "no longer
    # holds the compared value" reason.
    kwargs = ({"route": ex.get("route")}
              if ctx["project"] == "project"
              and getattr(adapter, "PROJECT_ROUTE_AWARE", False) else {})
    if (project(field, values[col], **kwargs)
            != project(field, ex[ctx["value_key"]], **kwargs)):
        return None, None, None, ("the compared workbook cell no longer "
                                  "holds the compared value"), None
    key_cols = [0]
    if resolve is not None:
        key_col = resolve(adapter.KEY_LABEL, header)
        if key_col is not None:
            key_cols.append(key_col)
    elif adapter.KEY_LABEL in header:
        key_cols.append(header.index(adapter.KEY_LABEL))
    img = _excel_strip(_display_header(adapter, header, resolve), values, col,
                       key_cols)
    address = f"{sheet}!{_column_letter(col + 1)}{excel_row}"
    label = f"{ctx['label']}  —  {ctx['book_name']} · {address}"
    return img, label, address, None, panel_cell_text(str(values[col]))[0]


def _env_example_sides(adapter, ex, field, env_loc, side_labels, page_cache):
    """Both sides of one env example: locate the record in each environment's
    own print, read the value back through the env projection, require the
    composed display to equal the published cell, and render the crops.

    Returns ([(img, label, verified_phrase), (…)], None) or (None, reason).
    The engine enforces the PCOA-FINAL-005 row-rectangle half here for every
    env render: a target box outside the captioned record's own printed lines
    is refused, whatever an adapter returned. An adapter whose print is too
    small for a page-width strip plans a close-up (`env_zoom`); the plan is
    checked by `_zoom_plan_problem` before anything renders."""
    import compare_core
    sides, values = [], []
    zoom = getattr(adapter, "env_zoom", None)
    for si, label in enumerate(side_labels):
        which = "A" if si == 0 else "B"
        recs = env_loc[si].get(ex["route"], {}).get(ex["key"], [])
        if len(recs) != 1:
            return None, (f"row not found uniquely in the side-{which} print"
                          if ex["route"] in env_loc[si]
                          else f"no readable print for the route on side {which}")
        rec = recs[0]
        box = adapter.env_box(rec, field)
        if box is None:
            return None, "the record's geometry isn't evidence-grade here"
        page_no, cell_box, yspan, xspan = box
        # Containment in BOTH axes — the shared engine backstop, so a bad
        # adapter box is refused identically on every print lane.
        contain = _box_within_record(cell_box, yspan, xspan)
        if contain is not None:
            return None, contain
        pdf = Path(rec.get("src") or "")
        if not pdf.is_file():
            return None, "the located record names no readable source print"
        if zoom is None:
            img = _strip(pdf, page_no, cell_box, yspan, xspan, page_cache)
        else:
            plan = zoom(rec, field)
            problem = _zoom_plan_problem(plan, cell_box, yspan)
            if problem is not None:
                return None, problem
            img = _zoom_strip(pdf, page_no, cell_box, yspan, xspan, plan)
            if img is None:
                return None, ("the print's page geometry can't be addressed "
                              "for a close-up (rotated or offset page)")
        sides.append((img, f"{label}  —  {pdf.name} · page {page_no}",
                      f"the side-{which} print"))
        values.append(adapter.env_value(rec, field))
    composed = (f"{values[0] or compare_core._BLANK_MARK}"
                f"{compare_core._DIFF_MARK}"
                f"{values[1] or compare_core._BLANK_MARK}")
    if composed != ex.get("display"):
        return None, ("the print values do not compose to the published cell "
                      "at this row")
    ex["va"], ex["vb"] = values[0], values[1]
    return sides, None


def _try_example(adapter, ex, field, out_dir, k, page_cache,
                 render_keys=("stacked", "pair"), *, flavor=FLAVOR_TSN,
                 side_labels=("TSMIS", "TSN"), tsn_ctx=None,
                 env_loc=({}, {}), commit_guard=None, out_dir_identity=None):
    """Verify one candidate end-to-end and render the selected layout(s).
    `render_keys` is the subset of ('stacked', 'pair') the user chose. Both
    sides are PRINT CROPS (the 2026-08-05 amendment): the per-route TSMIS
    export and the TSN library print on the vs-TSN lane, the two
    environments' per-route prints on the env lane.
    Returns (entry_dict, None) on success, (None, reason) otherwise."""
    dist = cnty = ""
    disagreements = []
    # The per-side print TOKEN the normalization disclosure reads, or None for
    # a side that says nothing (the env lane already REQUIRES both print
    # values to compose to the published cell, so its crops carry the compared
    # forms by construction and have nothing to disclose).
    drawn = (None, None)
    if flavor == FLAVOR_ENV:
        got, reason = _env_example_sides(adapter, ex, field, env_loc,
                                         side_labels, page_cache)
        if got is None:
            return None, reason
        (t_img, t_label, t_verified), (n_img, n_label, n_verified) = got
    else:
        ctx = tsn_ctx or {}
        # TSMIS side: the crop of the route's own per-route print.
        trecs = ctx.get("tsmis_loc", {}).get(ex["route"], {}).get(ex["key"], [])
        if len(trecs) != 1:
            return None, ("no readable TSMIS PDF for the route"
                          if ex["route"] not in ctx.get("tsmis_loc", {})
                          else "row not found uniquely in the TSMIS PDF")
        trec = trecs[0]
        tb = adapter.tsmis_box(trec, field)
        if tb is None:
            return None, "the TSMIS record's geometry isn't evidence-grade here"
        tpage, tbox, tyspan, txspan = tb
        contain = _box_within_record(tbox, tyspan, txspan)
        if contain is not None:
            return None, contain
        t_pdf = Path(trec.get("src")
                     or ctx.get("tsmis_pdf", {}).get(ex["route"]) or "")
        if not t_pdf.is_file():
            return None, "the located record names no readable source print"
        tv = adapter.tsmis_value(trec, field)
        t_img = _strip(t_pdf, tpage, tbox, tyspan, txspan, page_cache)
        t_label = f"{side_labels[0]}  —  {t_pdf.name} · page {tpage}"
        t_verified = "the TSMIS print"

        # TSN side: the crop of the district's library print. A record that
        # names its own source print (the Highway Log's per-print routing)
        # wins over the district index; likewise its district/county
        # provenance (learned from the print's own headers) enriches the
        # captions.
        nrecs = ctx.get("tsn_loc", {}).get(ex["dist"], {}).get(
            (ex["cnty"], ex["route"], ex["key"]), [])
        if len(nrecs) != 1:
            return None, "row not found uniquely in the TSN district print"
        nrec = nrecs[0]
        nb = adapter.tsn_box(nrec, field)
        if nb is None:
            return None, "the TSN record's geometry isn't evidence-grade here"
        npage, nbox, nyspan, nxspan = nb
        contain = _box_within_record(nbox, nyspan, nxspan)
        if contain is not None:
            return None, contain
        n_pdf = Path(nrec.get("src")
                     or ctx.get("dist_index", {}).get(ex["dist"]) or "")
        if not n_pdf.is_file():
            return None, "the located record names no readable source print"
        dist = nrec.get("dist") or ex["dist"]
        cnty = nrec.get("cnty") or ex["cnty"]
        nv = adapter.tsn_value(nrec, field)
        n_img = _strip(n_pdf, npage, nbox, nyspan, nxspan, page_cache)
        n_label = (f"{side_labels[1]}  —  {n_pdf.name} · page {npage} · "
                   f"{(cnty + '-') if cnty else ''}{ex['route']}")
        n_verified = "the TSN print"

        # The 2026-08-05 amendment: a print whose parsed value DISAGREES with
        # the compared value still renders — with the disagreement disclosed
        # on the image, never silently dropped. Disagreement is the
        # parser-bug signal this spot check exists to catch; the old drop hid
        # exactly that.
        if tv != ex["va"]:
            disagreements.append(
                f"⚠ the TSMIS print reads '{tv or '(blank)'}' at this cell, "
                f"not the compared '{ex['va'] or '(blank)'}'")
        if nv != ex["vb"]:
            disagreements.append(
                f"⚠ the TSN print reads '{nv or '(blank)'}' at this cell, "
                f"not the compared '{ex['vb'] or '(blank)'}'")
        # And the quieter half of the same honesty rule: a print whose own
        # TOKEN differs in FORM from the compared value, while still
        # NORMALIZING to it, is disclosed too. The reader is looking at the
        # print's glyphs — Ramp Detail's '-' null marker under a title saying
        # '(blank)', a two-digit year, a signalized code the comparator
        # crosswalks to 'S', a composite Location cell a District is derived
        # from. Without this the box and the title appear to disagree and
        # nothing on the image resolves it (the RB4-A1 native-scale
        # inspection caught exactly these). A side that already carries a
        # DISAGREEMENT note is left to it — that one is the louder statement.
        drawn = (None if tv != ex["va"] else _raw_token(adapter, "tsmis_raw",
                                                        trec, field),
                 None if nv != ex["vb"] else _raw_token(adapter, "tsn_raw",
                                                        nrec, field))

    title = (f"{field} — {side_labels[0]} '{ex['va'] or '(blank)'}'  vs  "
             f"{side_labels[1]} '{ex['vb'] or '(blank)'}'")
    # EVERY note that applies (RB-4 audit): a quote-character difference must
    # not swallow a disagreement disclosure, and neither may swallow the
    # normalization disclosure — each answers a different question a reader
    # asks of the same box.
    note = "   —   ".join(n for n in (
        _quote_note(ex["va"], ex["vb"], side_labels[1]),
        *disagreements,
        _normalization_note(drawn, (ex["va"], ex["vb"]), side_labels)) if n)
    verified_phrase = ("re-read and verified against the compared values"
                       if not disagreements else
                       "re-read against the compared values — a print "
                       "DISAGREES here (see the note line)")
    where = f" — TSN district D{dist} ({cnty})" if dist or cnty else ""
    sub = (f"Route {ex['route']} @ {ex['key']} — {t_verified} and "
           f"{n_verified} {verified_phrase}{where}")
    safe = re.sub(r"[^A-Za-z0-9]+", "_", field).strip("_")
    guard_kwargs = ({"anchor_path": out_dir,
                     "anchor_identity": out_dir_identity}
                    if out_dir_identity is not None else {})
    entry = {"field": field, "route": ex["route"], "key": ex["key"],
             "va": ex["va"], "vb": ex["vb"], "note": note}
    # CMP-AUD-208: carry the published coordinates this image illustrates, so
    # the workbook can name the exact cell instead of just the values.
    for name in ("published_row", "published_occurrence", "published_state",
                 "published_token"):
        if name in ex:
            entry[name] = ex[name]
    # Render ONLY the layout(s) the user chose (Settings). The costly page
    # strips above are shared; only the compose+save differ per layout.
    if "stacked" in render_keys:
        stacked = out_dir / f"{safe}_{k}_stacked.png"
        _require_output_guard(commit_guard, stacked,
                              "stacked evidence-image write", **guard_kwargs)
        _compose_stacked(title, sub, t_label, t_img, n_label, n_img, stacked,
                         note=note)
        _require_output_guard(commit_guard, stacked,
                              "evidence image verification", **guard_kwargs)
        entry["stacked"] = stacked.name
    if "pair" in render_keys:
        pair = out_dir / f"{safe}_{k}_pair.png"
        _require_output_guard(commit_guard, pair,
                              "paired evidence-image write", **guard_kwargs)
        _compose_pair(title, sub, t_label, t_img, n_label, n_img, pair,
                      note=note)
        _require_output_guard(commit_guard, pair,
                              "evidence image verification", **guard_kwargs)
        entry["pair"] = pair.name
    return entry, None


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
def _render_page(path, page_no, cache):
    key = (str(path), page_no)
    if key not in cache:
        if len(cache) >= _PAGE_CACHE_MAX:
            cache.pop(next(iter(cache)))
        with pdfplumber.open(path) as pdf:
            cache[key] = pdf.pages[page_no - 1].to_image(
                resolution=_RES).original.convert("RGB")
    return cache[key]


def _crop_window(img_w, img_h, cell_box, record_yspan):
    """The strip's crop box (pixels): a FULL-WIDTH page band around the record.
    The adapters' xspan covers only the record's own words, so cropping to it
    clipped whatever printed beyond them — a blank cell's red box (drawn where
    the value WOULD print) and the neighbors' longer text both fell outside.
    The band must span the page and stretch vertically over the cell box."""
    _x0, y0, _x1, y1 = cell_box
    ry0, ry1 = record_yspan
    top = min(ry0 - _CTX_PT, y0 - 4)
    bottom = max(ry1 + _CTX_PT + 2, y1 + 4)
    return (0, int(max(0, top * _SC)), img_w, int(min(img_h, bottom * _SC)))


def _strip(path, page_no, cell_box, record_yspan, xspan, cache):
    """A context crop around the record: gray box = the record's printed
    line(s) (its word extent, `xspan`), red box = the compared cell."""
    img = _render_page(path, page_no, cache).copy()
    d = ImageDraw.Draw(img)
    rx0, rx1 = xspan
    ry0, ry1 = record_yspan
    d.rectangle([rx0 * _SC, (ry0 - 1.5) * _SC, rx1 * _SC, (ry1 + 1.5) * _SC],
                outline=(150, 150, 150), width=2)
    x0, y0, x1, y1 = cell_box
    d.rectangle([x0 * _SC, y0 * _SC, x1 * _SC, y1 * _SC],
                outline=(220, 20, 20), width=4)
    return img.crop(_crop_window(img.width, img.height, cell_box, record_yspan))


# The close-up an adapter plans with `env_zoom` (Clean Road Highway: 52
# columns of 1.4-3.1 pt text on a landscape page). Only the planned regions are
# rendered, straight from the PDF at the plan's scale, so a 10x close-up costs
# a strip rather than a 50-megapixel page; the pieces are joined with a light
# gray band carrying a dashed line, so two windows can never be taken for
# neighbours on the page.
_ZOOM_SCALE_MAX = 30.0
_ZOOM_MAX_PIXELS = 12_000_000
_CUT_PX = 14
_CUT_FILL = (236, 236, 236)
_CUT_LINE = (150, 150, 150)


def _zoom_rows(plan):
    """The page bands a close-up renders, top-down: the header band and the
    record band, or ONE band when they touch (nothing between them to skip)."""
    band = (float(plan["band"][0]), float(plan["band"][1]))
    header = plan.get("header")
    if header is None:
        return [band]
    header = (float(header[0]), float(header[1]))
    if band[0] <= header[1] + 0.01:
        return [(header[0], band[1])]
    return [header, band]


def _zoom_plan_problem(plan, cell_box, record_yspan):
    """Why a close-up plan can't render as evidence, or None — the engine's
    backstop for zoomed crops, whatever the adapter returned: the red box must
    sit inside exactly ONE window and inside the rendered rows, the record's
    own line too; windows must run left to right with a gap between them (a
    marked cut must hide something); and the render must stay bounded."""
    if not isinstance(plan, dict):
        return "the record's close-up could not be planned — not evidence-grade"
    try:
        scale = float(plan["scale"])
        windows = [(float(a), float(b)) for a, b in plan["windows"]]
        rows = _zoom_rows(plan)
    except (KeyError, TypeError, ValueError, IndexError):   # silent-ok: the returned reason is the example's reported refusal
        return "the record's close-up plan is malformed — not evidence-grade"
    if not 0 < scale <= _ZOOM_SCALE_MAX or not windows:
        return "the record's close-up plan is malformed — not evidence-grade"
    if (any(b <= a for a, b in windows)
            or any(windows[i][1] >= windows[i + 1][0]
                   for i in range(len(windows) - 1))):
        return ("the close-up's windows overlap or run backwards — not "
                "evidence-grade")
    if (any(b <= a for a, b in rows)
            or any(rows[i][1] > rows[i + 1][0] for i in range(len(rows) - 1))):
        return "the close-up's rows overlap or run backwards — not evidence-grade"
    x0, y0, x1, y1 = cell_box
    if sum(1 for a, b in windows if a <= x0 and x1 <= b) != 1:
        return ("the compared cell falls outside the close-up's windows — not "
                "evidence-grade")
    band = rows[-1]
    if not (band[0] <= y0 and y1 <= band[1]
            and band[0] <= record_yspan[0] and record_yspan[1] <= band[1]):
        return ("the record falls outside the close-up's rows — not "
                "evidence-grade")
    pixels = (sum(b - a for a, b in windows) * sum(b - a for a, b in rows)
              * scale * scale)
    if pixels > _ZOOM_MAX_PIXELS:
        return "the close-up would be too large to render — not evidence-grade"
    return None


def _render_region(page, page_w, page_h, region, scale):
    """One page region (x0, top, x1, bottom in top-down points) rendered at
    `scale` pixels per point — pdfium crops before it rasterizes."""
    x0, y0, x1, y1 = region
    bitmap = page.render(scale=scale,
                         crop=(x0, page_h - y1, page_w - x1, y0))
    try:
        return bitmap.to_pil().convert("RGB")
    finally:
        bitmap.close()


def _join_cut(images, vertical):
    """Images joined top-to-bottom (`vertical`) or left-to-right, with a
    marked cut between each pair: a light gray band with a dashed line."""
    if len(images) == 1:
        return images[0]
    cuts = _CUT_PX * (len(images) - 1)
    if vertical:
        w, h = max(im.width for im in images), sum(im.height for im in images) + cuts
    else:
        w, h = sum(im.width for im in images) + cuts, max(im.height for im in images)
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    pos = 0
    for i, im in enumerate(images):
        if i:
            mid = pos + _CUT_PX // 2
            if vertical:
                d.rectangle([0, pos, w - 1, pos + _CUT_PX - 1], fill=_CUT_FILL)
                for x in range(0, w, 12):
                    d.line([x, mid, min(w - 1, x + 6), mid], fill=_CUT_LINE, width=2)
            else:
                d.rectangle([pos, 0, pos + _CUT_PX - 1, h - 1], fill=_CUT_FILL)
                for y in range(0, h, 12):
                    d.line([mid, y, mid, min(h - 1, y + 6)], fill=_CUT_LINE, width=2)
            pos += _CUT_PX
        canvas.paste(im, (0, pos) if vertical else (pos, 0))
        pos += im.height if vertical else im.width
    return canvas


def _zoom_strip(path, page_no, cell_box, record_yspan, xspan, plan):
    """The close-up for one record, from a plan `_zoom_plan_problem` passed:
    every window rendered over the plan's rows, the gray record box (the
    record's printed line, its table width) and the red cell box drawn in
    page coordinates on each piece, then the pieces joined with marked cuts.
    Returns None for a page whose geometry the plan can't address (rotated,
    or a crop box away from the origin)."""
    scale = float(plan["scale"])
    pad = float(plan.get("pad", 1.5))
    rows = _zoom_rows(plan)
    doc = pdfium.PdfDocument(str(path))
    try:
        page = doc[page_no - 1]
        try:
            box = page.get_cropbox()
            if page.get_rotation() or abs(box[0]) > 0.01 or abs(box[1]) > 0.01:
                return None
            page_w, page_h = page.get_width(), page.get_height()
            columns = []
            for wx0, wx1 in plan["windows"]:
                parts = []
                for ry0, ry1 in rows:
                    region = (max(0.0, wx0), max(0.0, ry0),
                              min(page_w, wx1), min(page_h, ry1))
                    im = _render_region(page, page_w, page_h, region, scale)
                    d = ImageDraw.Draw(im)

                    def at(x, y, region=region):
                        return ((x - region[0]) * scale, (y - region[1]) * scale)

                    d.rectangle([*at(xspan[0], record_yspan[0] - pad),
                                 *at(xspan[1], record_yspan[1] + pad)],
                                outline=(150, 150, 150), width=2)
                    d.rectangle([*at(cell_box[0], cell_box[1]),
                                 *at(cell_box[2], cell_box[3])],
                                outline=(220, 20, 20), width=4)
                    parts.append(im)
                columns.append(_join_cut(parts, vertical=True))
        finally:
            page.close()
    finally:
        doc.close()
    return _join_cut(columns, vertical=False)


def _workbook_cell_str(v):
    """One workbook cell as the text Excel shows for it: strings verbatim,
    ints plainly, an integral float without the '.0' (Excel's General format —
    `str(5.0)` would draw a form the workbook never displays and then refuse
    against the compared '5'; RB-4 audit). Every compared workbook in the
    corpus stores strings and ints only — this keeps the float case honest
    rather than reachable."""
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _workbook_rows_at(workbook_path, wanted, sheet=None):
    """{data_index: (sheet, excel_row_no, [values])} for the wanted 0-based DATA
    row indexes of a compared workbook (CMP-AUD-210).

    The compared workbooks are flat labelled tables — header on row 1 of the
    data sheet, one data row after — so the loader's row order IS the sheet's
    row order. Nothing downstream trusts that: the caller renders a cell only
    once its own value matches what the comparison compared, which is the panel
    counterpart of the print side's parse-back check. `sheet` names the data
    sheet when it is not the workbook's first (the normalized TSN workbooks and
    the PDF-edition consolidations carry marker sheets).
    """
    if not wanted:
        return {}, []
    wb = load_workbook(workbook_path, read_only=True, data_only=True)
    try:
        if sheet is not None and sheet not in wb.sheetnames:
            return {}, []
        ws = wb[sheet] if sheet is not None else wb[wb.sheetnames[0]]
        header, out = [], {}
        last = max(wanted)
        for excel_row, row in enumerate(
                ws.iter_rows(min_row=1, max_row=last + 2, values_only=True), 1):
            if excel_row == 1:
                header = [_workbook_cell_str(v) for v in row]
                continue
            index = excel_row - 2
            if index in wanted:
                out[index] = (ws.title, excel_row,
                              [_workbook_cell_str(v) for v in row])
        return out, header
    finally:
        wb.close()


def _column_letter(index):
    """1-based column index -> its Excel letter, so the address is one a user
    can type into the Name Box."""
    letters = ""
    while index > 0:
        index, rem = divmod(index - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


# The cell strip's geometry, in pixels.
_XL_PAD = 16
_XL_ROW_H = 46
_XL_HEAD_H = 34
_XL_MIN_COL_W = 92
_XL_CONTEXT_COLS = 3           # columns shown either side of the compared one
# The one bound on a drawn panel string. Real report values top out well under
# this (the longest censused Description is 55 chars); anything longer draws as
# a VISIBLY elided prefix ending in the ellipsis, never a silent cut
# (PCOA-FINAL-006: `text[:26]` with no marker endorsed a different string).
PANEL_TEXT_MAX = 120
PANEL_LABEL_MAX = 60
_ELLIPSIS = "…"


def panel_cell_text(value, limit=PANEL_TEXT_MAX):
    """(drawn_string, elided) for one Excel-panel cell — the pure decision the
    renderer draws with, exposed so a check or an acceptance harness can assert
    fidelity over 100 % of rendered examples without OCR: the drawn string
    equals the value, or ends in '…' and is a prefix of it."""
    s = str(value)
    if len(s) <= limit:
        return s, False
    return s[: limit - 1] + _ELLIPSIS, True


def _excel_strip(header, values, target_index, key_indexes=(0,)):
    """Render one compared-workbook row as a boxed cell strip.

    The Excel counterpart of `_strip`: same conventions, so the two sides of a
    composed image read alike — gray box around the row that was compared, red
    box around the compared cell. It is a rendering of the workbook's own
    values, never a screenshot of Excel, and the caller's label says so. Every
    drawn string is the full value (or a visibly elided prefix — see
    panel_cell_text); the column is sized to what is drawn.
    """
    show = sorted(set(key_indexes) | {
        i for i in range(max(0, target_index - _XL_CONTEXT_COLS),
                         min(len(values), target_index + _XL_CONTEXT_COLS + 1))})
    drawn = {i: (panel_cell_text(str(header[i] if i < len(header) else ""),
                                 PANEL_LABEL_MAX)[0],
                 panel_cell_text(str(values[i]))[0]) for i in show}
    # Columns are sized to the MEASURED width of what is actually drawn, in
    # the drawing fonts — the RB-4 audit showed the old per-character estimate
    # (13 px) under-allocates wide-glyph text (an all-caps M/W-heavy name
    # inks ~18 px/char at the value font), which overflowed the neighbouring
    # cell exactly like the silent truncation this bundle retires.
    head_font, cell_font = _font(15, True), _font(19)
    widths = [max(_XL_MIN_COL_W,
                  _text_w(drawn[i][0], head_font) + 18,
                  _text_w(drawn[i][1], cell_font) + 18)
              for i in show]
    w = sum(widths) + 2 * _XL_PAD
    h = _XL_HEAD_H + _XL_ROW_H + 2 * _XL_PAD
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    x = _XL_PAD
    gap_after = None
    for i, col in enumerate(show):
        cw = widths[i]
        top = _XL_PAD
        d.rectangle([x, top, x + cw, top + _XL_HEAD_H], fill=(242, 242, 242),
                    outline=(196, 196, 196))
        d.text((x + 8, top + 8), drawn[col][0], font=head_font, fill=(70, 70, 70))
        d.rectangle([x, top + _XL_HEAD_H, x + cw, top + _XL_HEAD_H + _XL_ROW_H],
                    outline=(196, 196, 196))
        d.text((x + 8, top + _XL_HEAD_H + 12), drawn[col][1], font=cell_font,
               fill=(20, 20, 20))
        if col == target_index:
            d.rectangle([x, top + _XL_HEAD_H, x + cw,
                         top + _XL_HEAD_H + _XL_ROW_H],
                        outline=(220, 20, 20), width=4)
        # A break in the shown columns is marked, so the strip never implies the
        # key column sits next to the compared one when it does not.
        if gap_after is not None and col != gap_after + 1:
            d.line([x - 1, top, x - 1, top + _XL_HEAD_H + _XL_ROW_H],
                   fill=(120, 120, 120), width=3)
        gap_after = col
        x += cw
    d.rectangle([_XL_PAD, _XL_PAD + _XL_HEAD_H, w - _XL_PAD,
                 _XL_PAD + _XL_HEAD_H + _XL_ROW_H],
                outline=(150, 150, 150), width=2)
    return img


_FONT_WARNED = False


def _font(size, bold=False):
    global _FONT_WARNED
    name = "arialbd.ttf" if bold else "arial.ttf"
    windir = os.environ.get("WINDIR", r"C:\Windows")
    try:
        return ImageFont.truetype(str(Path(windir) / "Fonts" / name), size)
    except OSError:
        if not _FONT_WARNED:
            _FONT_WARNED = True
            log.info("evidence: Arial not found; using the built-in font")
        return ImageFont.load_default()


def _scaled(im, width):
    if im.width <= width:
        return im
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


_NOTE_H = 30            # extra header height when the quote-characters note line shows


def _raw_token(adapter, hook, rec, field):
    """The print's OWN token for one side's boxed cell, or None when this
    adapter does not expose it.

    Optional by design: an adapter that has not declared how to reach its raw
    token simply discloses nothing, which is the pre-amendment behaviour —
    never a guess at what the box contains."""
    fn = getattr(adapter, hook, None)
    if fn is None:
        return None
    try:
        raw = fn(rec, field)
    except Exception as e:                       # noqa: BLE001 — cosmetic only
        log.warning("evidence: %s(%s) failed: %s: %s", hook, field,
                    type(e).__name__, e)
        return None
    return "" if raw is None else str(raw).strip()


def _normalization_note(drawn, compared, side_labels):
    """The note line for a box whose SOURCE text differs in form from the
    compared value the title names (PCOA-FINAL-006's truthfulness half, now
    serving the print crops).

    A comparison that normalizes (dates, padding, case, a null-render marker,
    a code crosswalk) or DERIVES (Ramp Detail's District is the leading
    component of the composite Location cell) legitimately compares a value
    the source spells differently — the ID print shows '64-01-01' where the
    comparison compared '1964-01-01', the RD print shows '-' where it compared
    a blank, a TSN print shows the signalized code 'P' where the comparator
    crosswalks to 'S'. The box must keep showing the source's own text (it is
    a crop of the document — that is the whole point), so the image states
    both forms outright rather than leaving the reader with a title and a box
    that appear to disagree. Returns "" when every side's token IS its
    compared value, or when a side has nothing to say (`None` — the env lane,
    a side already carrying the louder disagreement note, or an adapter that
    does not expose its raw token)."""
    parts = []
    for text, value, label in zip(drawn, compared, side_labels):
        if text is None:
            continue
        want = panel_cell_text(str(value or ""))[0]
        if text != want:
            parts.append(f"{label}'s boxed cell holds '{text}'")
    if not parts:
        return ""
    return (" and ".join(parts)
            + " — the comparison read the compared value out of it; the title "
              "names that compared value.")


def _text_w(text, font):
    """Rendered width of one line (Pillow ≥ 8 removed ImageDraw.textsize)."""
    if not text:
        return 0
    try:
        box = font.getbbox(text)
        return int(box[2] - box[0])
    except AttributeError:                       # the built-in bitmap fallback
        return int(font.getlength(text))


def _header_w(title, sub, note=""):
    """The canvas width the title block needs on one line each. The composers
    size the canvas from the widest of {panels, header}: a title clipped at
    the canvas edge mid-glyph is the very truncation-without-a-marker defect
    this bundle retires, so the canvas grows to the text instead of cutting
    it, up to `_TITLE_WRAP_W` (see `_canvas_w`)."""
    return 32 + max(_text_w(title, _font(26, True)),
                    _text_w(sub, _font(17)),
                    _text_w(note, _font(17, True)) if note else 0)


# A title block wider than its panels widens the canvas only up to this many
# pixels; past that its lines wrap at their spaces. A compared value hundreds
# of characters long (a Clean Road landmark list) otherwise stretched the
# canvas to thousands of pixels, and the workbook then shrank the whole picture
# until nothing in it could be read. Nothing is cut: every character is drawn.
_TITLE_WRAP_W = 1900
_TITLE_LINE_H = 34
_SUB_LINE_H = 24


def _wrap(text, font, width):
    """`text` as lines no wider than `width` pixels, broken only at its spaces
    (the spaces at a break are dropped, every other space kept). A text that
    fits stays one line, exactly as given; a single word wider than `width`
    keeps a line of its own, and the canvas widens to hold it."""
    if not text or _text_w(text, font) <= width:
        return [text]
    parts = re.split(r"( +)", text)
    lines, cur = [], parts[0]
    for i in range(2, len(parts), 2):
        if cur and _text_w(cur + parts[i - 1] + parts[i], font) > width:
            lines.append(cur)
            cur = parts[i]
        else:
            cur += parts[i - 1] + parts[i]
    lines.append(cur)
    return lines


def _header_layout(title, sub, note, width):
    """The title block for a canvas `width` pixels wide: the lines to draw as
    (y, text, font, colour), and the y where the content starts. A block that
    fits draws exactly as it always has: the title at 12, the subtitle at 50,
    the note at 80, the content from 84 (114 with a note)."""
    avail = width - 32
    fonts = (_font(26, True), _font(17), _font(17, True))
    blocks = ((title, fonts[0], (20, 20, 20), _TITLE_LINE_H, 38),
              (sub, fonts[1], (90, 90, 90), _SUB_LINE_H, 30),
              (note, fonts[2], (165, 20, 20), _SUB_LINE_H, 4 + _NOTE_H))
    draw, y = [], 12
    for i, (text, font, fill, line_h, after) in enumerate(blocks):
        if i == 2 and not note:
            return draw, y + 4
        lines = _wrap(text, font, avail)
        draw += [(y + line_h * k, line, font, fill) for k, line in enumerate(lines)]
        y += line_h * (len(lines) - 1) + after
    return draw, y


def _canvas_w(content_w, title, sub, note):
    """The canvas width: the content's, widened by the title block up to
    `_TITLE_WRAP_W` (past that the block wraps), and by any single word the
    block can't break."""
    w = max(content_w, min(_header_w(title, sub, note),
                           max(content_w, _TITLE_WRAP_W)))
    draw, _y = _header_layout(title, sub, note, w)
    return max(w, 32 + max(_text_w(text, font) for _y, text, font, _f in draw))


def _header(canvas, layout):
    """Draws the title block `_header_layout` planned; returns the y where the
    content starts. The note renders dark red under the subtitle — it flags
    something the boxed values themselves don't show (a quote-character
    difference, or a source form the comparison normalized before
    comparing)."""
    draw, start = layout
    d = ImageDraw.Draw(canvas)
    for y, text, font, fill in draw:
        d.text((16, y), text, font=font, fill=fill)
    return start


def _compose_stacked(title, sub, top_label, top_img, bot_label, bot_img, out,
                     note=""):
    top_img, bot_img = _scaled(top_img, _STACK_W), _scaled(bot_img, _STACK_W)
    lab = 30
    w = max(top_img.width + 32, bot_img.width + 32,
            32 + max(_text_w(top_label, _font(16, True)),
                     _text_w(bot_label, _font(16, True))))
    w = _canvas_w(w, title, sub, note)
    head = _header_layout(title, sub, note, w)
    h = head[1] + lab + top_img.height + 14 + lab + bot_img.height + 16
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    y = _header(canvas, head)
    d = ImageDraw.Draw(canvas)
    for label, im in ((top_label, top_img), (bot_label, bot_img)):
        d.text((16, y + 4), label, font=_font(16, True), fill=(31, 56, 100))
        y += lab
        canvas.paste(im, (16, y))
        d.rectangle([15, y - 1, 16 + im.width, y + im.height],
                    outline=(200, 200, 200), width=1)
        y += im.height + 14
    canvas.save(out)


def _compose_pair(title, sub, l_label, l_img, r_label, r_img, out, note=""):
    l_img, r_img = _scaled(l_img, _PAIR_SIDE_W), _scaled(r_img, _PAIR_SIDE_W)
    lab = 30
    col_h = max(l_img.height, r_img.height)
    # Each caption gets its OWN column: a long left caption used to run under
    # the right caption and the two overprinted into an unreadable mash. The
    # columns widen to hold their captions, so neither can reach the other.
    lab_font = _font(16, True)
    l_w = max(l_img.width, _text_w(l_label, lab_font))
    r_w = max(r_img.width, _text_w(r_label, lab_font))
    w = _canvas_w(l_w + r_w + 48, title, sub, note)
    head = _header_layout(title, sub, note, w)
    h = head[1] + lab + col_h + 16
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    y0 = _header(canvas, head)
    d = ImageDraw.Draw(canvas)
    x = 16
    for label, im, col_w in ((l_label, l_img, l_w), (r_label, r_img, r_w)):
        d.text((x, y0 + 4), label, font=lab_font, fill=(31, 56, 100))
        canvas.paste(im, (x, y0 + lab))
        d.rectangle([x - 1, y0 + lab - 1, x + im.width, y0 + lab + im.height],
                    outline=(200, 200, 200), width=1)
        x += col_w + 16
    canvas.save(out)


# --------------------------------------------------------------------------- #
# outputs (keep-last-good)
# --------------------------------------------------------------------------- #
def _safe_cell(ws, row, column, value, font=None):
    """Write workbook content that may contain source/user-controlled text."""
    cell = set_safe_literal_cell(ws.cell(row=row, column=column), value)
    if font is not None:
        cell.font = font
    return cell


_ILLEGAL_SHEET_RE = re.compile(r"[\[\]:*?/\\]")


def _sheet_name(base, used, suffix=""):
    """A legal (<=31 chars; no []:*?/\\), unique Excel sheet name for `base`,
    reserving room for `suffix` (the layout tag, present only when both layouts
    show). Collisions after truncation take a numeric disambiguator."""
    base = _ILLEGAL_SHEET_RE.sub("-", str(base)).strip() or "Column"
    room = max(1, 31 - len(suffix))
    name = base[:room] + suffix
    if name not in used:
        used.add(name)
        return name
    for i in range(2, 1000):
        tag = f" ({i}){suffix}"
        cand = base[:max(1, 31 - len(tag))] + tag
        if cand not in used:
            used.add(cand)
            return cand
    cand = (base[:20] + secrets.token_hex(4))[:31]
    used.add(cand)
    return cand


def _column_image_sheets(wb, entries, img_dir, img_key, embed_w, label,
                         fonts, used, suffix="", legend="", sides=("TSMIS", "TSN")):
    """Per-COMPARISON-COLUMN tabs of ONE layout: each differing column gets its
    own sheet (named for the field, tagged with the layout `suffix` only when
    both layouts show), holding that column's captioned example images scaled
    to `embed_w`. Columns with no rendered example in this layout are skipped —
    the Summary lists those as misses. `legend` states what the boxes were
    drawn from — it must assert only sources that were read. Returns
    [(field, sheet_name)]."""
    bold, small = fonts
    by_field = {}
    for e in entries:
        if e.get(img_key):
            by_field.setdefault(e["field"], []).append(e)
    made = []
    for field, group in by_field.items():
        name = _sheet_name(field, used, suffix)
        made.append((field, name))
        ev = wb.create_sheet(name)
        ev.sheet_properties.tabColor = "C00000"
        _safe_cell(ev, 1, 1,
                   f"{field} — {label} evidence   ·   {len(group)} example(s)",
                   bold)
        _safe_cell(ev, 2, 1, legend or _legend_for(FLAVOR_TSN), small)
        r = 4
        for e in group:
            note = e.get("note") or ""
            _safe_cell(ev, r, 1, (
                f"route {e['route']} @ {e['key']}   —   "
                f"{sides[0]} '{e['va']}' vs {sides[1]} '{e['vb']}'"
                + (f"   —   {note}" if note else "")), bold)
            img = XLImage(str(img_dir / e[img_key]))
            scale = min(1.0, embed_w / img.width)
            img.width, img.height = int(img.width * scale), int(img.height * scale)
            ev.add_image(img, f"A{r + 1}")
            r += 1 + max(1, round(img.height / _PX_PER_ROW)) + 2
    return made


def _published_cell_text(entry):
    """"Comparison!<row> · occurrence N · state D" for one rendered item."""
    row = entry.get("published_row")
    if not row:
        return ""
    return (f"Comparison!{row} · occurrence "
            f"{entry.get('published_occurrence', 1)} · state "
            f"{entry.get('published_state', '')}")


def _source_rows_text(entry):
    pairs = entry.get("source_rows") or ()
    return "  ·  ".join(f"{side}!{row}" for side, row in pairs if row)


_LEDGER_HEADERS = ("Column", "Counted differences", "With a unique row",
                   "Inside repeated-key groups", "Context cells",
                   "Identical cells", "One-sided cells", "Examples rendered",
                   "Why no example")


def _write_ledger_sheet(wb, info, misses, fonts):
    """The EXHAUSTIVE published accounting (CMP-AUD-209).

    Written from the ledger that was built and hash-bound BEFORE any sample was
    drawn, so the images are a presentation of this record and never a
    substitute for it. Absent when the caller supplied no ledger (an older
    caller); the sheet is the completeness record, not a decoration.
    """
    rows = info.get("ledger")
    totals = info.get("ledger_totals")
    if not rows or totals is None:
        return False
    bold, body, small = fonts
    ws = wb.create_sheet("Ledger")
    _safe_cell(ws, 1, 1, "Every difference the published comparison counts",
               bold)
    _safe_cell(ws, 2, 1,
               f"{totals.data_rows:,} compared row(s) · "
               f"{totals.matched_rows:,} matched · "
               f"{totals.one_sided_rows:,} one-sided · "
               f"{totals.duplicate_groups:,} repeated-key group(s) covering "
               f"{totals.duplicate_member_rows:,} row(s)", small)
    _safe_cell(ws, 3, 1,
               f"Ledger digest {info.get('ledger_digest', '')} · reader v"
               f"{info.get('reader_version', '')} — this accounting is complete "
               "before any example is chosen; the images below illustrate it.",
               small)
    for col, label in enumerate(_LEDGER_HEADERS, start=1):
        _safe_cell(ws, 5, col, label, bold)
    r = 6
    for row in rows:
        for col, value in enumerate(row, start=1):
            _safe_cell(ws, r, col, value, body)
        _safe_cell(ws, r, len(_LEDGER_HEADERS), misses.get(row[0], ""), small)
        r += 1
    _safe_cell(ws, r + 1, 1, "Totals", bold)
    _safe_cell(ws, r + 1, 2, totals.difference_cells, bold)
    _safe_cell(ws, r + 1, 5, totals.context_cells, body)
    _safe_cell(ws, r + 1, 6, totals.equal_cells, body)
    _safe_cell(ws, r + 1, 7, totals.one_sided_cells, body)
    for col, width in (("A", 26), ("B", 20), ("C", 18), ("D", 26), ("E", 14),
                       ("F", 15), ("G", 15), ("H", 18), ("I", 70)):
        ws.column_dimensions[col].width = width
    return True


def _write_workbook(wb_path, img_dir, entries, misses, info,
                    layout=DEFAULT_LAYOUT, source_paths=(),
                    captured_sources=(), source_set_check=None,
                    commit_guard=None):
    """Write '<comparison> (evidence).xlsx' — a Summary sheet + one tab PER
    COMPARISON COLUMN for the chosen `layout` (side-by-side / stacked / both;
    'both' gives each column two tabs) — via a temp file + os.replace. Returns
    a short note when the previous workbook was locked open and the new one
    diverted to an exclusively reserved, unpredictable .new-<token> sibling."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    keys = _layout_keys(layout)                # the rendered layout(s), in order
    title = Font(name="Arial", size=14, bold=True)
    bold = Font(name="Arial", size=10, bold=True)
    body = Font(name="Arial", size=10)
    small = Font(name="Arial", size=9, color="666666")
    _safe_cell(ws, 1, 1, f"{info['report']} — visual evidence", title)
    _safe_cell(ws, 2, 1,
               f"Comparison: {info['comparison']}   ·   examples per column: "
               f"{info['examples']}   ·   sample seed: {info['seed']}", small)
    # The declared sources are exactly the comparison's own recorded read set
    # (PCOA-FINAL-004: never a directory this generation did not read), plus —
    # on the vs-TSN lane — the print folders the crops were read from (the
    # 2026-08-05 amendment: the read set IS prints, declared honestly).
    sides = tuple(info.get("sides") or ("TSMIS", "TSN"))
    src_lines = [f"Compared {side_label}: {selection}"
                 for side_label, selection in (info.get("source_lines") or ())]
    src_lines += [f"{label}: {text}"
                  for label, text in (info.get("read_lines") or ())]
    for i, text in enumerate(src_lines):
        _safe_cell(ws, 3 + i, 1, text, small)
    hdr_row = 3 + max(len(src_lines) + 1, 3)   # row 6 for the two-line layout
    for col, value in enumerate(
            ("Column", "Route @ Post Mile", sides[0], sides[1], "Images",
             "Published cell", "Source rows", "Note"), start=1):
        _safe_cell(ws, hdr_row, col, value, bold)
    r = hdr_row + 1
    for e in entries:
        _safe_cell(ws, r, 1, e["field"], body)
        _safe_cell(ws, r, 2, f"{e['route']} @ {e['key']}", body)
        _safe_cell(ws, r, 3, e["va"], body)
        _safe_cell(ws, r, 4, e["vb"], body)
        _safe_cell(ws, r, 5,
                   "  /  ".join(e[k] for k in keys if e.get(k)), body)
        # CMP-AUD-208: the published coordinates this image illustrates.
        _safe_cell(ws, r, 6, _published_cell_text(e), small)
        _safe_cell(ws, r, 7, _source_rows_text(e), small)
        # The image's note line, repeated where a reviewer can FILTER for it —
        # a disagreement disclosure must not live only in pixels (2026-08-05).
        _safe_cell(ws, r, 8, e.get("note") or "", small)
        r += 1
    for f, why in misses.items():
        _safe_cell(ws, r, 1, f, body)
        _safe_cell(ws, r, 2, f"no verifiable example — {why}", small)
        r += 1
    for col, width in (("A", 14), ("B", 24), ("C", 26), ("D", 26), ("E", 46),
                       ("F", 34), ("G", 26), ("H", 40)):
        ws.column_dimensions[col].width = width

    used_sheet_names = {"Summary"}
    if _write_ledger_sheet(wb, info, misses, (bold, body, small)):
        used_sheet_names.add("Ledger")
    for img_key in keys:
        embed_w, label, layout_suffix = _LAYOUT_SPEC[img_key]
        _column_image_sheets(wb, entries, img_dir, img_key, embed_w, label,
                             (bold, small), used_sheet_names,
                             suffix=layout_suffix if len(keys) > 1 else "",
                             legend=info.get("legend", ""), sides=sides)

    tmp = None
    tmp_identity = ()

    def discard_tmp():
        if tmp is None or not os.path.lexists(tmp):
            return
        try:
            _ensure_captured_current(tmp_identity)
            artifact_store.ensure_outputs_do_not_alias_sources(
                (tmp,), source_paths, captured_sources=captured_sources)
            _require_output_guard(commit_guard, tmp,
                                  "temporary evidence-workbook cleanup")
        except (ValueError, owned_dir.OwnershipError):
            log.error("evidence: retained replaced/unsafe workbook temp instead "
                      "of deleting foreign or source content: %s", tmp)
            return
        Path(tmp).unlink(missing_ok=True)

    def discard_reserved_alt(alt, identity):
        if alt is None or not os.path.lexists(alt):
            return
        try:
            _ensure_captured_current(identity)
            _require_output_guard(commit_guard, alt,
                                  "fallback workbook-reservation cleanup")
        except (ValueError, owned_dir.OwnershipError):
            log.error("evidence: retained replaced fallback reservation instead "
                      "of deleting foreign content: %s", alt)
            return
        Path(alt).unlink(missing_ok=True)

    if source_set_check is not None:
        source_set_check()
    _require_output_guard(commit_guard, wb_path.parent,
                          "evidence workbook-folder creation")
    wb_path.parent.mkdir(parents=True, exist_ok=True)
    _require_output_guard(commit_guard, wb_path.parent,
                          "evidence workbook-folder creation")
    try:
        with tempfile.NamedTemporaryFile(
                mode="w+b", prefix=f".{wb_path.stem}.tmp-",
                suffix=wb_path.suffix, dir=wb_path.parent,
                delete=False) as temp_handle:
            tmp = Path(temp_handle.name)
            tmp_identity = artifact_store.capture_source_identities((tmp,))
            artifact_store.ensure_outputs_do_not_alias_sources(
                (wb_path, tmp), source_paths,
                captured_sources=captured_sources,
                require_sources_current=True)
            _require_output_guard(commit_guard, tmp,
                                  "temporary evidence-workbook write")
            wb.save(temp_handle)
    except BaseException:
        discard_tmp()
        raise
    try:
        if source_set_check is not None:
            source_set_check()
        artifact_store.ensure_outputs_do_not_alias_sources(
            (wb_path, tmp), source_paths,
            captured_sources=captured_sources, require_sources_current=True)
        _ensure_captured_current(tmp_identity)
        _require_output_guard(commit_guard, tmp,
                              "temporary evidence-workbook publish")
        _require_output_guard(commit_guard, wb_path,
                              "evidence-workbook publish")
        os.replace(tmp, wb_path)
        return None
    except ValueError:
        discard_tmp()
        raise
    except OSError as e:                       # workbook open in Excel, etc.
        log.warning("evidence: workbook swap failed: %s: %s",
                    type(e).__name__, e)
        alt = None
        alt_identity = ()
        try:
            # Reserve an unpredictable fallback exclusively. A foreign fixed
            # '<stem>.new.xlsx' sentinel is never named, replaced, or removed.
            with tempfile.NamedTemporaryFile(
                    mode="w+b", prefix=f"{wb_path.stem}.new-",
                    suffix=wb_path.suffix, dir=wb_path.parent,
                    delete=False) as alt_handle:
                alt = Path(alt_handle.name)
            alt_identity = artifact_store.capture_source_identities((alt,))
            if source_set_check is not None:
                source_set_check()
            artifact_store.ensure_outputs_do_not_alias_sources(
                (tmp, alt), source_paths, captured_sources=captured_sources,
                require_sources_current=True)
            _ensure_captured_current(tmp_identity)
            _ensure_captured_current(alt_identity)
            _require_output_guard(commit_guard, tmp,
                                  "temporary evidence-workbook fallback")
            _require_output_guard(commit_guard, alt,
                                  "fallback evidence-workbook publish")
            os.replace(tmp, alt)
            return f"previous evidence workbook is locked open — new set saved as {alt.name}"
        except ValueError:
            discard_reserved_alt(alt, alt_identity)
            discard_tmp()
            raise
        except OSError:
            discard_reserved_alt(alt, alt_identity)
            discard_tmp()
            return "previous evidence workbook is locked open — new workbook not saved"
        except BaseException:
            discard_reserved_alt(alt, alt_identity)
            discard_tmp()
            raise
    except BaseException:
        discard_tmp()
        raise


def _swap_dir(tmp_dir, target, source_paths=(), captured_sources=(),
              source_set_check=None, commit_guard=None,
              tmp_directory_identity=None):
    """Swap fresh images into place without touching guessed sibling names.

    The prior set is quarantined under an unpredictable per-operation name.
    Every failure after that rename restores it before propagating/returning;
    observed collisions are preserved and refused, never recursively removed.
    """
    tmp_dir, target = Path(tmp_dir), Path(target)
    old = _unique_dir_sibling(target, "old")
    tmp_identity = artifact_store.capture_source_identities((tmp_dir,))
    tmp_fs_identity = (tmp_directory_identity
                       if tmp_directory_identity is not None
                       else owned_dir.directory_identity(tmp_dir))
    if commit_guard is not None and tmp_fs_identity is None:
        raise owned_dir.OwnershipError(
            "The temporary evidence image folder changed before publication; "
            "it was left in place.")
    old_identity = ()
    old_fs_identity = None
    old_moved = False

    def ensure_swap_paths(*paths_to_check):
        if source_set_check is not None:
            source_set_check()
        artifact_store.ensure_outputs_do_not_alias_sources(
            paths_to_check, source_paths,
            directory_destinations=paths_to_check,
            captured_sources=captured_sources,
            require_sources_current=True)

    def restore_old():
        """Rollback only; a changed source-set must not block restoration."""
        nonlocal old_moved
        if not old_moved:
            return
        if not os.path.lexists(old):
            raise OSError(f"Evidence rollback lost its quarantine directory: {old}")
        if os.path.lexists(target):
            raise FileExistsError(
                f"Evidence rollback refused to replace a newly appeared path: {target}")
        _ensure_captured_current(old_identity)
        _require_output_guard(
            commit_guard, old, "evidence image-folder rollback",
            directory_identity=old_fs_identity)
        _require_output_guard(commit_guard, target,
                              "evidence image-folder rollback")
        # Do not require the compared sources to remain current for rollback:
        # that very guard may be why publication aborted. Still refuse a target
        # that now aliases the originally selected source object.
        artifact_store.ensure_outputs_do_not_alias_sources(
            (target,), source_paths, directory_destinations=(target,),
            captured_sources=captured_sources,
            require_sources_current=False)
        os.replace(old, target)
        old_moved = False
        _require_output_guard(
            commit_guard, target, "evidence image-folder rollback verification",
            directory_identity=old_fs_identity)

    def discard_old_after_success():
        nonlocal old_moved
        if not old_moved or not os.path.lexists(old):
            old_moved = False
            return
        try:
            _ensure_captured_current(old_identity)
            _require_output_guard(
                commit_guard, old, "prior evidence-folder cleanup",
                directory_identity=old_fs_identity)
            if not owned_dir.is_plain_directory_tree(old, old_fs_identity):
                raise ValueError(
                    "the prior evidence quarantine contains a linked or replaced path")
            shutil.rmtree(old)
            old_moved = False
        except (OSError, ValueError) as e:
            # Canonical publication succeeded. Retain an uncertain quarantine
            # instead of recursively deleting foreign replacement content.
            log.warning("evidence: retained prior image quarantine %s (%s: %s)",
                        old, type(e).__name__, e)

    try:
        ensure_swap_paths(tmp_dir, target, old)
        _ensure_captured_current(tmp_identity)
        _require_output_guard(
            commit_guard, tmp_dir, "temporary evidence-folder publication",
            directory_identity=tmp_fs_identity)
        _require_output_guard(commit_guard, target,
                              "evidence image-folder publication")
        _require_output_guard(commit_guard, old,
                              "evidence quarantine reservation")
        if os.path.lexists(old):
            raise FileExistsError(f"Evidence quarantine path appeared before use: {old}")
        if os.path.lexists(target):
            os.replace(target, old)
            old_moved = True
            old_identity = artifact_store.capture_source_identities((old,))
            old_fs_identity = owned_dir.directory_identity(old)
            if old_fs_identity is None:
                raise owned_dir.OwnershipError(
                    "The prior evidence image folder could not be bound after "
                    "quarantine; it was retained.")
            # Critical rollback boundary: every later guard failure is caught.
            ensure_swap_paths(tmp_dir, target, old)
            _ensure_captured_current(old_identity)
            _require_output_guard(
                commit_guard, old, "evidence quarantine verification",
                directory_identity=old_fs_identity)
            _require_output_guard(commit_guard, target,
                                  "evidence image-folder publication")
        _ensure_captured_current(tmp_identity)
        _require_output_guard(
            commit_guard, tmp_dir, "temporary evidence-folder publication",
            directory_identity=tmp_fs_identity)
        _require_output_guard(commit_guard, target,
                              "evidence image-folder publication")
        os.replace(tmp_dir, target)
        _require_output_guard(
            commit_guard, target, "evidence image-folder publish verification",
            directory_identity=tmp_fs_identity)
        discard_old_after_success()
        return None
    except OSError as e:                       # a file inside is locked open
        log.warning("evidence: image-folder swap failed: %s: %s",
                    type(e).__name__, e)
        try:
            alt = _unique_dir_sibling(target, "new")
            ensure_swap_paths(tmp_dir, alt)
            _ensure_captured_current(tmp_identity)
            _require_output_guard(
                commit_guard, tmp_dir, "temporary evidence-folder fallback",
                directory_identity=tmp_fs_identity)
            _require_output_guard(commit_guard, alt,
                                  "fallback evidence-folder publication")
            if os.path.lexists(alt):
                raise FileExistsError(f"Evidence fallback path appeared before use: {alt}")
            os.replace(tmp_dir, alt)
            _require_output_guard(
                commit_guard, alt, "fallback evidence-folder verification",
                directory_identity=tmp_fs_identity)
            restore_old()
            return f"previous images are locked open — new set saved to {alt.name}"
        except OSError:
            restore_old()
            return "previous images are locked open — new image set not saved"
        except BaseException:
            restore_old()
            raise
    except BaseException:
        # ValueError is the normal source-set/identity guard failure, but do the
        # same rollback for any unexpected guard exception.
        restore_old()
        raise


def _divert_images(tmp_dir, target, source_paths, captured_sources,
                   source_set_check, commit_guard, tmp_dir_fs_identity):
    """Move the freshly rendered images to an unpredictable .new-<token> sibling
    of `target` WITHOUT touching the canonical folder — used when the workbook
    could not reach its canonical name, so the OLD images stay in place and the
    workbook/images can't disagree (CMP-AUD-109). Returns the alt folder name,
    or None when even that could not be reserved (images dropped, keep-last-good;
    the temp is then cleaned by the caller)."""
    try:
        alt = _unique_dir_sibling(target, "new")
        if source_set_check is not None:
            source_set_check()
        artifact_store.ensure_outputs_do_not_alias_sources(
            (tmp_dir, alt), source_paths,
            directory_destinations=(tmp_dir, alt),
            captured_sources=captured_sources, require_sources_current=True)
        _require_output_guard(commit_guard, tmp_dir,
                              "temporary evidence-folder divert",
                              directory_identity=tmp_dir_fs_identity)
        _require_output_guard(commit_guard, alt,
                              "diverted evidence-folder publication")
        if os.path.lexists(alt):
            raise FileExistsError(f"Evidence divert path appeared before use: {alt}")
        os.replace(tmp_dir, alt)
        return alt.name
    except (OSError, ValueError, owned_dir.OwnershipError) as e:
        log.warning("evidence: could not divert images alongside the diverted "
                    "workbook: %s: %s", type(e).__name__, e)
        return None


def _quarantine_member(target, label, is_dir, source_paths, captured_sources,
                       source_set_check, commit_guard):
    """Move an existing canonical member out of the way under an unpredictable
    name, leaving its slot EMPTY so whatever replaces it stays undoable.

    Returns the quarantine path, or None when there was nothing there. Raises
    OSError when the member is locked open — the caller then publishes nothing,
    which is the same signal a direct replace would have given.
    """
    if not os.path.lexists(target):
        return None
    if source_set_check is not None:
        source_set_check()
    artifact_store.ensure_outputs_do_not_alias_sources(
        (target,), source_paths,
        directory_destinations=(target,) if is_dir else (),
        captured_sources=captured_sources, require_sources_current=True)
    quarantine = _unique_dir_sibling(target, "old", keep_suffix=not is_dir)
    _require_output_guard(commit_guard, target, f"evidence {label} quarantine")
    _require_output_guard(commit_guard, quarantine,
                          f"evidence {label} quarantine reservation")
    if os.path.lexists(quarantine):
        raise FileExistsError(
            f"Evidence quarantine path appeared before use: {quarantine}")
    os.replace(target, quarantine)
    return quarantine


def _restore_member(quarantine, target, label, commit_guard):
    """Put a quarantined member back. Rollback only, and loud when it fails —
    a lost quarantine is the one state that leaves nothing at the canonical
    name, so it may never be swallowed."""
    if quarantine is None:
        return
    if not os.path.lexists(quarantine):
        raise OSError(f"Evidence rollback lost its {label} quarantine: {quarantine}")
    if os.path.lexists(target):
        raise FileExistsError(
            f"Evidence rollback refused to replace a newly appeared path: {target}")
    _require_output_guard(commit_guard, target, f"evidence {label} rollback")
    os.replace(quarantine, target)


def _discard_quarantine(quarantine, label, is_dir, commit_guard):
    """Delete a superseded quarantine — never a path that replaced it."""
    if quarantine is None or not os.path.lexists(quarantine):
        return
    try:
        _require_output_guard(commit_guard, quarantine,
                              f"prior evidence {label} cleanup")
        if is_dir:
            fs_identity = owned_dir.directory_identity(quarantine)
            if not owned_dir.is_plain_directory_tree(quarantine, fs_identity):
                raise ValueError(
                    "the prior evidence quarantine contains a linked or replaced path")
            shutil.rmtree(quarantine)
        else:
            Path(quarantine).unlink(missing_ok=True)
    except (OSError, ValueError, owned_dir.OwnershipError) as e:
        log.warning("evidence: retained prior %s quarantine %s (%s: %s)",
                    label, quarantine, type(e).__name__, e)


def _withdraw_workbook(wb_path, commit_guard):
    """Take back a workbook committed into an emptied slot so the SET can roll
    back as a whole. It moves to a .new sibling rather than being deleted — the
    user still gets the freshly built workbook, just not at the canonical name."""
    alt = _unique_dir_sibling(wb_path, "new", keep_suffix=True)
    _require_output_guard(commit_guard, wb_path, "evidence workbook withdrawal")
    _require_output_guard(commit_guard, alt, "withdrawn evidence-workbook reservation")
    if os.path.lexists(alt):
        raise FileExistsError(f"Evidence withdrawal path appeared before use: {alt}")
    os.replace(wb_path, alt)
    return alt.name


def _commit_manifest(man_path, manifest, source_paths, captured_sources,
                     source_set_check, commit_guard):
    """Write the generation record into its EMPTIED slot — the last rename of
    the publication, so the manifest's presence means the whole set landed."""
    if source_set_check is not None:
        source_set_check()
    artifact_store.ensure_outputs_do_not_alias_sources(
        (man_path,), source_paths, captured_sources=captured_sources,
        require_sources_current=True)
    _require_output_guard(commit_guard, man_path.parent,
                          "evidence manifest-folder creation")
    tmp = None
    try:
        state_parent = output_state.ensure_state_dir(
            man_path.parent.parent, commit_guard)
        if state_parent != man_path.parent:
            raise OSError("organized evidence state directory is unavailable")
        with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="",
                prefix=f".{man_path.stem}.tmp-", suffix=man_path.suffix,
                dir=man_path.parent, delete=False) as handle:
            tmp = Path(handle.name)
            _require_output_guard(commit_guard, tmp,
                                  "temporary evidence-manifest write")
            handle.write(evidence_manifest.dumps(manifest))
        _require_output_guard(commit_guard, man_path,
                              "evidence manifest publication")
        os.replace(tmp, man_path)
        return None
    except (OSError, ValueError, owned_dir.OwnershipError) as e:
        if tmp is not None:
            Path(tmp).unlink(missing_ok=True)
        log.error("evidence: could not write the generation manifest %s: %s: %s",
                  man_path, type(e).__name__, e)
        return (f"the evidence generation record {man_path.name} could not be "
                "written — the published set is not durably identified")


def _publish_evidence_set(wb_path, img_dir, tmp_dir, entries, misses, info,
                          layout, source_paths, captured_sources,
                          source_set_check, commit_guard, tmp_dir_fs_identity,
                          man_path=None, manifest_for=None):
    """Publish the workbook + image folder + manifest as ONE set (CMP-AUD-109).

    Two-phase: every canonical member is QUARANTINED first, so each slot is
    empty and each replacement is undoable. Only then is the workbook written and
    the image folder swapped. If either fails — the common case is one of them
    locked open in Excel — the whole set rolls back to the prior generation and
    the new members divert to .new siblings. The canonical folder therefore never
    shows a new workbook beside old images, which the previous divert-both path
    could not guarantee because a committed workbook could not be taken back.

    The manifest commits last, into the slot emptied at the start, so its
    presence means the whole set landed and its absence never certifies a
    half-published one. A rollback restores the PRIOR manifest, which still
    describes the prior workbook and images exactly — the diverted state stays
    internally consistent.

    Returns {status, workbook, folder, manifest, note}: 'promoted' (all at
    canonical) or 'diverted' (see note). `workbook`/`folder` are the ACTUAL
    committed canonical paths, or None when nothing reached canonical.
    """
    man_quarantine = wb_quarantine = None
    images_handled = False
    try:
        if man_path is not None:
            man_quarantine = _quarantine_member(
                man_path, "manifest", False, source_paths, captured_sources,
                source_set_check, commit_guard)
        wb_quarantine = _quarantine_member(
            wb_path, "workbook", False, source_paths, captured_sources,
            source_set_check, commit_guard)
        wb_note = _write_workbook(
            wb_path, tmp_dir, entries, misses, info, layout=layout,
            source_paths=source_paths, captured_sources=captured_sources,
            source_set_check=source_set_check, commit_guard=commit_guard)
        if wb_note is None:
            dir_note = _swap_dir(
                tmp_dir, img_dir, source_paths=source_paths,
                captured_sources=captured_sources,
                source_set_check=source_set_check, commit_guard=commit_guard,
                tmp_directory_identity=tmp_dir_fs_identity)
            if dir_note is None:
                _discard_quarantine(wb_quarantine, "workbook", False, commit_guard)
                _discard_quarantine(man_quarantine, "manifest", False, commit_guard)
                note = None
                if man_path is not None and manifest_for is not None:
                    note = _commit_manifest(
                        man_path, manifest_for(wb_path, img_dir), source_paths,
                        captured_sources, source_set_check, commit_guard)
                return {"status": "promoted", "workbook": str(wb_path),
                        "folder": str(img_dir),
                        "manifest": str(man_path) if man_path else None,
                        "note": note}
            # The images are locked: take the workbook back so the canonical
            # pair stays the PRIOR consistent generation. `_swap_dir` has
            # already parked or dropped the new images, so they are not
            # diverted a second time.
            diverted_wb = _withdraw_workbook(wb_path, commit_guard)
            wb_note = (f"{dir_note}; the new workbook was withdrawn to "
                       f"{diverted_wb} so it cannot sit beside the old images")
            images_handled = True
    except BaseException:
        _restore_member(wb_quarantine, wb_path, "workbook", commit_guard)
        _restore_member(man_quarantine, man_path, "manifest", commit_guard)
        raise
    # Roll the whole set back to the prior generation and park the new one. The
    # restored manifest still describes the restored workbook and images
    # exactly, so the canonical set stays internally consistent.
    _restore_member(wb_quarantine, wb_path, "workbook", commit_guard)
    _restore_member(man_quarantine, man_path, "manifest", commit_guard)
    note = wb_note
    if not images_handled:
        dir_alt = _divert_images(tmp_dir, img_dir, source_paths,
                                 captured_sources, source_set_check,
                                 commit_guard, tmp_dir_fs_identity)
        note += (f"; new images saved to {dir_alt}" if dir_alt
                 else "; new images not saved")
    return {"status": "diverted", "workbook": None, "folder": None,
            "manifest": None, "note": note}
