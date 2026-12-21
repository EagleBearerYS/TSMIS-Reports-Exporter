"""Check the comparison coverage table against the app's live registries.

The default verifies docs/comparison-coverage.md. Use --table to print the
current table or --json for the underlying row keys. No input files needed.
"""
import argparse
import json
from collections import Counter

from _checklib import ROOT, Checker, scripts_path

scripts_path()

import arcgis_reports as arcgis  # noqa: E402
import baseline_matrix  # noqa: E402
import day_matrix  # noqa: E402
import matrix  # noqa: E402
import matrix_state  # noqa: E402
import pdf_excel_matrix  # noqa: E402
import report_catalog as catalog  # noqa: E402
import reports  # noqa: E402
import three_day_matrix  # noqa: E402
import three_way_matrix  # noqa: E402
import visual_evidence as evidence  # noqa: E402

DOC = ROOT / "docs" / "comparison-coverage.md"
START = "<!-- comparison-coverage -->"
END = "<!-- /comparison-coverage -->"


def _same(label, actual, expected):
    """Catch duplicates and substitutions even if the total stays constant."""
    actual, expected = sorted(actual), sorted(expected)
    if actual != expected:
        raise ValueError(f"{label} differs. Found {actual}, expected {expected}")


def coverage():
    """Count real adapters and enabled rows. Baseline reuses the env adapters."""
    enabled = [spec.subdir for _, _, _, spec in reports.enabled_export_reports()]
    entries = {r.row_key: r for r in catalog.MATRIX}
    _same("Active export editions", enabled, [r.row_key for r in catalog.MATRIX])
    env = [key for key, _, _, _, adapter in reports.matrix_rows() if adapter is not None]
    baseline = [key for key, _, _, ready in baseline_matrix._rows() if ready]
    tsn = {key: dataset for key, _, _, _, ready, dataset in day_matrix._day_rows() if ready}
    pairs = {pdf: excel for _, _, pdf, excel in pdf_excel_matrix._pve_rows()
             if matrix.self_supported(pdf)}
    _same("Environment rows", env, enabled)
    _same("Baseline rows", baseline, env)
    _same("TSN datasets", set(tsn.values()), [r.subdir for r in catalog.TSN])
    _same("Editions with a dataset", tsn, enabled)
    _same("PDF and Excel pair members", [*pairs, *pairs.values()], enabled)
    _same("Registered comparisons", [r.key for r in catalog.COMPARE if r.adapter is not None],
          [*(f"cmp:{key}:env" for key in env), *(entries[k].tsn_key for k in tsn),
           *(entries[k].self_key for k in pairs)])
    _same("PDF vs Excel families", [tsn[p] for p in pairs], set(tsn.values()))
    for pdf, excel in pairs.items():
        if tsn[pdf] != tsn[excel]:
            raise ValueError(f"{pdf} and {excel} point at different datasets")
    modes = matrix_state.all_row_modes()
    placements = [(k, m["id"]) for k, options in modes.items() for m in options if m["supported"]]
    _same("Everything choices", placements,
          [(k, "env") for k in env] + [(k, "tsn") for k in tsn]
          + [(k, "vs_excel") for k in pairs] + [("highway_log", "vs_pdf")])
    _same("Registered comparison groups", Counter(r.group for r in catalog.COMPARE).items(),
          [("env", len(env)), ("tsn", len(tsn)), ("self", len(pairs))])

    arc_rows = arcgis.editions()
    live = {
        "environment": env, "baseline": baseline, "tsn": tsn,
        "three_way": three_way_matrix.row_keys(), "three_days": three_day_matrix.row_keys(),
        "evidence_tsn": evidence.rows(),
        "evidence_environment": [k for k in evidence.env_rows() if evidence.env_capable(k)],
    }
    for name, keys in live.items():
        if set(keys) - set(enabled):
            raise ValueError(f"{name} contains unknown editions {set(keys) - set(enabled)}")
    _same("Environment evidence hooks", live["evidence_environment"], evidence.env_rows())
    _same("Self-check evidence", [k for k in enabled if evidence.self_capable(k)], [])
    if (set(evidence.rows()) | set(evidence.env_rows())) - set(pairs):
        raise ValueError("An evidence row does not have a PDF source")

    rows = []
    for pdf, excel in pairs.items():
        key = tsn[pdf]
        title = next(e.label for e in catalog.EXPORT if e.key == key)
        editions = [e.key for e in catalog.EXPORT if e.key in (pdf, excel)]
        # ArcGIS has two sources for Clean Road Intersection. Use the export
        # subdirectory each consumes, not a suffix guessed from the row key.
        slots = [e for e in arc_rows if e.subdir in editions]
        builds = list(dict.fromkeys(e.family for e in slots if arcgis.can_build(e.family)))
        rows.append({
            "key": key, "name": title.removeprefix("TSAR: ").replace("Clean Road: ", "Clean Road "),
            "editions": editions, "pdf_excel": entries[pdf].self_key,
            "arcgis_builds": builds, "arcgis_rows": [s.key for s in slots if s.comparable],
            **{name: [k for k in editions if k in keys] for name, keys in live.items()},
        })
    order = {e.key: i for i, e in enumerate(catalog.EXPORT)}
    rows.sort(key=lambda r: order[r["key"]])
    _same("ArcGIS builds", [k for r in rows for k in r["arcgis_builds"]],
          [k for k in arcgis.KEYS if arcgis.can_build(k)])
    _same("ArcGIS comparisons", [k for r in rows for k in r["arcgis_rows"]],
          [e.key for e in arc_rows if e.comparable])
    totals = {"families": len(rows), "editions": len(enabled), "comparators": len(catalog.COMPARE),
              "pdf_excel": len(pairs), "arcgis_slots": len(arc_rows),
              "arcgis_builds": sum(len(r["arcgis_builds"]) for r in rows),
              "arcgis_families": sum(bool(r["arcgis_builds"]) for r in rows),
              "arcgis_rows": sum(len(r["arcgis_rows"]) for r in rows),
              **{name: len(keys) for name, keys in live.items()}}
    return {"totals": totals, "reports": rows}


def table(data):
    """Generate only the verified facts. The owner ranks future work separately."""
    t = data["totals"]
    lines = [
        f"**{t['families']} reports · {t['editions']} editions · "
        f"{t['comparators']} registered comparisons**",
        "",
        f"{t['arcgis_builds']} ArcGIS builds cover {t['arcgis_families']} reports.",
        "",
        "| Report | Environments | Baseline | TSN | PDF vs Excel | ArcGIS rows | "
        "Three-way | Three Days | PDF evidence |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in data["reports"]:
        def editions(name):
            keys = r[name]
            return "Both" if len(keys) == 2 else ", ".join(keys) or "—"

        images = [label for key, label in (("evidence_tsn", "TSN"),
                                           ("evidence_environment", "Days / env")) if r[key]]
        values = [r["name"], editions("environment"), editions("baseline"), editions("tsn"),
                  "Yes" if r["pdf_excel"] else "—", str(len(r["arcgis_rows"]) or "—"),
                  editions("three_way"), editions("three_days"), " + ".join(images) or "—"]
        lines.append("| " + " | ".join(values) + " |")
    lines.append(
        f"| **Total** | {t['environment']} | {t['baseline']} | {t['tsn']} | {t['pdf_excel']} | "
        f"{t['arcgis_rows']} of {t['arcgis_slots']} | {t['three_way']} | {t['three_days']} | "
        f"{t['evidence_tsn']} TSN, {t['evidence_environment']} days / env |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="Print the live coverage data")
    output.add_argument("--table", action="store_true", help="Print the current Markdown table")
    args = parser.parse_args()
    data = coverage()
    if args.json:
        print(json.dumps(data, indent=2))
        return 0
    if args.table:
        print(table(data))
        return 0
    doc = DOC.read_text(encoding="utf-8")
    c = Checker()
    c.check("The comparison coverage table matches the live registries",
            doc.count(START) == doc.count(END) == 1
            and doc.partition(START)[2].partition(END)[0].strip() == table(data),
            "Run this check with --table and review the coverage and backlog together.")
    return c.summary()


if __name__ == "__main__":
    raise SystemExit(main())
