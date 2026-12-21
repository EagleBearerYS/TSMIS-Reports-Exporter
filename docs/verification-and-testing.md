# Verification & Testing

How this repo — which has **no unit-test framework** — is actually verified: the
golden `build/check_*.py` guards, the frozen `-SelfTest` gate, the comparison
verification loop against real data, the `#mock` GUI preview, and the still-owed
live-export on the work PC. This doc OWNS the golden-checks catalog and the
verification loops; it links out for the regression-lock internals
([comparison-engine.md](comparison-engine.md)) and CI mechanics
([build-and-release.md](build-and-release.md)).

## Distribution checks added in v0.58.3

Run `build\.venv\Scripts\python.exe build\run_checks.py -j 4 -k` in the pinned
build environment, plus `python -m ruff check scripts`. The direct Excel writer
fixture needs the release environment without optional `lxml`. A different
Python installation may exercise openpyxl's fallback instead. Run the new
checks directly when investigating one area.

| Check under `build/` | Regression it covers |
|---|---|
| `check_signin_readiness.py` | Session shape and expiry, Edge fallback and cancellation, first-click export, site changes, address presets, settings locks and browser indicators |
| `check_gui_launch.py` and `check_page_server_backlog.py` | One GUI per data root, independent maintenance modes and owned loopback listener |
| `check_gui_readiness.py` | Empty grids, missing inputs, file/day labels, overwrites and ArcGIS readiness |
| `check_batch_resume.py` | Prior files, incomplete stages, per-report proofs, Resume, unavailable reports and target changes |
| `check_persistence.py` | Windows identity, atomic session writes, unusable captures, failures and permission fallback |
| `check_three_counts.py` | Workbook-bound Three Days and Three-way counts and untrusted legacy results |
| `check_compare_representation_class.py` | Unicode letter and number changes cannot be classified as punctuation alone |
| `check_tsn_freshness.py` | Copied workbook timestamps and content, source and publication guards |
| `check_comparison_coverage.py` | Registry counts and the [coverage table](comparison-coverage.md). Use `--json` to inspect the exact keys. |

For visual review, run `tools/ui_walk.py` in both themes, including the
910 × 512 high-DPI layout, then regenerate the release images with
`tools/screenshots.py`. These use the local preview. See the
[work-PC checklist](work-pc-validation.md) for real authentication and report data.

## The core fact: there is no test framework

There is **no pytest / unittest suite, no coverage tooling**. "True"
verification of behavior is one of two real-world acts:

1. **A live export against TSMIS** (needs a login; exercises the engine end to
   end against the real site), or
2. **Running a consolidator / comparison over real exported files** and checking
   the output.

Everything below is the scaffolding that approximates those two acts when they
can't be run — runnable golden guards, a frozen self-test, an Excel-COM recalc,
and a browser preview of the UI. None of them replaces a live export; they catch
regressions cheaply between live runs.

## The verification ladder

Cheapest/fastest first; each rung catches what the rung below can't:

| Rung | What it proves | Needs | Where |
|---|---|---|---|
| **Byte-compile** | nothing imports-broken | python only | CI `compileall` |
| **Golden `check_*.py`** | engine / GUI-bridge / updater / compare-engine / parsers locked | `build\.venv` python; no login, no browser (except fake-site), no Excel, no network | local + CI (blocking) |
| **Fake-site selector contract** | the live-site JS/selector predicates still match real DOM | a drivable headless Chromium/Edge (skips cleanly if none) | `check_fake_site.py`, CI |
| **COM-recalc compare verification** | the formulas/values flavors agree and every SELF-CHECK reads OK after F9 | real Excel installed (dev PC) | `%TEMP%\tsmis_regress\com_verify.ps1` |
| **`#mock` GUI preview** | `scripts/ui/` renders + behaves without launching the app | preview HTTP server on port 8765 | Any available browser |
| **Frozen `-SelfTest`** | the **pruned frozen bundle** still runs every code path | a build (`build.ps1 -SelfTest`) | release gate, CI release.yml |
| **Live export on the work PC** | the only proof the engine works against the real TSMIS site | the locked-down Caltrans work PC + a login | **STILL OWED** (see below) |

The dev PC cannot reach the TSMIS intranet host, so rungs 1–6 are everything that
can run off the work PC; the top rung is owed work (see
[Live-export verification is owed](#live-export-verification-is-owed-on-the-work-pc)).

## Golden `check_*.py` catalog

Plain runnable guards (no login). **Run the whole suite with one command** (the
same globbed set CI runs; `check_ci_manifest.py` guards the workflow list against
drift, so the glob IS the canonical list):

```
build\.venv\Scripts\python.exe build/run_checks.py           # stop on first failure
build\.venv\Scripts\python.exe build/run_checks.py -j 4 -k   # parallel, keep going
```

One check at a time (e.g. while iterating on it):

```
build\.venv\Scripts\python.exe build\check_<name>.py
```

### Comparison audit Phase-1 safety checks

| Check | Safety contract |
|---|---|
| `check_compare_overwrite_consent.js` | Classic both-mode uses an exact-path, single-use server token before replacing an existing derived values twin; decline, mismatch, and replay never launch. |
| `check_artifact_store.py` | Source/output alias rejection, exclusively reserved identity-bound workbook temps, target-aware commit guards, and reparse/replacement-safe promotion journals/recovery. |
| `check_owned_dir.py` / `check_reset_safety.py` | Create-only purpose markers, exact leases, exclusive staging, linked/replaced descendant refusal, and preview-bound Reset quarantine with real Windows junction probes. |
| `check_matrix_ownership.py` | Everything Matrix comparisons/store dual-lease routing, unknown/link/replacement refusal, guarded cache/consolidation/PDF scratch/evidence; Day/Baseline stay app-private. |
| `check_evidence_literal_cells.py` | Evidence source text beginning `= + - @` or equal to any Excel error token remains byte-exact STRING data. |
| `check_visual_evidence.py` | Source-safe and lease-bound evidence workbook/image temp, fallback, swap, rollback, and cleanup transactions. |
| `check_matrix_tsn.py` / `check_day_matrix.py` / `check_persistence.py` / `check_validation.py` | Versioned explicit TSN selection identity, eleven edition-to-base aliases, path-only migration blocking, and no silent canonical fallback after deletion/replacement. |
| `check_evidence_bundle.py` / `check_validation.py` | Shared credential redaction plus final all-member ZIP scanning (metadata, UTF-16, raw/nested Office bytes) with prior-good preservation on rejection. |

Phase-1 close (2026-07-11): discovery is 92 Python checks + 5 Node checks +
`compileall` = 98 runner entries; `build/run_checks.py -j 4 -k` passed 98/98.

### Comparison audit Phase-2 typed-outcome checks

| Check | Typed truth contract |
|---|---|
| `check_comparison_contract.py` | Canonical validation/round-trip invariants for `SourceIdentity`, `LoadedSide`, `ComparisonCounts`, `ComparisonOutcome`, `ArtifactGeneration`, and `AttemptState`; also locks public terminal normalization for error, cancellation, and `no_data`, including the rule that a no-artifact result has no invented generation. |
| `check_comparison_outcome.py` | `run_compare` produces exact typed counts/completion/verdict for match, diff, one-sided, partial, and structured failure inputs without parsing summary prose. |
| `check_compare_input_outcomes.py` | Direct-file adapters consume coupled producer outcomes and preserve exact complete/partial/skipped/failed coverage. The real file and folder public boundaries additionally return typed fail-closed outcome/attempt state for missing inputs, malformed-shape/preflight errors, overwrite cancellation, blocked non-comparable inputs, and artifact-commit failure, with no fabricated `ArtifactGeneration`. |
| `check_compare_env_pdf_completion.py` | All eight convert-then-compare PDF environment families (the five originals + the three Clean Road prints, v0.48.0) carry both sides' completion and diagnostics into the comparison before publication; returned and persisted truth agree. |
| `check_comparison_sidecars.py` | Strict schema-v2/v3 single/multi-member sidecars, SHA-bound peer validation, malformed/tampered/stale rejection, crash-safe no-replace chunks, bounded fallback slots, parent-scoped local/subprocess serialization, exact-winning-generation checks, sentinels, and all-member-safe interruption recovery. |
| `check_comparison_payload_resources.py` | The 64 MiB/16-chunk/32:1 schema-v3 resource policy, pre-zlib bomb rejection, peer/workbook validation before exactly one shared decode, streamed canonicality, tamper rejection, and inline schema-v2 compatibility. |
| `check_comparison_sidecar_scale.py` | The real 41,000 exact-duplicate-trace shape crosses the legacy 16 MiB inline boundary, publishes as five schema-v3 chunks, round-trips every trace in both peer orders, and rejects reordered/duplicate descriptors. |
| `check_output_state.py` | The clean `_state` namespace: exact filename ownership, legacy-read fallback, verified migration, arbitrary-file refusal, conflict retention, and idempotence. |
| `check_comparison_publication.py` | The production `commit_workbook` path publishes formulas/values/both generations and matching succeeded attempts; interrupted metadata remains untrusted. |
| `check_phase3_canary_payload_evidence.py` | The production canary requires schema v3, binds persisted truth to the returned generation, records every shared chunk exactly once, rejects orphan payloads/sentinels, and prevents case-insensitive artifact-key loss. |
| `check_consolidate_worker_publication.py` | Generic workers do not race or overwrite comparison-owned generation publication. |
| `check_classic_comparison_outcome.py` | Classic dialogs use trusted typed completion/verdict, reject returned/persisted disagreement, and title comparison failures correctly. |

The terminal contract and artifact contract are intentionally distinct. A public comparison that
returns without committing a workbook still has a `ComparisonOutcome` and terminal `AttemptState`,
but `artifact_generation is None` and `attempt_state.generation_id == ""`; no sidecar is expected.
Strict artifact consumers continue to require a real committed generation and matching persisted
member metadata. These checks do not close the deferred Phase-5 Matrix formula-twin/provenance/
attempt-overlay work or the Phase-7 exact-generation evidence transaction.

**Current gate (2026-08-20, v0.41.0): `build/run_checks.py -j 4 -k` passes 166/166.**
Discovery globs `build/check_*.py` plus the Node checks and `compileall`, so a new
`check_*.py` auto-registers — adding one is how you extend the gate.
(Historical: 152/152 at v0.28.0, 2026-07-22; 106/106 at the Phase-2 gate,
2026-07-11.)

**The glob is the catalog — this document is not.** There are 176 `check_*.py`
files and the curated tables below describe roughly half of them, by design: they
carry the ones whose *contract* is non-obvious. To see the real list, run
`build/run_checks.py` or `ls build/check_*.py`; never conclude a behavior is
unguarded because it is missing from a table here.
On local Windows shells, set `$env:PYTHONUTF8='1'` before the command so diagnostic
symbols cannot be rejected by a cp1252 console.

### Comparison audit Phase-3 equality, publication, and production gate

Phase 3 closed on 2026-07-12. The complete offline runner passed 119/119 and the
comparison-specific `check_compare*` selection passed 31/31. The clean installed-Excel
production canary `CORE-ID-78-XLSX-TSN-2026-07-12-r3` then reproduced the independent
oracle exactly: 16,199 paired rows, 260/427 one-sided rows, 16,053 differing rows,
21,675 differing cells, 518,368 asserted cells, and 106 exact duplicate groups. Its
218-member raw-input manifest SHA-256 is
`9d1c0ae4f9bc8de098497695cd87d3c543dba01e34cb9f4b03cb883791b52bd6`; the accepted
production result SHA-256 is
`a54448f621beb27cea4e4b7a82af1b0a65580e84c5eac6df313242959a1111b2`.

The accepted formulas and values peers carry one strict schema-v3 comparison generation,
small member envelopes, and one bounded shared compressed payload. The canary rehashed
all 15 artifacts and all 11 production source files, strict-read both peers as
trusted/current, verified installed-Excel formula/value parity, and found no publication
sentinels or owner locks. Full hashes, paths, payload/chunk identity, and Excel counts live
in [planning/comparison-perfection/comparison-canary-bindings.md](planning/comparison-perfection/comparison-canary-bindings.md). Phase 4
must treat this as the pre-change freeze, not as an oracle for known-wrong loader identity
or parser behavior.

### Comparison audit Phase-4 source progress and Stage-5 lifecycle close

Current verified boundary on 2026-07-12:

- `check_tsn_raw_source_contract.py` passes exact-one statewide admission, owner-lock
  exclusion, stale-reuse invalidation, exact RD/ID/HD headers, sole visible `Sheet 1`,
  extra visible/hidden sheet rejection, formula/error rejection, mandatory row claims,
  explicit complete outcomes, and both Summary exact-one paths. It also proves immutable
  captured parsing under transient A→B→A mutation, last-good preservation on persistent
  mutation, the final atomic commit source guard, snapshot cleanup, and exact builder
  manifest certificates.
- The same strict loaders read the authoritative workbooks as exactly 15,410 Ramp,
  16,626 Intersection, and 60,083 Highway Detail rows. A real Ramp blank `PR` corrected
  an initially over-strict fixture: blank prefix is a retained claim, not missing truth.
- `check_tsn_highway_log_isolation.py` passes custom-root containment, two interleaved
  attempts, exact generated-member manifests, cancel/fail/retry/guard-loss cleanup, and
  global/foreign sentinel survival.
- `check_tsn_district_source_contract.py` passes sole internal district identity,
  title/group consistency, optional filename agreement, exact unique D01-D12 universe,
  canonical content manifests, preserved-mtime replacement rejection, unowned-row and
  malformed-group rejection, build-time source mutation, commit cancellation, and
  no-publication behavior for missing/duplicate/extra/failed members in both Highway Log
  and Highway Sequence. Partial r3/r4 were stopped on those defects and remain rejected.
- A second witness/consumer review reopened CMP-AUD-035 before r5 completed. Its new
  permanent gates are green: raw removal/unreadability/ambiguity and legacy/foreign
  consolidated sources stop both matrices; real complete-sidecar failure cannot certify
  TSN success; post-predicate mutation cannot return success; and the freshness suite's
  stub emits the exact builder manifest.
- `check_phase4_tsn_rebaseline_runner.py` proves the real public build/sidecar/current/
  unchanged-reuse lifecycle under isolated paths, final global raw/evidence re-scan,
  code provenance recheck, exact generated workbook+sidecar universe, and atomic refusal
  of partial results. The combined 13-check compatibility sweep and `compileall` passed,
  but a third review rejected r6 on preserved-mtime normalized-workbook replacement and
  raw drift after `ensure_current`; r3-r6 remain rejected audit attempts, not witnesses.
- `check_tsn_status_coherence.py` permanently closes the status/reuse false greens. It
  injects preserved-mtime raw, normalized-workbook, and sidecar mutations after the
  initial and first revalidation reads; requires two full coherent revalidation passes;
  rejects partial/nonzero producer outcomes; proves Settings cannot show them current;
  and proves a valid rebuild heals the state without manufacturing completeness.
- `check_tsn_canonical_consumer_identity.py` permanently closes the consumer boundary.
  It covers synchronized A-to-B-to-A and persistent normalized-workbook drift, one
  identity-checked attempt-local capture shared by comparison/formulas/evidence, exact
  explicit-PARTIAL propagation through capture-local structured outcome metadata,
  identity-bound cleanup, mandatory target-lease bindings, and exact-token Everything/
  by-day caches. No temporary capture pathname is persisted in comparison metadata.
- The clean `raw-2026-07-12-r2` pre-hardening baseline built all seven normalized datasets
  with explicit `complete`, zero skipped/failed inputs, zero suspicious events, zero
  leftover Highway Log scratch directories, and zero writes to the former global
  intermediate boundary. Result SHA-256:
  `1e9e6e689589f5a30eb32899ed163abffc00e73889806a2a8775179df9fd4e25`.
  It predates Highway Log v4, Highway Sequence v3, and the final manifest/snapshot/token
  contracts, so it remains the pre-hardening semantic baseline rather than current-code
  lifecycle proof.
- The accepted current-code `raw-2026-07-12-r7` result is schema v2,
  `acceptance=complete`, 7/7 families complete with zero skipped/failed inputs, coherent
  current tokens, and certified unchanged immediate reuse. Its result SHA-256 is
  `b2af1ce140de93e70db76b96c0a775ff79287d7b47ab092ce02fb11c18e18caa`;
  code provenance is 28 members / 867,593 bytes /
  `aee75325c5268e097c0fc389148b65a8ad97564ae314751e90e51062628dbfa7`,
  and its exact 14-workbook/sidecar universe is 20,794,592 bytes /
  `56fd098c268f14951ba5b860205ed5d9a40aad4aa809237726f5700fc951f3c4`.
- An independent read-only r2/r7 stream covered every sheet name, cell type, and all
  5,547,205 cell values in the seven workbooks and found zero differences. The hardening
  changed certification and consumption behavior without changing normalized facts.
- Stage 5 does not certify mutable live PDF reads. Stage 10 still must capture and
  manifest the exact TSMIS/TSN PDF read sets used by visual evidence so same-object and
  A-to-B-to-A content interposition cannot pass; that residual does not reopen
  CMP-AUD-035's normalized-workbook closure.
- `check_comparison_contract.py` and `check_compare_pairing_policy.py` pass the shared
  typed-identity and legacy pairing core. Family projector identity integration remains
  intentionally red and is owned by later family remediation after source conservation.
- Ramp v3 and Intersection v2 are accepted full-corpus XLSX-to-PDF permanent gates with
  exact source/script/result hashes and zero unresolved residue. Ramp proves 15,410
  records, 15,404 extracted exact plus six clip equivalents, an exact four-item
  `(cid:13)` contract, all Summary totals, and one disposition for all 18 XLSX fields.
  Intersection proves 16,626 two-line records / 598,536 assertions, directional PDF-only
  date flags, the measured exact 32-character Description boundary, one exact source
  delta, all Summary conservation, and Report View source mapping.
- Highway Detail's accepted 12-PDF / 4,123-page XLSX-to-PDF oracle binds 60,081 printed
  records to 60,083 XLSX rows, two exact XLSX-only occurrences, and an exact 443-item
  dated-delta manifest with zero unexplained residue. No source-date difference by itself
  blesses a value delta; Stage 6 independently reclassified one Length item as a current
  raw-to-r7 product defect because exact raw Decimal and the PDF agree.

Stage-6 raw-to-normalized conservation now adds a stricter family acceptance layer:

- `phase3_xlsx_stream.py` captures compressed workbook bytes privately before ZIP/XML
  parsing, requires coherent pre/capture/post identities, rejects error-typed cells while
  preserving literal error-looking text, and passes an actual same-object A-to-B-to-A
  mutation fixture in `check_phase3_xlsx_stream.py`.
- Ramp Detail's corrected 15,410-row result has SHA-256
  `3386ca24768c7182ad79069c80d2d4e103a192bb6af6a6c8b1bcba7c6c1ea1bd`; its detached
  acceptance has SHA-256
  `2c346786f27eab3999f225e5821ddf7b08296faf006f5ab2738293a40ccca6cb`. They bind the final
  result, raw/r7 sources, sidecar, lifecycle witness, generator, reader, and post-write
  identities. All 14 invariants and six mutations pass, and two full replays are
  byte-identical. The exact projection residue is 15 numeric Description prefixes—nine
  same-route and six different-route. Audit is true while projection/full conservation
  remain false for the documented omitted/changed product facts.
- Intersection Detail is accepted over all 16,626 rows with 24/24 invariants and 25/25
  mutations. Result SHA-256
  `4d507661835cdd9e9267f05f7700777ba97b8a3948797ac3e436be8db8d21b88` and detached
  acceptance SHA-256
  `7077358da9ca016c12a4d1bc2cf8e09c95b20ac588272febf9b307f5856c7b43` bind the same
  lifecycle/code boundary. Numeric-PM collision facts are canonical rather than display-
  formatted; three omitted source fields keep full conservation false.
- Highway Detail is accepted over all 60,083 rows with 23/23 invariants, 22/22 mutations,
  and zero unexplained residue. Result SHA-256
  `283315b30605461e748246444ea523542f61b0a205cd70131c73e1f6b77fb20b` and detached
  acceptance SHA-256
  `d26dee5d11517478312cde6361c4567c30a4f8d534d822539bb36388c170cf03` bind the result
  plus eight post-write source/provenance/code identities. Audit is true; projection/full
  remain false for three documented product findings. CMP-AUD-141/CMP-AUD-143/
  CMP-AUD-147 are closed in the harness, not in product normalization.
- Ramp Summary is accepted from its authoritative three-page PDF through all 31 r7 rows.
  Result SHA-256 `38b500489c8a310529c4c7b76bea3fe7461374d6c786b992caaa458e0ef65421`
  and detached acceptance SHA-256
  `55c43d501960d3ca3702e5eac1202f96ac6c9b3e1df2eb915b19c593669bf74c` pass 18/18
  invariants, 13/13 mutations, exact 13-role coverage, 95 loaded parser modules, and 103
  live identity rehashes. Projection is exact/zero-residue; full conservation remains
  false only for CMP-AUD-146 printed provenance loss.
- Intersection Summary is accepted from its authoritative three-page PDF through all 58
  r7 rows. Result SHA-256
  `f3a0aa0dfb15cf2ca911ec98721c8dcc0d5d9b25c0ce3cc89184d2959aaf64de` and detached
  acceptance SHA-256
  `cdf63defdb62d2066a2cafb7229d0c1539a0c6d90f80ea1b96c07c77f609b703` pass 19/19
  invariants, 17/17 mutations, 62 source dispositions, 58/58 typed category ledgers,
  137 loaded modules, full-result JSON round-trip, and independent visual/lifecycle
  review. Projection is exact/zero-residue; raw-granularity full conservation remains
  false for CMP-AUD-144/CMP-AUD-145/CMP-AUD-146.
- Highway Sequence is accepted from all 12 authoritative PDFs / 1,540 pages through
  69,804 source records and 69,758 r7 rows. Result SHA-256
  `bdd344258ced0e138196c518be2d49ee058f5f9c0f52dea860c328fc3216d1e2` and detached
  acceptance SHA-256
  `71fe59a5f4676d3b935bcbea380374b14fdccfd77b674ea88148fa18760ffde2` reproduce
  byte-identically across two full replays and pass 22/22 invariants, 14/14 mutations,
  exact page/metadata/role claims, 47 loaded parser modules, and zero unexplained
  residue. Audit is true; projection/full remain false only for the exact
  CMP-AUD-155/156/158/159 source dispositions.

Stage-8 base comparison auditing is complete at 7/7 families. The final Highway Log
gate binds the 252-file Excel and 252-file PDF current TSMIS trees, the accepted
12-PDF/60,083-row TSN chain, an independent projection oracle, and both complete product
publication legs. Excel-vs-TSN is 48,094 paired / 3,790 Excel-only / 11,989 TSN-only /
39,466 differing rows / 140,333 differing cells; PDF-vs-TSN is 48,096 / 3,790 / 11,987 /
39,463 / 139,786. Each leg's 989 duplicate-assignment groups match the independent
oracle exactly. Two clean final-gate roots reproduce the same 9,036-byte result SHA-256
`7acf9986055750bbc49be0d4fa422329d06893f379da0cd6ded945936549860b`
and 839-byte acceptance SHA-256
`170d622d751e96e97c7f8420c0a60172e57a31838a3d1b3de090c76972dd62b6`.
This accepts only the base audit: product comparison, physical-source identity,
workbook/evidence, and end-to-end perfection remain false under the documented findings.
No product code was changed during this closeout; implementation and Stages 9–12 are
deferred to [the implementation handoff](planning/comparison-perfection/archive/comparison-implementation-handoff.md).

`.github/workflows/checks.yml` runs them **blocking** on every push/PR (after a
`compileall` of `scripts build version.py`). CI forces `PYTHONIOENCODING=utf-8`
because the comparison checks print the ` ≠ ` diff marker, which a Windows cp1252
stdout (the runner default) would crash on. Ruff's error checks also block CI. Bandit and dependency
audits are advisory. To review both the console installation and the packaged
Windows build locally, use a separate environment with `pip-audit` installed.

```powershell
python -m pip_audit -r requirements.txt
python -m pip_audit --disable-pip --require-hashes -r requirements-build.lock.txt
```

### Engine / GUI / updater (the "og" set)

| Check | Locks |
|---|---|
| `check_export_engine.py` | WS1/WS3 audit-fix hardening: integrity helpers (XLSX `PK` / PDF `%PDF` magic), empty-marker predicates incl. Highway Sequence's positive "No results found" marker, `cs-disabled` detection in `select_report`; the Phase-3 fixes — `require_site_params` env backstop, the retry-once-then-empty path (`_process_route`), `report_error_text` logging; **v0.18.1** — `data_value`-first selection match (`test_data_value_match`), nested-`cs-submenu` disabled detection (`test_nested_disabled`), and `wait_js` config-error validation (`test_wait_condition_validation` over `_build_wait_condition`); **v0.19.3** — the per-route stale-form guard keys on the stable id (`test_ensure_report_armed`: a grouped-menu leaf whose visible label is the short "Detail" does NOT re-arm when the armed `data_value` matches, a different armed id DOES, and an unreadable id falls back to the label text). Pure Python, no browser. |
| `check_parallel_reconcile.py` | Phase-3 parallel-engine reconciliation (`_reconcile_unaccounted`): lock-tolerant `_can_resume` (not read-strict), and reconcile-on-crash-even-if-cancelled. |
| `check_intersection_gate.py` | the app-wide export-disable gate (`DISABLED_EXPORT_SUBDIRS`): **empty as of v0.19.1** — every export report enabled (Highway Detail/Summary's export went live from the v0.18.1 reserved groundwork). Locks (a) the default all-enabled state and (b) the gate MECHANISM still works: a subdir re-added to the set is SHOWN greyed (per-report `disabled` flag) rather than hidden, `enabled_export_reports`/`report_library_info`/matrix exclude it, and `start_*` reject it by its stable export-op key server-side (P3 — selection travels by key, not index). (The gate formerly held Intersection [enabled v0.16.1/v0.17.0], then the reserved Highway pair [v0.18.1], now empty.) |
| `check_report_recipe.py` | The "add a report family" recipe is executable, not just documented. Highway Detail/Summary retain stable ids 8/9 and real export specs; Highway Detail is fully consolidated/compared, and Highway Summary (v0.37.0) is asserted BOTH ways — registered in consolidate + cross-env compare, AND still vs-TSN-less (no `cmp:*:tsn`, no TSN entry, no `tsn_key`) so neither half can drift. Also proves catalog derivation, a small shared TSN comparator, and the PDF-table writer. |
| `check_highway_detail_pdf.py` → `test_186_multibaseline_line2` | The CMP-AUD-186 contract (v0.38.0), on synthetic pages driven through the REAL `parse_pdf`: a line 2 that prints as three baselines rejoins into one Description, attributes printed on a LATER baseline survive, a DCR group row CLOSES the record so a following group is not absorbed, a continuation crosses a page break (the reprinted header stays furniture), a record with no line 2 is still the single-line case, and e2e the merged continuations stay COMPLETE while riding `parse_anomalies.continuation_lines`. `test_053_leading_orphans` gained the collision case: a FOREIGN line 2 merged onto a complete record is counted and escalates. |
| `check_tsn_raw_source_contract.py` → `test_hd_extract_dates` | The CMP-AUD-142 contract (v0.38.0): a coherent dump builds COMPLETE and stamps both printed snapshot dates as marker provenance that `tsn_snapshot_dates` reads back; a blank, two-snapshot, non-date or impossible-date (`2025-02-30`) dump is REFUSED and writes NO normalized workbook. |
| `check_highway_summary_layout.py` | The Highway Summary layout contract (v0.37.0): the spec's own invariants (10 sections / 95 codes / unique keys+slugs / 97-wide header), a well-formed sheet reading correctly in exact thousandths, and — the point — that the **tripwire actually fires**: renamed section, unknown/dropped/duplicated code, reordered sections, missing/duplicated total, and every strict-value refusal (boolean, empty, non-numeric, negative, over-precise, NaN, infinity). Plus the bounded-partition contract (above-total refused, below-total exposed as a note, NON-ADD independent). Hermetic — every sheet is synthesized from the spec, so it needs no corpus. |
| `check_compare_highway_summary_tsn.py` | The Highway Summary vs-TSN contract (v0.37.0): the shared TSMIS/TSN code taxonomy (95 TSMIS / 92 TSN categories, the censused one-sided three, and that the code pairs the two systems' different spellings); the TSN row reader's special cases — glued DVM prefix, MEDIAN TYPE mapping parentheses, RURAL-URBAN parent binding **and its parentless refusal**, and a masked `**********` being ABSENT rather than zero; the TSMIS loader's refusals; and `summary_layout`'s opt-in MEASURE mode, asserting the two COUNT specs are untouched. Hermetic. |
| `check_summary_editions.py` | The three summary second editions (v0.48.0) on synthetic files in the sites' own layouts: Ramp Summary (Excel) reads the PDF parser's exact record (and refuses an unknown row as a changed layout); Intersection Summary (PDF) reads BOTH print layouts (July and October) count-for-count; Highway Summary (PDF) reads every section including RURAL-URBAN's `- O -` binding and the figure-less MEDIAN TYPE group headers, and refuses a missing category. Each edition consolidates to its sibling's identical per-route sheet; its vs-TSN flavor gives the sibling comparison's exact verdict; PDF vs Excel matches; the role gates refuse swapped or unmarked sides; between environments a moved count differs, and an unreadable print makes the result partial, never complete. Hermetic. |
| `check_clean_road_print.py` | The Clean Road print reader (v0.48.0) on REAL Chromium prints of the site's own print CSS, at the type sizes the site produces (7 px and 2.2 px): the cover's route claim, the header found from the table frame, every printed label mapped back to its column by the site's rule, rows in column order with the unprinted columns blank; and the refusals — an unknown printed label (named in the error), a body cell beyond the header's columns (text outside every column, so values never shift), a cover with no data page, a PDF without the print's table. Since v0.58.1 also the print's closing `Generated on …` line (2026-12-16): under the table (reaching past its right edge, as on the real prints, with the cells' `-` that pdfium then marks as line-end hyphens read back as `-`) or alone on the last page, and a last page with no text, all read as the same records; the same line before the last page, another line in its place, and an empty page before the last still refuse. |
| `check_clean_road_layouts.py` | The Clean Road Highway layout of 2026-12-15 (v0.58.2), on synthetic files through the shipped paths: both layouts known by name and a column more or less refused; a print's 49 printed columns mapped to the 56-column layout and its 52 to the full one, and a printed set matching neither refused; vs Baseline 74 vs 74 unchanged (the extract date the only grey column, the old Notes line word for word), 56 vs 56 and 56 vs 74 (either side) counting a kept column's change but none of the eighteen missing ones, which are grey and named on the Notes sheet; a 55-column file refused; three days 74 → 56 → 56 as one comparison; the print conversion writing each route in its print's layout; vs TSN, PDF vs Excel and vs ArcGIS over a consolidated 56-column file, where the values TSN and the build still carry never count, and a consolidated file in an unknown layout refused; the three-way counting none of the eighteen. |
| `check_clean_road_compare.py` | The site's Clean Road files vs TSN (v0.48.0), shipped path end to end on synthetic data: the Excel consolidators; the measured reconciliations (county `LA.` = `LA`, TSN's `R`/`I` design prefixes, the signal fold, On/Off `Z` = `OTH`, MM/DD/YYYY and YY-MM-DD dates, blank toll/forest = 0, the route suffix in the name, the equation marker `E`); a real difference counts, context never does, one-sided rows stay one-sided; the library's normalized copy reads like the raw extract; the role gates (since v0.51.0 they refuse the Clean Road Intersection and Ramp builds too, not only the CA HIGHWAYS one); PDF vs Excel decodes the Excel file's `_x000d_` escapes and edge tabs (CMP-AUD-197) while vs TSN keeps the decoded carriage return as content; cross-environment keys on the file's route token. |
| `check_three_way.py` | The three-way comparison (v0.51.0, [comparison-engine.md](comparison-engine.md) §9o): the five value classes partition every compared cell (report differs = TSN and ArcGIS agree against the report; the HF-01 anchor is undecided, never a finding); Ramp end to end on the shipped path — a real layer build, a real consolidation, a raw TSN extract — with the counts, every sheet, the Report differs list's layer, field and grid link, the grid's texts and fills, a record missing from the report, the role gates, and the counts bound to the workbook through the outcome sidecar (a rewritten workbook reads unknown); the pairing and differing cells equal BOTH two-sided comparisons' own counts-only previews; every column of all three reports traced to a library layer; and the Three-way matrix — its rows, cell states, the stale rules over all three sources, a real `build_cell`. |
| `check_three_day.py` | The three-day comparison (v0.52.0, [comparison-engine.md](comparison-engine.md) §9p + §12f): the five classes and the seven presences; a hand fixture with every one of them — the published counts, all six sheets, the Changes and Added & removed lists, the grid's texts, tallies, order and links, formula-looking text kept as text, the counts bound to the workbook; **120 random datasets, with and without repeated keys, where each pair of days' records, one-sided records, differing records, differing cells and per-column counts equal `compare_core.run_compare`'s own and every cell's class agrees with `compared_cell`**; the schema gate (dittos, Med Wid, an unavailable anchor and duplicate column names refused) and `compare_days`' refusals; Clean Road Ramp end to end through the matrix on three day folders of per-route files, each pair equal to `compare_folders` on the same folders, a repeated key paired by likeness; `tools/three_day_check.py` passing on that workbook and going red on a tampered raw file and on a value that reads like a workbook mark; the edges (a formula-looking location with several changed cells, a mark look-alike disclosed in the Summary, fourteen damaged counts records each reading as unknown, a control character and a locked destination each ending in a result, a day that is a link to another day refused); staleness for each of the three days, a deleted route, a lost results cache and a rewritten workbook; two sources never sharing a file or a cache record; the bridge's set validation, source fallback and queued job; the worker run to completion and cancelled. Twelve mutations of the engine each turn it red. |
| `check_three_day_formulas.py` | The three-day comparison's live-formulas copy (v0.52.1, [comparison-engine.md](comparison-engine.md) §9p): written beside the values workbook from the same computed comparison under the matrices' name, and never deciding a result (past the size limit, on a writer failure or a cancel the values workbook and its counts stand; a copy left from an earlier build is removed, one held open is said); the seven sheets, each day's block holding that day's values exactly as exported, every formula column stored ONCE as a shared formula that reads its own sheet only and reads back from the file as written; no formula past 8,192 characters or text literal past 255 on a 300-column report; `_xHHHH_` (also two sharing an underscore), a carriage return, a line feed and a tab stored escaped; a failed counts publication removing the earlier copy; the matrix's own persisted option, handed to the worker and carried in the page state. **In Excel, where it is installed** (`tools/three_day_formulas_check.py`): the hand fixture, 12 random and 8 awkward-value datasets with and without repeated keys and a 62-column report all recalculate to the values workbook cell for cell with every check line OK, and each day's block AS EXCEL READS IT is the export's own text (a carriage-return dataset is held against the exports and the app's counts, since a values workbook's file reads a return as a line feed); after a value is changed in Excel the copy equals a fresh comparison of the changed data while saying it no longer matches its build; sorted from a column header, every record keeps its own route, location and values and the copy says it is out of order; the class colours are the values workbook's. Without Excel that part is skipped and says so. |
| `check_validation.py` | One-click validation runs on-disk samples through the real Matrix path; accepts only a strict returned/persisted generation; records explicit OK/partial/untrusted/failed/cancelled/blocked buckets; forwards worker failures; returns the actual ZIP member count; records only safe counts/outcomes/folder names; excludes phantom `_tsn_input`/`comparisons` environments; honors comparison cancellation; redacts the shared credential grammar; heals supported canonical TSN libraries; and blocks every missing explicit TSN selection instead of falling back. |
| `check_coalesce_editions.py` | **v0.19.2:** dual-edition coalescing. `_coalesce_groups` pairs same-`data_value` editions (keeps solos + order); the page-rebuilding PDF Print save is ordered LAST (`_save_rebuilds_page`); `_process_route_combined` clicks Generate ONCE then saves every edition, landing the shared outcome in each edition's result and notifying the UI once; an empty route saves nothing (both empty), a site error fails both (no partial); `run_export_combined` rejects <2 editions or a `data_value` mismatch. Faked page — no browser. |
| `check_fake_site.py` | Selector contract via a **real headless browser** over authored synthetic HTML fixtures (`build/fake_site/*`) that reconstruct only the contract-bearing DOM (the shared action bar, per-report empty states, `#rampResults` error box, `#customReport` dropdown). Catches selector drift pure Python cannot — e.g. `EXPORT_READY_JS` keying on a button's *text*, not the bare `.export-btn` class shared by Print. **v0.18.1** adds the flat→nested `cs-submenu` menu contract and **v0.19.3** locks the hidden `#reportSelect` stable-id re-arm guard. **2026-08:** `test_duplicate_district_labels` reconstructs both District-labelled modes and proves selection, preflight, Route, and Generate use `#modeBtnDistrictRoute`, `#districtSelect`, `#districtCountySelect`, `#districtRouteSelect`, and `#districtRouteBtn` without strict-mode ambiguity. Fixtures are AUTHORED reconstructions, **not** copies of Caltrans-internal source. Prints SKIPPED and exits 0 if no Chromium-based browser is drivable. |
| `check_gui_bridge.py` | `gui_api` bridge methods. Its "dialog blew up" traceback is an **intentional** test fixture — the run still reports `[OK]`. |
| `check_updater.py` | WS4 updater hardening (including `test_resolve_previous_release` for the v0.13.0 revert). `test_helper_readiness_marker_access_retries` locks the 2026-08 field fix: transient ready-marker `PermissionError` is retried to exact nonce proof, persistent denial cannot downgrade to the legacy log signal, and the unready helper is terminated. Updater swap/SHA detail is owned by [build-and-release.md](build-and-release.md). |

### Comparison engine (correctness-locked `compare_core`)

These lock `compare_core.py` and the consolidators. The default gates are pure
openpyxl/pdfplumber — no Excel, browser, or network — with explicit optional installed-Excel
and external-corpus tiers. The correctness-lock contract (preserve correct output; explain and
re-bless every deliberate fix) is owned by [comparison-engine.md](comparison-engine.md).

| Check | Locks |
|---|---|
| `check_compare_blankkey.py` | blank-key-field self-check path |
| `check_compare_keyfield.py` | key-is-NOT-always-first-column (PM-keyed Highway Sequence / Ramp Detail vs coarse County) |
| `check_compare_skipwarn.py` | skipped-files-still-match + consolidate-xlsx partial-OK (incompleteness contract) |
| `check_compare_injection.py` | shared literal-cell guard (`= + - @` and every Excel error token stored as TEXT) on compare_core + consolidators |
| `check_compare_coercion.py` | `compare_core.normalize_value` value coercion (dates → ISO) |
| `check_compare_limits.py` | Excel row/column-limit overflow + side-name⇄sheet-name collision guards |
| `check_compare_audit.py` | audit-round hardening across compare_core + compare_env |
| `check_compare_equality_policy.py` | Phase-3 E1 authority: typed Python decisions; `E`/`D`/`N`/`U` formula/value masks; case, Boolean, ASCII-space-only TRIM, blank/zero, literal marker/error tokens, exact finite numeric text (Decimal scale/exponent + float notation), NaN/infinity fail-closed behavior, Med-Wid helpers, Summary/Spot/CF marker independence, formula length, and physical width. `--excel` performs the installed-Excel full-rebuild parity gate. |
| `check_compare_build_freshness.py` | Very-hidden E2 source/helper snapshots, row/tail sentinels, and the Summary certification wrapper. `--excel` mutates ordinary values, identity keys, opaque helpers, duplicate order, and row presence; every mutation must force `REGENERATE REQUIRED`, including a swap that creates phantom live observations. |
| `check_compare_pairing_policy.py` | Independent exhaustive rectangular oracle, lexicographic smaller-side tie rule in both orientations, retained greedy traps, strict malformed-matrix rejection, exact `1×100,000` boundary, fail-closed `317×316`/`317×317` cap behavior, full typed traces/diagnostics, and opaque delimiter-collision resistance. `--excel` recalculates the pipe-bearing identity fixture and requires every Summary self-check to remain `OK`. |
| `check_compare_cancellation.py` | Cancellation during source validation, exact cost construction, Hungarian scans, above-cap positional fallback, and typed diff counting returns cancelled/unknown with no trace or output; an approved existing output stays byte-exact. False polling is assignment/count equivalent. |
| `check_medwid_formula_prototype.py` | Independent narrow Med-Wid grammar/prototype over all printable suffixes plus fuzz; proves the staged legacy formulas stay exact and below Excel's formula limit. |
| `check_read_counts_layout.py` | Diagnostic workbook reader sums the unique numeric `Diffs` column by header and never scans rendered marker text. |
| `check_phase3_independent_oracle.py` | Standalone comparison oracle primitives that do not import production equality/key/pairing code. |
| `check_phase3_xlsx_stream.py` | Hardened stdlib XLSX reader: exact namespaces/schema, formula/error rejection, ZIP/XML limits, encoding/DTD/entity rejection, bound-file identity checks, and typed scalar policy. |
| `check_phase3_intersection_detail_oracle.py` | Independent current-schema Intersection Detail adapter/oracle: exact 35/36-column shapes, route provenance diagnostics, report numeric seam, selector manifest, and duplicate trace. The real statewide runner binds source/runtime/evidence hashes. |
| `check_phase6_ramp_detail_conservation.py` | Permanent synthetic Stage-6 Ramp gate: independent schemas/dispositions, typed order/multiset digests, impossible-date refusal, verbatim raw Description conservation, exact 15-row loss manifest, physical identity/collision census, and physical-row-contiguity acceptance. |
| `check_phase8_ramp_detail_comparison.py` | Permanent Stage-8 Ramp Detail source/comparison gate: exact D4 `(Route, County, norm_pm(PM))` identity and collision census; District/PR/PM_SFX assertions; all 15 numeric Description prefixes; duplicate occurrence pairing; strict PM/date rules; TSMIS/TSN PDF header, prefix, page, and render classes; malformed/formula XLSX rejection including physically omitted trailing blanks; raw/normalized product equivalence; package volatility; and fail-closed detached acceptance/rejection. The 1,703,996-byte result SHA `6cdf3ad5…f556` and 13,473-byte acceptance SHA `77b3af5f…bd64` reproduced byte-identically across two full five-leg runs; 36 assertions pass while CMP-AUD-045/133/135/185 remain deliberately product-red. |
| `check_phase8_intersection_detail_comparison.py` | Permanent Stage-8 Intersection Detail source/comparison gate: approved `(base Route, County, complete PP, numeric Post Mile)` identity versus weak Route+PM masking; District/County/explicit Route/physical `S` claims; exact 217+217 TSMIS member and 1,844-page PDF census; raw/normalized source-only Report View fields; PDF-vs-TSN Report View capability; all five formulas+values legs, sheet universes, snapshots, paired-cell/one-sided ledgers, per-sheet formula tags, consolidation blank serialization, per-document PDF grids, tabs, and vestigial-cell behavior. The 1,059,072-byte result SHA `7c7734aa…d86c` reproduced byte-identically across two full runs; both detached acceptances pass and differ only by result path. All 24 audit invariants and 31 permanent assertions pass while CMP-AUD-045/068/070/133 remain deliberately product-red. |
| `check_phase6_ramp_summary_conservation.py` | Permanent Stage-6 Ramp Summary gate: typed order/multiset and 31-row shape, four independent 15,410 totals, exact 13-role disposition universe, same-version loaded-parser drift, and detached acceptance/open-finding/post-write rejection semantics. |
| `check_phase8_ramp_summary_comparison.py` | Permanent Stage-8 Ramp Summary base-comparison gate: strict integer counts; exact suffixed/unique/ordered route universes; Summary PDF↔Excel and Summary↔Detail count mutations; P/V residual proof; TSN order/duplicate/type drift; the exact P/V/footnote semantic-gap set; XLSX stability that excludes only `docProps/core.xml`; formula/literal semantic drift; and fail-closed detached acceptance. Full oracle result `f05bad6e…f3ba2` passes 22 invariants and two byte-identical source-bound replays. |
| `check_phase6_intersection_summary_conservation.py` | Permanent Stage-6 Intersection Summary gate: 62→58 exact projection, six-to-one J–P→S fold, 58/58 per-category typed digests including Total, geometry/raw-only/sidecar/r7-output mutations, semantic label visibility, and ordered/multiset truth. |
| `check_phase8_intersection_summary_comparison.py` | Permanent Stage-8 Intersection Summary base-comparison gate: strict typed counts and partitions; exact 217-route suffix/drop/duplicate/order/170 behavior; Rural/Urban parent/orphan rules; distinct J–P fold versus repeated-row rejection; PDF header/band/route/provenance mutations; all 14,322 Excel/PDF paired values; TSN/TSNR drift; `core.xml`-only package volatility; formula/literal semantics; structural absence; and detached acceptance/rejection. Full oracle result `7e4aceba…a7bd` passes 12 source + 24 audit invariants and two byte-identical direct-authoritative replays. |
| `check_phase6_highway_sequence_conservation.py` | Permanent Stage-6 Highway Sequence gate: exact 12-PDF plus named-placeholder role universe, typed r7 terminal, per-owner printed pagination, exact-one page-header roles, member-specific PDF metadata/time claims including D12's unequal timestamp pair, stable detached identity, field dispositions, and semantic mutation detection. The full oracle separately binds all 1,540 pages and 69,804 source records. |
| `check_compare_ramp_detail.py` | cross-env Ramp Detail PM re-key (planted mid-list insert isolates one new row) |
| `check_compare_ramp_summary.py` | cross-env Ramp Summary route-keyed compare + route-key normalizer (unpadded `5` == zero-padded `005`) |
| `check_compare_highway_sequence.py` | cross-env Highway Sequence adapter end to end: PM key, "Highway Locations" sheet, `(col X)` unnamed-column labels (the stage-1 audit gap) |
| `check_compare_env_highway_log_pdf.py` | **cross-env Highway Log (PDF)** (v0.17.0): the adapter wiring (flat_pdf_loader + sheet_name/force_header = the corrected HL header), the matrix env mode flipped from greyed to supported (matrix_rows + _row_modes, HL-PDF kept last), and end-to-end (via a stub PDF loader) that the flat-PDF path yields a Route+Location-keyed Highway Log comparison flagging a genuine cell diff — see [comparison-engine.md](comparison-engine.md) §9c |
| `check_compare_env_intersection.py` | **cross-env Intersection Summary + Detail** (v0.17.0): both adapters' wiring (Summary AGGREGATE-per-route via side_loader/agg_header; Detail flat with key_col "Post Mile"); their promotion to full matrix rows (in COMPARE_REPORTS + matrix_rows, the TSN-only extra-rows list now empty); and end-to-end that the Summary aggregate path keys on Route (one per-route diff), and the Detail flat path keys on Route+Post Mile (a non-key cell diff flagged), each emitting the env-labelled workbook — see [comparison-engine.md](comparison-engine.md) §9c |
| `check_compare_ramp_detail_tsn.py` | **vs-TSN Ramp Detail** (v0.17.0 reference FLAT recipe): PM key + route-from-LOCATION + PM/date/desc normalization, position-based TSMIS-consolidated loader, mid-list-insert key collapse, and the `context_fields` (TSN-only cols) contributing ZERO diff cells — see [comparison-engine.md](comparison-engine.md) §9c |
| `check_compare_ramp_summary_tsn.py` | **vs-TSN Ramp Summary legacy/product-red behavior fixture, not the business oracle:** it currently locks missing-column→0, P/V as shared 0-vs-N, and the no-linework metric in *Only in TSMIS*. Stage-8 source truth supersedes those semantic expectations: 29 shared, P/V `Only in TSN`, and no-linework display-only/excluded from verdict. Update this fixture with CMP-AUD-024/025 remediation; retain its valid Category/Count, statewide aggregation, and familiar-sheet coverage. See [comparison-engine.md](comparison-engine.md) §9d. |
| `check_compare_intersection_summary_tsn.py` | **vs-TSN Intersection Summary product behavior fixture:** 65 taxonomy rows plus Total after folding raw CONTROL J–P into shared Signalized; unique keys/slugs; no TSN-only comparison rows; eight genuine TSMIS-only rows; `+ no data` buckets compared; the spec-driven block-walk mapper (incl. Rural/Urban `-O` parent disambiguation); and end-to-end **58 both / 8 only-TSMIS / 0 only-TSN**. The accepted Stage-8 source oracle now supplies the independent real count: TSMIS 16,459 vs TSN 16,626, 53 differing + 5 identical shared rows. Keep this fixture, but do not use its shared product mapper as its own oracle; see [comparison-engine.md](comparison-engine.md) §9e. |
| `check_compare_intersection_detail_tsn.py` | **vs-TSN Intersection Detail** (July-2026 shape): exact raw header order + old-format refusal, 33 shared fields ending `Xing Line Lgth`, normalization/crosswalk behavior, and typed Report View truth. Its adversarial view fixture proves complete/no-duplicate field coverage, ASCII-space equality, case sensitivity, literal marker content, blank/zero, context, hard/soft styling, and the full Diffs total on both physical rows. |
| `check_compare_highway_sequence_tsn.py` | **vs-TSN Highway Sequence** (v0.17.0 FLAT, the LAST report): the **county-relative** composite key (`key_normalizer` → "COUNTY POSTMILE"; the same postmile in two counties is NOT confused), county trailing-period strip (`LA.`→`LA`), prefix/PM/suffix re-glue, description route-prefix strip + whitespace collapse, the position-based TSMIS-consolidated loader, the TSN PDF parser's pure helpers (x-window bucketing, 2-char flag split, route/location regex), and end-to-end that FT + Description are genuine diffs while HG/City/Distance (context) contribute ZERO — see [comparison-engine.md](comparison-engine.md) §9g |
| `check_compare_highway_detail_tsn.py` | **vs-TSN Highway Detail**: roadbed-aware Post Mile identity, PS as a compared field, all report normalizations, raw/normalized idempotence, and typed Report View truth. The view gate proves complete/no-duplicate field coverage plus ASCII-space, case, literal-marker, blank/zero, context, styling, and repeated two-row count parity. |
| `check_highway_detail_pdf.py` | **Highway Detail (PDF) pipeline** (v0.20.0): the 34-column header pinned to `highway_detail_columns`, the line1(10)+line2(25)→34 mapping, the line-1 postmile classifier (accepts every real PM shape; rejects DCR group rows + page furniture), and the compare-adapter + matrix wiring (PDF↔TSN / PDF↔Excel side labels, `_pdf_self_comparator`, `_pdf_store_consolidator`, the 3-mode row) |
| `check_visual_evidence.py` | Render-free visual-evidence contract across Highway Detail, Intersection Detail, Highway Log, Highway Sequence, and Ramp Detail (Excel/PDF rows): source routing, LOCKSTEP parser pins, projections/diff enumeration, TSN sidecars, unpredictable keep-last-good workbook/image transactions, source-alias checks, and target-aware lease/rollback boundaries. The frozen self-test covers raster rendering. |
| `check_consolidate_intersection.py` | **Intersection Detail + Summary consolidators** (v0.17.0): Detail (thin `consolidate_xlsx` wrapper — subdir/sheet/filename + 2-route consolidation, leading Route column); Summary (block-walk category summer — per-route columns sum across routes, Combined statewide total) |
| `check_no_misspelling.py` | **Product-name guard** (blocking): fails the build if the "TSMIS" transposition appears anywhere in tracked source/docs — the name is always TSMIS |
| `check_matrix.py` | the 12-row comparison-matrix engine, strict sidecar truth, cache generation/output-identity/fingerprint binding, stale/retryable partial and missing-cache states, stable dateless paths, hidden row/env filters, scoped rebuilds, and real cross-environment orchestration with planted typed counts cached |
| `check_matrix_tsn.py` | the multi-mode / TSN engine: per-row mode registry (env / vs-TSN / PDF-vs-Excel; HL is two rows), TSN source detection (file > consolidated > PDFs > none), snapshot mode + greyed unsupported cells, `build_comparison` guards |
| `check_matrix_bridge.py` / `check_mx_partial_render.js` | the matrix `gui_api` bridge (stubbed workers), every method and queue invariant, plus fail-closed cell rendering: only an explicit complete, internally consistent typed match is green; partial is amber/retryable with no checkmark or `match` claim. Each matrix's live-formulas toggle persists and is carried in the page state — the PDF vs Excel matrix's too since v0.52.1 (the state never carried it, so its box un-ticked itself the moment it was ticked). |
| `check_report_wiring.py` | **the report-integration WIRING gate** (v0.31.0, M2-A): derives from `report_catalog.MATRIX` what every registered report MUST have — `MATRIX`↔`matrix_rows` parity, a DISPATCHABLE vs-TSN/self comparator per declared key, dual-edition completeness (Excel sibling + shared TSN dataset), a by-day row whose fmt agrees, and Reset cleanup coverage — and FAILS **naming the missing touchpoint**. Kills the v0.17.3 "added a report, forgot one mirror" field-crash class |
| `check_pdf_excel_matrix.py` | the **PDF-vs-Excel by-day matrix** engine (v0.31.0, M2-B): the catalog-derived family rows, the snapshot render model (a cell needs BOTH editions — one-edition days are honestly not-buildable), the self-identifying names, the scoped rebuild list, and `build_pve_cell` end-to-end (both editions consolidated → self-compare → counts cached → the snapshot reads it built) over the SHARED self primitives |
| `check_compare_dupmatch.py` | duplicate-key similarity pairing (`pair_occurrences_by_similarity` — opposite file order still pairs the truly-equal rows); the exhaustive authority and cap/tie contract live in `check_compare_pairing_policy.py` |
| `check_compare_ditto.py` | ditto (`+`-run) cells are NON-ASSERTING in a Highway Log compare (the `+`/`++` domain convention is owned by [highway_log/comparison-study.md](highway_log/comparison-study.md)) |
| `check_ramp_summary_partial.py` | ramp-summary failures-OK + short-PDF-blank |
| `check_tsn_description_leak.py` | TSN Highway Log Description-leak guards (x0-gate / `*`-totals close / `_is_totals_line`) |
| `check_tsmis_pdf_parse.py` | TSMIS Highway Log (PDF) cell-rect consolidator (char-conservation, 1:1 cell mapping) — see [highway_log/pdf-and-tsn-parsing.md](highway_log/pdf-and-tsn-parsing.md) |
| `check_tsmis_pdf_reconcile.py` | TSMIS Highway Log (PDF) row-drop reconciliation: ⚠ INCOMPLETE (dropped-no-geometry lines) + the unfit-carry ⚠ escalate PARTIAL; VALIDATED carried-geometry pages get an info line and stay COMPLETE (v0.26.2) |
| `check_highway_log_columns.py` | the corrected 31-column Highway Log labels (position → canonical label) — see [highway_log/columns.md](highway_log/columns.md) |
| `check_highway_log_ditto.py` | the Highway Log ditto resolver (`is_ditto` / `fill_paired_roadbed` / `display_fills`) |
| `check_highway_log_roadbed.py` | the roadbed-aware comparison key (`roadbed_tag` / `roadbed_canonical_location` / `keys_for` opt-in; strictly refines, never merges) |
| `check_compare_style_cache.py` | **the writer is output-locked** (v0.40.0). A/Bs `_styled_cell`'s composite-style cache against the historical assignment sequence and requires every stable OOXML member byte-exact in BOTH flavors; also holds the three properties that make the cache safe (per-cell `StyleArray` ownership, identity keying with retained components, style bound before the value). |
| `check_xlsx_fast_rows.py` | **the direct row writer produces openpyxl's bytes** (2026-11-12). Writes every cell shape the big sheets carry (whitespace, markup, astral characters, 32,767+ characters, numbers of every size, Booleans, formulas, error literals, str subclasses), rows the direct path must hand back to openpyxl (dates, Decimals, a row with its own height) and whole comparison workbooks in every mode through `_SheetRows` and through `TSMIS_CLASSIC_XLSX=1`, and requires every package member byte-exact; also that refused values fail the same way on both paths. A fixture row must describe the same cells each time it is filled — the first draft of this check failed on its own random fill, not on the writer. |
| `check_xlsx_fast_read.py` | **cheap read-only loads return openpyxl's rows** — values AND types, sheet sizes and padding — for a write-only workbook, a sized one, and hand-written sheet XML (rich runs, phonetics, empty text, ref-less cells, formula mode); that the shortcut is opt-in, per thread and re-entrant; and the one documented difference (a sheet damaged past its head fails at read, not at open). |
| `check_text_measure.py` | **assembled text widths equal `font.getlength`** exactly (32,304 measurements over the real fonts, report text and random strings), a non-BASIC layout engine is measured directly, and the tables are bounded. |
| `check_snapshot_memo.py` | **the read-side memos behind a fast matrix snapshot**: the one-handle change token equals `os.stat`'s; the shared digest memo, the comparison headline and their on-disk copies are each really used and are never served across the audit's tamper (same size, mtime and file id, different bytes) — in memory or after a restart; a headline from another app version is not loaded; `read_scope` reads a folder once and ends with its block. |
| `check_job_host.py` | **process-hosted GUI workers**: off until enabled; a hosted job runs in another process and its messages, log records and Stop cross the boundary; a non-plain worker keeps its thread; a child that dies mid-job still ends it with one terminal message (under the run's own name when the worker has one); a child that cannot start never costs the job and switches hosting off for the session; the self-test's probe passes only when the child imported every module it was given, and names the one it could not. |
| `check_page_server_backlog.py` | **the window's page server keeps a burst of connections waiting** (2026-11-12). Starts a server the way `webview.start` does, holds its accept loop, opens 24 connections at once and requires all 24 to connect and then be served; the control, the same server on socketserver's stock queue of 5, must refuse part of the same burst (7 of 24 connect on this box). Guards the refused sixth connection that left the page half built — see [gui.md](gui.md). |
| `check_comparison_artifact_schema.py` | the versioned `COMPARISON_ARTIFACT_SCHEMA` at the commit boundary — plus, since v0.40.0, an assertion that a typed comparison commit makes **zero openpyxl loads of its own output**. |
| `check_comparison_preview.py` | **a counts-only preview certifies nothing** (v0.41.0). Its counts equal the build's exactly; it writes no file and claims no artifact; the staleness rules that hide it; a real build clears it; the shipped `build_comparison(preview=True)` records to the preview store and never the result cache; the renderer never paints it as a match. |
| `check_arcgis_report.py` | the ArcGIS-report projection (Highway Detail) — the primary-layer effective-date rule, the printed-column merge and start-anchored Description, and the HF-01 unavailable-marker rule (CMP-AUD-245). |
| `check_arcgis_matrix.py` | the ArcGIS tab's **ArcGIS reports** library + **Reports vs ArcGIS matrix** (2026-09-02; editions + the reports tab v0.47.0): the registry-derived EDITION rows (Excel and PDF each a row, the report's own key first, both compared against the report's ONE build; an unconsolidated edition of a comparable report says so), the layer DROP identity on a synthetic library (the manifest's own export timestamp; the fingerprint changes with a layer's bytes), the per-report build states (current drop / another drop / untrusted outcome / the last refresh that did not land), the needs-ArcGIS / needs-export / buildable / stale cell states for both editions, the scoped rebuild list, `build_cell` end to end over the shared primitives with a stub comparator for the Excel AND the PDF edition (cache record with the build's identity; a rebuilt build reads the cell stale; zero evidence artifacts), `build_report`'s guards + its as-of default, and the reports endpoints (`refresh_arcgis_reports` as ONE job over several reports) + the `ArcgisReportBuildWorker` message stream and its per-report attempt record. |
| `check_clean_road.py` | the CA HIGHWAYS clean-road build — `chc.HEADER` as the exact TSN gate, `ARC_HEADER` as its strict superset, and the build-only column contract. |
| `check_clean_road_points.py` | **the Clean Road Highway build's point rules and how the vs-TSMIS comparison reads them** (2026-11-18): a landmark on one roadbed of an independent alignment cuts and labels that roadbed alone; a landmark or equation no segment begins at is a zero-length row read at the point as the site reads one (the span that begins there, the network date by the spans that hold the measure alone, a landmark's own date where none does); several landmarks at one postmile are a row each and an equation's row joins them; a realignment marker beside a named landmark and SELF INTERSECT are left out; a county the route runs on from ends in a zero-length row and the segments keep their markers; `site_points=False` builds as before. In the comparison: the realignment spelling, a zero-length row agreeing on either stretch and never joined. |
| `check_clean_road_sources.py` | **the Clean Road builds against the vendor's source list** (2026-11-17, `clean_road_sources`): every Highway and Ramp column the list covers is built from the layer AND field it names (29 and 9), and a build that declares another layer or another field is caught; every library layer carries the number the list gives it; the list's one layer the library lacks, the attributes the file has no column for and the Intersection source the site's code does not read are exactly the documented ones; the data-source line (the layers' feature service beside the export's source: SSOR prod on the default service reads as one source, ARS or another environment is flagged). |
| `check_highway_detail_ditto.py` | Highway Detail vs TSN honors the paired-roadbed ditto convention (CMP-AUD-244) — a `+` run is a pointer, not data. |
| `check_tsn_highway_summary_masked.py` | a masked (`**********`) TSN Summary value is disregarded, shown one-sided, and recorded — but a category the print never mentions still reports PARTIAL. |

### v0.12.0+ feature checks (GUI/batch/filenames)

| Check | Locks |
|---|---|
| `check_a1_filenames.py` | A1 self-describing output filenames (`<date> <src>-<env>` stamping; env-tagged batch filenames) |
| `check_run_folder_site.py` | v0.49.0 — run folders record the TSMIS site (`… dev-site` / `… main-site`): host classification, the name/parse round trip, the readers' precedence (own site > not recorded > bare date, never the other site), the matrices' pickers/labels/comparison names, a REAL `run_export` from the dev and then the main address (two folders, no cross-site resume, the run report's Site column), the compare side labels, and the evidence-path budget at the work-PC depth |
| `check_a2_compare_filter.py` | A2 — the cross-env compare dropdowns only offer run folders that contain the chosen report |
| `check_b1_pause.py` | B1 Pause/Resume (between-routes hold, works in fast mode) |
| `check_b2_autoconsolidate.py` | B2 auto-consolidate on export finish |
| `check_b3_batch.py` | B3 Export Everything batch engine |
| `check_report_library.py` | always-current destination plumbing / report-ages library |

> When adding a check, mirror CI: add it to the relevant blocking step in
> `checks.yml` and to the `APP_MODULES`/loop as appropriate. Several checks are
> grouped into `bash` loop steps with `set -e` so the first failure reds the job.

## Frozen `-SelfTest` gate (`build/full_smoke.py`)

`full_smoke.py` is the **release gate** — it exercises EVERY real code path the
app depends on, used two ways:

1. **Against the build venv**, exercising every bundled-library path the app uses —
   `PIL` / `pypdfium2` / `pypdfium2_raw` included, which SHIP since v0.21.0 (the
   visual-evidence render stack and, since v0.48.0, the Clean Road print reader).
2. **Frozen** (`build.ps1 -SelfTest`), as the gate that proves a **pruned**
   bundle still runs everything. `-SelfTest -BundleChromium` gates the
   bundled-Chromium path.

What it does (exit 0 = all good; nonzero/raise = something the app needs is broken):

1. **Chromium:** `launch_browser` (system Edge/Chrome) → `page.pdf()` (the Ramp
   Summary path, format `Letter`) + a real `expect_download()` round-trip;
   asserts the PDF is non-empty.
2. **pdfplumber:** exactly the calls `consolidate_ramp_summary` makes —
   `extract_text` / `extract_words` / `extract_tables`; asserts `Route 005` in
   the text and the word `1234` is found.
3. **openpyxl:** a write/read round-trip (the consolidator output path);
   asserts `C2 == 1234`.
4. Reports whether the excludable optional libs got imported (and that
   `cryptography`, a hard pdfminer import, did).
   **4b.** (v0.48.0) Reads a miniature Clean Road print — printed in step 1 with the
   site's print structure — back through `clean_road_print` (pypdfium2's text and
   path APIs), asserting the two ramps and the cover's route claim.
5. **GUI:** imports `webview` + `gui_api`, builds `GuiApi`, asserts
   `get_initial_state()` returns reports + routes and the UI assets exist
   (`gui_api._ui_index_path()`); then actually creates a hidden WebView2 window,
   waits up to 30 s for `window.__tsmis` to appear, reads
   `window.__tsmis.test_state()`, with a 60 s watchdog. A window that can't start
   in the environment is **tolerated as a skip** (printed), but a *started*
   window that fails its JS cycle is a hard `AssertionError`. `UpdateWorker` and
   `CheckWorker` are stubbed to `_NoWorker` so the gate is deterministic and
   offline-safe (never touches the network/GitHub).

The frozen gate runs on `windows-latest` in `.github/workflows/release.yml`;
nothing is published if any gate fails. Build/release mechanics are owned by
[build-and-release.md](build-and-release.md).

## Comparison verification loop (the real "test suite" for compares)

The user approves comparison changes by **opening real samples**; the
throwaway verifier is the only test suite this no-tests repo has for the
comparison engine.

### Real input pairs (LOCAL ONLY)

Live under `C:\Users\Yunus\Downloads\TSMIS\ground-truth\inputs` (the `Downloads\TSMIS`
folder was organized into categories on 2026-07-07 — see its `_INDEX.md`):

- **Per-route (fast):** `tsmis_highway_log_route 1.xlsx` + `tsn_highway_log_route 1.xlsx`.
- **Consolidated (50k/60k rows):** `tsmis_highway_log_consolidated 1.xlsx` +
  `tsn_highway_log_consolidated 1.xlsx`. Both-flavors generate+verify ≈ 12 min —
  **run in background**.

### The loop (established v0.9.0, 2026-06-11)

1. Run a **standalone verifier** that regenerates the workbook(s) and checks every
   asserted cell against expectations rebuilt without importing the production reader,
   adapter, equality, key, or pairing helpers. Bind the exact source-member manifest,
   source/runtime hashes, typed pairing trace, and derived evidence hashes.
2. Deliver samples to Downloads named
   `TSMIS_vs_TSN_<scope>_Comparison_vN_SAMPLE.xlsx` for the user to approve;
   **delete the superseded `vN-1`** files; **bump the `SAMPLE` version per
   iteration**.

### Route-1 approved baseline — never change silently

The per-route format is locked to the approved **Route-1** sample:

```
299 both / 18 / 69 / 221 diff rows / 969 diff cells
```

**969** is the current approved figure (was **971** before the v0.11.0 TSN
totals-block fix removed Route-1's 2 leak-caused Description false positives).
(The `comparison-verification-flow` memory claims project-guide.md "still says 971 and
is stale", but the current project-guide.md already reads 969 — the memory note is the
stale one.)

### Correctness/re-bless harness (`%TEMP%\tsmis_regress\`)

`compare_core.py` is **correctness-locked** — any formula/semantic change must be
proved cell-for-cell. Correct historical cells stay identical; every deliberate corrected
cell/count must be enumerated and independently justified before the baseline is re-blessed
(the v0.10.0 extraction was accepted because **756,892 cell positions** matched exactly across
4 workbooks). The harness scripts (`make_minis.py` /
`gen_outputs.py before|after` / `diff_outputs.py` / `test_env_compare.py` /
`com_verify.ps1`) live **outside the repo** at `%TEMP%\tsmis_regress\` (regenerate
`before/` from a pre-change checkout if the folder is gone). **The full harness
table, the regression-lock contract, and `compare_core` internals are owned by
[comparison-engine.md](comparison-engine.md) §2** — that is the canonical home; this
section is just the verification-ladder entry pointing to it.

### Excel is installed → use COM for empirical behavior

Excel is on the dev PC, so COM automation works
(`New-Object -ComObject Excel.Application`) for empirical tests — used to prove,
e.g., that whole-row `57:57` link targets don't scroll right while bounded ranges
do, and to F9-recalc the formulas flavor so every SELF-CHECK reads OK. This is
the **only** way to verify formula/HYPERLINK behavior (see gotchas below).

## Per-report flawless-audit recipe (v0.17.0 standard)

The bar for the v0.17.0 effort (a full audit + rethink + perfection of **every**
consolidator/comparator, existing and new) is **flawless, cell-for-cell, proven ≥3
independent ways**. Run this recipe for each report's consolidator + vs-TSN comparator
before it is marked done; record the result + the report's approved counts in
[tsn-parsers.md](tsn-parsers.md).

1. **Reconcile both raw files by hand FIRST.** Open the TSN and the TSMIS file and agree
   the key column(s), row identity, and normalization rules **before** writing the loader —
   the `CompareSchema` comes from the data, not a guess.
2. **Assert the wiring** in a `check_compare_<report>_tsn.py` / `check_consolidate_<report>.py`:
   the `CompareSchema` key field + side names, the `COMPARE_REPORTS` row (`group="tsn"`),
   `_CONSOLIDATOR_BY_SUBDIR`, and the `day_matrix._day_rows()` `supported` flip + `build_day_cell`
   dispatch.
3. **Synthetic key-collapse test** — plant a mid-list insert; prove the key field collapses
   the spurious diffs to the real rows (the `check_compare_ramp_detail.py` pattern).
4. **End-to-end** — drive `compare()` / `compare_folders` to a VALUES workbook in `%TEMP%`,
   read it back with openpyxl, assert the diff/one-sided counts and a known diff cell.
5. **Throwaway `%TEMP%` verifier vs RAW ground truth** — regenerate the consolidated +
   comparison from the raw files and check **every cell** against an **independent
   from-scratch recompute that does NOT import the engine** (the v0.9.0 loop).
6. **COM recalc** the live-formulas flavor (F9): every SELF-CHECK row reads OK and the
   formulas flavor equals the values flavor.
7. **Adversarial refutation** — a separate agent/method tries to **refute** the counts
   against the raw source; **verify against the actual PDF/XLSX, don't relay an agent's
   claim** (the ramp-audit gotcha below). A real source inconsistency stays flagged RED.
8. **Lock it** — record the approved counts as that report's canary in tsn-parsers.md, add
   the new `build/check_*.py` for automatic discovery by `build/run_checks.py`, and for any
   `compare_core` change confirm **Route-1 = 969** unless the approved policy deliberately
   changes it; in that case enumerate every changed cell and re-bind the canary evidence.

`compare_core` stays **correctness-locked** — touching formula/label/state semantics needs the
independent oracle, before/after workbook harness, and installed-Excel tier. Use an opt-in
`CompareSchema` field for report-specific behavior; fix shared defects in the shared engine.

## Three-day workbooks: the raw-file check (v0.52.0)

A three-day workbook's own sheets agree with each other by construction, so they
cannot say whether it tells the truth about the files. Before one is delivered, run
`tools/three_day_check.py` on it with the three days' per-route export folders. It
shares no code with the comparison: it reads the raw files with openpyxl, keys each
row by route, county, postmile prefix, postmile and roadbed, and requires that every
raw row of each day is in the workbook's grid exactly once with its values unaltered,
that a location on one row a day is one grid record, that the Summary's classes,
counts and each pair of days re-derive from the grid's values, and that the Routes
sheet, the grid's tallies and both lists match the grid. Any `FAIL` blocks the
delivery. `--spot N` prints N random changed cells with each day's
file, Excel row and raw cell for a person to read. The other half of the evidence is
in-app and automatic: each pair of days in the Summary is the two-day comparison's own
count ([comparison-engine.md](comparison-engine.md) §9p), which `check_three_day.py`
holds on random data and which the 2026-11-09 run held on all three real reports.

**The live-formulas copy (v0.52.1)** is held against the values workbook, which the
raw-file check above has already held against the files. Run
`tools/three_day_formulas_check.py <values workbook>` on a PC with Excel: it opens the
copy beside the workbook, recalculates it, and requires every cell of the six shared
sheets to equal the values workbook's and every check line at the foot of the Summary
to read OK. `check_three_day_formulas.py` does the same on synthetic data wherever
Excel is installed (it says so and skips that part where it is not), and also changes
a value in Excel and requires the recalculated copy to equal a fresh comparison of
the changed data.

## Clean Road builds: the raw-layer check (v0.51.1)

The "ArcGIS" side of a Reports vs ArcGIS comparison is the app's reconstruction of
the file from the layers, so the golden checks (synthetic layers) and the vs-TSN
canary cannot tell a misplaced span from a real difference. Before a Clean Road
comparison workbook is delivered, run `tools/clean_road_layer_check.py` against the
library it was built from: `workbook` judges every flagged cell by a direct read of
the raw layer (false = the layer says what TSMIS says, so the build was wrong), `file`
judges a whole export or build, and `spot` prints random differing and agreeing cells
beside the raw layer rows and the raw per-route export row for a person to read. A
false-difference share above a few percent, or a build that differs from its own
layers on more than a fraction of a percent of judged cells, blocks the delivery. The
three-way's "ArcGIS differs" count is the in-app signal of the same thing and is a
release blocker above the explained residual ([comparison-engine.md](comparison-engine.md)
§9o). The check judges every span-layer column on every paired row, the other
roadbed's columns on an independent R or L row included (the site reads them off the
other side's layer; TSN blanks them): nothing is skipped as a convention, because its
first version skipped exactly that class and hid about 8,000 false cells a day. On
2026-11-03 the check found that 54% of the delivered 2026-10-22 Highway differences
were the build's own, before that class was counted; the v0.51.1 build differed from
its layers on 0.03% (458 cells), the v0.51.2 build on 2 cells of 1.46 million.

## `#mock` GUI preview (verify `scripts/ui/` without the app)

Verify `scripts/ui/` changes without launching the real app, via a preview HTTP
server. The pywebview traps + the GUI threading model are owned by [gui.md](gui.md).

**To look at every screen at once, run `python tools/ui_walk.py <out_dir>
[width height [dark|light]]`** (2026-11-13). It walks the same `#mock` in a
headless browser — every tab and sub-tab, each matrix with columns added, the
options corners scrolled, Remove all / Add all, one confirm dialog — writes a
PNG per view and prints what overflows: a container that scrolls sideways, text
cut without an ellipsis, text running past the window. It needs no preview
server and no visible window, and it found eleven layout defects the first time
it ran, none of which a check had caught. 1164×741 is the default window's page
area and 910×512 a 1366×768 work PC at 150% DPI; run both, in both themes. The
mock shows layout, not the app: [gui.md](gui.md) ("What a first-time user
needed") has the two ways to drive the REAL window and the real bridge, and
`build/check_shipped_readmes.py` holds the text files that ship beside the exe
to what the window shows.

- **Mock server:** from the repository root, run
  `python -m http.server 8765 --bind 127.0.0.1 --directory scripts/ui`, then open
  `http://127.0.0.1:8765/index.html#mock` in an available browser. Use the project's
  Python interpreter if `python` does not resolve to it. The `#mock` hash enables
  the built-in mock API; without it the page waits for the real pywebview bridge.
  Keep mock mode explicit so the packaged app cannot silently display fake exports.
  An editor's local preview launcher is optional.
- **Bare `S`, not `window.S`:** app state is `const S` at module scope and does
  NOT attach to `window`. In a browser-console evaluation, reference **`S.st` / `S.init`**
  directly — `window.S` is always `undefined` (false-negative "not booted").
- **If screenshots stall:** inspect DOM state, classes, computed styles, and
  geometry with the browser's available inspection tools. Record which visual
  checks could not be completed; a screenshot-tool failure is not an app failure.
- **Headless viewport and transitions:** set an explicit viewport before
  checking responsive layouts. Some headless renderers do not advance CSS
  transitions; disable transitions temporarily in the inspected page to check
  final computed values, and check actual motion in the real WebView2 window.
- **Cache / stale page:** the browser caches `app.js` **and `app.css`**; a
  `?cb=`/`#mock` cache-bust on the URL only reloads `index.html`, not the linked
  stylesheet — after a CSS edit, force-refresh it too:
  `var l=document.querySelector('link[rel=stylesheet]'); l.href=l.href.split('?')[0]+'?cb='+Date.now()`.
  If the server died/restarted the page can stay on OLD `app.js` (reloads silently
  fail while down); confirm fresh code with `typeof <a-newly-added-fn> !== 'undefined'`,
  else navigate cache-busted:
  `location.replace('/index.html?v='+Math.floor(performance.now())+'#mock')`.
  `Date.now()` / `Math.random()` are fine in a browser-console evaluation (they execute in the inspected page).
- **Async confirms:** clicking `#btnStartExport` shows the "No saved login"
  confirm asynchronously — click Start, then in a **separate** eval click the
  "Start anyway" button, then check `S.st.task`. A single combined eval finds no
  modal yet.

## Where the real test data + the TSMIS website-source live

**LOCAL ONLY — under `C:\Users\Yunus\Downloads\TSMIS\...` on the dev PC.** Never
commit, copy into the repo, or push any of it.

- Read `…\TSMIS\_INDEX.md` first. It is the maintained corpus map (15,890 files,
  about 5.8 GB at the 2026-07-11 inventory), including which bundle owns each locked
  canary and where older top-level names moved.
- `_INDEX.md` routes to the oracle; it is not itself identity proof. Hash/bind only the
  exact selected canary inputs and record those identities with the run. The durable
  readiness/binding ledger is
  [planning/comparison-perfection/comparison-canary-bindings.md](planning/comparison-perfection/comparison-canary-bindings.md).
- `ground-truth\inputs\` holds the direct real comparison pairs above.
  `ground-truth\All Reports 6.19\` is the locked statewide engine re-proof set;
  `ground-truth\All Reports 7.9\` is the freshest complete both-format field set.
  The dedicated Highway Detail 7.7, Intersection Detail 7.8, HSL 7.8/7.9, and Ramp
  Detail TSN-print bundles own their parser/triangle/evidence canaries.
- `report-samples\` contains curated parser spot-check sets. `comparison-outputs\`
  contains historical workbooks and may explain an old investigation, but is never the
  source for a new expected count. `_scratch\` is explicitly disposable and must never
  be treated as ground truth.
- `evidence-bundles\` contains work-PC diagnostics. It can prove field behavior but
  does not replace the owning raw source pair for a semantic re-bless.
- The **TSMIS website source** (the live page's HTML/JS) is **Caltrans-internal**
  under `site-captures\`. It is the **ground truth** for selectors, dropdown labels,
  print/export functions, and the page's `CONFIG` (env/src). When prose disagrees with
  code about a selector or label, the website source decides — but it must **never** be
  committed, copied into the repo, or pushed. The fake-site fixtures in
  `build/fake_site/` are *authored synthetic reconstructions* that carry only the
  class names / element types / marker text the predicates depend on, precisely so
  the real source never enters the repo.

## Live-export verification is owed (on the work PC)

The dev/personal PC **cannot reach the TSMIS intranet host**, so live-site
verification only happens on the locked-down Caltrans **work PC**. A live export
against TSMIS is the only proof the engine works end to end, and several releases
carry it as **owed** work (e.g. v0.10.0/0.10.1 shipped 2026-06-12 with work-PC
live checks pending).

**As of 2026-08-20 that debt is seventeen releases deep**: everything since
v0.32.0 is offline-verified only. The maintained checklist — what to run, and what
each release since added to it — is **[roadmap.md](roadmap.md) B1**; the method
(the credential-safe `--collect-evidence` kit, the manual fallback, the per-item
acceptance form) is [work-pc-validation.md](work-pc-validation.md), whose own
version numbers are historical. **This is the top open item on the project and
only the owner can close it.**

Likewise the managed-PC security controls (Defender / DLP / corporate proxy /
managed Edge) exist on **neither** the personal dev PC nor any cloud runner, so
IT/DLP/endpoint behavior can only be **reasoned about from code, never
empirically tested** off the work PC. The work-PC constraints (no PowerShell /
cmd / admin; unsigned-exe-from-user-folder only) are owned by
[it-and-security.md](it-and-security.md).

## Diagnosing field reports — which machine?

Before diagnosing any "couldn't update" / "it failed" report:

- **It is almost always the WORK PC install, not the dev machine.** Stale copies
  of the app exist locally (e.g. an old one in Downloads); diagnosing those wastes
  a round-trip and annoys the user. **Establish which machine/install the report
  concerns first** — ask, or check whether the local evidence even matches the
  symptoms (version/dates). (Historical miss: 2026-06-12, an ancient local install
  was wrongly blamed; the real failure was the PowerShell-blocked work PC.)
- **Chat file attachments fail silently.** When the user says "I attached X" and
  nothing is visible, **say so immediately** and ask for a re-send or paste —
  don't search the filesystem for it.

## Gotchas that waste time

- **openpyxl reads HYPERLINK cells as blank.** A naive Python/openpyxl reader
  sees the `<side> Row` HYPERLINK columns (and any `=HYPERLINK(...)`-backed cell)
  as blank, because Excel caches no numeric result for `HYPERLINK`. They are
  **correct in real Excel** (COM-verified). **Do NOT flag them as broken** —
  verify in real Excel / COM.
- **Verify agent claims against ground truth — don't relay them.** In the
  2026-06-16 ramp audit, a workflow agent claimed `parse_pdf` "undercounts
  ramp-types" on 9 dense routes; a deeper check **refuted it** (cross-checked
  against an independent geometric word-position extraction across all 378 PDFs ×
  14 ramp types = 5,292 values → **0 mismatches**; exact match to raw page-2
  text). The real shortfall was a **TSMIS source-data inconsistency** (the PDF's
  own Ramp Types breakdown sums short of its stated Total), correctly flagged RED
  by `_audit_ok` — fudging it green would HIDE a real source issue. Always verify
  an agent's claim against the **actual ground-truth PDF/source**, not the agent's
  summary.
- **Verify numbers ≥3 independent ways for an audit you'll "take as fact".** The
  high-confidence method in the ramp audit: an independent from-scratch recompute
  (NOT importing the engine) + Excel COM self-check/parity recalc + v0.11.0
  regeneration + an adversarial refutation agent + the workbooks' own literals —
  all agreed.
- **Checks must be HERMETIC — sandbox every canonical root a fixture touches.**
  `tsn_source`/the matrix snapshots consult the CANONICAL TSN library as well as
  the staged dest; two checks (`check_day_matrix`, `check_matrix_tsn`) overrode
  `OUTPUT_ROOT` but not `paths.TSN_LIBRARY_ROOT`, so they passed on CI (empty
  library) and on any dev PC — until v0.24.0 staged the Highway Log district
  prints into the real `tsn_library/highway_log/raw/` (they're the HL evidence
  source) and both checks' staged "consolidated" fixtures started reading as
  "pdfs". A check that reads ANY live app root is machine-state-dependent; fix
  the CHECK (sandbox + restore in `finally`), don't unstage the data.

## Release-branch / tag pitfall

Don't name a release branch after the tag — the v0.9.0 branch+tag collided on
push. If it happens, push tags as `refs/tags/<tag>`.

## See also

- [comparison-engine.md](comparison-engine.md) — the compare_core regression-lock
  contract + engine internals the compare checks guard.
- [build-and-release.md](build-and-release.md) — CI mechanics, the release gate,
  updater swap/SHA/revert.
- [gui.md](gui.md) — the pywebview traps + GUI threading/queue model behind the
  `#mock` preview.
- [it-and-security.md](it-and-security.md) — work-PC constraints (no PowerShell /
  cmd / admin), DLP, managed Edge.
- [highway_log/columns.md](highway_log/columns.md),
  [highway_log/pdf-and-tsn-parsing.md](highway_log/pdf-and-tsn-parsing.md),
  [highway_log/comparison-study.md](highway_log/comparison-study.md) — the
  Highway Log specifics the parser/column/ditto checks lock.
