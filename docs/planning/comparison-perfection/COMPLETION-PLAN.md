# Comparison-perfection — plan to completion

**The audit closed all 246 findings.** The last resolution was CMP-AUD-246 on
2026-09-02, recorded in the [findings ledger](comparison-audit-findings.md).
The timeline and phase chart below preserve the project's history.
Use [comparison coverage](../../comparison-coverage.md) for current capabilities
and remaining code, and [the roadmap](../../roadmap.md) for acceptance work.
The [archive](archive/README.md) and [references](#reference) retain the evidence.

---

## 1. YOU ARE HERE

_Updated 2026-07-22._

```
Phase:  0 ── 1 ── 2 ── 3 ── 4 ── 5 ── 6 ── 7 ── 8 ── 9 ── 10
        ✅   ✅   ✅   🔨   ⬜   🟨   🟨   ⬜   🟨   ⬜   ⬜
        └───── done ─────┘  └── you are here ──┘        └ release ┘
        ✅ done   🔨 in progress   🟨 code built, proof incomplete   ⬜ not started
```

| | |
|---|---|
| **Branch** | `comparison-perfection` — **MERGED INTO `main` 2026-07-22** (fast-forward; main had zero unique commits, so `main` now IS the completion state and the `v0.28.0` tag is reachable from it). The project is CLOSED OUT; future work branches from `main`. |
| **Owner dashboard** | Live completion Artifact: https://claude.ai/code/artifact/5a8dc468-16cb-4231-a8e2-e5102b102ef4 · source **[completion-dashboard.html](completion-dashboard.html)** (committed here so it survives compaction). **Refresh it IN PLACE as part of every finding's wrap-up** (edit that file, re-publish with `url=` the link above — never mint a new one): bump the closed count / % + the segmented bar, flip a bucket's status when it completes, add the finding to "Shipped this session", update the footer HEAD/gate. This is a standing step in the per-finding workflow (see the RESUME block's method line). |
| **Gate** | **152/152** full-suite checks (Python + JS) + ruff(scripts) + byte-compile green; **identity gate 11 green / 0 known-red** (CMP-AUD-045 fully promoted) |
| **Audit floor** | Stage 6 (raw→normalized) **7/7**; Stage 8 base (TSMIS-vs-TSN) **7/7** — all seven witnesses hash-verified on disk |
| **Findings** | **243 total · 239 CLOSED (Resolved/Remediated) · 4 open** (98% closed; S0 closed 193 + 242, **M-A closed the whole DUR cluster 80 · 85 · 89 · 115 · 187**, **M-B closed the evidence spine 108 · 208 · 209**, **M-C closed the evidence completion batch 98 · 106 · 109 · 210**). **2026-08-17 (v0.37.0), on the vendor's HD release:** 192 RESOLVED, **243 opened AND resolved** (HD-PDF single-record-page data loss), 045's HD-Excel county question ANSWERED (no county column — now an owner decision, not a vendor wait). **The 4 open: 133 · 142 · 186 · 045-HD** — no longer deferred; actionable against trustworthy data. ~~HL-county~~ was never vendor-blocked (resolved 2026-07-16/17). |
| **Next action** | **See the ▶ RESUME HERE block below — it is the ONLY live next-action surface.** (The dated per-batch resolution notes that used to live in this cell are recorded where they belong: each finding's ledger entry, the dated resume blocks below, and git history. Keeping a second prose copy here is what caused the stale-directive incidents.) |

## Marathon roadmap to completion (2026-07-18)

Buckets **A · B · C · D are COMPLETE; M6, M7 and M8 (bucket E) are COMPLETE; M9 is 5/6**
(035/040/075 closed, and M-A closed 085 + 115 on 2026-07-22 — only **098** remains, and it
belongs to the EV-10 evidence spine). The remaining open findings carve into these
marathon-sized chunks (M6–M13). Confirm each finding's detail + tractability at the marathon's
start; **census-first + full old-vs-new proof on anything that touches real matrix/comparison
data** (the HD-053 lesson: identical counts can still hide moved content). Pick a marathon, close
its findings back-to-back, then update this roadmap.

| Marathon | Theme | Findings | Notes |
|---|---|---|---|
| ~~**M6**~~ ✅ | Matrix artifact identity & freshness (bucket E) | ~~081 082 084 088 100~~ (080 089 Phase-5/7-deferred) | **DONE 2026-07-18 — 5 closed + 2 deferred.** Matrix cache miss changed source/output, stale formula twins, auth drops queued work. |
| ~~**M7**~~ ✅ | Day / matrix state machine (bucket E) | ~~091 092 093 094 095 096 097 099~~ | **DONE 2026-07-18 — all 8 closed** (91eaee1 / 1400516 / b0add06 / b107c32). Day discovery / date-crossing / source-scoping / rebuild-filter honesty. |
| ~~**M8**~~ ✅ | Compare / matrix GUI dispatch (bucket E) | ~~007 010 016 079 101 102 103 104~~ | **DONE 2026-07-18 — all 8 closed** (ac63f10 / 2b1e516 / 86c8e76), CI-green. Open-comparisons common root, set-all authoritative catalog, shared buildability predicate, canonical TSN consolidate routing, Cancel visibility, queue-capable day export, recipe-bound classic inputs, validation coverage pin. |
| **M9** ◑ | Completion / partial-artifact policy + transaction (bucket E) | ~~035 040 075~~ · 085 098 115 | **PARTIAL 2026-07-18 — 3 closed (035 040 075), 3 DEFERRED.** 035 direct-builder post-`os.replace` recheck; 040 folder run-root/subfolder aliasing; 075 closed-by-082. **DEFERRED:** 115 (deep commit-schema gate on the correctness-locked path — read half already fixed; needs exhaustive per-comparator census), 098 (evidence-gate half = Stage-10), 085 (owner-gated last-complete/latest-attempt policy + Phase-5/7 durable overlay — with 089). |
| ~~**BIG-1**~~ ◑ | **Evidence arc — bucket F. DONE to the tractable line: 107/110/112 ✅ + 106/109 partial + the layout feature (2026-07-18/19).** The remainder is EV-10 below. | ~~106~~ ~~107~~ ~~109~~ ~~110~~ ~~112~~ + 108 · 208 209 210 · 098 | 107 (compared_cell equality), 110 (queued-evidence identity), 112 (parse↔render byte digest) CLOSED; 106 (retire-stale-on-clean) + 109 (workbook+images one set) PARTIAL. What's left is the Stage-10 published-cell spine → **EV-10**. |
| ~~**EV-10**~~ ✅ | **Evidence — Stage-10 published-cell rebuild + transaction completion — COMPLETE** | ~~108~~ ~~208~~ ~~209~~ ~~210~~ ~~098~~ ~~106~~ ~~109~~ | **SPINE DONE 2026-07-22 (M-B, `1cf791b` + `fe25f4e`)**: evidence drives off the PUBLISHED comparison — `published_comparison.py` decodes and authenticates the committed workbook's own per-cell E/D/N/U masks, anchored Status/Diffs and opaque row tokens; `enumerate_diffs` is demoted to a PROPOSER and the published cell decides whether an image may be rendered (**208**); an exhaustive hash-bound **Ledger** sheet ships before any sample is drawn (**209**); duplicate-only differences are a named per-column miss, never a false zero (**108**). **COMPLETED 2026-07-22 (M-C, `d124a50` + `e1f4a8e` + `1aa6c9b`)**: `evidence_manifest.py` records every terminal state including the no-artifact ones and reads back with no in-memory state (**106**); publication is two-phase quarantine-and-promote, so a committed workbook is withdrawable and the canonical pair is never a new workbook beside old images (**109**); the candidate sources are copied into a private snapshot and the COPIES digested, closing the A→B→A window a start/end digest cannot see (**098**); each side is evidenced from the source that side was read from, and the PDF-vs-Excel self check is illustrated (**210**). Acceptance: the independent stdlib oracle agrees cell-for-cell at gate scale; statewide HSL recomputation gave 342,432 cell states / 0 disagreements; and three real-corpus legs ran through the shipped `generate()` with 0 misses (HL 30/30 columns, HSL-Excel 2/2, HSL PDF-vs-Excel 3/3), the vs-TSN ledger digests unchanged. **Left open by design:** the per-cell on-demand camera stays TSN-only (a convenience gap — a self comparison gets evidence when built with the toggle on). NOT claimed: the loaders' per-field projections vs the raw PDFs (the separately-tracked direct-source acceptance).
| ~~**NORM**~~ ✅ | **Source normalization fidelity — bucket G — ACTIONABLE SIDE COMPLETE 2026-07-22** | ~~042~~ ~~138~~ ~~144~~ ~~145~~ ~~193~~ · HD-deferred (⛔ pre-release): 133◑ 142 186 | HD normalizer drops/rounds source data: PS equation markers (042), source identity/print/RU (133), exact-decimal Length through binary64 rounding (138), two PDF snapshot dates (142), **multi-baseline line-two truncation = the HD analogue of the shipped ID-056 (186)**. IS: irreversibly folds six authoritative CONTROL categories (144), drops the TSN PDF's erroneous raw CONTROL **F** label (145). HSL: stale cross-bundle residual (193). **Source-first + HIGH correctness risk** — prove raw→normalized record/field conservation, re-prove comparison cells, re-bless with exact evidence. **HD is provisional** (vendor-approval caveat — see the vendor-blocked row). **Most tractable of the three (the source-conservation pattern is well-trodden from ID-056) — good candidate to do FIRST.** |
| ~~**DUR**~~ ✅ | **Phase-5/7 durability & policy — CLOSED 2026-07-22 by marathon M-A** (`233e294` + `671dfaf`, both CI-green) | ~~080 085 089 115 187~~ | **DONE — all five.** 085 last-complete publication (divert-then-promote; a partial refresh keeps last-good, publishes an unpromoted attempt beside it, and REFUSES so the stale complete generation is never diffed against current inputs) + 089 durable per-cell attempt overlay with honest attempted/succeeded/failed/cancelled/partial counts and a grid marker that never erases the prior result + 080 v2 CONTENT fingerprint with a Windows-ChangeTime-validated digest memo (statewide: cold 1.53 s, warm 0.27 s — parity with the v1 stat walk, plus a racy-window rule so a same-clock-tick rewrite can never hide) and content-keyed evidence parse caches + 115 the versioned comparison-artifact schema at the commit boundary, whose rejection domain is provably a subset of the already-unreadable domain (census: 119 real production comparison commits accepted, 0 false rejections) + 187 indexed oracle grouping proved equivalent over every fixture class (40,000 rows in 0.34 s). Four new gate checks: `check_last_complete`, `check_content_identity`, `check_comparison_artifact_schema`, `check_oracle_grouping`. Gate **148/148**. |

| ~~**PATH**~~ ✅ | **MAX_PATH — RESOLVED 2026-07-22 (rides the completion release)** | ~~242~~ | **Chunk basenames 167→71 chars** (16-hex name abbreviations; manifests keep + verify the FULL digests); legacy full-hex names stay readable in manifest validation, fingerprint exclusion, and reclamation. **Two UNCONDITIONAL gates** now in `check_comparison_path_limits` — field-depth arithmetic (was 270>260, now 174) and a real publication with the OS shimmed to refuse ≥260 — both red on the old code for exactly the field failure, green now; neither can be skipped by a long-path-aware dev box. Real-corpus: a legacy-named real HSL publication reads trusted under the new code (5,589/16,154 intact), and the shipped path over the real 126-route RD corpus publishes 71-char names canary-EXACT (843/202). Per the owner's 2026-07-22 policy the fix ships with the completion release (no interim tags); CHANGELOG section sits under "Unreleased". Full detail: CMP-AUD-242. |

> **⚠ THE LEDGER'S PER-ENTRY `Status:` LINE IS THE SOURCE OF TRUTH — not this table, and not
> even the ledger's own index table.** 144, 145, 241 and 061 were listed here as open long after
> they were resolved (2026-07-14/17/18); on 2026-07-22 the ledger's INDEX table itself was caught
> stale (042/138/144/145 still "Verified" after their entries said Resolved; 242 missing) and was
> reconciled. When a finding closes, update its entry Status line AND its index-table row AND this
> roadmap together. Full-parse-verified count 2026-07-22 (post-S0, post-M-A, post-M-B, post-M-C):
> **5 open** — ALL of them HD-pre-release-deferred: 133/142/186/192 + 045-HD.
> **Updated 2026-08-17 (v0.37.0), on the vendor's HD release: 4 open** — 133/142/186 +
> 045-HD, no longer deferred; ~~192~~ resolved by the same-build delivery and
> ~~243~~ opened+closed (HD-PDF single-record-page data loss).
> **Updated 2026-09-02: 0 open — 246 of 246 CLOSED.** ~~246~~ (the Highway Sequence
> Excel-vs-TSN equate seat, roadmap E10: the export seats the `E` on the realignment
> record where TSN puts it on the target, so both rows of ~220 relations went one-sided;
> bound 7.9 pair 57,072 → 57,518 paired, 0 pairs lost) was found from an owner question
> and closed on discovery.
> **Updated 2026-08-20: 0 open — 245 of 245 CLOSED.** ~~244~~ (v0.38.2, the HD ditto
> convention) and ~~245~~ (v0.39.1, the ArcGIS HF-01 marker) were found after this plan
> was written and closed on discovery.
> **Updated 2026-08-18 (v0.38.0): 0 open — 243 of 243 CLOSED.** ~~186~~ + ~~053~~
> (the logical line 2 stays OPEN and merges every following baseline; statewide
> PDF-vs-Excel is now 51,327/51,327 identical, 0 differing cells, and HD-PDF
> consolidation returns COMPLETE), ~~133~~ + ~~142~~ (the v4 HD library's 15-column
> sidecar conserves the Report View DCR + ADT block and every source-only raw column;
> the two printed snapshot dates ride the marker sheet as validated provenance), and
> ~~045~~ (OWNER DECISION: the Excel and PDF editions stay SEPARATE sources, so
> HD-Excel pairs county-blind by decision with the exposure measured and disclosed).
> ~~193~~ and ~~242~~ closed in S0; ~~080/085/089/115/187~~ in M-A; ~~108/208/209~~ in M-B;
> ~~098/106/109/210~~ in M-C.

> ### ✅ HIGHWAY DETAIL PRE-RELEASE FREEZE — LIFTED 2026-08-17
>
> **The vendor RELEASED Highway Detail (and Highway Summary) on 2026-08-17.** The
> delivery — `ground-truth/HD + HS Release 8.17/`, 252 routes × Excel + PDF + the HS
> Excel, one same-build pull — is the trigger the freeze named, so the ⛔ block below
> it is retired. (Kept for context: from 2026-07-21 the report was frozen because the
> vendor had ACCIDENTALLY enabled its exports and then re-greyed them; every HD
> artifact from that window was a snapshot of an unfinished report.)
>
> **What the release settled:**
> - **The schema did NOT change.** The released Excel export carries the SAME 34
>   columns the app already read — one header across all 252 routes, 0 deviations,
>   51,327 statewide rows. So the freeze was about data TRUST, not format, and the
>   existing HD parser/normalizer/comparators were built against a correct layout.
> - **CMP-AUD-192 is RESOLVED** — the cross-build skew it describes cannot arise in a
>   single same-build pull; route 005 converts 3,472 PDF rows against 3,472 Excel rows.
> - **045's HD-Excel county question is ANSWERED: the released Excel export has NO
>   county column.** This is no longer a vendor wait — it is an **owner decision**:
>   accept HD-Excel pairing without county as a disclosed weakness, or source county
>   from the HD PDF page banner (`08 INY 127`) or the TSN District/County sidecars.
>   Still never infer it.
> - **CMP-AUD-243 (new, found on the released data and FIXED in v0.37.0)** — HD (PDF)
>   silently lost the record on every single-record page (13 pages / 12 routes; the
>   PDF workbook was 51,314 rows against Excel's 51,327).
>
> **All of it is now CLOSED (v0.38.0, 2026-08-18).** **186 + 053** — census-first (the
> statewide continuation histogram is `{0: 51326, 2: 1}`), the converter keeps a logical
> line 2 OPEN and merges every following baseline until the next proved line 1, a DCR
> boundary, or the document end; 251 of 252 routes byte-identical, route 395
> `R000.000E` gains its full Description + all 23 attributes, the statewide
> PDF-vs-Excel self-check reads **51,327/51,327 identical, 0 differing cells**, and
> HD-PDF consolidation returns COMPLETE. **133 + 142** — the HD normalized library is
> v4: a 15-column sidecar conserves the Report View's DCR + five-value ADT block (which
> every library-sourced comparison used to blank) plus the source-only
> surrogate/order/change-flag columns, and the extract's two printed snapshot dates
> ride the marker sheet as validated extract-level provenance. **045-HD** — OWNER
> DECISION: the Excel and PDF editions stay SEPARATE sources.
>
> **Net effect on NORM: the bucket is COMPLETE.**

**Vendor-blocked / next-statewide-batch — NOT a marathon.** **045** (HD-Excel county — the
report-family integration leg still red) and **192** (HD route-005 stale 7.7 Excel beside a newer
PDF). ~~HL raw county~~ is **NOT blocked and never was a vendor question** — resolved 2026-07-16 by
census and SHIPPED 2026-07-17 with 045-HL: the TSMIS Highway Log export has **no county column**
(only numeric "Cnty Odom"), so county cannot be a two-sided key; identity is (Route, canonical
Location) + occurrence pairing under the source-identity objective, with district/county retained
as TSN-side sidecar CLAIMS. **Never infer the two that remain** — they need the vendor/site answer or a fresh source
pull; fold them into the next-batch re-verify (with the `evidence_highway_detail.py` doc-median
follow-up). (**054** accept-amber is RESOLVED 2026-07-18 — owner accepts the HD-PDF PARTIAL; still
re-check on the next statewide HD batch.)

**Not a marathon — misc / owed (do anytime).**
- **187** — the independent oracle builds statewide key order quadratically (bucket H, **non-product
  audit instrument**, perf only). No product impact.
- **Owed small:** **061** evidence-locator per-page polling; **054** line-2-band recovery for
  `evidence_highway_detail.py` (17 fallback pages share the old doc-median → mis-aligned images).

**REMAINING WORK TOTAL: 5 findings** (237/242 closed, 98%) — and every one of them is
HD-pre-release-deferred (133/142/186/192 + 045-HD). S0 (193 + 242), M-A (the whole DUR
cluster 080/085/089/115/187), M-B (the evidence spine 108/208/209) and M-C (the evidence
completion batch 098/106/109/210) are all CLOSED. Nothing open is a live false-green
today, and **no marathon remains**: what is left is the COMPLETION RELEASE and the
owner's work-PC acceptance run. The HD block resumes only when the owner delivers the
official Highway Detail exports.

> ### ▶ RESUME HERE (2026-07-22 — ALL FOUR MARATHONS CLOSED, **v0.28.0 IS CUT, AND THE BRANCH IS MERGED TO `main`** — the project is CLOSED OUT)
>
> **Every owned finding is closed. 237 of 242 (98%).** The 5 still open are ALL the
> ⛔ HD pre-release block (133 · 142 · 186 · 192 + 045-HD) and they reopen only when
> the owner delivers the official Highway Detail exports. **Never infer an HD answer.**
>
> **M-C IS DONE (2026-07-22)** — the evidence completion batch, three commits, all
> CI-green, gate **152/152**, ruff clean. Four findings, two defects:
> - **098 · 106 · 109 — the evidence set is now ONE generation, recorded durably.**
>   `scripts/evidence_manifest.py` binds the comparison generation (the workbook's
>   CONTENT digest + the published ledger digest), the exact READ SET, and a digest for
>   every published member. **109**: every canonical member is quarantined before
>   anything replaces it, so the workbook commit is undoable — when the image folder
>   turns out to be separately locked the workbook is withdrawn and the prior generation
>   is restored whole, and the canonical pair can never be a new workbook beside old
>   images. **106**: a run that publishes nothing still records a state
>   (`no_differences` / `no_examples`), so a restart, a toggled-off rebuild (stale by
>   content, never mtime), a torn set and "evidence never ran" are all distinguishable.
>   **098**: the candidate sources are copied into a private snapshot and the COPIES
>   digested, closing the A→B→A window a start/end digest of a live file cannot see.
> - **210 — each side is evidenced from the source THAT SIDE was read from.** An
>   Excel-compared row is drawn from the workbook it was compared from (sheet, cell
>   address, neighbouring values, labelled `TSMIS (Excel)`), so a value the companion
>   print never carried is finally evidenceable instead of silently dropped. The
>   PDF-vs-Excel self check is illustrated too, through the SELF comparator's own
>   loader pair and schema.
>
> **One latent defect surfaced and was fixed**: `enumerate_diffs` walked a HARDCODED
> copy of the vs-TSN header, so under a schema carrying an extra column every field
> index past it shifted and the engine judged the wrong column. Nothing wrong was ever
> published — M-B's published-cell check refused all 766 candidates — and the vs-TSN
> ledger digests are identical before and after. Pinned red→green in the gate.
>
> Real-corpus acceptance through the SHIPPED `generate()` (2026-07-09 ssor-prod):
> HL vs TSN **30/30** columns · HSL Excel vs TSN **2/2** · HSL PDF vs Excel **3/3**,
> **0 misses** on all three, ledger digests `53f37bdd` / `e95d3718` unchanged from M-B.
>
> **THE COMPLETION RELEASE IS CUT: `v0.28.0`, tagged on `40e3835` on THIS branch**
> (owner-chosen version; `main` is far behind and has no v0.27.x/v0.28.x). Release gate
> run pre-tag: **152/152** checks, ruff(scripts) clean, byte-compile clean, and a LOCAL
> `build.ps1 -SelfTest` PASSED on the exact shipped exe — including the evidence render
> stack and every new module.
>
> **NEXT: the owner's WORK-PC acceptance run.** Nothing in this repo can substitute for
> it — the dev box cannot reach the TSMIS intranet, and the field has disagreed with a
> green suite before. What to tell them, and what to expect:
> - **Comparison counts and evidence output intentionally CHANGE vs v0.26.2/v0.27.x.**
>   Re-run both sides; never reconcile a new run against an old one.
> - **One-time migrations on first launch:** the TSN libraries rebuild once, and
>   PDF-sourced consolidated workbooks re-consolidate once (the CMP-AUD-066 marker).
> - **CMP-AUD-242 ships here**, so the short-path install workaround
>   (`C:\TSMIS\…`) is no longer needed — a normal install depth now fits MAX_PATH.
> - Force a re-consolidate of any amber Highway Log (PDF) day column after updating.
>
> **Still owed, and only the owner can unblock it:** the official Highway Detail exports.
> All 5 open findings (133 · 142 · 186 · 192 + 045-HD) wait on that delivery, and until
> it lands **no HD artifact on disk is ground truth** — never infer an HD answer.
>
> **Left open by design, and worth saying plainly:** the per-cell on-demand camera stays
> TSN-only — a self comparison gets its evidence when it is built with the Evidence-images
> toggle on, but its matrix cell offers no camera button. That is a convenience gap, not a
> correctness one. **Not claimed by any of this:** the loaders' per-field projections
> against the raw PDFs — that is the separately-tracked direct-source acceptance.
>

> ### Prior status (2026-07-22 — M-B closed the evidence spine; M-C was next)
>
> **⚠ MARATHON START GATE (owner, 2026-07-22): do NOT begin a marathon unprompted — the
> owner starts each one explicitly.**
>
> **M-B IS DONE (2026-07-22).** The evidence spine closed in one run — `1cf791b` (the
> spine) and `fe25f4e` (the independent-oracle acceptance), both CI-green, gate
> **150/150**, ruff clean. Three findings, one change, because they were one defect:
> evidence decided what was true by RE-RUNNING the loaders instead of reading what the
> comparison published.
> - **208** — new `scripts/published_comparison.py` decodes a committed VALUES workbook's
>   own cells (hidden per-column `E`/`D`/`N`/`U` masks, the anchored `Status`/`Diffs`
>   contract by unique label, the opaque row token) and AUTHENTICATES them — 14 mutations
>   each produce a refusal. `visual_evidence.generate` opens the comparison it was handed;
>   `adapter.enumerate_diffs` is demoted to a PROPOSER and `_reconcile` lets the published
>   cell decide whether the image may be taken. Every rendered item names
>   `Comparison!<row> · occurrence N · state D` plus BOTH persisted source rows, resolved
>   through the row token (Comparison's hyperlinks carry no cached value — all 73,226 read
>   blank). `compare_core.published_key_text` addresses through `keys_for`'s own
>   `_row_key_token`, so the Highway Log's key normalizer can't misaddress a row.
> - **209** — `PublishedComparison.ledger()` builds the EXHAUSTIVE accounting first
>   (per column: counted differences split unique-row vs repeated-key, context, identical,
>   one-sided; plus the row universe, the per-side one-sided partition, and the duplicate
>   inventory), hash-binds it, and ships it as the evidence workbook's new **Ledger**
>   sheet. Sampling happens strictly after; an unphotographable class still gets a line.
> - **108** — `fields_with_diffs` comes from the published counts, so a duplicate-only
>   column is a NAMED miss, never "no differing columns".
>
> Red baseline reproduced first: 2 counted differences inside one duplicate group →
> the old path returned `fields_with_diffs = []`. Real corpus (HSL Excel vs normalized
> TSN, 2026-07-09 ssor-prod, 242 routes): 73,226 published rows, 5,589 counted
> differences, 16,154 one-sided, 4,618 repeated-key groups; the re-execution path saw
> 4,420 and silently dropped **1,169 (20.92%)**, all duplicate-keyed, and the ledger's
> split explains them field-for-field. Acceptance: `build/check_evidence_oracle.py` runs
> one raw corpus through the stdlib oracle AND the product and requires agreement on
> every class (with proven teeth — a downgraded `D` breaks it); statewide, the oracle
> recomputed **342,432 cell states with 0 disagreements** and all **439,356** cells
> classified. New gate checks: `check_published_comparison`, `check_evidence_oracle`.
>
> **NOT claimed by M-B** (say it plainly to the owner): the loaders' per-field
> projections against the raw PDFs. M-B verified the comparison/publication layer —
> keying, pairing, equality, context, counting, classification, accounting. Direct-source
> acceptance stays open and separately tracked.
>
> **NEXT ON "GO": M-C — evidence completion + closeout.** **210** (source-faithful Excel
> and PDF-vs-Excel evidence routes — the last two clauses of the old CLAUDE.md warning;
> its scope question goes to the owner the moment it is concrete, mid-run) + **106** (the
> durable per-comparison generation MANIFEST: no-example / toggle-off / restart) + **109**
> (the two-phase workbook+images transaction with quarantine rollback) + **098** (the
> evidence-gate read-set snapshot), then the full statewide evidence re-verify, the final
> ledger/plan/docs/dashboard reconciliation, the **completion RELEASE** (full gate +
> frozen self-test + notes + tag + CI), and the owner's work-PC checklist.
>

> ### Prior status (2026-07-22 — S0 CLOSED: 193 + 242 done)
>
> **Gate 144/144 · released v0.27.4 (no interim tags — completion release only) ·
> 225 closed / 17 open of 242 (full-parse-verified).**
>
> **S0 CLOSED (2026-07-22).** CMP-AUD-242 resolved (`a0c53fb`, CI green): chunk names
> 167→71, legacy readable, two unconditional field-depth gates red→green, RD real-corpus
> canary-exact, live-store short/legacy coexistence proven. CMP-AUD-193 resolved: the
> shipped-path final replay reproduced ALL THREE HSL legs per-column digit-exact
> (5,589 {4,894+695} · 5,001 {4,916+85} · 3,721 {549+910+1,129+1,133}, shapes exact,
> route-037 paired, five unrepresented Description claims visible); docs qualified;
> HSL-PDF-79 bound historical. Replay note for future harnesses: matrix mode ids are
> env/tsn/vs_pdf/vs_excel — `_mode_by_id` defaults unknown ids to env.
>
> **RECONCILIATION PASS DONE (owner-directed).** All 242 per-entry `Status:` lines were parsed
> and diffed against the ledger index table and this plan. The index table itself had drifted
> (042/138/144/145 stale-"Verified", 242 missing) — fixed; the drift warning above now covers it.
> The verified open set is exactly the 19 listed in the warning box above.
>
> **⛔ RELEASE POLICY (owner, 2026-07-22): NO release until comparison perfection is DONE.**
> The next release IS the completion release — it carries the CMP-AUD-242 basename fix
> (already implemented + red→green; its CHANGELOG section sits under "Unreleased") plus
> everything below. Do not cut interim tags; version.py stays 0.27.4 until then.
>
> **MARATHON SPLIT TO DONE (owner-directed COMPRESSION, 2026-07-22 — "we need this
> done by tomorrow"): THREE autonomous marathons after S0, each as long as it takes.**
> - ~~**S0**~~ ✅ **CLOSED 2026-07-22** — 193 (all three legs per-column canary-exact
>   through the shipped path) + 242 (`a0c53fb`, CI green, live-store coexistence proven).
> - ~~**M-A · THE DUR MARATHON**~~ ✅ **CLOSED 2026-07-22** (`233e294` + `671dfaf`, both CI-green, gate 148/148). Original scope, all met: 085 + 089 + 080 + 115 + 187.
>   085-core last-complete/keep-last-good publication (divert-then-promote in
>   `_consolidate_store_folder`; a partial NEVER overwrites a complete canonical) +
>   the last-complete comparison-cache rule + 089's durable per-cell last-attempt
>   overlay with honest attempted/succeeded/failed/cancelled counts + UI overlay
>   (085/089 share the attempt-record design — one change, two findings); then 080
>   durable content identity for sources + cached outputs (change-token-validated
>   manifest, stat-only memoization prohibited) + evidence parse-cache keys + the
>   one-time metadata-only→stale migration + a perf proof on a real statewide store;
>   then 115's commit-boundary versioned artifact-schema gate + the per-comparator
>   census over all 29 recipes on the real corpus; 187 (instrument perf) at the tail.
>   The four "false-green under either policy" defects are ALREADY fixed (verified in
>   code 2026-07-22), so M-A is publication core + identity + schema, not UI triage.
> - ~~**M-B · THE EVIDENCE SPINE MARATHON**~~ ✅ **CLOSED 2026-07-22** (`1cf791b` +
>   `fe25f4e`, both CI-green, gate 150/150). Original scope, all met: 208 + 108 + 209.
>   The published-comparison decoder (E/D/N/U state masks + anchored counts + opaque
>   row tokens read from the persisted generation — never a re-execution), proven on
>   HSL and applied to ALL FIVE evidence families through the shared engine, with the
>   independent stdlib oracle agreeing cell-for-cell at gate scale and statewide.
>   Duplicate-only diffs are named, not erased (108); the exhaustive hash-bound ledger
>   precedes every sample (209).
> - **M-C · EVIDENCE COMPLETION + CLOSEOUT — 210 + 106 + 109 + 098, then done.**
>   Source-faithful Excel + PDF-vs-Excel evidence routes (210 — its scope question
>   goes to the owner the moment it is concrete, mid-run), the durable per-comparison
>   evidence MANIFEST finishing 106 (no-example/toggle-off/restart), the 109
>   two-phase workbook+images transaction (quarantine rollback), the 098 evidence
>   read-set snapshot gate, full statewide evidence re-verify — then the final
>   ledger/plan/docs/dashboard reconciliation, the completion RELEASE (full gate +
>   frozen self-test + notes + tag + CI), and the owner's work-PC checklist.
>
> Target: **M-A today, M-B following immediately, M-C tomorrow → completion release
> tomorrow.** The stretch valve is 210's owner answer (M-C splits only if the answer
> expands scope). OUTSIDE the count (owner-gated, not blockers to "done"): the
> work-PC acceptance run itself (~1–2h owner time), and the ⛔ HD-deferred block
> (133/142/186/192 + 045-HD) which reopens only on the official HD delivery.
>
> **ACTIVE ORDER (owner, 2026-07-22): 193 → 242 → then as much of DUR as possible.**
> - **193 (NORM/HSL)** — its Status: "Current source correction proved; product publication,
>   permanent gate, and final replay pending." Read the full ledger entry FIRST; the owed halves
>   are product-side. Census against the real HSL corpus; drive the shipped comparison path.
> - **242 (PATH ⛔)** — shorten the payload chunk basename (persisted-format change; census the
>   pinned `{64}`-hex regexes; keep reading existing v3 payloads) + the UNCONDITIONAL deep-parent
>   budget assertion in `check_comparison_path_limits.py`. Do NOT close as "diagnosed".
> - **DUR** — 085 is DECIDED (LAST-COMPLETE). Fix the four policy-independent false-greens, then
>   089 durable attempt overlay, 080 source-fingerprint identity, 115 commit-schema census.
>
> Method stands: census-first (reconcile the count against corpus size) → red→green → real-corpus
> → full gate + ruff → push → SHA-verified CI → dashboard-in-place → ledger entry AND index table
> AND this block AND memory.
>
> ---
>
> ### Prior resume (2026-07-21 — NORM 2/8; field batch shipped through v0.27.4)
>
> **Gate 144/144 · code tip `4258416` · released v0.27.4 · ~221 closed + 21 open of 242.**
>
> **FIELD BATCH CLOSED (v0.27.1→v0.27.4, all CI-green).** The owner ran v0.27.0 on the work PC and
> filed five observations; four are fixed and the fifth (MAX_PATH) is worked around and tracked:
> - **Matrix hid every comparison** — CMP-AUD-242, the 260-char Windows path limit. **CONFIRMED FIXED
>   in the field by moving the install to a short path.** The permanent basename fix is still owed —
>   see the PATH row; it MUST ship before "done".
> - **TSN report stayed STALE after every successful rebuild** — `ConsolidateWorker` wrote a generic
>   outcome sidecar OVER the library's authoritative certificate, dropping `tsn_normalization_version`
>   + the raw manifest + both identity bindings. Fixed by a producer claim
>   (`ConsolidateResult.sidecar_published`), the same exemption comparisons already had (v0.27.4).
> - Plus: bulk "Rebuild all out of date", evidence-print status per report, the panel refresh keyed to
>   the consolidate task ending, the startup sign-in check made visible, and every fail-closed
>   publication gate + stale verdict now naming itself with its deciding values.
>
> **⚠ METHOD — THE MOST IMPORTANT LESSON OF THIS BATCH.** Three field bugs were all locally
> reproducible with data already on disk, and all three were MISSED because the test exercised a
> CLEANER path than production, went green, and green was read as proof:
> short temp dir vs the real install depth · `build_consolidated` directly vs through
> `ConsolidateWorker` (the defect was in the DRIVER) · `write_outcome` patched out vs reading the
> bytes back (asserted a decision, not the artifact). **Drive the shipped entry point, assert the
> FILE, reproduce at the real environment's shape, prefer rebuild-over-existing to first-build, and
> give every regression test teeth. A green suite that never runs the failing path is not
> information — when the field disagrees with the suite, the SUITE is wrong.**
>
> ### ▶ NORM (2026-07-21 — 2 of 8 done; next = 186, then 133/142/144/145/193)
>
> **Gate 144/144 · code tip `06f2d85` · released v0.27.2 · ~221 closed + 242 open.**
>
> **NORM IN PROGRESS (bucket G) — 2 of 8 closed, both CI-green:**
> - **CMP-AUD-138 ✅ (`d553fbd`)** — Length quantized from the EXACT decimal, never binary64.
>   Census read the raw workbook's OOXML lexicals: 60,083 LENGTH values (= corpus row count),
>   the float path wrong on exactly ONE (row 32565, `1.35E-2`, `000.013`→`000.014`), and
>   half-up/half-even agree on all 60,083 — so the mode is documented, not load-bearing.
> - **CMP-AUD-042 ✅ (`06f2d85`)** — `_normalized_row` re-ran `pm_suffix()` over the STORED PS
>   marker, parsed `E` as a postmile token and erased it → an **invented match**. Now consumes
>   the stored value; proven idempotent across every blank/E × roadbed combination.
> - Neither needed a `normalization_version` bump: both normalize at COMPARISON time, so the
>   cached library content is untouched and no user rebuild is required.
>
> ~~**NEXT: CMP-AUD-186**~~ **(SUPERSEDED same-day by the ⛔ HD pre-release ruling — 186/133/142
> deferred to the official HD delivery; see the current RESUME block.)** The rewrite notes below
> stay valid for when it resumes — it is a **parser rewrite, not a quick fix**: a continuation
> ledger held until the next proved line one / DCR boundary / document end, geometry-and-reading-order
> merging of every continuation baseline, description-overflow vs attribute-wrap discrimination,
> exactly-once word reconciliation, cross-page continuation, and partial/failed on any unexplained
> fragment — bound to the real `highway_detail_route_395.pdf` (page 4, `08 SIE 395 / R000.000E`)
> plus synthetic wraps in every line-two cell. **Give it a fresh session.** After it: 133, 142
> (these two DO touch the library → D2 `normalization_version` bump + re-bless), then IS 144/145,
> HSL 193.
>
> **METHOD WARNING (learned the hard way, 2026-07-21):** a census that reports "nothing changes"
> is the most dangerous artifact in this project. The first CMP-AUD-138 census read 1,177 values
> and reported ZERO changes because its cell regex mishandled self-closing `<c/>` elements and
> mis-attributed columns. It was caught only because 1,177 was implausible against a 60,083-row
> corpus and the finding's named row was absent. **Always reconcile a census count against the
> known corpus size before trusting a null result.**
>
> **⛔ CMP-AUD-242 (MAX_PATH) MUST SHIP BEFORE COMPARISON-PERFECTION IS CALLED DONE** — owner-directed
> 2026-07-21. v0.27.1 shipped the diagnosis only; the basename shortening is still owed. It is a
> persisted-format change (three `{64}`-hex regexes + the reclamation capture + the fallback-prefix
> parse) and `check_comparison_path_limits.py` must gain an UNCONDITIONAL deep-parent budget assertion,
> because its current >260 test is skipped on any long-path-aware dev box. **Do NOT let this close as
> "diagnosed".** Full repro + call sites: CMP-AUD-242. Owner workaround meanwhile: short install path.
>
> **v0.27.1 field batch (2026-07-21, all CI-green):** `556090c` every fail-closed publication gate names
> itself + leaf OSError/path-length logging · `eddda72` TSN "Rebuild all out of date" (first-failure
> honest) + the startup sign-in check announces itself · `b4de00f` TSN panel reports evidence prints
> (4 states) + panel refresh keys off the consolidate task ENDING, not off who started it (it only
> refreshed for the Settings button, so matrix-triggered rebuilds read STALE until restart) ·
> `f55d946` the MAX_PATH diagnosis + v0.27.1.
>
> ---
>
> ### Prior resume (2026-07-19 — BIG-1: 107/110/112 CLOSED + 106/109 PARTIAL; 108/208/209/210 = Stage-10)
>
> **Gate 136/136 + 8 JS · code tip `49e42f8` · ~219 closed (~91%).** BIG-1 is as far as it goes without
> the Stage-10 published-cell rebuild. This session's evidence work — all CI-verified:
> - **CMP-AUD-109 (`49e42f8`, CI green) — PARTIAL:** `_publish_evidence_set` commits the workbook first;
>   if it can't reach canonical (the common case — the workbook open in Excel), `_divert_images` diverts
>   the new images too, so BOTH old stay at canonical, BOTH new go to .new — never a new-wb/old-images
>   mix. + cancellation rechecked at the commit boundary + honest `status` (promoted/diverted) & actual
>   committed paths. Reuses the tested `_write_workbook`/`_swap_dir` primitives (low churn). **Residual:**
>   the images-locked-but-not-wb case still diverts images (honestly reported) — full close needs a
>   quarantine-based TWO-PHASE commit (the workbook commit isn't rollback-able yet) + manifested-gen id.
>
> **REMAINING WORK — re-carved into 3 chunks (see the roadmap table below; 22 open, 219/241 closed):**
> - **NORM (8) — source normalization fidelity, bucket G — DO FIRST** (most tractable; the source-
>   conservation proof pattern is well-trodden from ID-056). HD 042/133/138/142/186 + IS/HSL 144/145/193:
>   the normalizer drops/rounds authoritative source data. Source-first; prove raw→normalized
>   conservation, re-prove cells, re-bless. HD provisional on the vendor county answer.
> - **DUR (4) — Phase-5/7 durability & policy — needs the OWNER DECISION on 085 first** (canonical
>   artifact = last-complete or latest-attempt?). 080/085/089/115; read `comparison-phase3-decision-
>   gates.md` first. No live false-green — durability + defense-in-depth.
> - **EV-10 (7) — evidence Stage-10 published-cell rebuild — the DEEPEST, do LAST.** 108/208/209/210 +
>   the 098/106/109 residuals. Drive evidence from the PUBLISHED comparison (per-cell E/D/N/U state
>   masks + `pairing_trace` + counts) instead of re-executing the loaders, with an INDEPENDENT
>   raw-source oracle. The truth is persisted as Excel formulas/value caches → a state-mask/pairing-
>   trace decoder + the oracle = Stage-9/10, a dedicated multi-session effort, NOT a marathon slice.
>   Deliberately un-sliced (a partial reader risks a false "evidence reads the cells now" impression).
>   Detail: the `#### Disposition — 2026-07-19` note at CMP-AUD-208.
> - **Not a chunk:** 187 (non-product audit instrument, perf), 045/192 + HL-county (vendor-blocked —
>   NEVER infer), owed-small 061/054.
>
> ### ▶ (2026-07-18 — BIG-1 evidence arc: layout feature + 107 + 110 + 112 + 106(partial))
>
> **Gate 136/136 + 8 JS · ~219 closed (~91%).** BIG-1 progress — CI-verified:
> - **CMP-AUD-110 (`3b82fc1`, CI green):** `_capture_evidence_identity` freezes an on-demand evidence
>   job's targeting (baseline/day-source/dest/TSN-selections/examples/layout) at ENQUEUE;
>   `_dispatch_evidence_job` uses that frozen identity, never live settings. Test in
>   `check_matrix_ownership.evidence_identity_checks` (freeze under A, change to B, assert A).
> - **CMP-AUD-112 (`145b039`, CI green):** `generate()` digests the candidate PDFs' bytes BEFORE parse
>   (`_pdf_content_digests`) and `_ensure_pdf_content_unchanged` re-verifies before commit — catches a
>   same-size/same-mtime swap the `(dev,inode,size,mtime)` tripwire can't. Only the sampled subset.
> - **CMP-AUD-106 (`6b889f1`, CI pending→verify) — PARTIAL:** the no-differing-columns path retires the
>   now-stale prior evidence (`_retire_stale_evidence` — guarded, quarantine-then-delete). **Still open:**
>   no-example/toggle-off/restart paths + the durable per-comparison evidence manifest (with 109).
>
> **NEXT in BIG-1 — the two HARDEST remain:** **109** = evidence workbook + images as ONE transaction
> (a two-phase-commit / rollback refactor of `_write_workbook`+`_swap_dir`+`generate()`'s publish — the
> most-hardened code; quarantine the old workbook too so a failed image swap rolls BOTH back; recheck
> cancel/identity at the commit boundary; return structured promoted/diverted/preserved/failed). Then
> **108/208/209** = drive evidence from the PUBLISHED Comparison cells + pairing trace, not a
> re-execution (the CLAUDE.md-flagged HSL end-to-end gap; exhaustive locator; all source roles/flavors;
> Stage-10-coupled) — **210 own mini-plan.** Do 109 as its own focused session (commit-machinery risk).
>
> ### ▶ (2026-07-18 — earlier: layout feature + CMP-AUD-107 CLOSED)
>
> **Two clean, CI-verified units earlier this day:**
> - **Owner feature — evidence workbook layout (`f0a1d0e`, CI green):** a Settings-backed choice
>   (`get/set_evidence_layout` ∈ side-by-side / stacked / both, default side-by-side) threaded through
>   the toggle-driven + on-demand + day paths; `visual_evidence` renders ONLY the chosen layout(s) (tabs
>   AND loose PNGs) and splits the example sheets into **one tab per comparison column** (`_column_image_sheets`
>   + `_sheet_name` legal/unique Excel names; `_write_workbook(layout=…)`). New `set_evidence_layout` bridge
>   endpoint + a `<select>` on both matrix pages (mock parity, #mock-verified).
> - **CMP-AUD-107 CLOSED (`217d02f`, CI pending→verify):** every evidence adapter now enumerates via the
>   engine's own `compare_core.compared_cell` verdict. HD was the verified defect (raw `cht._s`, no Excel
>   TRIM / Med-Wid fold / context suppression); its `enumerate_diffs` uses `compared_cell` and `project()`
>   applies `_xl_trim` so an example round-trips. ID (already `_xl_trim`/empty-context) folded on
>   byte-identically; RD's parallel skip lists replaced by the live per-flavor schema (`_schema_for`). Real
>   corpus (252-route HD): NEW ⊆ OLD provably; NEW == OLD == 198,752 (latent here); shipped adapter
>   reproduces 198,752. Red→green (HG-whitespace + Med-Wid) pinned in `check_visual_evidence`.
>
> **NEXT in BIG-1 (bucket F evidence arc):** the transaction/identity findings — **112** (parse↔render byte
> snapshot), **110** (queued evidence bound to immutable comparison identity), **106** (stale evidence
> retired on clean/fail/cancel via a generation manifest) + **109** (workbook+images one transaction). Then
> the deep **108/208/209** published-cell/pairing-trace rebuild (drive evidence from the committed
> Comparison cells + exhaustive locator; 210 own mini-plan). Start with 112 — most self-contained.
>
> ### ▶ (2026-07-18 — 8th + 9th marathons: M8 COMPLETE (8/8) · M9 PARTIAL (3 closed, 3 deferred))
>
> **8TH MARATHON COMPLETE (M8 — Compare/matrix GUI dispatch): ALL 8 CLOSED (007/010/016/079/101/102/103/104),
> CI-verified (sha 86c8e76 = success), gate 136/136 + 8 JS checks, ~216 closed (~90%).** Commits:
> 101/102/103/010 (`ac63f10`) · 079/104/016 (`2b1e516`) · 007 (`86c8e76`). Per finding: **101** Open
> comparisons opens the COMMON `comparisons/` root (reaches `tsn/` too); **102** "set all" spans
> `matrix.all_row_modes` (authoritative catalog, not the hidden-filtered snapshot); **103** ONE shared
> `matrix.cell_buildable`/`cell_unbuildable_reason` gates the bulk selectors AND the explicit per-cell
> Build endpoints + queue accounting (refuses a known-missing TSN/export/baseline side); **010**
> `consolidate_matrix_tsn` routes by source ORIGIN — a canonical library source builds via the
> registered TSN builder from the library `raw/` (every PDF-backed family), a legacy `_tsn_input` drop
> keeps the back-compat path; tsn_meta advertises the real raw folder + `source_legacy`; **079** locks
> the Compare sub-tab strip while a Compare-tab comparison is live (`compareSubtabsShouldLock`); **104**
> the by-day "Export today" button is queue-based, no longer uniquely lock-disabled; **016** binds the
> classic file/Browse selections to the recipe (clear on change) + preflights existence/type in
> `start_compare`; **007** verify+pin (already drives every row via base-family TSN + passes selected
> files; positive-path pin added). Two new JS checks (cancel-visibility, input-recipe-binding).
>
> **9TH MARATHON PARTIAL (M9 — completion/partial-artifact + transaction): 3 CLOSED, 3 DEFERRED,
> gate 136/136.** Closed **035** (`b8f70df` — direct HSL/HL builders re-verify the raw source AFTER the
> os.replace; HSL red→green in check_consolidate_toctou; HL symmetric), **040** (`ddf2b57` — the FOLDER
> half: compare_env refuses a run-ROOT vs its own `<report>` SUBFOLDER / identical file-set alias;
> census 0 false-rejections on the real 7.9 pairs), **075** (`857b218` — verify+pin: the matrix twin
> residual is closed by 082's `_settle_formulas_twin`). **DEFERRED (documented in the ledger):** **115**
> — the deep comparison-workbook SCHEMA gate at the correctness-locked `commit_workbook` boundary; the
> read-path half (`read_counts` header-label lookup) is already fixed and the truth is the typed
> generation, so no false-green today, but adding the commit gate safely needs an exhaustive
> per-comparator census (a false rejection would BLOCK a valid report) — Phase-5 artifact epoch, with
> 080/089. **098** — the evidence-gate mid-generation mutation half is explicitly Stage-10 (evidence
> oracles), grouped with the M10/M11 evidence arc. **085** — owner-gated (last-complete vs
> latest-attempt policy) + a durable attempt overlay (`CLAUDE.md` assigns to Phase-5/7), with 089.
> **KEY LESSONS: (a) the M8 buildability predicate + the 016 recipe-binding are the "one predicate,
> many call-sites" DRY pattern (bulk selector = explicit endpoint); (b) 007/075 were verify+pins
> (already-closed by a later remediation — census before writing code, the 081 lesson); (c) a
> full-gate flake (check_day_matrix under -j4 contention with the 113s sidecar-scale check) is NOT a
> real failure — standalone 3/3 + a clean re-run confirm before diagnosing; (d) M9's deferrals are
> honest correctness calls: don't force a commit-boundary schema gate or an owner policy without the
> full proof/decision — the directive forbids a change that "can lead to discrepancies".** **NEXT
> MARATHON: M10** (evidence transaction & correctness 106–112) or M12 (HD normalization fidelity
> 042/133/138/142/186) or M13 (IS categories + HSL parity). The Phase-5/7 cluster (080/085/089/098-evidence/115)
> wants its own focused session (read the Phase-3/5 decision gates + surface the 085 policy decision first).
>
> **(prior) 7TH MARATHON COMPLETE (M7 — day/matrix state machine): ALL 8 findings CLOSED (091–097, 099),
> CI-verified, gate 136/136, 205 closed (85%).** Plus the owed **CMP-AUD-053** HD PDF-leg
> re-measure (statewide 7.9 ars-prod: PDF-vs-Excel **50,724 / 477 / 549 / 1,219**; PDF-vs-TSN
> **48,173 / 3,028 / 11,910 / 204,240**; Excel-vs-TSN 48,644/… UNAFFECTED — recorded in the
> canary bindings). Commits: 096/097/099 (`91eaee1`) · 092+095 (`1400516`) · 094+093 (`b0add06`)
> · 091 (`b107c32`, also repairs the b0add06 `check_p2_freshness` badge-fixture regression). Per
> finding: **091** by-day export binds its captured run date end to end (additive `day` param
> through the worker → `output_run_dir(src,env,day)`; normal exports byte-identical); **092**
> calendar-valid dates + real legacy folder identity (`paths.valid_calendar_date`/`day_source_dir`);
> **093** badge = actionable (visible+TSN-ready) universe + force short-circuits on zero targets;
> **094** lock running-day removal; **095** source-switch reconciliation; **096** reject invalid
> rebuild scopes; **097** canonical `both` missing-side; **099** baseline switch recomputes
> stale-only. **KEY LESSONS: (a) changing the day-consolidation badge (`day_consolidated`) must
> re-run `check_p2_freshness` — the lighter-check path skipped it and b0add06/c6596e6 CI went RED
> until 091's fixup; (b) ALWAYS read the CI run's real `conclusion` (`gh run list … conclusion`),
> never a `|| echo FAILED`-masked watch echo (a false "success" hid two red commits); (c) an
> additive `param=None` threaded through the export engine is discrepancy-safe by construction —
> the default preserves today's behavior byte-for-byte, only the captured value overrides.** **NEXT
> MARATHON: M8** (`#mock` GUI-dispatch fast wins 007/010/016/079/101–104 — ~zero comparison-value
> risk) OR M9 (Phase-5 partial-artifact policy, HARDEST — read the Phase-3/5 decision gates first).
>
> **(prior) 6TH MARATHON WRAP-UP (M6 — matrix identity & freshness): 5 CLOSED + 2 Phase-5/7-DEFERRED, all
> CI-verified, gate 136/136, 197 closed (82%).** Closed 084 (`b820ff5`) / 081 (`3d77f4f`) / 082
> (`442b19b`) / 088 (`5e168b6`) / 100 (`ae45581`). **DEFERRED (both genuinely Phase-5/7-scoped, NOT
> forced): 080** (source-folder `fingerprint` content-identity — metadata-only + called per-cell
> per-snapshot → content-hashing is the finding's-own-note Phase-5 perf-cache challenge; a stat cache
> was tested + rejected; forcing risks a snapshot perf regression on statewide stores) and **089**
> (its core "persist a per-cell last-attempt record separate from the last-good cache" IS a *durable
> attempt overlay*, which CLAUDE.md conventions explicitly assign to Phase-5/7 — "durable attempt
> overlays/provenance remain their assigned Phase-5/7 work"; full-stack worker+bridge+new-persistence
> +`ui-matrix.js`; the counting half alone can't close it while the primary defect — a crashed
> rebuild silently reverting to the old ✓ match — needs the overlay). **089 belongs with 085** (same
> durable-attempt-overlay Phase-5/7 family) — do them together in a Phase-5/7 session. **NEXT
> MARATHON: M7** (day/matrix state machine 091–099) per the M6–M13 roadmap, OR M8 (`#mock` GUI-dispatch
> fast wins). ⚠ Still owed from bucket B: the 053 HD PDF-vs-Excel/PDF-vs-TSN canary re-measure.
>
> **DONE 2026-07-18 (6th marathon, M6): CMP-AUD-100 CLOSED (`ae45581`, CI SHA-verified), gate 135→
> 136, 197 closed (82%).** The Everything/day/baseline cache loaders were already corrected to
> require their exact output identity + isolate malformed nested records; the finding stayed open for
> lack of the dedicated cross-product fixture. NEW `check_matrix_cache_adversarial.py` provides it (no
> product code changed): the 4×4 cross-matrix identity (`baseline_key`/`tsn`/`tsn-by-day`/
> `baseline-by-day` — accepted only by its own) + an END-TO-END persisted swap at each loader's real
> path (the finding's `baseline-by-day`-at-the-by-day-path case); nine adversarial nested-record
> shapes through `_cmp_state` read stale with no trusted verdict + never crash; `_nested_record`
> returns None for foreign containers; and a LIST cell record renders the day snapshot without the
> finding's `AttributeError`. Red→green: neutralizing the `_staleness` record-type guard crashes the
> adversarial records + the day snapshot. **NEXT: 089** (the LAST M6 finding — durable per-cell
> last-attempt state: a failed/cancelled rebuild returns to the old ✓ match cell with no indication
> the verification failed; workers increment `done` for a cancelled result. FULL-STACK: worker +
> bridge + persistence + `ui-matrix.js` — budget for the `#mock` preview). After 089, M6 is complete
> bar the 080 Phase-5 deferral. ⚠ Still owed from bucket B: the 053 HD PDF-vs-Excel/PDF-vs-TSN canary
> re-measure.
>
> **DONE 2026-07-18 (6th marathon, M6): CMP-AUD-088 CLOSED (`5e168b6`, CI SHA-verified), gate
> 135/135, 196 closed (81%).** An auth/browser failure cleared the WHOLE shared matrix queue —
> deleting queued day-vs-TSN + baseline comparisons that run OFFLINE. The queue holds four kinds and
> only `export` re-authenticates/launches a browser; `compare` (Everything/day/baseline), `evidence`,
> `tsn_consolidate` are local. Fix: a classifier `_matrix_job_needs_auth` (frozen
> `_AUTH_DEPENDENT_MATRIX_KINDS={"export"}`) + a new `TaskCoordinator.drop_matching(predicate)` →
> `_on_error` drops ONLY the export jobs (fail-safe: an unclassifiable job is kept), the local jobs
> are retained in FIFO order and `_end_task`'s existing auto-advance continues them; returns
> `(removed, retained)` so the user is told what to re-queue AND what continues. Export-only queue
> still fully clears. `check_matrix_bridge` gains the mixed-queue coverage (drop_matching removes
> exactly the exports; the e2e `_on_error` on running-export + queued-compare keeps the compare) + a
> RED leg (classifier→all-kinds reddens 4 checks), git-stash confirmed. **⚠ 080 DEFERRED (Phase-5-
> hard): its output half is fixed (SHA sidecars); the two remaining halves are (1) the source-folder
> fingerprint (`artifact_store.fingerprint`) is metadata-only + called PER-CELL PER-SNAPSHOT →
> content-hashing it there is the exact perf-vs-correctness tension the finding's OWN note defers to a
> "Phase-5 performance cache (trustworthy file-ID/change token; a stat cache was tested + rejected)";
> (2) evidence PDF parse caches keyed by `(size,mtime_ns)` — cheaper but doesn't close 080 alone.
> Forcing (1) risks a snapshot perf regression on statewide stores. Left as the documented Phase-5
> remainder rather than a partial/risky close.** **NEXT in M6: 089** (durable per-cell last-attempt
> state — a failed/cancelled rebuild returns to the old match cell; cancelled increments `done`),
> then 100 (adversarial cross-matrix cache-swap gate). ⚠ Still owed from bucket B: the 053 HD
> PDF-vs-Excel/PDF-vs-TSN canary re-measure.
>
> **DONE 2026-07-18 (6th marathon, M6): CMP-AUD-082 CLOSED (`442b19b`, CI SHA-verified), gate
> 135/135, 195 closed (81%).** The values workbook is canonical but the optional live-formulas twin
> had no freshness state, so a values-only refresh / inputs-changed skip / row-cap skip / failed
> formulas commit left an audit-looking `(formulas)` sibling from an OLDER generation looking current
> beside the newer values copy. Fix: every matrix comparator settles the twin on each successful
> values commit through one shared `matrix_build._settle_formulas_twin(compare_call, out_path,
> do_write, …)` — refresh it when `do_write` (toggle on + inputs unchanged + under the row cap), else
> clear any prior sibling (the safe "remove" resolution — the values workbook holds every value, a
> real live-formulas copy is one explicit rebuild away). `_try_formulas` now RETURNS whether it
> committed a fresh twin, so an over-limit skip or a failed commit also falls through to the clear;
> the clear is ownership/alias-guarded + best-effort (a locked twin is announced). Covers cross-env /
> TSN / self / baseline (by-day rides the shared TSN path). `check_formulas_twin_guard` gains the 082
> matrix (each not-refreshed path clears a seeded twin, a successful refresh keeps the fresh one) + a
> RED leg (bare `_try_formulas` over-limit leaves the stale twin), git-stash confirmed. Zero churn.
> The multi-artifact manifest + a UI durable-stale marker are the heavier Phase-5 option NOT taken
> (removal fully closes the masquerading-stale defect). **NEXT in M6: 080** (source-fingerprint
> content identity — a same-size/mtime tamper of a matrix SOURCE folder passes `artifact_store
> .fingerprint`; + the evidence PDF parse caches keyed by `(size, mtime_ns)`), then 088 (auth retains
> offline jobs), 089 (durable last-attempt state), 100 (adversarial cross-matrix cache-swap gate). ⚠
> Still owed from bucket B: the 053 HD PDF-vs-Excel/PDF-vs-TSN canary re-measure.
>
> **DONE 2026-07-18 (6th marathon, M6): CMP-AUD-081 CLOSED (`3d77f4f`, CI SHA-verified), gate
> 135/135, 194 closed (80%).** The canonical-library residual (the part the finding coupled to 084)
> was RE-EXAMINED and found ALREADY CLOSED by CMP-AUD-105 — verified + pinned, not re-fixed (the
> YAGNI call: a first `needs_rebuild` flag was written, then reverted once the census showed the
> existing gate already covers it). Mechanism: when consolidated TSN resolution gained an identity
> token (105), it inherited `tsn_library.status`'s deliberate contract `identity_token if current
> else None` — so a library `ensure_current` WOULD rebuild (raw newer than its consolidated, a
> `normalization_version` bump, or a manifest/bytes mismatch) resolves `current=False` → `resolve()`
> hands the snapshot `identity=None` → a cell built against the prior current token reads stale via
> the existing identity gate (`source_identity_changed`), even though the consolidated bytes/mtime
> are unchanged (the finding's exact "resolve returns the consolidated mtime and reports fresh"
> case). The single token comparison subsumes the raw-input + normalizer-version signals (all drive
> `current=False`); a comparison can't even be built against a stale library (`tsn_identity_check_for`
> raises), so a cell's recorded token is always a valid current one. PINNED: `check_tsn_freshness`
> drifts the raw newer, proves status flips not-current + resolve nulls the token (bytes/mtime
> unchanged) + the cell reads stale, with a RED leg (retained token → fresh) AND a git-stash confirm
> (neutralizing the nulling collapses the coverage). Script edits are comment-only (documenting the
> mechanism, no behavior change); the by-day matrix inherits it via `matrix._cmp_state`. **NEXT in
> M6: 082** (formula-twin manifest/quarantine — a values-only refresh / failed formulas refresh /
> over-limit skip leaves a stale `(formulas)` sibling looking current), then 080 (source-fingerprint
> content identity + evidence parse caches), 088 (auth retains offline jobs), 089 (durable
> last-attempt state), 100 (adversarial cross-matrix cache-swap gate). ⚠ Still owed from bucket B:
> the 053 HD PDF-vs-Excel/PDF-vs-TSN canary re-measure.
>
> **DONE 2026-07-18 (6th marathon, M6 — matrix identity & freshness): CMP-AUD-084 CLOSED
> (fix+docs one commit, CI SHA-verified), offline gate 135/135, 193 closed (80%).** The keystone of
> M6: matrix caches survived comparator/parser/normalizer/consolidator changes because neither a
> cache record nor a persistent consolidation recorded a semantic producer version. Fix rides the
> EXISTING extension points (no hardened `commit_workbook`/transaction edits): a
> `matrix_state.producer_identity()` (`{"app": version.__version__}`, ONE place all three matrices
> share) is stamped in every cache record (`record_result`/`record_tsn_result` + the day + baseline
> `record_result`s) and gated in the shared `matrix_state._staleness` (reason
> `producer_version_changed`); `consolidation_meta.write_outcome` stamps `producer_app_version` in
> every outcome sidecar and `matrix._consolidated_stale` rebuilds a workbook whose stamp trails the
> running app (so a corrected parser re-parses, never feeds pre-fix rows to a fixed comparator). The
> app version auto-bumps on every release (a shipped comparator/parser/normalizer fix always rides
> one), so an upgrade invalidates every affected cell/consolidation exactly once (rebuild, never a
> silent stale verdict); a legacy record/sidecar migrates once. The TSN normalizer stays covered by
> its finer `normalization_version`→identity-token signal (unchanged). The version accessor resolves
> `version.py` under a scripts-only `sys.path` via `ast` (zero check churn beyond 4 fixture updates
> that hand-built current records). Record-SHAPE migration stays the SEPARATE `cache_envelope`
> version. NEW `check_matrix_producer_version.py` (upgrade test: cell + consolidation read stale
> once after an upgrade with every other signal held equal, rebuild-once, legacy migrates); gate
> 134→**135**. **NEXT in M6: 081** (TSN library staleness — raw newer than consolidated / would-
> rebuild — must surface into the snapshot; the 084-coupled remainder), then 080 (source-fingerprint
> content identity + evidence parse caches), 082 (formula-twin manifest/quarantine), 088 (auth
> retains offline jobs), 089 (durable last-attempt state), 100 (adversarial cross-matrix cache-swap
> gate). ⚠ Still owed from bucket B: the 053 HD PDF-vs-Excel/PDF-vs-TSN canary re-measure.
>
> **DONE 2026-07-18 (5th marathon — BUCKET B COMPLETE): CMP-AUD-061 CLOSED (`7e16fea`, CI
> SHA-verified), offline gate 134/134, 192 closed (80%). BUCKET B (PDF-parser robustness) is now
> COMPLETE** (044/054/051–053/055/056–062/061). 061: the ID `_doc_windows` geometry scan now derives
> both grids in ONE pass, polls `events.is_cancelled()` between pages, and `parse_pdf` returns a
> distinct cancelled `(None,None)` — byte-identical (16,459 rows, same sha256 `5104861d…`), a pure
> polling addition (`_shaded_column_windows` removed). Test `test_061_cancellation`. **Bounded
> follow-up (documented, not required by the correction):** the evidence locators
> `locate_tsmis`/`locate_tsn` scan one PDF's pages without an internal poll — but `visual_evidence`
> already polls per-route/per-district before each call, so the uninterruptible window is one PDF;
> per-page polling in the 5 adapters is a clean future improvement. **NEXT: BUCKET E** (matrix/day/GUI
> lifecycle — the largest remaining bucket, mostly P2 state-machine honesty: 082 stale formula twins,
> 084 semantic cache invalidation, 088/089 auth-clears-offline-work, 010/016/079/091–104 …) / **G**
> (source-semantics; HD-Excel + HL raw county VENDOR-BLOCKED) / **F** (evidence arc; 210 DEFERRED) /
> **H** (Stage-8 instruments) / **I** (label/doc trivia). ⚠ Also owed from earlier: the 053 HD
> PDF-vs-Excel/PDF-vs-TSN canary re-measure. **054 owner decision RESOLVED 2026-07-18 — ACCEPT AMBER
> (subject to change on the next statewide batch; HD not yet vendor-approved).**
>
> **DONE 2026-07-18 (5th marathon, bucket B — 055): CMP-AUD-055 CLOSED (`874b8d5`, CI SHA-verified),
> offline gate 134/134.** The Highway Sequence + Ramp Detail PDF parsers required
> every data page to repeat all 7 column-header anchors; a page missing one was skipped wholesale as
> cover/legend, dropping its data. Now, once in the data section, a headerless page carrying a
> postmile-shaped token is flagged (`damaged_pages`) → PARTIAL + `parse_anomalies` diagnostic (the
> finding's "reject as partial" path). Census (HSL 252 + RD 126 PDFs): every real headerless page is
> a genuine cover/legend/trailer (0-1 anchor words, 0 postmile tokens) → no-op on real data, clean
> render stays COMPLETE. Shared `pdf_table_lib.page_has_postmile`; red→green + clean multi-page no-op
> in `check_pm_code_vocabulary`. **BUCKET B is now all but complete — only 061 (ID grid-scan
> cancellation, P2, mechanical, touches 5 evidence adapters) remains. NEXT: 061, then bucket E
> (082/084/088/089 matrix/cache lifecycle) / G (source-semantics; HD-Excel + HL raw county
> VENDOR-BLOCKED) / H (Stage-8 instruments).**
>
> **DONE 2026-07-18 (5th marathon, bucket B HD): CMP-AUD-051/052/053 CLOSED (`ab8d103`, CI
> SHA-verified), offline gate 134/134. 053 is a REAL CORRECTNESS FIX** — the
> census surfaced a 054-missed corruption: the reprinted "Acc-Cont Eff" header wraps as "ACC-" then
> a bare "CONT" line, which the parser consumed as a record's line-2 (garbage "C"/"ONT" in the
> roadbed columns, no Description) while the real line-2 orphaned. Recognizing "CONT" (+ dashed
> group headers) as furniture pairs each line-1 with its real line-2 — **7 records across 5 routes
> (018/101/110/152/395) corrected** to the printed Description + roadbed data (cell-for-cell), 2 hard
> orphans → PARTIAL. Old-vs-new (git-stash, 252 PDFs): count unchanged 51,201, ONLY those 7 rows
> moved (sha256 83fd8fb7→f8cf36d0). 052 (THEAD anchored on LEFT/RIGHTROADBED, not bare ROADBED/
> MEDIAN) byte-identical; 051 already closed by 054 `_is_line1`. **Downstream: the HD PDF-vs-Excel /
> PDF-vs-TSN legs lose ≤7 false-diff records — re-measure on the next full HD comparison pass
> (Excel-vs-TSN 48,644 UNAFFECTED).** Red→green in `check_highway_detail_pdf`. **NEXT in bucket B:
> 055 (HSL/RD damaged repeated header — `census_hslrd_055.py` ready) + 061 (ID grid-scan
> cancellation — mechanical, touches 5 evidence adapters).**
>
> **DONE 2026-07-18 (5th marathon, bucket B ID): CMP-AUD-056/057/058/059/060/062 CLOSED in one
> commit (`c6f72a6`, CI SHA-verified success), offline gate 134/134.** The
> Intersection Detail PDF parser now reconciles every data shape or escalates to PARTIAL —
> `_is_rowB` requires the integer AND a Description (058: numeric furniture can't hijack a record);
> a leading rowB is counted (057); a wrapped Description continuation is counted (056); vestigial
> 21st-column data escalates + is kept in diagnostics (060); a legacy postmile alongside current
> rows escalates (059); and a page whose own band grid diverges from the document median past
> `_PAGE_GEOM_TOL` is flagged (062). **Census-first (217 statewide 7.9 PDFs): every scenario is
> 0-occurrence; byte-identical rows old-vs-new (16,459/16,459, sha256 `5104861d…`), all counters 0
> — a discrepancy-safe no-op** (the ID grid is genuinely uniform: 0.000pt max per-page delta, so
> unlike HD-054 no per-page recovery is needed). Anomalies escalate completion only, never the
> file-count fields (CMP-AUD-064). Red→green + clean-render no-op + e2e escalation in
> `check_intersection_detail_pdf`. **NEXT in bucket B: 051/052/053 (HD parser — census running) +
> 055 (HSL/RD damaged header) + 061 (ID grid-scan cancellation).**
>
> **DONE 2026-07-18 (4th marathon): 073+074 (`d140cfc`) → 083 (`05cd0d8`) → 086 (`373203c`) → 072
> (`c244fc4`), all CI-green, offline gate 134/134.**
> - **072** (bucket E): `renderCompareDirs` fired `get_compare_folders` with no sequencing → a slow
>   response for an abandoned recipe stomped the current one (A→B→A). Added a `compareDirsSeq`
>   generation token + recipe-key snapshot (mirrors `refreshConsDest`'s `consDestSeq`) + a
>   `compareDirsLoading` flag holding Start disabled while a discovery is unresolved. NEW
>   `check_compare_dirs_race.js` (vm-sandbox, deferred out-of-order promises; red→green). #mock
>   confirmed the normal path still populates + enables.
> - **073+074** (UI tier): the classic Compare-tab file pickers were extension-blind (always
>   `*.xlsx`) and told every recipe "per-route OR consolidated". Added a census-confirmed
>   input-profile registry to `report_catalog` (std / hl / summary_tsn) — `pick_compare_file(side,
>   key)` now offers the raw TSN PDF on the two Summary-vs-TSN recipes' TSN side and Excel
>   elsewhere; the hint renders each recipe's real per-side shape (shipped via
>   `file_a_shape`/`file_b_shape` + mock.js). Guidance only; #mock-verified all three profiles.
> - **083** (bucket E): Matrix presence/mtime/discovery counted ANY file (a `~$lock`/`notes.txt`
>   folder read as an export). New `artifact_store.is_report_data_file` wired into all four scanners
>   (report_library ×2, day/baseline `_folder_newest_mtime`); census 6,897/6,897 real files kept.
>   `fingerprint` deliberately KEEPS conservative `_is_excluded` inclusion (near-match `.zlib` must
>   still bust freshness) — the allowlist answers "is this an export?", not "did anything change?".
> - **086** (bucket I): regenerated the reports.md COMPARE_REPORTS table from the catalog (20→29
>   rows, self groups fixed), fixed the 10→12 counts, corrected the "disabled gate empty" prose in 4
>   docs to name Route History, and made the work-PC live-verify set the 15 enabled reports (not 16).
>   New `check_docs_capability` pins it all to the catalog.
>
> **NEXT — heavy-census bucket B** (051/052/053/055 HD/HSL/RD parser robustness + 056–062 ID PDF) —
> each needs a statewide pdfplumber census in the background + Monitor, real DISCREPANCY RISK (a
> too-strict gate could false-reject a legit page), so census EXHAUSTIVELY. Or bucket **E** (more
> matrix/GUI lifecycle: 072 stale-folder-discovery race, 082 stale formula twins, 084 semantic cache
> invalidation, 088/089 …) / **G** (source-semantics — HD-Excel + HL raw county VENDOR-BLOCKED,
> never infer) / **H** (Stage-8 instruments). Pick by tractability; census-first on any new gate.
>
> ---
> ### ▶ (prior resume, pre-073/074/083/086)
>
> **✅ OWNER DECISION RESOLVED 2026-07-18 — ACCEPT AMBER (subject to change).** 054's product-visible
> consequence: the statewide HD-PDF consolidation reports PARTIAL (15 routes each print a single
> final UNSHADED record with no recoverable geometry; they escalate rather than certify the document
> median's corrupt parse), so its comparison surfaces amber, never green. Strictly more honest than
> the prior silent corruption + discrepancy-safe (dropped row is one-sided, never wrong). **The owner
> ACCEPTS the amber** rather than building a field-type-tokenisation recovery now. **⚠ SUBJECT TO
> CHANGE: HD is not yet vendor-approved; the owner will supply a new statewide batch, and if the
> problem persists on it the decision is re-evaluated then. Treat this as provisional — everything is
> subject to change on new source data, this especially.**
>
> **NEXT — UI tier half-cleared (013 + 014 DONE); 073/074 remain.** Both need ONE thing: a
> registry of per-recipe-role input specs (accepted extensions + shape hint). **Design (mapped, not
> yet built):** 3 profiles keyed by recipe — `std` (both sides a consolidated `.xlsx`, the default),
> `hl` (the 3 Highway Log FILE recipes — `_load_input` accepts per-route OR consolidated `.xlsx`),
> `summary_tsn` (`ramp_summary:tsn` + `intersection_summary:tsn` — TSMIS side consolidated `.xlsx`,
> TSN side a raw statewide `.pdf` via `parse_tsn_pdf` OR a normalized `.xlsx`). **073:** `pick_compare_file`
> (gui_compare_api.py:124) hardcodes `file_types=("Excel workbook (*.xlsx)",)` + receives only `side`
> — thread the recipe KEY + side in from `ui-compare.js:179` `pickCompareFile`, look up the profile's
> per-side extensions, set the native filter (so the Summary TSN side offers `.pdf`). **074:**
> `ui-compare.js:150` hint is hardcoded "per-route OR consolidated" for EVERY recipe — render the
> selected recipe's per-side shape from the profile instead. Verify profiles vs the real loaders
> (HL `_load_input`, the 2 Summary `parse_tsn_pdf`), mirror the payload field(s) in `mock.js`
> compare_reports (the tedious part — 26 rows; watch the BOM/cache traps), + a `check_report_catalog`
> semantic guard, + `#mock` DOM verify. Zero comparison-VALUE risk (guidance only; comparators still
> enforce). Heavy-census bucket **B**: **054 DONE** (the live bug); remaining
> 051/052/053/055 (HD spill/header-swallow/orphan; HSL+RD damaged-header) + 056–062 (ID PDF
> robustness) — each needs its own statewide pdfplumber census (background + Monitor), and the parser
> fixes carry real DISCREPANCY RISK (a too-strict gate false-rejects a legit page) so census
> EXHAUSTIVELY. **G** (source-semantics — **HD-Excel + HL raw county VENDOR-BLOCKED, never infer**).
> **E** (matrix/day/GUI lifecycle) largest cluster; **F** evidence arc (210 DEFERRED); **H** Stage-8
> instruments (non-product). Pick by tractability; census-first on any new gate.
>
> **DONE 2026-07-18: CMP-AUD-054 CLOSED (`d1d5ccc`) — the live HD-PDF fallback-grid corruption.**
> Band-less-line-1 pages parsed on a document-median grid that fits no page, shifting every field
> (route 005 p7: PM 005.009 → blank Length / Date=000.083, certified COMPLETE). Census-first: the
> statewide grid sweep (252 PDFs / 4,452 pages) proved the 10-cell line-1 grid is the EXACT merge of
> the 25-cell line-2 base edges at `_L1_FROM_L2_EDGES` on all 3,664 both-band pages (0 exceptions),
> so a band-less-line-1 page recovers its line-1 geometry from its OWN line-2 band — 17 pages /
> 13 routes parse faithfully (005.009 + 16 more digit-for-digit; old-vs-new route 005 3,068→3,070,
> the 2 removed rows were the median's corrupt versions, the 4 recovered match the raw print). The
> document median is gone for data; 15 routes' rect-less final records escalate to PARTIAL (see the
> owner flag above). Hermetic `test_fallback_recovery` (monkeypatched pdfplumber). Gate 132/132 +
> ruff, CI-green. Full re-bless: comparison-canary-bindings.md.
>
> **DONE 2026-07-18: CMP-AUD-013 + 014 CLOSED (UI tier).** 013 (`2b13df7`): the matrix's per-row
> comparison-mode support was hand-written `True` in `matrix_state._row_modes` (tsn + self modes of
> HL + the 5 PDF rows) and `day_matrix._day_rows`, so patching the registry left every row supported
> — now DERIVES from `tsn_supported` / new `self_supported` (proven no-op, all True today) + a
> negative-mutation parity guard. 014 (`d592462`): the 5 PDF-vs-Excel self-checks lived in the
> "Cross-environment" (`env`) sub-tab; added a third `("self","Self-consistency")` group and moved
> them (keys unchanged, display-only) + semantic guard + docs; #mock-verified the sub-tab renders
> the 5 checks and Cross-environment holds none. Both gate 132/132 + ruff, CI-green.
>
> **DONE 2026-07-18: CMP-AUD-044 CLOSED (trailing-blank-header data guard).** Both trim-and-slice
> flat loaders (`compare_env._load_xlsx_side`, `compare_highway_log._load_input`) trimmed trailing
> blank headers then sliced rows to that width, silently dropping data beneath a trailing blank
> header. Now each refuses a row with a nonblank cell beyond the declared width — compare_env skips
> loudly (incompleteness channel), HL raises. Census: 1,316 real flat exports carry 0 data beyond
> the trimmed header (branch never fires; confirmed e2e on 252 HD exports, 0 refusals). Red→green
> in both checks. `e482827`, gate **132/132** + ruff clean.
>
> **DONE 2026-07-18: CMP-AUD-039 + 043 CLOSED (Summary-by-Category typed flags + snapshot).** The
> shared `summary_layout._render` (Ramp + Intersection `Summary by Category` sheet) re-derived its
> flag from an independent numeric delta and emitted literal values with no snapshot disclosure —
> the last open 039 slice + the aggregate half of 043. 039: each category now flags from
> `compared_cell` (the SAME verdict count_diffs already computed on those rows → agreement by
> construction; no-op on real integer counts per CMP-AUD-021). 043: unmistakable "build-time
> snapshot; do NOT recalculate" label (the finding's accepted values-only-snapshot path). Red→green
> on a `5` vs `"05"` fixture (delta says equal, typed verdict says different, sheet follows the
> verdict) + snapshot-label gates in both family checks. `732f9c5`, gate **132/132** + ruff clean.
>
> **DONE 2026-07-18: CMP-AUD-009 CLOSED (numeric identity key parity).** `keys_for` keyed on
> raw `str()`, so a float `5.0` alignment key never met its `"5"` twin — a false one-sided split
> BEFORE values compared (the value path already treats them equal via `_xl_trim`). New
> `_key_text` mirrors `_xl_trim`'s numeric/bool canon at the bare-`str()` else branch only;
> whitespace/case stay significant (identity ≠ display normalization). Step-0 census: the
> bare-`str()` path is reachable only by cross-env HD/HD-PDF/ID-PDF/HSL-PDF, whose 128,226 real
> key cells are 0 numeric / 0 whitespace → shipped `_key_text` == old `str()` byte-for-byte
> (no-op on real data; only latent numeric keys change, a correct fix). `db38c22`, gate
> **132/132** + ruff clean.
>
> **DONE 2026-07-18 (post-compact marathon start): CMP-AUD-038 CLOSED (date normalizer).**
> The shared TSN date normalizer `iso_date` prefix-matched with no calendar validation, so
> trailing junk (`02/25/1976 junk`) was truncated to a clean date and impossible dates
> (`02/31/1976`, non-leap `02/29/1900`) were faked into plausible ISO strings. Now it
> `re.fullmatch`-es each documented form + calendar-validates via a shared `_valid_ymd`
> (`datetime.date` probe); junk/impossible input is preserved VERBATIM as a visible diff.
> Discrepancy-safe two ways: the strict fullmatch set ⊆ the old prefix-match set, and the
> shipped normalizer == old on ALL 121,464 distinct real date cells (RD+ID, both editions;
> 0 valid dates moved). Red→green in `check_compare_tsn_common` (leap/impossible/trailing/
> timestamp/2-digit). `2507257`, gate **132/132** + ruff clean.
>
> **DONE 2026-07-18: CMP-AUD-064 CLOSED (PDF anomaly counts).** The HSL-PDF + RD-PDF
> consolidators put their unparsed-line count (`loud`) into the file-level `skipped_inputs`,
> so one PDF with three malformed lines reported three skips. Treated `loud` like the
> already-correct `bad_tokens` path — escalate completion only, record line counts in a
> structured `producer_extra['parse_anomalies']` — and added a shared
> `pdf_table_lib._clamp_input_counts` capping skipped/failed to discovered inputs. Real
> 3-route RD-PDF stays COMPLETE/skipped=0/no-anomalies; red→green (1 PDF/3 bad lines →
> skipped 3→0). `3c28bcd`, gate **132/132** + ruff clean.
>
> **DONE 2026-07-18: CMP-AUD-015 CLOSED (label fix).** The four base Intersection
> comparison labels (summary/detail × env/tsn) carried a wrong `TSAR:` (Ramp-family)
> prefix; Intersection's export/consolidate entries + PDF-variant labels never did.
> Dropped it on the four, synced the frozen-catalog baseline + `mock.js` + architecture/
> reports doc tables, and added a one-directional guard (no non-Ramp entry may start
> `TSAR:`) so it can't regress. `af70443`, gate **132/132** + ruff clean. Marathon-batched
> quick win between the heavier finds.
>
> **DONE 2026-07-18: CMP-AUD-068 + 069 CLOSED (Report View parity + PDF diagnostics).**
> **068** — the Highway Detail PDF-vs-TSN comparison omitted the two-line 'Report View'
> replica the Excel-vs-TSN leg builds (the ID half was already closed by CMP-AUD-239).
> Extracted `compare_highway_detail_tsn.add_report_view` as the shared per-call composer;
> the Excel `compare()` routes through it and the PDF `TSMIS_PDF_VS_TSN` opts in
> (`report_view=True` + `_schema_for`); the same-source PDF-vs-Excel keeps NONE (TSN-specific
> soft/ADT semantics don't apply to two TSMIS renders). Real-corpus: a PDF-vs-TSN compare
> builds a populated Report View (120,384 rows, route 001), parity with Excel; schema-parity +
> red→green in `check_highway_detail_pdf`. `011d8c1`. **069** — the Ramp Detail PDF wrapper
> didn't forward its `side_a`/`side_b` to `run_files_compare`, so a missing PDF-vs-Excel second
> file said "The TSN file doesn't exist" (default roles). Forward the flavor's own labels (like
> ID/HD); red→green existence-message test. `782b203`. Offline gate **132/132** + ruff clean.
> **NEXT: continue buckets B/E/G/H/I** — B (HD/ID PDF-parser robustness 051–062+044), the
> label/diagnostic tail (015/064/014), source-semantics (G), matrix/GUI (E), instrument (H).
>
> **DONE 2026-07-18: CMP-AUD-071 CLOSED — the Ramp Summary comparator now
> validates its route universe.** The vs-TSN comparator summed the consolidated workbook's
> category columns without requiring any route rows or checking route identity/uniqueness, so
> a header-only workbook certified a phantom zero universe and two Route-001 rows carrying 5
> each summed silently to 10 (the comparator-side twin of the consolidation-side CMP-AUD-050).
> Fix: Intersection Summary's `_validate_route_universe` (CMP-AUD-183) is promoted to the shared
> `compare_tsn_common.validate_route_universe` and BOTH aggregate comparators wire to it —
> require ≥1 valid normalized route, reject blank/duplicate, and reconcile against the producer's
> ordered `route_census`; the Ramp Summary consolidator now records that census in its outcome
> sidecar (mirroring IS), so a dropped/added/reordered/renamed row after consolidation is
> detectable. Census: the real 126-route ssor-prod consolidation records 001..980 and the
> comparator emits the verified note (total_ramps=15216). Red→green route-universe suite
> (header-only/blank/dup-identical/dup-conflicting/dropped/reordered) in
> `check_compare_ramp_summary_tsn`. `e850937`, offline gate **132/132** + ruff clean, CI-green.
> **NEXT: continue buckets B/E/G/H/I** (068 Report View parity in flight; then HD/ID parser
> robustness, matrix/GUI lifecycle, source-semantics, instrument hardening, trivia).
>
> **DONE 2026-07-18 (latest): CMP-AUD-022 CLOSED — BUCKET D COMPLETE (no silent
> double-count in the raw summary block-walk).** `summary_layout.counts_from_rows` — the
> raw parse shared by BOTH `compare_intersection_summary_tsn.parse_tsn_pdf` (per column band)
> and `consolidate_intersection_summary.parse_route` (per TSMIS route) — accumulated
> `out[slug] += count`, so a repeated `(block, code)` in one parse silently summed. The
> existing 022 guards only covered the NORMALIZED (`_load_tsn`, exact-key repeat) and
> CONSOLIDATED (`_load_tsmis`, duplicate-column) read paths; the raw block-walk had none.
> Fix: each matched category is now keyed by `(block, PRE-FOLD code)` and a repeat refuses —
> DISTINCT pre-fold codes may still share a slug (J–P legitimately fold into Signalized), but
> the SAME pre-fold code twice is a duplicate/reshaped table. **The trap** (CONTROL TYPES has
> a standalone `S` category AND the J–P→S fold) was settled by census: the bound corpus's 437
> real calls (3 TSN bands + 434 TSMIS routes across both envs) carry **0** repeated
> `(block, pre-fold code)` and **0** calls mixing a standalone `S` with any J–P — so pre-fold
> keying never false-fires, and the TSN print (`+,A–I,J,K,L,M,N,P,Z`, each once, no standalone
> `S`) confirms J–P are the only signal rows on that side. Red→green in
> `check_compare_intersection_summary_tsn::test_block_walk` (repeat refuses; a repeated J
> sub-type refuses before folding; distinct S+J+P still sums to 11). Offline gate **132/132** +
> ruff clean. **NEXT: buckets B/E/G/H/I** — B (HD/ID PDF-parser robustness 051–062+044),
> E (matrix/day/GUI lifecycle), G (source-semantics/vendor; HD-Excel county vendor-blocked),
> H (Stage-8 instrument hardening, non-product), I (labels/docs trivia). 210 DEFERRED.
>
>
> **STANDING OWNER DIRECTIVE (2026-07-16, verbatim policy):** *"Do what you think
> will get us to perfect reports; if it leads to perfection it's approved, if it
> can lead to discrepancies it's not. Your call."* — correctness decides; changes
> that provably move comparisons toward source truth are pre-approved; anything
> that could introduce a discrepancy is not. Every change still carries exact
> red→green + real-corpus + oracle evidence.
>
> **DONE 2026-07-18 (latest): CMP-AUD-046 CLOSED — shifted exports now show diffs under
> the right field.** Ramp Detail & Intersection Detail exports have header labels shifted
> right of their VALUE positions, so cross-env reported a real Ramp Description change under
> "R/U" and an Intersection INT Type change under "INT Eff-Date" (diff fired correctly by
> position, but pointed at the wrong attribute). Per-position census of the real 7.9 exports
> (RD/ID Excel + converted PDF) pinned each position's correct label: **Ramp Detail (Excel +
> PDF)** now applies a position-authoritative `force_header` (`_RD_ENV_HEADER` + On/Off/Ramp
> Type for the PDF), like Highway Log's corrected labels; **Intersection Detail**'s current
> edition realigned its labels over their values — the Excel side was already fixed by
> `_id_canonical_header` (032/048), and the **PDF** side (no canonicalizer → shifted legacy
> labels) now pins the same one. Values compare BY POSITION so no diff COUNT changes — display
> only. New `check_compare_env_field_labels` proves end-to-end: a Description change shows
> under Description (not R/U), an INT Type change under INT Type (not INT Eff-Date). `1edca5f`.
> Offline gate **132/132** + ruff clean. **NEXT (bucket D — LAST): 022** (duplicate normalized
> categories — the `counts_from_rows` double-count; mind the CONTROL-TYPES signal fold, key on
> (block, pre-fold-code); see the takeover memory's 022 scope). Then buckets B/E/G/H/I.
>
> **DONE 2026-07-18: CMP-AUD-032 CLOSED — BUCKET C COMPLETE (flat cross-env
> schema pinning).** The flat cross-env families locked their header from the
> alphabetically-first readable file, so two identically-malformed or legacy sides
> compared as a clean MATCH (Highway Detail never called its exact recognizer; ID's
> canonicalizer returned an unrecognized layout unchanged). Fix: every flat family now
> pins its EXACT current export schema via a `header_canonicalizer` (the pattern Highway
> Log already used) — a shared `_flat_header_recognizer` factory over the vs-TSN
> `_TSMIS_HEADER[1:]` (RD/HSL/ID, unnamed columns included) / `highway_detail_columns.HEADER`
> (HD), returning None for anything else → an "unrecognized layout" refusal; `_id_canonical_header`
> refuses non-edition layouts (still bridges current↔legacy). The two PDF-conversion loaders
> (HSL-PDF reuses the Excel recognizer; RD-PDF pins its own 13-col print header with the
> On/Off + Ramp Type sentinels) pin the same way via the config path. **Census:** the bound
> 7.9 statewide exports (126 RD / 252 HSL / 252 HD / 217 ID) + both converted PDF headers —
> one consistent shape each, none carrying a leading Route, so pinning drops no real file.
> Two commits (`528e91c` XLSX + `62d1593` PDF). New `check_compare_env_flat_schema` (per-family
> recognizer matrix + end-to-end refuse/accept + PDF coverage); 5 fixtures
> (`check_compare_ramp_detail`, `_highway_sequence`, `_env_intersection`, `_baseline_matrix`,
> `check_matrix`) rebuilt from fake short headers onto real layouts (red→green). Offline gate
> **131/131** + ruff clean. **NEXT (bucket D): 046** (position-shifted header projection) +
> **022** (duplicate normalized categories — the `counts_from_rows` double-count; mind the
> CONTROL-TYPES signal fold, key on (block, pre-fold-code); see the takeover memory's 022 scope).
>
> **DONE 2026-07-17: CMP-AUD-019 CLOSED — the Ramp Summary producer now
> reflects its own audit reds (census-first, 126-route real-data verified).** Four
> coupled changes: (1) `record_has_data` requires the Total **+** ≥1 category in every
> printed section, so the `{route, total_ramps}` total-only phantom is rejected (dropped
> none of the 126); (2) new `reconcile_record` classifies each route against the censused
> `_TSMIS_RULES` partition contract — an **unexplained** gap (an exact block off, Ramp
> Types over the total, or an unknown/duplicate matcher row) → **PARTIAL** + names the
> route; the **explained** P/V Ramp-Types shortfall (the TSN-only dummy classes the
> Summary form never prints) → a **typed note**, stays COMPLETE; (3) new
> `schema_diagnostics` surfaces the ordered/case-sensitive matcher's renamed/duplicate
> blind spots (`match_schema` unchanged — still shared with the TSN parser); (4) cross-env
> `_load_ramp_summary_side` applies the same gate (sibling of CMP-AUD-018). **Census** on
> the bound 126-route 7.9 ssor-prod pull: 0 unexplained / 0 unknown / 0 duplicate, 9 routes
> / 22 P/V-residual ramps (P2+V20 = the same-pull Detail evidence). Real-corpus run:
> `complete`, 0 skipped/failed, note = "9 route(s) carry 22 ramp(s) in the TSN-only P/V
> dummy classes…". Red→green + new controls in `check_ramp_summary_partial`;
> `check_compare_ramp_summary` + `check_pdf_route_universe` fixtures rebuilt to
> fully-reconciling records (planted diff moved into a bounded Ramp-Types cell). Offline
> gate **130/130** + ruff clean. **NEXT (bucket D): 046** (position-shifted header
> projection) + **022** (duplicate normalized categories — note: the vs-TSN normalized-table
> duplicate guard already exists in `compare_intersection_summary_tsn`; re-verify scope);
> then buckets B/E/G/H/I.
>
> **DONE 2026-07-17: CMP-AUD-018 CLOSED — Intersection Summary cross-env now
> shares the consolidator's section-partition gate (bucket D opened).** The consolidator
> FAILs a layout-drifted route (a non-exempt block not summing to the route total — the
> MASTARM→MASTERARM shape), but the cross-env loader emitted the row WITHOUT that gate, so
> two identically malformed sides returned match / EVERYTHING MATCHES; a dropped Total also
> slipped both paths (`_layout_drift` returns None on a falsy total). Fix: one shared
> `consolidate_intersection_summary.record_problem` (require-Total + partition) called by BOTH
> the consolidator and `compare_env._load_intersection_summary_side` (a problem → loud skip
> naming the route, never a silent row); the vs-TSN path reads the consolidated already-gated
> workbook + shares strict count parsing, so it's protected transitively. **Census:** 434 real
> IS exports (both envs) — 0 drift, 0 data-without-Total → never false-fires. Red→green
> (pre-fix the cross-env loader silently includes a drifted/Total-less record; the consolidator
> accepts a Total-less data route). New coverage in `check_consolidate_intersection` +
> `check_compare_env_intersection`; the `check_consolidate_toctou` save-gate stub neutralizes
> the new validator. Also integrated **sol-001 reliability hardening** this session (merge
> `7a7f0e7`, F-01 closed `99b7ab2` — see STATUS.md). Offline gate **130/130** + ruff clean.
> **NEXT (bucket D): 019** (Ramp Summary one-field-partial predicate) + **046**
> (position-shifted header projection) + **022** (duplicate normalized categories); then
> buckets B/E/G/H/I.
>
> **DONE 2026-07-17: the MER-059 census CLOSED — dashed-district HL group
> headers are recognized, not glued onto Descriptions.** A centered `<district>
> <county> <route>` group header whose district renders as a long dash ("— MER 059"
> route 059 p5; "— SBD 058U" 058U p3) failed `GROUP_RE[0]` (`^\d{2}$`), so the
> TSMIS Highway Log (PDF) parser fell it through to the description branch and glued
> "— MER 059" onto the prior row's Description — the last same-source PDF-vs-Excel
> Description false diff. **Census** (all 252 HL prints): those two are the ONLY
> long-dash lines in the corpus (0 other centered long-dash, 0 long-dash anywhere
> else), so widening the district slot to a long dash (`^(?:\d{2}|[–—−]+)$`) captures
> only real headers. `GROUP_RE` is shared by the parser AND its evidence-adapter twin
> (`evidence_highway_log` reads `chlp.GROUP_RE`) → lockstep by construction. **Proof:
> one cell statewide** — route 059 row 39's Description drops the "— MER 059" tail to
> match the vendor Excel exactly (which carries no "MER 059" text); emitted count
> unchanged (162); 058U byte-identical; 250 others untouched. Red→green
> (`check_tsmis_pdf_parse.check_dashed_district_group_header` — `GROUP_RE` boundary +
> a WinAnsi em-dash fixture PDF through the real parser; the shared `_hl_fixture_pdf`
> gained an opt-in `win_ansi` mode). Offline gate **128/128** + ruff clean. **NEXT:
> the remaining triage buckets B/D/E/G/H/I** (the HL same-source sweep is fully
> closed; no more one-off census items pending).
> **DONE 2026-07-17 (latest): CMP-AUD-027 CLOSED — header-only routes no longer
> vanish from cross-env coverage (census-first).** A valid-header per-route XLSX with
> ZERO data rows appended no `[route, …]` row, so its route silently disappeared and the
> comparison could certify a clean match while a whole route present on one side was
> invisible (it errored only when the WHOLE side was empty). **Census** (the decision
> gate — legitimate data-less route vs anomaly): a read-only sweep of all 756 real
> per-route XLSX exports in the bound 7.9 corpora (RD 126 / HSL 252 / HL 252 ssor-prod +
> HD 252 ars-prod; min data-row count 1/5/2/2) found **ZERO header-only files** → a
> data-less export is anomalous. Fix: `_load_xlsx_side` now discloses a `count == 0` file
> LOUDLY into the same `skipped` incompleteness channel as the 030/031 skips (naming the
> route), so `_coerce_loaded_side` marks the comparison `partial` and the route is never
> erased; the whole-empty-side raise is unchanged. Never false-fires (no real export is
> header-only). Red→green (pre-fix `skipped == []`); 3 new tests in
> `check_compare_env_route_universe.py` (disclosure, sole-file error, the finding's exact
> end-to-end fixture → `completion="partial"` with route 002 named). Offline gate
> **128/128** + ruff clean. **NEXT: the MER-059 census** (route 059 p5 em-dash
> group-header-shaped line — scan all 252 HL prints, classify with evidence before any
> rule), then buckets B/D/E/G/H/I.
> **DONE 2026-07-17 (latest): CMP-AUD-063 CLOSED — the Sequence/Ramp PDF
> consolidators escalate an invalid post-mile code token to PARTIAL (census-first).**
> An unexpected post-mile PREFIX was logged but KEPT under a COMPLETE outcome, and
> Highway Sequence never validated its equate SUFFIX at all (a stray `Z` was
> silently accepted) — either alters the canonical PM key and can turn a schema
> anomaly into ordinary one-sided rows with no durable "source suspect" signal.
> Now a shared `pdf_table_lib.unexpected_pm_tokens` owns the membership rule (exact
> match against each parser's censused, VERSIONED `PREFIX_SET`/`SUFFIX_SET` +
> `PM_VOCAB_VERSION`; lowercase/joined/multi-char/unknown all count), each
> `parse_pdf` counts them into `stats["bad_tokens"]`, and `finalize` escalates
> `completion` to PARTIAL with a ⚠ note. `bad_tokens` drives COMPLETION only —
> never `skipped/failed_inputs` (the separate CMP-AUD-064 defect is untouched).
> **Census (the false-fire guard)**: a serialized read-only sweep of the bound 7.9
> ssor-prod corpus — HSL 252 PDFs / 60,493 rows / prefixes `{C,D,G,H,L,M,N,R,S,T}`
> / suffix `{E}`; RD 126 PDFs / 15,216 rows / prefixes `{C,L,M,R,S,T}`; both 0
> unclassified/stray — proves every real token ⊆ the accepted vocabulary, so both
> statewide consolidations STAY COMPLETE (no false PARTIAL). Red→green on the same
> defect input: pre-fix `('ok','complete')`, post-fix `('ok','partial')`. NEW
> `check_pm_code_vocabulary.py` (exhaustive membership matrix + hermetic fixture
> PDFs driving both consolidators end to end; clean render stays COMPLETE);
> `check_pdf_route_identity` stub base dicts gained `bad_tokens: 0`. Offline gate
> **128/128** + ruff clean. **NEXT: CMP-AUD-027** (header-only routes silently
> disappear from cross-env coverage), then MER-059 census → buckets B/D/E/G/H/I.
>
> **DONE 2026-07-17 (latest): the owner-run Intersection Detail comparison test —
> all 5 ID comparisons run statewide on the 2026-07-17 export; 3 fixes shipped, the
> two vs-TSN legs now agree.**
> - **(A) Excel-vs-TSN** — 5,092 diff cells (the reference canary; UNCHANGED by the fixes).
> - **(B) PDF-vs-TSN** — gained the two-line **Report View** the Excel leg already had
>   (**CMP-AUD-239**: shared `add_report_view` helper wired into `TSMIS_PDF_VS_TSN`;
>   NOT the same-source PDF-vs-Excel, whose TSN-specific soft/structural date
>   classification doesn't apply to two TSMIS renders), and dropped 5,100->5,092 after
>   **CMP-AUD-241** (owner-directed — "two identical descriptions shown as a mismatch is
>   not proper comparison, fix it"): 8 trailing-tab-only Description false positives (TSN
>   field-padding tabs the PDF print can't render) removed by `_norm_text`, which maps
>   tab/CR/LF whitespace to spaces on BOTH vs-TSN sides. Report-specific (the shared
>   engine's `_xl_trim` treats tabs as data by policy — untouched), re-applied on read by
>   `_normalized_row` so cached libraries need no rebuild, and interior content untouched
>   so genuine edits incl. the KER 046 `''F''` vs `"F"` quote still flag. **A and B are
>   now EQUAL: 5,092 / Description 4** (the 4 are real street differences + the quote edit).
> - **(C) PDF-vs-Excel (same-source)** — 0 diff cells / 0 one-sided. Perfect; Description
>   render normalization already correct.
> - **(D/E) new-vs-old cross-env** — was BLOCKED on the July-2026 LABEL-ONLY edition change
>   (`P`->`PP`, `S`->`PS`, INT Type/Eff-Date labels realigned, `Xing P/S`->`Int PS`).
>   **CMP-AUD-240** added `_id_canonical_header` to `compare_env.INTERSECTION_DETAIL` (the
>   Highway Log CMP-AUD-048 pattern; returns identity for a non-edition header so strict
>   same-layout equality + genuine-column-move refusal are preserved). Excel now aligns
>   16,459 intersections; PDF (native canonical header) matches EXACTLY — both 17,562 diff
>   cells / 0 one-sided, the expected data refresh (Int St Eff-Date 16,307 + H/G 682 +
>   suffix/Location). Offline gate **127/127** + ruff clean.
>
> **DONE 2026-07-17: CMP-AUD-034 CLOSED — the CONSOLIDATED `_load_tsmis`
> loaders bind their EXACT header.** The four consolidated TSMIS loaders read every
> field BY POSITION, but their gates established almost no semantics (HSL/HD: only a
> leading 'Route'; RD: `PM in h[:5] and len>=11`; ID: `len==36 and last=='Xing Line
> Lgth'`), so a block-shifted / junk-relabelled / wrong-report header was projected
> as the intended schema. Now the shared `compare_tsn_common.exact_consolidated_header_ok`
> binds each to its documented `_TSMIS_HEADER` exactly (relabels/shifts/insertions/
> deletions/wrong-editions refused). **Safety proven first** (statewide single-header
> per family + RD/HSL byte-identical across all six source/env combos + 7.9 edition).
> **Caller-trace completed**: `_load_tsmis` is polymorphic (HSL PDF-vs-TSN, HD/ID
> PDF-vs-Excel load the PDF-consolidated workbook through the SAME `_load_tsmis`), and
> each PDF consolidator's header was verified byte-identical to the Excel one, so one
> exact bind serves both shapes; RD's `_load_tsmis` is Excel-only (RD-PDF keeps its own
> 14-col gate). NEW `check_compare_consolidated_layout.py` (exact accepted; relabel/
> shift/insert/delete/route-only refused; the OLD gates shown accepting that junk;
> end-to-end shifted-workbook refusal per family). Real-corpus no-false-rejection: RD
> 472 / HSL 3,362 / ID 1,670 / HD 2,642 rows accepted + the ID PDF-consolidated
> workbook accepted (1,423 rows). Five synthetic-`c1..cN` fixtures updated to the real
> header (rows positional → no assertion moved). Offline gate **126/126**.
>
> **DONE 2026-07-17: CMP-AUD-030 + CMP-AUD-031 CLOSED — the cross-env
> flat XLSX loader's per-route universe is now faithful.** `_load_xlsx_side`
> (the shared cross-environment / baseline-matrix loader for Ramp Detail /
> Highway Sequence / Highway Detail / Highway Log) keyed each side off the RAW
> `..._route_<token>` filename token, so two silent-corruption holes lived in
> that mapping:
> - **031**: the token was used raw (or an arbitrary file stem when no `_route_`
>   pattern matched), never zero-pad-normalized — so `route_1` and `route_001`
>   keyed as two DIFFERENT routes (one route split into two one-sided rows) and a
>   canonical workbook named `totally_unrelated.xlsx` was promoted to route
>   `TOTALLY_UNRELATED` and cleanly matched. **Fix**: require the
>   `..._route_<n>.xlsx` naming contract (a non-route file is skipped LOUDLY,
>   never promoted from its stem) and run the matched token through the same
>   `_norm_route_key` normalizer the Ramp Summary path already used. `005S` stays
>   `005S`; `_route_from_name` (the Ramp Summary PDF fallback) is untouched.
> - **030**: no seen-route set existed, so two files resolving to the same route
>   on one side silently concatenated (a stale copy / split export doubling
>   coverage). **Fix**: a per-side `seen_routes` set; a repeat is skipped into the
>   existing `skipped` incompleteness channel, never concatenated.
> - **Proof**: NEW `check_compare_env_route_universe.py` (3 red→green fixtures by
>   git-stash — normalize, non-route rejection, duplicate disclosure — plus a
>   `005` vs `005S` positive control). **Output-safety**: the real ssor-prod
>   corpus loads BYTE-IDENTICALLY fixed vs unfixed — Ramp Detail
>   15,216 rows / 126 routes / routehash `fbbfdfc974e319d8` / 0 skipped, Highway
>   Sequence 60,494 rows / 252 routes / routehash `96808159b7c7d8d0` / 0 skipped
>   (on canonical names `_norm_route_key(m.group(1))` == the old
>   `_route_from_name(p)` exactly). Offline gate **125/125**. (027 — header-only
>   route presence — stays OPEN in the same function: its correct fix surfaces the
>   empty route in coverage rather than a plain skip, since some reports may
>   legitimately export a data-less route; handled as its own batch.)
>
> **DONE 2026-07-17: CMP-AUD-029 CLOSED — the generic cross-env XLSX discovery
> now filters Office owner-lock stubs.** `_find_input_dir` (the single glob
> chokepoint `_load_xlsx_side` + the Ramp/Intersection Summary + PDF-side loaders
> all pass through) dropped `~$`-prefixed names, matching the owner-lock filter the
> shared consolidator / Intersection Summary / `baseline_matrix` / `day_matrix` /
> `tsn_library` / `validation` already applied. A `~$` stub could open-fail into a
> skip and mark identical exports incomplete (then CMP-AUD-017 could cache the
> matrix cell green). Red→green in `check_compare_env_route_universe`
> (`test_029_owner_lock_ignored`: pre-fix a `~$hs_route_001.xlsx` stub → "could not
> open" skip; post-fix ignored, `skipped` empty). Output-safe (`~$` files exist
> only while Excel holds a file open; the real corpus has none → identical member
> set). Offline gate **125/125**.
>
> **INVESTIGATED 2026-07-17 — CMP-AUD-070 re-classified to OWNER-GATED (no code
> shipped).** A read-only agreement census on the real ID corpus (16,459 rows)
> proved 070's prescribed fix is output-affecting, NOT safe-by-construction:
> **259 rows** carry a genuine mainline-route (col 0) vs Location-route disagreement
> (e.g. `route_009` with Location `05 SCR 001`), so keying by the authoritative
> col-0 route would re-group all 259 and move the ID canary; the suffix switch
> (Location-derived → raw col-3) has a None-vs-`""` gap on every row plus **33**
> genuine differences. The core question — which route is authoritative when the two
> disagree — is a source-truth ruling for the owner + a probe of what the Location
> column encodes on those rows. Full census recorded in the CMP-AUD-070 finding.
> **This exhausts the safe-by-construction C-bucket refusal gates; the remaining
> C items (034 refuse-invalid-consolidated-layout is next-safe; 063 needs a token
> census; 027 + 070 are owner-ish/output-affecting) are a different, heavier class.**
>
> **DONE 2026-07-17: CMP-AUD-037 CLOSED — the direct-path
> normalization-freshness gate now covers all five families.** The matrix/
> library path already refused a stale library via the D2 certificate, but a
> classic FILE comparison trusted any workbook carrying the normalized sheet —
> so a library built by an older normalizer was silently compared (an
> otherwise-identical row split into "005" vs "5"). HSL v4 / HL v5 (their
> consolidators' markers) already closed their direct paths; the three
> XLSX-sourced families now do too:
> - **Shared mechanics** in `compare_tsn_common`: `write_normalization_marker`
>   (create_sheet + append — the write-only normalized workbook included) /
>   `normalization_marker_version(wb)` (0 on absent OR malformed — fail-safe) /
>   `require_current_normalization(wb, name, version, detail)`. Each normalized
>   workbook carries an in-workbook **"TSN Normalization"** marker sheet, written
>   by `tsn_library.build_normalized(marker_version=…)` (an opt-in param — RS/IS
>   and other callers pass nothing and stay unmarked).
> - **Gate + version**: each comparator's `_load_tsn` refuses a pre-current
>   library with a rebuild hint (**HD had NO freshness gate at all before**; RD/ID
>   keep their prior sidecar-shape refusals for the truly-old case, the marker
>   catching the newer shape-valid-but-stale case). `NORMALIZATION_VERSION` lives
>   in each comparator (RD 5, ID 5, HD 3 — the loader already imports the
>   comparator, so this direction avoids a cycle); the catalog mirrors it
>   (RD 4→5, ID 4→5, HD 2→3). Each is a MARKER-ONLY bump — the normalized rows
>   are byte-identical, so the D2 rebuild that adds the marker moves no count.
> - **Proof**: red→green by git-stash (all three ACCEPT a marker-less library
>   pre-fix, REFUSE post-fix); NEW `check_tsn_normalization_marker` (helper
>   round-trip incl. write-only + malformed→0; the catalog-mirror invariant; the
>   real `build_normalized` writer seam stamps + preserves the data sheet + writes
>   nothing when asked not to); per-family refusal/acceptance in each family
>   check; REAL-CORPUS rebuild of all three statewide libraries from their bound
>   raw XLSX (RD 15,410 rows, ID 16,626, HD 60,083 — each marked at the new
>   version, `_load_tsn` accepts the marked build + refuses a marker-stripped
>   copy) with the RD unmarked-vs-marked rebuild BYTE-IDENTICAL (additive-only).
>   Offline gate **123/123** (full CI 128 with the 5 JS checks).
>
> **DONE 2026-07-16: CMP-AUD-218 — Spot Check row matching is
> INDEPENDENT.** The Comparison sheet now carries a hidden trailing
> `__CMP_E2_KEY_V1_TOKEN` column — each row's opaque helper key as a LITERAL
> in both twins (injective, guarded, outside the visible filter/CF geometry;
> `_Layout.c_token`; the Excel-limit guard counts it). Spot Check pulls the
> selected row's token (`M12 = INDEX(Comparison!<token col>, $C$6)`), MATCHes
> it into each side's literal "Key (helper)" column (`K12`/`L12`), and
> `$C$12`/`$F$12` — the cells every field lookup and the K/L independent
> recomputation ride — display those INDEPENDENT rows; the one-sided callout
> rides the independent membership; the new Row-integrity line (row 14, loud
> CF) EXACT-compares Comparison's claimed trow/nrow/status against the
> derivation, and is the ONLY claimed-link consumer on the sheet. F_FIRST=16
> and every pinned Spot geometry unchanged; counts/status/display semantics
> byte-identical. Red→green under installed Excel: pre-fix BOTH finding
> forgeries (consistently relinked pair; falsely one-sided status/link set)
> showed all-OK; post-fix both say CHECK (per-field AND Row integrity) while
> the untouched workbook stays all-OK. Permanent gates:
> `check_compare_audit.test_p5_spot_row_matching_independent` (structural,
> both twins) + `check_compare_equality_policy --excel` (plants both
> forgeries → CHECK via `CalculateFullRebuild`; CI stays hermetic); the
> keyfield/equality-policy width pins updated to the new physical last
> column. Real corpus (ssor-prod 7.9 HSL PDF-vs-Excel, 60,493×60,494):
> counts canary-exact 1,410/3,721; token column complete + injective in both
> twins; clean COM rebuild all-OK; the planted relink says CHECK at scale;
> Summary SELF-CHECK all OK. Gate 121/121 + ruff. The frozen
> `check_phase8_highway_sequence_summary_spot.py` witness models the PRE-fix
> behavior — a post-fix Spot audit needs a NEW instrument version.
> CMP-AUD-214 (the Spot banner-overwrite display defect) stays open for
> Wave 5.
>
> **DONE 2026-07-16 (earlier): CMP-AUD-220 + the 197 HSL half — the
> assignment/verdict split is live engine-wide and the product is
> ORACLE-EXACT on every Highway Sequence leg.**
> - `pair_occurrences_by_similarity` now assigns every within-cap duplicate
>   group by the source-identity objective — lexicographic (all-compared-field
>   diff count, summed char edit distance, |position gap|), one compared-cell
>   pass per candidate (`_pair_cost_components` + the oracle-mirroring
>   `_char_distance`), encoded order-preservingly into the exact solver; the
>   D3.2 smallest-vector tie rule and the 100k capped semantics are unchanged.
>   Verdicts/counts stay asserted-only. New `SOURCE_PAIRING_ALGORITHM` traces
>   carry additive `objective`/`objective_total`/`objective_positional`
>   triples (monotonicity binds the OBJECTIVE — identity may legitimately cost
>   more asserting cells than file order); v1 payloads keep their invariants,
>   stay readable, AND serialize byte-identically (None fields omitted — the
>   41,000-trace sidecar scale pin still measures 16,795,872 bytes exactly).
>   HSL's `_v` gained the shared `decode_ooxml_escapes` (byte-equivalent to
>   openpyxl's unescape = the oracle's xlsx reading).
> - **Corpus proof (ssor-prod 7.9 + the bound 12-PDF TSN v4 build): the
>   PRODUCT engine lands on the Stage-8 oracle table EXACTLY on all three HSL
>   legs** — Excel 4,894 rows / 5,589 cells {Desc 4,894, FT 695}; PDF 4,916 /
>   5,001 {4,916, 85}; same-source 1,410 / 3,721; all shapes exact; zero
>   literal `_x000d_` survives the loader. The independent oracle-objective
>   recount and the same-source hard-assert harness both pass unchanged.
> - **Family re-bless**: RD (3 legs, the one 101/LA/1.284 group) and ID
>   (3 legs, 16/16/18 groups) pair BYTE-IDENTICALLY under both objectives —
>   no count moved. HL Route-1 exact on the locked 299/18/69/221/969 canary;
>   the June statewide diagnostic pair re-pairs 57/1,002 groups toward
>   full-content identity (asserted cells in changed groups 457→500; 96/16
>   one-sided membership moves) — measured and recorded, not canary-bound.
>   **HD statewide was NOT re-measured** (no consolidated input on the dev
>   PC; golden fixtures pass) — re-measure before any HD statewide re-bless
>   claim. Profile under the cap: adversarial 316×316 all-distinct 17.4s
>   (no real group exceeds ~12 rows), realistic near-cap 1.1s, 1×100k 0.9s.
> - Checks: `check_compare_pairing_policy` (component pins + the
>   source-identity fixture + the finding's mutation tests),
>   `check_comparison_contract` (v2 round-trip/rejections/legacy bytes),
>   `check_comparison_sidecars` (v2 persistence), `check_compare_cancellation`
>   (the new cost seam), `check_compare_tsn_common` (decode ==
>   openpyxl byte-for-byte), `check_compare_highway_sequence_tsn` (`_v`
>   decode pins). Harnesses: this session's scratchpad
>   `verify_families_220.py` / `verify_hsl_corpus_220.py` / `profile_220.py`
>   (+ the a5532b5-era `verify_hsl_oracle_objective.py`/`verify_same_source.py`
>   rerun as-is).
> - Remaining under 197: only RD's vs-TSN family decision (census whether the
>   four RD `_x000d_` cells' TSN partners differ anyway; RD-79 preserved bytes).
>
> **DONE 2026-07-16 (same day, later): the same-source render-artifact fix**
> (owner-reported ID PDF↔Excel false positives; commit a5532b5, CI green):
> `compare_tsn_common.same_source_render_text` (OOXML `_xHHHH_` decode incl.
> `_x005F_` literals + edge-whitespace padding; PhysicalKey passthrough) at the
> load boundary of the three PDF-vs-Excel flavors ONLY. Corpus: ID 16,459/0/0
> (only the real 108/TUO HG defect remains); RD 15,216 fully identical; HSL
> 1,410/3,721 == the oracle EXACTLY. The owner's same reply approved CMP-AUD-220
> (recorded in the D3 gate doc).
>
> **DONE earlier 2026-07-16 — the whole HSL family in one commit
> (CMP-AUD-045-HSL / 155 / 156 / 158 / 159 / 199 / 204):**
> - **Normalizer v4** (`consolidate_tsn_highway_sequence`, catalog bump 3→4 + a
>   `TSN Normalization` marker sheet the loader gates on): pointer distance tokens
>   verbatim with a refusal on any foreign token (156), the 46 pre-county equates
>   conserved with their blank County (158), single-space wrap joins (159), and the
>   CMP-AUD-155 claims capture (cover NOTE policy + identity band exactly-once per
>   document; per-route directions with conflict refusal; `_cross_member_claims`
>   refuses a member from a different pull) riding `producer_extra` → sidecar →
>   per-run Notes via `_schema_with_claims`.
> - **Typed identity everywhere** (045): `_physical_pm_key` — canonical
>   (Route, County, complete GLUED postmile "R001.000E"; the one family whose
>   canonical keeps the suffix), reserved `"(county not printed)"` /
>   `"(no postmile printed)"` markers for the legitimately blank rows (46 TSN
>   annotations; 5 TSMIS PM-less rows per render — both corpus-proven), claims
>   lossless; wired into `_tsmis_row`, `_load_tsn` (v4-gated), the NEW same-source
>   loader, and `compare_env.HIGHWAY_SEQUENCE` via `physical_key_builder` (engages
>   only on the real shape: County named + PM flanked by the two UNNAMED columns;
>   else logs + falls back). **Both KNOWN_RED promoted → the identity gate is
>   10 green / 0 known-red.**
> - **CMP-AUD-199**: PDF-vs-Excel keys WITHOUT the suffix; "PM Suffix" is a compared
>   column; ALL columns asserted; descriptions verbatim both sides
>   (`compare_highway_sequence_pdf.SS_HEADER/_SS_SCHEMA/_tsmis_row_same_source`).
> - **CMP-AUD-204**: `_desc_plain` (TSN + same-source, verbatim) / `_desc_tsmis`
>   (own-route label only, canonical token compare, `.lstrip()` per 205's rule);
>   evidence projection side-aware.
> - **Corpus verify (ssor-prod 7.9 pair + the 12 bound raw PDFs)**: normalized
>   69,804 rows / 46 blank-county / 283+282 pointers / no comma / 154 prefixes /
>   directions {S-N 190, W-E 172, E-W 5, N-S 2}; all three leg SHAPES ==
>   `EXPECTED_CURRENT_LEGS` exactly; re-pairing the product-loaded rows under the
>   ORACLE's assignment objective reproduces every per-field count EXACTLY (+197's
>   four `_x000d_` cells unescaped) — and the live product's asserted deltas
>   (-7 = -10 Desc +3 FT Excel; -6 = -9 +3 PDF) equal CMP-AUD-220's own bound
>   reconciliation arithmetic digit for digit. Zero unexplained residue.
>
> **✅ CMP-AUD-220 UNBLOCKED → IMPLEMENTED (2026-07-16): the owner approved the
> recommendation** (*"Whatever you did is approved as long as it results in all
> correct comparisons"*) — the approval record is appended to the D3 gate doc
> (assignment/verdict split: the source-proven objective may drive ASSIGNMENT;
> counts/verdicts stay asserted-only). Implemented the same day as option (B)
> exactly — see the DONE record above. The original memo, kept for its analysis:
> - **The conflict.** `comparison-phase3-decision-gates.md` fixed-architecture
>   item 5 (owner-approved 2026-07-12): *"Duplicate-pair cost is computed only from
>   the same asserting compared-cell equality state. Context/non-asserting cells
>   cannot influence assignment."* CMP-AUD-220 (verified Stage-8, AFTER that
>   approval) proves that objective changes WHICH physical occurrence pairs with
>   which relative to source truth in 445/448 Excel and 357/360 PDF HSL duplicate
>   groups, and its correction requirement mandates the source-proven objective —
>   the oracle's `(all-field diff count, character edit distance, |position gap|)`
>   for ASSIGNMENT while the VERDICT stays asserted-only ("pairing identity and
>   asserting verdict are separate decisions"). Both this batch's live measurement
>   and the finding's bound arithmetic agree digit-for-digit on the effect
>   (asserted −7 = −10 Desc +3 FT Excel; −6 = −9 +3 PDF vs the oracle).
> - **The options.** (A) Keep item 5 → the product's assignments stay a
>   permanently-attributed distance from source truth (the route-152-style
>   occurrence swaps stay possible wherever context distinguishes duplicates);
>   220 gets dispositioned "by approved design", contradicting its correction
>   requirement and the source-first rule. (B) Approve 220's split: context/source
>   fields MAY determine assignment (the oracle objective), counts stay
>   asserted-only — a compare_core-locked change + an all-family re-bless
>   (RD-79/ID-79 exact numbers, HL Route-1 969, all golden checks; HSL's asserted
>   counts MOVE to 5,589 / 5,001 / 3,721+4; this batch's scratchpad harnesses
>   `verify_hsl_corpus.py` / `verify_hsl_oracle_objective.py` are the re-verify
>   pattern). (C) Something narrower (e.g. per-family opt-in via CompareSchema).
> - **Recommendation: (B)** — the north star is "properly represent the data",
>   220's evidence is source-owned and exactly reconciled, and (B) preserves
>   item 5's real intent (context never inflates COUNTS) while fixing what it
>   got wrong (identity ≠ verdict). Costs: the Levenshtein cost component must be
>   profiled under the 100,000-cell cap; the typed trace/tie-break vocabulary
>   needs a deterministic extension (the oracle's position term already breaks
>   most ties); every family re-blesses.
> - ~~Until the owner appends an approval record to the D3 gate doc, do NOT touch
>   the pairing objective.~~ The approval was recorded and the batch shipped —
>   see the DONE record above.
>
> **DONE 2026-07-17: the HL 157/045 batch — CMP-AUD-157 closed, 045-HL
> integrated, TSN Highway Log normalizer v5.**
> - **The owner qualifier is the route suffix (proven, not inferred).** The
>   full-corpus census found exactly 19 four-token group headers; their
>   (route, letter) combos are exactly TSMIS's ten suffixed routes (005S 008U
>   010S 014U 015S 058U 101U 178S 210U 880S; 317 rows across 11
>   (district,county) sections — 005S 47, 008U 6, 010S 110, 014U 16, 015S 53,
>   058U 6, 101U 11, 178S 12, 210U 41 = LA 7 + SBD 34, 880S 15). Row-verified:
>   TSMIS 101U's 8 rows are postmile-for-postmile a subset of the
>   "01 MEN 101 U" section (equate included), and the print's own
>   COUNTY/ROUTE totals for suffixed sections are ALL-ZERO (22/22 lines) —
>   the source itself excludes them from the base route. v5 keys those rows
>   as the suffixed route; a non-single-letter 4th token (or a 5th) refuses.
> - **v4 dropped real printed Descriptions**: the zero-residue instrument
>   found asterisk-leading desc-band lines eaten as totals — exactly FOUR
>   rows statewide (065/R009.327 "**** CODE ACCIDENTS TO"; bare "*" on
>   041/031.050, 041/009.920, 145/005.010), and the TSMIS export prints the
>   SAME text on the SAME four rows, so every one was a manufactured false
>   Description difference until now. v5 conserves them; totals star lines
>   print left of the desc band.
> - **CMP-AUD-157 claims + reconciliation**: `tsn_source_claims` carries the
>   per-document ownership manifest (2,363 header occurrences, rows sum
>   60,083), the three per-row ADT claims (token-split around the P/S flag —
>   immune to the 448pt window overhang; digest-bound;
>   `tsn_only_no_tsmis_column_conserved_by_digest`), every typed totals block
>   (wrap-rejoined across page breaks INCLUDING past the reprinted page-top
>   group header; stranded keyword/value halves conserved as stray
>   fragments), report identity (OTM52010 · 09/15/25 · title · cover year
>   2025; per-page and cross-member agreement enforced), and the
>   reconciliation record. HARD GATES: TOTAL=CONST+UNCONST on every parsed
>   mileage line; suffixed sections all-zero; zero unexplained below-band
>   residue (refusal lists it). RECORDED (disclosed, never certified):
>   route/county totals vs additive NA-aware MI sums (the print's
>   odometer-based accounting), volume Length/DVM tracking.
> - **Wiring**: catalog normalization_version 4→5 (D2 auto-rebuild); the
>   marker sheet + `_load_pair_tsn` gate refuse pre-v5 TSN files in BOTH
>   vs-TSN flavors (PDF-vs-Excel ungated — closes CMP-AUD-066's HL
>   PDF-vs-TSN instance as a side effect); `_schema_with_claims` writes
>   Legend + a claims Notes sheet.
> - **Gates**: NEW `check_tsn_highway_log_claims` (26 pins, hand-rolled
>   fixture PDFs through the production pdfplumber pipeline —
>   `build/_hl_fixture_pdf.py` shared writer; red-proven by git stash);
>   identity gate 11 green / 0 known-red
>   (`test_highway_log_route_and_location_identity`); marker-gate +
>   Notes pins in `check_compare_highway_log`; isolation +
>   district-source-contract fakes updated to the 3-tuple/v5 contract.
> - **Corpus (the 12 live-library prints)**: build complete — 12 documents,
>   380 per-route members (369 base + the 11 suffixed sections = exactly the
>   route-totals census), 60,083 rows, 11 suffixed sections, print identity
>   agreed. **Route-1 canary re-blessed EXACT** (299/18/69/221/969, all 30
>   per-field counts identical, 8,970 asserted; the v5 per-route TSN rows are
>   tuple-identical to the frozen HL-R1-E1 input; new input filed as
>   `ground-truth/inputs/tsn_highway_log_route 1 v5.xlsx` and bound in the
>   bindings doc). Corpus verify PASS: 60,083 rows / 273 routes (263 + ten
>   suffixed, counts census-exact) / the four recovered descriptions match
>   the TSMIS-side rows / ownership sums 60,083 over 2,363 occurrences /
>   tcu 2,914 clean ×12 docs / suffixed-zero 22/22. **Statewide TSMIS-vs-TSN
>   v5 measured reference** (7.9 ssor-prod TSMIS 51,884×252 vs TSN v5
>   60,083×273; ~10-month vintage gap — reference, never a match target):
>   48,351 paired / 3,533 / 11,732 / 39,623 differing rows / 140,643 cells /
>   1,437,881 asserted — and ALL ten suffixed routes now pair (v4 had their
>   284 TSMIS rows structurally unpairable); 21 TSN-only routes stay honestly
>   one-sided (vintage). Full numbers in the bindings doc. **The v4-vs-v5
>   statewide row-diff proof is EXACT** (same 12 raw prints, HEAD module vs
>   v5): 60,083 rows both; exactly 317 rows moved base→suffixed route;
>   exactly the four desc-recovered rows; 0 unexplained v4-only, 0 unmatched
>   v5-only — every other row byte-identical (the corpus-level form of 157's
>   source-only mutation test).
>
> **DONE 2026-07-17 (after the HL batch): CMP-AUD-050 — PDF conversion
> enforces a route universe.** Both paths keep a route→source map and REFUSE
> instead of absorbing by file order: the shared `run_pdf_conversion` driver
> (all five table-PDF consolidators) errors on a blank route identity or a
> second PDF claiming an already-converted route (both source PDFs named;
> the combined workbook not written; last-good preserved; the old
> warn-overwrite-double-count path is gone), and Ramp Summary's collection
> loop refuses duplicates the same way while a populated no-route record
> becomes a named FAILED input (loud ⚠ INCOMPLETE banner, PARTIAL, counted)
> — never a complete workbook with a blank Route. NEW
> `check_pdf_route_universe` (12 pins; 8 pre-fix failures by git-stash).
>
> **THE UNOWNED-FINDINGS TRIAGE (2026-07-17) — the sweep's deliverable.**
> First, 17 stale statuses were reconciled with their own remediation
> records (`66562c7`): 020/021/023/076/135/146/183/184/185 tables now
> mirror their Resolved records, 098/115 their partials, and the six
> HSL-batch findings (155/156/158/159/199/204) are Remediated in both the
> table and the record Status lines. **112 findings remain open**, bucketed:
> - **A. RE-VERIFIED 2026-07-17 (probes recorded in each finding):** 065
>   CLOSED by 199 (context_fields empty — all columns compared). 040 file
>   half CLOSED by 066 (the same file refuses BOTH role gates,
>   probe-verified); its folder run-root/subfolder aliasing half stays open
>   (→ D/E). **037 CLOSED 2026-07-17** (all three XLSX-sourced families now gate
>   the direct path: RD v5 / ID v5 / HD v3 in-workbook "TSN Normalization"
>   markers + `_load_tsn` refusals — HD's loader had none before; the shared
>   `compare_tsn_common` helpers; the mirror invariant gated; marker-only bumps,
>   rows byte-identical on the real corpus — see the DONE block above). 006
>   CLOSED the same day: the RD physical identity's postmile component is
>   DECIMAL-canonical (`compare_tsn_common.decimal_pm`; ID's `_decimal_pm`
>   delegates), so `9.6`/`9.600`/`009.600` are ONE ramp and the zero
>   variants ONE zero. Statewide coincidence census (all three real sources,
>   244 route/county groups): ZERO norm-vs-decimal partition merges —
>   pairing identical, every count canary holds by construction; the visible
>   delta is the canonical-key DISPLAY on 1,755 trailing-zero PM texts. Gate
>   127/127; identity gate back to 11/0. 071 NOT closed by 050 (different
>   surface: the COMPARATOR's TSMIS loader) — stays bucket C.
> - **B. PDF-parser robustness (HD/ID):** 051–062 + 044 — a dedicated
>   parser-hardening wave (spill/orphan/fallback/truncation/vestigial/
>   cancellation classes).
> - **C. Loader/validation contracts:** 027/028/029/030/031/032/033/034/
>   036/063/070 — refusal-first loader wave.
> - **D. Cross-env validation:** 018/019/022/046.
> - **E. Matrix/day/GUI lifecycle:** 010/013/016/072/073/074/079/082/083/
>   084/088/089/091–104 (the largest bucket; mostly P2 state-machine
>   honesty).
> - **F. Evidence truth:** 106/107/108/109/110/112 + 208/209/210 (the
>   Stage-10 evidence-gate arc; 210 is now UNBLOCKED by 067's same-source
>   schemas — the adapters can ride them).
> - **G. Source-semantics / vendor data:** 009/038/039/042/043/133/138/
>   142/144/145/186/192 (several are data facts to conserve/expose rather
>   than code defects; 192 is a stale vendor payload fact).
> - **H. Stage-8 instrument hardening (non-product):** 187/206/211/212/
>   213/215/216/217/219/221–237.
> - **I. Labels/docs trivia:** 014/015/086 + the P3 tail.
> The ONE remaining census from the HL same-source sweep — the "— MER 059"
> dashed-district group header — is **CLOSED 2026-07-17** (census-proven the only
> two long-dash lines statewide are real group headers; `GROUP_RE` widened to accept
> a dashed district; one cell corrected on route 059, matching the Excel; see the
> latest DONE block above). **Next actionable
> batch: the C-bucket refusal-first loader gates** — the same
> red→green-refusal pattern as 037/050/066. **028 CLOSED 2026-07-17** (the
> cross-env `_resolve_key_field` fell back to column 0 when the configured key
> column was missing → two key-less workbooks returned a false MATCH; now it
> raises, the `_schema` call site returns a typed error, all four keyed adapters
> covered + the end-to-end fail-closed fixture). **033 CLOSED 2026-07-17** (all
> four normalized `_load_tsn` loaders now bind the exact `['Route']+SHARED_HEADER`
> prefix + documented sidecars via `compare_tsn_common.require_shared_header_prefix`
> before reading positionally — pre-fix a reordered header was read column-by-column
> and mis-mapped; the sidecar list is comparator-owned and mirror-gated; red→green
> across all four + the real libraries still load). **036 CLOSED 2026-07-17** (the
> Ramp Detail (PDF) source gate accepted a fabricated four-column
> `Route/Location/PM/On-Off` workbook and expanded it with blank fields — it now
> requires the exact PDF-consolidated width + the trailing On/Off/Ramp Type
> sentinels; red→green + real 324-row consolidation still loads). **Next
> candidates (pick by tractability): 070** (the Intersection loader derives Route
> + Suffix from Location instead of the explicit source fields — but it touches
> the identity derivation, so it is output-affecting and needs oracle
> re-confirm), **034** (versioned positional-layout contracts for the CONSOLIDATED
> TSMIS `_load_tsmis` loaders — HARDER: the RD/ID consolidated headers are
> column-SHIFTED, so validate the documented shifted signature not width), or the
> lighter **030/027/063**. **F's 210 is DEFERRED**: it is a multi-part evidence FEATURE (new
> Excel-cell image evidence + a PDF-vs-Excel Matrix hook + UI camera un-gating +
> the triangle ledger), not a single-batch correctness fix — it needs its own
> mini-plan and should not be started as a sprawling incomplete change. After
> the C gates + the MER-059 census (all DONE): 210's feature, then buckets
> B/D/E/G/H/I. (Bucket A is DONE: 065/040-file/006/037 closed, 071 → C.) HD-Excel
> county stays vendor-blocked — never infer it.
>
> **DONE 2026-07-17 (after 067): the TSMIS-PDF HL star-description
> recovery — the TSN-v5 mirror.** The star-guard is POSITIONAL now: a
> left-margin totals star (x0 ≈ 35 < col0_right) still closes the open row;
> a star line INSIDE the description band (x0 ≈ 156 — "**** CODE ACCIDENTS
> TO" on 065 R009.327 + the three bare "*" rows on 041/031.050, 041/009.920,
> 145/005.010) is a PRINTED description and now attaches like any other
> description line (`consolidate_tsmis_highway_log_pdf` + the
> `evidence_highway_log` LOCKSTEP twin; conservative close-and-drop stands
> before geometry exists). Red→green in `check_tsmis_pdf_parse
> .check_star_descriptions` on a rect-bearing fixture PDF
> (`_hl_fixture_pdf.make_pdf` gained `rects_per_page` — the TSMIS HL parser
> windows on zebra rects) incl. the totals-close and adapter-twin pins; all
> four REAL rows recovered on the ssor 7.9 prints (values == the vendor
> Excel == TSN v5). Statewide same-source rerun: Description class **5 → 1**
> (only the MER-tail census case remains), fully identical rows 51,261 →
> **51,265** (+4 = exactly the recovered rows), 620 cells / 619 rows, every
> other class byte-unchanged (LB T-W 608, Sig Chg 11, 2 PDF-only). Gate
> 127/127. The parsing doc's line-classification section now pins the
> positional rule.
>
> **DONE 2026-07-17 (after 066): CMP-AUD-067 CLOSED — same-source
> projections separated from cross-system normalization in all four
> families.** Probes first (HSL fixed by 199/204; RD never had an instance;
> ID/HD/HL reproduced), then per family: ID verbatim values on the shared
> 045 pairing key (`_tsmis_row_with` seam — J→S fold + display rewrite
> gone); HD `SS_HEADER` + "PM (raw)" compared cell + verbatim NA (canonical
> pairing kept — the finding's own hatch); HL "Location (raw)" compared
> cell in the PDF-vs-Excel flavor only (§7b key + ditto conventions
> UNTOUCHED; the stale "PDF-vs-Excel unaffected" comment was
> probe-refuted). NEW `check_compare_same_source` mutation matrix (5 red
> pre-fix + HSL/RD guards); gate 127/127. Statewide (fresh consolidations,
> zero refusals under the 049+066 stack): ID **16,459/0/0 + exactly the one
> real 108/TUO HG cell** (no-delta re-bless); HD **topology == the v0.26.0
> reference exactly** (50,730/50,171/559 rows/1,019 one-sided) with
> verbatim cells 1,622 incl. the newly-visible PM (raw) 5 / NA 6 / PS 5;
> HL measured reference **51,884/51,261/623 rows/624 cells/2 PDF-only**
> {LB T-W 608 = the vendor blank-width bug, Sig Chg 11, Desc 5;
> Location (raw) 0 statewide — latent, matrix-guarded}.
>
> **DONE 2026-07-17 (after the 049 closure): CMP-AUD-066 CLOSED — PDF-role
> provenance.** Every workbook written FROM PDFs carries a very-hidden
> versioned `TSMIS PDF Conversion` marker (per-route via
> `write_route_workbook(pdf_source_marker=True)` — OPT-IN because the TSN HL
> consolidator shares that writer and stays unmarked; combined via
> `run_pdf_conversion`'s decorate wrapper, append()-based for the write-only
> combine). HL/HSL/HD/ID flavors enforce roles at load
> (`compare_tsn_common.require_pdf_source` / `reject_pdf_source`): the
> TSMIS (PDF) side requires a valid marker (unmarked/pre-marker → refusal
> with the re-consolidate hint = the legacy path), the TSMIS (Excel) side
> rejects ANY marker presence (malformed included — `pdf_source_marker_state`
> fails closed, -1), the vs-TSN flavors' PDF sides gate identically, TSN
> sides keep v4/v5. RD needs no gate (its 13-col PDF header already rejects
> the Excel shape — the finding verified that itself). Proof: NEW
> `check_pdf_role_provenance` (15 red pre-fix — every mismatched-role run
> returned ok), gate 126/126 (check_compare_highway_log's PDF-side fixtures
> now marked like real conversions), REAL e2e: the route-051 HL conversion
> stamps both artifacts, the honest real pair vs the vendor Excel compares
> 82/82 identical, swapped roles refuse. Operational: pre-marker PDF-sourced
> workbooks (stores/old runs) refuse on the PDF role until re-consolidated
> once — the message says so.
>
> **DONE 2026-07-17: CMP-AUD-049 CLOSED — all three halves; the document's
> own route claim is now the authoritative per-route identity everywhere.**
> - Direct-compare half (earlier commit `63df86d`):
>   `compare_tsn_common.require_per_route_identity` in
>   `compare_highway_log._load_pair` (all three HL flavors) — mismatched or
>   token-less per-route filenames refuse; Route-1 re-verified 969.
> - Converter half: `pdf_table_lib.reconcile_route_identity` in all five
>   convert_ones — missing/conflicting/filename-disagreeing claims are
>   NAMED FAILED inputs (PARTIAL); a token-less filename converts under the
>   document's route. In-document sources: HSL/RD per-data-page banners
>   (captured in the previously-skipped band; `stats["doc_routes"]`), HD's
>   "Ref Date: … Route NNN Page N" banner on spaceless group text BEFORE
>   the geometry gate, ID's cover "ROUTE : NNN" REPORT-PARAMETER
>   (`COVER_ROUTE_RE`; the census PROVED the per-record Location cells
>   cannot identify the document — 118/217 real prints carry multi-route
>   Location sets because an intersection with another route prints the
>   OTHER route's mainline; the first, rows-based census leg caught this
>   before the wrong rule shipped), HL's cover line now authoritative (the
>   old WARN-and-use-filename path is gone).
> - Evidence half: every adapter's locate_tsmis captures the same claims in
>   LOCKSTEP and raises `pdf_table_lib.RouteIdentityError`
>   (`require_document_route`) on non-confirmation; the engine's extracted
>   `visual_evidence._locate_tsmis_sources` excludes such PDFs loudly (⚠ +
>   misses) — a renamed foreign-route PDF can't be captioned as the
>   requested route.
> - Proof: NEW `check_pdf_route_identity` (helper contract + 5-family rule
>   flows + real-fixture parser/adapter pins + engine exclusion; 34 pins
>   red pre-fix, adapters "did not raise" pre-fix; gate 125/125).
>   Statewide census through the PRODUCTION parsers, bound 7.9 sets, ZERO
>   refusals: RD 126/126 (15,216 rows) · HSL 252/252 (60,493) · HD 252/252
>   (51,206) · HL 252/252 (51,886) · ID 217/217 cover-based (16,459; 0
>   record-less — the 35 intersection-less routes have no PDF at all).
>   Real e2e: RD 004/051/880S convert COMPLETE; a REAL renamed print (880S
>   content as `…route_002.pdf`) refuses loudly with both routes named; all
>   five adapters locate real PDFs (incl. 008U/178S/020) with zero
>   refusals. Ramp Summary needs no change (route already document-parsed;
>   050 covers its refusals).
>
> **The 067 census — PROBED 2026-07-17 (the finding's exact mutations
> replayed against the CURRENT flavors, fixtures under the 066 marker;
> scratchpad probe_067_mutations.py / probe_067_b.py, session 119c7c70):**
> - **HSL: FIXED.** PDF desc "001/JCT 5" vs Excel "JCT 5" FLAGS (1 differing
>   cell) through CMP-AUD-199/204's same-source loader.
> - **RD: clean.** No 067 instance (the finding lists none); a Description
>   spot-mutation flags verbatim ("EB ON FR MAIN ≠ EB ON FR OTHER").
> - **ID: OPEN, reproduced.** The folded field is "Ctrl Type" (consolidated
>   index 12; index 11 "Ctrl T" is compared verbatim): PDF `J` vs Excel `S`
>   → "EVERYTHING MATCHES" (the `_norm_control_type` J→S fold erases it);
>   PDF `J` vs Excel `A` → flags but DISPLAYS the rewritten "S ≠ A".
> - **HD: OPEN, both reproduced.** PDF PM "000.100R" vs Excel "000.100"
>   under HG R → "EVERYTHING MATCHES" (`pm_canon` fills the R/L from HG and
>   the projected token is ALSO the key, so the lost text can't appear as a
>   compared cell); PDF NA "" vs Excel NA "A" → "EVERYTHING MATCHES" (the
>   TSN-only NA crosswalk).
> - **HL: OPEN (not re-probed — correctness-locked).** The roadbed-canonical
>   key normalizer infers Excel `000.100` → `000.100R`; read
>   docs/highway_log/comparison-study.md + the Phase-3 decision gates BEFORE
>   touching; "surface canonical and raw identity separately" is the
>   finding's own escape hatch (canonical stays the PAIRING key, the raw
>   Location becomes a compared cell in the PDF-vs-Excel flavor only —
>   flavor-scoped CompareSchema opt-in, never a shared-engine edit).
> Implementation per family (ID → HD → HL): a same-source projection that
> keeps the 045 physical PAIRING key but projects value cells VERBATIM
> (same_source_render_rows' OOXML/tab-padding equivalences stay; every OTHER
> normalization must re-justify as a documented same-source render
> equivalence or drop), the probe cases as red check pins, and a statewide
> PDF↔Excel canary re-bless with every delta class adjudicated (ID current
> reference 16,459/0/0; HD 50,171/50,730 + 1,019 one-sided).
>
> **DONE 2026-07-16 (after 047/048): the HD statewide re-measure — EXACT.**
> The bound 7.7-bundle harness re-run under the post-220 objective
> reproduces **48,644 / 2,599 / 11,439 / 208,596 {RU Eff 48,211}**
> digit-for-digit (consolidate complete; TSN normalize 60,083/273 exact) —
> the assignment-objective change moved nothing in HD statewide, closing the
> "awaits re-measure" disclosure (recorded in the bindings; the PDF↔Excel
> self-check leg's 2/5 one-sided vs the pre-v0.26.0 README's 3/5 is the
> documented v0.26.0 HD-PDF parser fix, not a vs-TSN fact).
>
> **THE HL COUNTY/COLLISION CENSUS (2026-07-16, the 045-HL unblock —
> measured over the 12 live-library district prints with the production
> parsing primitives, county tracked from the group headers the parser
> currently grammar-checks and then DISCARDS):**
> - Inventory: **60,083 data rows** (== the known library row count exactly)
>   across 12 districts / **65 district-county groups** / 263 routes.
> - Duplicate (route, verbatim Location) groups statewide: **798** (728 pairs,
>   the rest 3–10); **437 span more than one COUNTY; 273 span more than one
>   DISTRICT** (route 001 @ 000.000 exists in EIGHT counties). County
>   genuinely distinguishes repeated postmiles within a route — on the TSN
>   side.
> - **The TSMIS Highway Log export has NO county column** (its 31 columns
>   carry the numeric "Cnty Odom" only, which IS a compared column and
>   already feeds the 220 source-identity assignment objective). County can
>   therefore NOT be a two-sided key component; the honest 045-HL identity is
>   (Route, canonical Location) + occurrence pairing under the source-identity
>   objective, with **district/county (+ the CMP-AUD-157 owner qualifier,
>   e.g. D01 p40 `01 MEN 101 U`) retained as TSN-side sidecar CLAIMS** — a
>   normalization_version bump — powering audit visibility and evidence, not
>   the key. The census harness is scratchpad `census_hl_county.py`
>   (session 119c7c70); its roadbed-canonical section is INVALID (the
>   canonicalizer was misapplied — single-char keys) and must be re-run with
>   the comparator's real key path if canonical-key collision numbers are
>   ever needed; the verbatim-Location census above is the authoritative
>   unblock evidence.
> - 157's remaining scope for the batch: retain group ownership + the owner
>   qualifier + the three printed ADT claims + totals + report provenance
>   with typed dispositions, reconcile totals against row universes, and the
>   qualifier corpus census (my census matched 3-token headers; qualifiers
>   ride token 4+ and need their own scan).
>
> **DONE 2026-07-16 (after the validation trio): CMP-AUD-047 + 048 — the
> Highway Log cross-environment adapter.** `_load_xlsx_side` accepts the
> report's own `value_normalizer` (HL passes `_hl_normalize`; the HL-PDF
> conversion read too) and `EnvCompare.header_canonicalizer` canonicalizes
> EACH side before layout equality (canonical/vendor editions compare with
> corrected labels; unrecognized same-width layouts are refused by name).
> Red→green proven by git-stash (4/4 checks fail pre-fix) in the NEW
> `check_compare_env_highway_log`; the gate grew to **122**. One stub
> signature updated (`check_compare_env_pdf_completion`).
>
> **DONE 2026-07-16 (after the lifecycle trio): the CMP-AUD-118/119/120
> validation TSN trio.** `_ensure_tsn_ready` first-builds raw-only libraries
> (`ensure_current` None → `build_consolidated`; failing build = not-ready,
> never a silent skip); `_tsn_state_text` renders the complete 119 truth
> table (HEALED→current disclosed, heal-but-stale alarmed, HEAL
> FAILED/CANCELLED, raw-awaiting-first-build, no-data, stale-no-raw,
> cancelled-before-heal) with before/attempt/after preserved in JSON
> (`cancelled_before_heal` added); `_tsn_stage` polls `should_cancel` before
> every heal so a pre-cancelled validation never rewrites a library, and
> builders receive the events sink for mid-build cancellation. All branches
> pinned in `check_validation`. Gate 121/121 + ruff.
>
> **DONE 2026-07-16 (after 214): the CMP-AUD-127/130/131 artifact-lifecycle
> trio.**
> - **130**: `_unlink_through_verified_handle` — Windows deletions verify
>   identity ON the handle (volume serial + file index vs `(st_dev, st_ino,
>   S_IFMT)`, reparse/directory rejected) and remove via delete-on-close, so
>   the finding's controlled same-path replacement now survives (red→green
>   proven; `_safe_unlink_sidecar` + `_unlink_bound_payload_temp` ride it;
>   POSIX keeps the honestly documented best-effort fallback).
> - **127**: `_collect_superseded_payload_chunks` — post-publication,
>   same-lease, reference-aware collection (strict sibling manifest union;
>   sentinel/malformed/unlistable ⇒ retain ALL; exact reserved names only;
>   guard + grace window + content-must-match-own-name-digest; removal via
>   the 130 primitive; exception-isolated so publication success can never
>   become failure). Gated end-to-end in `check_comparison_sidecars`
>   (supersession, suspension, near-match/mismatch/grace retention).
> - **131**: the sanctioned claims-narrowing option — every crash-safety
>   claim now says process-interruption safety with power loss explicitly
>   unproven (code docstrings + CLAUDE.md + engine doc), and the fail-closed
>   read side is named as the conservative sentinel through that boundary.
> Gate 121/121 + ruff (incl. a new silent-swallow waiver census).
>
> **DONE 2026-07-16 (after 197): CMP-AUD-214 — banner and header on distinct
> rows.** `F_FIRST` 16→17 (banner keeps row 15, header row 16); everything
> below derives from `F_FIRST` so the shift was atomic; the rows-2–14 block
> (incl. the 218 derivation/Row-integrity cells) is unchanged. Red→green on
> both twins; pins shifted in `check_compare_audit` (G17 + an
> exactly-one-banner/one-header gate) and `check_compare_equality_policy`
> (header row 16, field scans 17/18, all cell reads +1 in hermetic + COM
> sections — the COM run re-verified green incl. the 218 mutation gate).
> Counts/status/display byte-identical. Gate 121/121 + ruff.
>
> **DONE 2026-07-16 (after 218): CMP-AUD-197 is CLOSED for every current
> family — the RD vs-TSN half landed.** The census settled the deferred
> family decision with source facts: RD's four Cactus City Excel cells
> (route 010 @ 71.863/72.028/72.200/72.355) end `…REST AREA_x000d_\n` while
> the bound raw TSN extract (zero literal `_x000d_` anywhere) prints
> `…REST AREA\n` — pure Excel-export encoding (unlike HSL, whose TSN partners
> carry `(cid:13)` strings and stay different post-decode).
> `compare_ramp_detail_tsn._v` + `_strip_desc_prefix` now decode OOXML
> escapes at the load boundary (decode-before-trim; both hex cases;
> `_x005F_` literals preserved; interior decoded characters survive),
> red→green pinned in `check_compare_ramp_detail_tsn`. Corpus (product
> engine, bound inputs): Excel-vs-TSN **741/847 {Desc 185} → 737/843
> {Desc 181}** with the 15,212/4/198 shape and every other per-field count
> identical (RD-79's Excel-vs-TSN leg amended source-first, recorded in the
> bindings); PDF-vs-TSN exactly 774/998; PDF-vs-Excel 15,216 fully identical.
> Gate 121/121 + ruff. Harnesses: scratchpad `measure_197_rd.py` /
> `verify_197_rd_all_legs.py` (session 119c7c70).
>
> **The consumed CMP-AUD-218 brief (implemented 2026-07-16 — kept for its
> census):**
> - **The defect** (`compare_core._write_spot_check`, ~line 2074): Spot Check's
>   `$C$11` (status) and `$C$12`/`$F$12` (both data-sheet rows) are
>   `INDEX(Comparison!…, $C$6)` pulls, and EVERY field lookup rides those rows —
>   so a consistently-relinked wrong pair or a falsely one-sided status/link set
>   still shows six OKs (mutation-proven across all five legs in the finding).
> - **The design**: (1) add a hidden injective per-row TOKEN column to the
>   Comparison sheet (the row's `__CMP_E2_KEY_V1_<ordinal>` helper key as a
>   LITERAL, appended after the state chunks in BOTH twins —
>   `_write_comparison` ~1944 formulas branch AND values branch; the data
>   sheets' hidden `lay.key_col` column already carries the same tokens as
>   literals in both twins, which is what `_row_link` MATCHes, ~1435).
>   (2) Spot Check derives `T = INDEX(Comparison!<c_token>, $C$6)`, then the
>   INDEPENDENT rows `IFERROR(MATCH(T, <side>!$<key_col>:$<key_col>, 0), "")` —
>   `$C$12`/`$F$12` BECOME those independent cells (keep the addresses: golden
>   checks pin them; `check_compare_physical_identity` pins Spot `F7`), and
>   membership derives from `ISNUMBER(MATCH(...))` per side, NOT from
>   Comparison's status. (3) a new "Row integrity" line EXACT-compares
>   Comparison's claimed trow/nrow/status against the independent derivation
>   (OK/CHECK, loud CF); the one-sided callout + `independent_status` ride the
>   independent membership; the per-field K/L recomputation automatically
>   becomes truly independent once C12/F12 are.
> - **Blast radius to check while implementing**: `lay` construction
>   (~1178-1332) — append `c_token` cleanly after the state chunks (Comparison's
>   auto_filter/CF ranges end at `last_field_col`, so a hidden trailing column
>   is outside them, like the state chunks; keep it hidden);
>   `_write_snapshot_sheet` (~1905) + `_build_snapshot_freshness_expr` (~2665)
>   bind SOURCE sheets, not Comparison width — verify; Summary SELF-CHECK
>   COUNT formulas over Comparison columns (grep `SELF-CHECK`); `read_counts`
>   is label-based (safe); the Spot Check structural pins live in
>   `check_compare_audit` (~94) and `check_compare_equality_policy`
>   (~567-693 formula scans + ~762-886 the installed-Excel COM recalc model).
> - **The gate** (finding's acceptance): structural pins that C12/F12 MATCH the
>   token into the data sheets and never INDEX Comparison's row links; plus the
>   two mutation cases — a consistently RELINKED pair and a FALSE one-sided
>   status/link set — proven to say CHECK via installed-Excel
>   `CalculateFullRebuild` (the check_compare_equality_policy COM section is
>   the template, incl. its no-Excel skip behavior for CI).
> - **Canary discipline**: counts/status/display semantics must stay
>   byte-identical (Route-1 969; the RD/ID/HSL goldens; values↔formulas twin
>   parity) — this batch adds a hidden column + rewires Spot Check only.
> - **Census delta (2026-07-16, read against the live code — start here):**
>   `_row_link` (~1536) is the MATCH pattern to reuse —
>   `MATCH(<token literal>, <side>!$<key_col>:$<key_col>, 0)`; Spot's version
>   MATCHes the T cell reference instead of a literal. `helper_tokens` is
>   validated injective over the union at `_write_comparison` entry
>   (~2098-2102); the formulas branch embeds tokens only inside `_row_link`
>   formulas and the values branch writes none — BOTH branches must write the
>   new literal token cell (values branch appends it after `mask_chunks`;
>   formulas branch after `state_formulas`; add it to that branch's literal
>   guard set). `lay.comparison_physical_n_cols` (~1383) has exactly ONE
>   consumer — the Excel-limit guard (~3547) — and NO tail sentinel binds the
>   Comparison sheet (snapshots bind SOURCE sheets only), so `c_token` extends
>   the width cleanly. **F_FIRST=16 must NOT shift**: `check_compare_audit`
>   (~94) pins Spot `G16` (`EXACT($K16,$M16)` + `EXACT($L16,$F16)`) and K/L/M
>   hidden; `check_compare_equality_policy` (~567-693) pins the row-15 helper
>   headers at columns 11-13 and 20-29 in BOTH twins plus formula shapes —
>   put the new Row-integrity line on the currently EMPTY row 14. The one
>   Spot writer serves both twins (values Spot stays live), so one rewiring
>   covers both. `check_phase8_highway_sequence_summary_spot.py` is the FROZEN
>   five-leg witness that MODELS the old C12/F12←Comparison behavior — never
>   edit it; a post-fix Spot audit needs a NEW instrument version.
>
> (The 197/Wave-5 sequencing moved up into "Do this next" above.)
> - HL stays BLOCKED on its raw county-retention + collision census; HD-Excel on
>   the vendor county answer. Do NOT infer either.
> - **CI discipline** (unchanged): verify the watched RUN ID belongs to the pushed
>   SHA; never `|| echo` over the exit code; fixture paths compare
>   RESOLVED-to-RESOLVED (8.3 short temp names); PYTHONIOENCODING=utf-8 for ` ≠ `.
>
> **DONE — Intersection Detail (2026-07-14): re-blessed against ID-79 EXACTLY** (all
> three legs incl. asserted cells; District+County asserted; v4 lib; identity gate
> 8 green / 2 known-red).
>
> **EARLIER — the ID brief (kept for its census):** (045-ID vs the accepted
> `ID-79` oracle). Tuple: **(base Route, County, complete PP, numeric Post Mile)** —
> unlike RD, the PREFIX is a key component (six within-county groups carry distinct PPs
> at one numeric PM); route SUFFIX / PR / District stay conserved claims. Re-bless
> targets (ars-prod 7.9 trees ×217 + raw `TSAR - INTERSECTION DETAIL_TSN.xlsx`):
> Excel vs raw TSN **16,199 / 260 / 427 · 146 identical / 16,053 differing / 21,676
> cells / 550,766 asserted**; PDF vs TSN same split / **21,683** cells; PDF↔Excel
> **16,459 · 16,450 / 9 · 9 cells** (8 tab-ending Excel Descriptions + the REAL
> `108/TUO/<blank>/5.87` HG defect — Excel `U` vs PDF+TSN `D`, stays visible);
> raw-vs-normalized 16,626 / 0. TSN has **15 exact duplicate groups (30 occurrences)**
> — the Hungarian pairing engages for real; persist the typed trace. NOTE the current
> product canary 21,675 ≠ the oracle's 21,676 (Excel) — expect the golden check's
> numbers to MOVE to the oracle's. Correct the ID KNOWN_RED glued expectation
> (`R1.000E` includes the suffix; the ID tuple has NO suffix — prefix+numeric-PM only)
> the same evidenced way as RD, then promote. Reuse the RD pattern: `_physical_pm_key`-
> style builder (canonical postmile = complete PP + numeric PM, e.g. `R1.000`?
> — derive the exact canonical string from the oracle script's identity, read
> `build/phase8_intersection_detail_comparison.py` FIRST — **census DONE
> 2026-07-14**: `physical_key = (route, county, complete_pp, numeric_pm)` with
> `_location` giving (district, county dot-stripped upper, base route `%03d`,
> suffix separate); `_numeric_pm` = Decimal canonical — `normalize_pm` →
> `Decimal.normalize()` `format 'f'`, trailing zeros + dot stripped, `0` for zero
> (so "005.870"→"5.87"); the engine's 3-component canonical postmile = complete
> PP + that Decimal form GLUED (e.g. "R5.87"; the ID KNOWN_RED's "R1.000E" is
> wrong twice: padded PM + suffix included). **NO edge-trimming in ID** — the 8
> trailing-tab Excel Descriptions are DATABASE data both Excel and raw TSN carry
> (equal on the Excel-vs-TSN leg without trimming; the 9 PDF↔Excel diffs = those
> 8 + the real 108/TUO HG defect, because the PDF render drops tabs) — do NOT
> copy RD's `_edge_text`. ID's normalizer is ALREADY conservation-exact
> (raw-vs-r7 16,626/0) and the v3 library already carries District/County
> sidecars + PR/Route Suffix in the shared width → likely NO
> `normalization_version` bump — the loaders just STOP SLICING the sidecar), the
> `EnvCompare.physical_key_builder` hook for the ID env adapter, and evidence
> adapter county-awareness (`evidence_intersection_detail`).
>
> **DONE — Ramp Detail (2026-07-14): re-blessed against RD-79 EXACTLY** (all three
> legs + every per-field count; 045-RD/135/185 resolved; 133 partial; lib v4).
>
> **EARLIER — the original Wave-4 brief (CMP-AUD-045 map):** Opening brief
> (censused 2026-07-14): the E2 typed-identity CORE is green; the four KNOWN_RED
> contracts in `check_compare_physical_identity` fail because projectors hand the engine
> plain route/PM strings. **Integration API:** each loader path emits its KEY CELL as a
> `comparison_contract.PhysicalKey` (with `physical_identity.canonical_components`, e.g.
> postmile/county) so `keys_for` keys become (route, PhysicalKey); the engine + Hungarian
> pairing already honor it (similarity pairing then runs only within genuine duplicates
> of the approved tuple). Promote each KNOWN_RED into TESTS as its family lands.
> **Approved tuples:** HSL route+county+complete glued PM (vs-TSN path already does this
> — the CROSS-ENV path doesn't); RD D4 `(Route, County, norm_pm(PM))` with PR/PM_SFX
> separately asserted; ID `(base Route, County, complete PP, numeric Post Mile)` with
> suffix/PR/District separately asserted. **Blocked (do NOT infer):** Highway Log needs
> its raw county claim retained + a collision census first; Highway Detail Excel is
> vendor-pending county. **Re-bless targets = the accepted Stage-8 oracles:** RD Excel
> 15,212 paired / 4 / 198 / 14,471 identical / 741 differing rows / 847 cells; RD PDF
> …774/998; PDF↔Excel 15,216 with exactly 4 Description renders; ID 16,199 / 260 / 427 /
> 16,053 / 21,675 cells / 518,368 asserting / 106 exact duplicate groups (production
> currently shows 15 false Description differences the oracle lacks). Real collision
> counts are bound in `comparison-phase4-red-fixture-index.md`. **Batch discipline (gate
> doc):** E2 runs focused adversarial fixtures + full gate + bound real-data canaries +
> installed-Excel `CalculateFullRebuild` parity before the next batch; test county
> resets, value swaps, prefix/suffix variants, real duplicate tuples, mid-list inserts
> on EVERY triangle edge. Start with **Ramp Detail** (smallest triangle, D4 approved,
> both oracle legs bound, County present in all its sources). **RD integration census
> (2026-07-14):** `PhysicalKey` is a str subclass (display = the source PM text; equality/
> hash/order ride `PhysicalIdentity(canonical_components=(("route",r),("county",c),
> ("postmile",norm_pm)), raw_claims=(RawIdentityClaim…,) non-empty, display auto)`) — the
> workbook writer + engine consume it transparently, and `check_compare_physical_identity`
> TESTS show green construction patterns. County per RD path: raw TSN `LOCATION`
> "01-DN-101" (the `_ROUTE_FROM_LOCATION` regex currently DISCARDS district+county);
> TSMIS consolidated position 1 Location "12 ORA 001" (currently unused in `_tsmis_row`);
> normalized library sidecar `["TSN District", "TSN County"]` after Route+SHARED_HEADER
> (indices 13/14 — `_normalized_row` currently slices to `[:13]`, exactly the finding's
> "loaders sliced them away"); the PDF flavor shares the positional consolidated shape
> (Location at 1). Cross-env RD is `EnvCompare(..., key_col="PM")` — generic, so the env
> path needs a per-report key-projection hook on EnvCompare (design carefully; it serves
> HSL too). Preserve PR/PM_SFX/District as raw claims, never key components. Re-bless =
> the RD Stage-8 oracle numbers above; also re-verify the RD evidence adapter (dual-row
> aware) after keys change, and promote the RD KNOWN_RED contract into TESTS.
>
> **DONE EARLIER — CMP-AUD-076 (durable cross-family comparison provenance).** 098's
> comparison half is DONE (2026-07-14: pre-read fingerprint capture recorded at all four
> record sites — Matrix env / vs-TSN+self / by-day / baseline; raced results
> auto-invalidate via `_fingerprint_for_record`; the formulas twin skips loudly on a
> mid-build change; CT-6d in `check_p2_freshness` locks it); 098's evidence-gate half
> rides Stage 10. **076 design notes (censused 2026-07-14):** the cited line numbers have
> drifted — the defects are (a) `run_files_compare`'s banner + `compare_core`'s Summary
> record only source BASENAMES (`A\same.xlsx` vs `B\same.xlsx` indistinguishable);
> (b) `compare_env` records folder basenames; (c) the outcome sidecar carries no recipe/
> selection/content identity. Build on what exists: `run_files_compare` already calls
> `artifact_store.capture_source_identities(...)` BEFORE loading (the capture seam), and
> the typed `ArtifactGeneration` already has `content_digests` + `producer_versions`
> mappings (FrozenMap since CMP-AUD-238) — the machine-readable home. Plan: persist
> {stable recipe key, role/side labels, canonical full selection, effective input
> identity + content fingerprint, producer metadata (input consolidation outcomes; the
> TSN sidecar identity/claims)} into (1) the typed generation record and (2) a small
> structured Provenance sheet appended to the comparison workbook (human-concise; NOTE:
> adds a sheet to EVERY comparison workbook — sweep golden checks that assert exact sheet
> lists, and mind `compare_core` correctness-locked semantics: content additive only).
> Mutation tests required: same basenames in different dirs, copies, aliases, moved
> files, folder discoveries with overlapping members. Seam facts (censused):
> `capture_source_identities` records INODE identity only (`_stat_identity` — no content
> digest; the exact gap 076 names), and `artifact_store.fingerprint(folder)` is a
> (name,size,mtime_ns) METADATA identity — for file-kind comparisons persist a real
> sha256 (the loaders read the whole file anyway); for folder-kind, the member census +
> metadata fingerprint is the proportionate record (state the distinction honestly in
> the ledger). 183/184 are Resolved. 183 follow-ups parked: matrix auto-rebuild when a consolidated
> workbook lacks a route census (then harden census-required), typed-contract census
> surfacing (Phase-5/7 overlay), and Ramp's own universe contract (CMP-AUD-071).
> - **Method (mandatory, proven):** (1) read the finding; (2) red fixture confirmed RED on
>   current code; (3) fix; (4) GREEN; (5) **verify against the real corpus** and, for anything
>   touching Ramp/Intersection Summary counts, **re-confirm the accepted oracles hold**
>   (Ramp Summary vs TSN MUST stay **29 shared / 2 TSN-only / 0 TSMIS-only / 5 identical /
>   24 differing**; Intersection Summary MUST stay **58 shared / 8 TSMIS-only / 0 TSN-only /
>   5 identical / 53 differing**, totals TSMIS 16,459 / TSN 16,626);
>   (6) local gate `build/.venv/Scripts/python.exe build/run_checks.py -j 4 -k` **AND**
>   `uvx ruff check scripts --select E9,F63,F7,F82,F811,F401`; (7) commit + push + `gh run watch`.
> - **Owner directive (2026-07-14):** *one-sided fields are EXPECTED and CORRECT.* Categories in
>   one summary but not the other (e.g. P/V only in TSN, TSMIS-only intersection codes) must be
>   represented as `Only in …`, **not** eliminated and **not** fabricated as zero-vs-count. Goal
>   is faithful representation, not forcing symmetry.
> - **Real inputs:** Ramp Summary — `Downloads\TSMIS\ground-truth\All Reports 7.9\2026-07-09 ssor-prod\consolidated\tsar_ramp_summary_consolidated 2026-07-09 ssor-prod.xlsx`
>   vs `Downloads\TSMIS\tsn_library\ramp_summary\raw\Ramp Summary Statewide_TSN.pdf`.
>   Intersection Summary — consolidate the ars-prod 217-route tree
>   `Downloads\TSMIS\ground-truth\All Reports 7.9\2026-07-09 ars-prod\intersection_summary\`
>   into a scratchpad workbook (the ground truth deliberately keeps no generated
>   consolidations) vs `Downloads\TSMIS\tsn_library\intersection_summary\raw\Intersection Summary Statewide_TSN.pdf`.
> - **Traps:** CI is Windows two-drive (D: checkout, C: temp) — no cross-drive `relpath`/cwd;
>   ruff is NOT in `build/.venv` (use `uvx`); `build/` has non-blocking F401s (ignore); the
>   `check_phase*` audit instruments are excluded from the gate on purpose; console prints of
>   comparison cells need `PYTHONIOENCODING=utf-8` (the ` ≠ ` marker breaks cp1252).
> - After the IS reds: the bigger structural findings (Wave 3: CMP-AUD-098 source-capture
>   digests; Wave 4: 045 PhysicalKey integration, 220, 218, 199, 197). Full sequence + external
>   gates in the sections below.

**What "you are here" means honestly:** the recovered engine rewrite already *implements*
much of the Phase 3–8 machinery (typed contracts, identity infra, ownership, transactional
publication), and it is committed and regression-green. What is **not** done is
*integration* (physical identity into the family projectors), *correction* (the open
semantic + contract findings), *proof* (per-finding red→green and evidence end-to-end),
and *acceptance* (the release gate). Regression-green ≠ comparison-perfect.

---

## 2. What "complete" means

Completion = **Phase 10, Tier 5 green** (from [comparison-remediation-plan.md](comparison-remediation-plan.md)):

- all 122 open findings resolved (red fixture before → green after → owning family gate green);
- all **29 classic recipes**, **30 Matrix placements**, **5 evidence families** green;
- both workbook modes, installed-Excel twins, cancellation/publication recovery;
- raw-source → normalized → comparison-cell → evidence-PDF conservation proven end-to-end;
- real-source canaries + **work-PC acceptance** pass.

Anything short of that is progress, not completion. "Audit complete" (where we are) means
source truth and current product projection were *classified* — the acceptances literally
record `stage8_family_accepted: false`.

---

## 3. The phase map

Detailed per-phase work is in [comparison-remediation-plan.md](comparison-remediation-plan.md); this is the state overlay.

| Phase | Scope | State | What remains |
|---:|---|---|---|
| 0 | Freeze reproductions, record decisions | ✅ done | — |
| 1 | Safety containment (S1–S5) | ✅ done | — |
| 2 | Typed contracts & truthful outcomes | ✅ done | — |
| 3 | One equality + identity engine (E1, E2) | 🔨 E1 done; **E2 infra built, 045 not integrated** | Integrate `PhysicalKey` into every family projector → **Wave 4** |
| 4 | Validated loaders, one family per batch (L0a–L7) | ⬜ not started | The bulk of family remediation → **Waves 2, 4** + later batches |
| 5 | One artifact-identity epoch | 🟨 code built, unproven | Prove/accept persisted schemas, migration, exact-generation evidence |
| 6 | Shared Matrix orchestration | 🟨 code built, partial | Attempt/ownership lifecycle, date/source truth, cache integration proof |
| 7 | Secondary views + **evidence** (Stage 10) | ⬜ not started | Evidence end-to-end proof for all 5 families; Report-View parity |
| 8 | Validation & evidence bundles | 🟨 partial | Coverage/readiness, truthful outcomes, bundle accounting |
| 9 | Classic UI, taxonomy, docs | ⬜ not started | **Most of the 78 unowned findings** live here |
| 10 | Acceptance & release gate (Tiers 1–5) | ⬜ not started | The final proof; needs the work PC + real corpus |

---

## 4. Codex review outcome (2026-07-14, verified against code)

An independent three-pass adversarial review of the engine diff. Every actionable claim
was re-verified against the source before acceptance.

| Finding | P | Status | Essence |
|---|---|---|---|
| CMP-AUD-045 | 1 | reconfirmed | `PhysicalKey` not integrated into any family projector — the 4 documented-red gate contracts |
| CMP-AUD-098 (+076/080) | 1 | verified | Generic source capture binds `(dev,inode)`, not bytes — same-inode / A→B→A edits pass "source-current" |
| CMP-AUD-115 | 1 | verified | Typed contract accepts impossible truth (asserted≠differing unchecked; a diff with no differences; trace indices unbounded by the source population) |
| CMP-AUD-220 | 1 | reconfirmed | Duplicate pairing optimizes asserted differences, not occurrence/source identity (the frozen objective) |
| CMP-AUD-218 | 1 | reconfirmed | Spot Check imports status + row links from Comparison — not independent |
| CMP-AUD-035 | 2 | **reopened** | Cert validation not type-exact (`1.0`/`True` alias ints); direct TSN builders lack a post-`os.replace` recheck |
| **CMP-AUD-238** | 2 | **new** | Public decoder permissive (`NaN`, dup keys, unknown fields); `frozen=True` objects shallowly mutable |
| ACL lease-leak | — | **disproved** | The 3 locked dirs are audit residue (protected DACLs omit the sandbox ACE); no product lease defect. Closes against CMP-AUD-203/236 |

Confirmed-still-open P2s: CMP-AUD-127, 130, 131, 118/119/120, 214. Qualified passes:
Hungarian solver, schema-v3 decode/chunk/generation binding, UTF-16 path limits, the TSN
library capture path.

---

## 5. Execution waves (the near term)

Ordered by dependency and risk. The principle: **harden the trust model before making
semantic corrections**, so every later red→green proof is enforced by a contract that
actually rejects impossible states.

### Wave 0 — record the review _(docs only, no code)_
Add CMP-AUD-238 (new) and reopen CMP-AUD-035 in [the ledger](comparison-audit-findings.md); record the ACL disproof against CMP-AUD-203/236. Update the [red-fixture index](comparison-phase4-red-fixture-index.md).

### Wave 1 — contract & validation hardening _(no count change, no canary re-bless · low risk)_
| Finding | Files | Fix | Guard |
|---|---|---|---|
| CMP-AUD-115 | `comparison_contract.py` | 3 missing invariants: asserted+context vs differing_cells; diff-requires-a-difference; trace indices bounded by source population | replay real persisted E2 traces + fix the gate's own out-of-range fixture first |
| CMP-AUD-238 | `comparison_contract.py` | strict `from_json`/`from_dict` (reject NaN/Inf, dup keys, unknown envelope fields); `MappingProxyType` for true immutability | round-trip existing sidecars through the stricter decoder |
| CMP-AUD-035a | `tsn_district_contract.py`, `tsn_library.py` | type-exact cert/manifest validation | replay accepted certs |
| CMP-AUD-035b | `consolidate_tsn_highway_sequence.py`, `consolidate_tsn_highway_log.py` | post-`os.replace` raw-source recheck (TOCTOU) | direct-builder fixture |

### Wave 2 — first semantic fix _(re-blesses 1 canary · low risk)_
**CMP-AUD-024/025 — Ramp Summary vs TSN.** Accepted, replayed oracle (29 shared / 2 TSN-only / 0 TSMIS-only / 5 identical / 24 differing). One comparator, 31 rows, no evidence family, no Report View. Pre: fabricated `0` for P/V + the 59-pt metric in the verdict universe → post: P/V as TSN-only, metric removed.

### Wave 3 — provenance / capture integrity _(medium risk)_
**CMP-AUD-098 (+076/080).** Generic source capture binds content digests, not just inode; thread `source_identities` through `run_compare`; update the gate that expects `source_identities == []`.

### Wave 4 — structural identity + pairing + spot-check _(re-blesses canaries across families · heaviest)_
**CMP-AUD-045** (PhysicalKey into all family projectors → promotes the 4 documented-red contracts to green) · **CMP-AUD-220** (pairing objective → occurrence/source identity) · **CMP-AUD-218** (Spot Check independence) · then **CMP-AUD-199** (HSL PDF↔Excel identity) · **CMP-AUD-197** (shared-reader CRLF, global). Done together with full oracle re-bless. This retires the "121/121 has 4 documented-red" asterisk.

### Wave 5 — confirmed-P2 cleanup + triage
CMP-AUD-127, 130, 131, 118/119/120, 214; then **triage the 78 unowned `Verified` findings** into owners and rewrite the ledger's status column (it currently conflates audit-harness "remediated" with product "remediated" — 48 strings against a declared 5).

---

## 6. The back half (Phases 5–10 → completion)

Beyond the waves, completion requires (further out, so less granular here):

- **Phase 4 (rest):** the remaining loader families L1–L7 (each: validated loader, red fixture → green, family gate).
- **Phase 5–6:** prove/accept the artifact-identity epoch and Matrix orchestration the recovered code already drafts.
- **Phase 7 / Stage 10 — evidence end-to-end:** all 5 evidence families proven raw→normalized→comparison-cell→image→Report-View with zero unexplained residue. **This defines what "correct evidence" is and must precede any evidence-image change** (CMP-AUD-208/209/210/214/218). Blocked findings wait here.
- **Phase 8:** validation & evidence bundles, coverage/readiness, bundle accounting.
- **Phase 9:** classic UI, taxonomy, docs — where most of the 78 unowned findings resolve.
- **Phase 10 — release gate (Tiers 1–5):** the final acceptance.

---

## 7. External dependencies — completion is not purely coding

These gate completion and are **not** in the implementer's control:

1. **Missing source files (Stage 9 / Phase 4).** Companion-format and historical-edition oracles need source pulls that may not all be on disk. Rule: *if a required source role is absent, stop and request the file* — never infer it.
2. **Highway Detail is vendor-provisional.** Its TSMIS layout is not vendor-finalized; it fail-closes on drift and may not reach "perfect-green" until Caltrans finalizes the format. External dependency, not a bug to code around.
3. **Work-PC-only acceptance (Phase 10 Tier 4/5).** Installed-Excel COM recalc, real-source canaries, and work-PC acceptance can only run on the locked-down Caltrans PC. The dev machine cannot self-certify these.
4. **The dev machine's OS policy is not the target's.** CMP-AUD-242 proved a class of defect the dev box structurally cannot see: `LongPathsEnabled=1` here vs the managed default `0` there made a 265-character publication path succeed locally and fail 100% in the field, and the existing path-limit gate skips its >260 case exactly when the runtime is long-path aware. **A gate that is conditional on dev-machine policy proves nothing about the deployment target** — assert the target's budget unconditionally, and measure the real install depth rather than a short temp directory.

---

## 8. How we work (the discipline)

- **Per batch:** run the original red fixture *before* the change (record red) → apply → require green on the identical fixture → run the whole owning-family gate + all dependent placements. Never re-bless an unexplained count or cell delta.
- **Local gate before every push** (CI has bitten us twice): `build/run_checks.py -j 4 -k` **and** `uvx ruff check scripts --select E9,F63,F7,F82,F811,F401` **and** byte-compile. Ruff is not in `build/.venv` by design, so it must be run separately.
- **Honor the frozen invariants:** the approved semantics in [comparison-phase3-decision-gates.md](comparison-phase3-decision-gates.md) (D1–D7) and the correctness-locked `compare_core` contract. A confirmed global defect is fixed globally with exact evidence — never disguised as a per-report `CompareSchema` opt-in.
- **Source-first:** raw TSN under `Downloads\TSMIS\tsn_library` is truth; rebuild normalized inputs in isolation; a missing source fact is a hard stop.

---

## 9. Finding accounting

| Set | Count |
|---|---:|
| Total findings | 237 |
| Resolved | 53 |
| **Open (reproduced)** | **122** |
| — carried by the 7 family gates ("the 44") | 44 |
| — unowned `Verified` (mostly Phase 9) | 78 |

The "44" (7 gate sets, 51 with duplicates → 44 unique; CMP-AUD-045 alone spans 4 families)
is real but is **not** the whole debt — the 78 unowned findings are reproduced defects with
no family-gate owner yet. Wave 5 assigns them.

---

## <a id="reference"></a>10. Reference (living data — trust these over any prose)

| Document | Role |
|---|---|
| [comparison-audit-findings.md](comparison-audit-findings.md) | The 237-finding ledger (authoritative) |
| [comparison-canary-bindings.md](comparison-canary-bindings.md) | Exact sources, counts, result/acceptance hashes |
| [comparison-phase4-tsn-source-rebaseline.md](comparison-phase4-tsn-source-rebaseline.md) | Raw TSN roles, manifests, source facts |
| [comparison-phase3-decision-gates.md](comparison-phase3-decision-gates.md) | Approved comparison-engine semantics (D1–D7) |
| [comparison-phase4-red-fixture-index.md](comparison-phase4-red-fixture-index.md) | Finding → red-fixture / family-gate ownership |
| [comparison-remediation-plan.md](comparison-remediation-plan.md) | The detailed Phase 0–10 roadmap |
| [archive/](archive/README.md) | Retired status/handoff/reconciliation history |

---

## 11. Progress log (append-only — real progress, not recursion)

- **2026-07-16 — CMP-AUD-220 Resolved + CMP-AUD-197's HSL vs-TSN half (the owner-approved assignment/verdict split; compare_core batch).** `pair_occurrences_by_similarity` now assigns every within-cap duplicate group by the source-identity objective — the lexicographic (all-compared-field diff count, summed character edit distance, |within-group position gap|) tuple, one `compared_cell` pass per candidate via the new `_pair_cost_components` + the oracle-mirroring `_char_distance` (per-group symmetric memo), encoded order-preservingly into the exact integer solver so the D3.2 smallest-vector tie rule and the 100,000-cell capped/partial semantics are untouched. Verdicts/counts stay asserted-only: `PairingPair.cost`/`total_cost`/`positional_cost` remain asserting-cell sums; the new `SOURCE_PAIRING_ALGORITHM` traces carry additive `objective`/`objective_total`/`objective_positional` triples with monotonicity bound to the OBJECTIVE (the finding's own violation class — identity may cost more asserting cells than file order — is now a pinned fixture); v1 payloads keep their invariants, stay readable, and serialize byte-identically (None-omission; the 41,000-trace scale pin still measures 16,795,872 bytes). HSL's `_v` gained the shared `decode_ooxml_escapes` (byte-equivalent to openpyxl's unescape, pinned against it). **Corpus: the PRODUCT is now ORACLE-EXACT on all three HSL legs** — Excel 4,894/5,589 {Desc 4,894, FT 695}, PDF 4,916/5,001 {4,916, 85}, same-source 1,410/3,721, shapes exact, zero literal `_x000d_` — and the independent oracle-objective recount + same-source hard asserts pass unchanged. Family re-bless: RD (3 legs, 1 group) and ID (3 legs, 16/16/18 groups) pair byte-identically under both objectives; HL Route-1 exact at 299/18/69/221/969; HL's June statewide diagnostic pair re-pairs 57/1,002 groups toward full-content identity (asserted 457→500 in changed groups; 96/16 one-sided moves — measured, not canary-bound); HD statewide NOT re-measured (no local consolidated input — disclosed in the ledger). Profile under the cap: 17.4s adversarial 316×316 all-distinct / 1.1s realistic / 0.9s boundary. The finding's mutation tests (each context field moved → the occurrence follows the source row) are pinned in `check_compare_pairing_policy`. Gate 121/121 + ruff clean.

- **2026-07-16 — the same-source render-artifact fix (owner-reported; CMP-AUD-197's same-source half).** The owner reported eight "HILLCREST RD ≠ HILLCREST RD" Description false positives in an Intersection Detail PDF-vs-Excel workbook — byte inspection proved them the censused trailing-tab class (`'HILLCREST RD\t\t'`; Excel TRIM collapses spaces only, so tabs survived), which ID-79 had deliberately kept as honest byte differences. The owner ruled the class false positives; `compare_tsn_common.same_source_render_text` now applies render-artifact equivalence (OOXML `_xHHHH_` decode incl. `_x005F_` literals + edge-whitespace padding; PhysicalKey passthrough) at the load boundary of the three PDF-vs-Excel flavors ONLY — every vs-TSN leg keeps its oracle's byte semantics (pinned in `check_compare_tsn_common`). Corpus-verified: ID (ars-prod pair) 16,459/0/0 with exactly the one real 108/TUO HG defect left; RD (ssor-prod) 15,216/0/0 fully identical (the 4 `_x000d_` gone); HSL (ssor-prod) 1,410 rows / 3,721 cells == the Stage-8 oracle EXACTLY. The same owner reply approved the CMP-AUD-220 recommendation — the approval record (assignment/verdict split) is appended to the D3 gate doc; 220 is the next batch. Gate 121/121 + ruff clean.

- **2026-07-16 — Wave 4: the Highway Sequence family, one commit (CMP-AUD-045-HSL + 155 + 156 + 158 + 159 + 199 + 204 Resolved).** Normalizer v4 (catalog 3→4 + a `TSN Normalization` marker sheet the comparison loader gates on): the 565 printed pointer tokens conserved verbatim with a loud refusal on any foreign distance token; the 46 pre-county `EQUATES TO` annotations conserved with their blank County; wrapped descriptions joined on a single space (no invented comma); and the CMP-AUD-155 claims capture (cover reliability NOTE + identity fields exactly-once per document, per-route printed directions with conflict refusal, cross-member same-pull enforcement) riding `producer_extra` → the library sidecar → per-run Notes. Typed physical identity on every HSL path — canonical (Route, County, complete GLUED postmile "R001.000E"; verified against the Stage-8 oracle's `Row.identity` — HSL is the one family whose canonical keeps the equate suffix), with reserved `"(county not printed)"` / `"(no postmile printed)"` markers for the corpus-proven blank rows; both KNOWN_RED contracts promoted → **the CMP-AUD-045 identity gate is 10 green / 0 known-red**. CMP-AUD-199: PDF-vs-Excel got its own same-source profile (suffix OUT of identity, "PM Suffix" compared, every column asserted, descriptions verbatim) — 60,493/0/1 with PM Suffix 549 + HG 910 exact, the route-152 swap class structurally gone. CMP-AUD-204: TSN descriptions verbatim (154 numeric prefixes preserved); the TSMIS strip is own-route-token-only with 205's padding rule; evidence projection side-aware. Corpus verify: the v4 rebuild reproduced the bound census (69,804 rows; directions S-N 190 / W-E 172 / E-W 5 / N-S 2; one policy text), all three leg SHAPES equal `EXPECTED_CURRENT_LEGS` exactly, and re-pairing the product-loaded rows under the oracle's own assignment objective reproduces every per-field cell count EXACTLY — the live product's asserted deltas (-7 = -10 Desc + 3 FT Excel; -6 = -9 + 3 PDF) equal CMP-AUD-220's bound reconciliation arithmetic digit for digit, and the four `_x000d_` cells are 197's. Zero unexplained residue; next: 220 (shared assignment objective) → 218 → 197. Suite 121/121 + ruff clean.

- **2026-07-14 — Wave 4: the Intersection Detail family re-blessed against ID-79 EXACTLY (CMP-AUD-045-ID).** Every ID path keys on the accepted 4-part PhysicalKey (base route, county, complete PP inside the canonical postmile as PP+Decimal-PM, suffixes conserved as claims); District + County joined the compared header (the oracle's 34 asserted fields — the first re-bless attempt matched every diff count but the asserted denominators, which factored exactly to the two missing columns: 16,199×34=550,766); the v4 library reads its sidecars into the key (pre-v4 refused); the ID KNOWN_RED contracts were corrected from the glued-suffix expectation with oracle evidence and promoted (identity gate 8 green / 2 known-red — HSL only). All three legs equal the oracle exactly incl. asserted cells and exact pairing quality over TSN's 15 real duplicate groups; the 9 PDF↔Excel diffs stay honest (8 database trailing-tabs + the real 108/TUO HG defect). Gate 121/121 + ruff.

- **2026-07-14 — Wave 4: the Ramp Detail family re-blessed against RD-79 EXACTLY (CMP-AUD-045-RD + 135 + 185 resolved; 133 partial).** Every RD path keys on the owner-approved D4 `PhysicalKey` (route, county, norm_pm) — raw TSN, the v4 library (District/County/PM-Suffix sidecars read, v3 refused), Excel/PDF consolidated, and cross-env via the new `EnvCompare.physical_key_builder` → engine `key_normalizer` hook; prefix/suffix/Location/District ride as conserved raw claims (the KNOWN_RED contracts' glued-canonical expectation was corrected to D4 with corpus evidence — PR diffs 0, 313 unmatched TSN suffixes — and promoted into TESTS). District is compared everywhere (the 005/SD/72.366 12-vs-11 disagreement now surfaces); TSN Descriptions are preserved (edges trimmed per the accepted oracle's reading contract — two censused route-126 trailing-tab rows; internal whitespace per D2) and the TSMIS strip is route-matched. All three production legs + every per-field count equal the accepted oracle: 15,212/4/198 · 14,471/741/847 (Excel), …/774/998 (PDF, On/Off 95 + Ramp Type 60), 15,216 · 4/4 (PDF↔Excel). Gate 121/121 + ruff; identity gate 6 green / 3 known-red (HSL/ID pending).

- **2026-07-14 — Wave 3: CMP-AUD-076 Resolved (in-workbook Provenance sheet completes it).** `run_compare` gained the opt-in additive `provenance=` kwarg (None default keeps every caller byte-identical); both drivers pass the pre-read record, so every comparison workbook now displays what it compared — recipe, roles, full canonical selections, digests / member counts, producer completions — while the `.provenance.json` sidecar keeps the machine binding to the committed generation. Real-corpus verified; oracles unchanged; gate 121/121 (no sheet-list assertions broke). Only the schema-v4 fold-in remains, tracked under Phase 5.

- **2026-07-14 — Wave 3: CMP-AUD-076 folder-kind half (compare_env provenance).** Cross-environment comparisons persist the exact discovered member census per side (statted pre-read; the census is the effective identity — the discovery-set tripwire guards the read window), roles = derived side labels, full folder selections, recipe + generation binding, through the same tolerant sidecar writer. Hermetic e2e through the strict publication machinery. Remaining in 076: the in-workbook Provenance sheet + schema-v4 fold-in. Suite 121/121 + ruff clean.

- **2026-07-14 — Wave 3: CMP-AUD-076 file-kind half Resolved (durable comparison provenance).** Every file-kind comparison (the `run_files_compare` driver, all 12+ comparators) captures each input's full canonical selection + streaming sha256 + stat identity + coupled producer completion BEFORE the loaders read, logs the full selections under the banner, and persists the record (+ recipe + committed generation/member digests) as a tolerant guard-disciplined `.provenance.json` beside the workbook. Same-basename inputs are now durably distinguishable; copies keep their digest under their own selection; absence reads as an older comparison. Real-corpus verified (real sidecars beside both summary comparisons; oracles unchanged). Remainder: compare_env folder-kind + the in-workbook sheet + schema-v4 fold-in. Suite 121/121 + ruff clean.

- **2026-07-14 — Wave 3: CMP-AUD-098 comparison-pipeline half Resolved (mid-comparison mutation races).** All four comparison record sites (Matrix env / vs-TSN / self, by-day, baseline) capture the source-folder fingerprint BEFORE any read and record that capture, so a mid-build mutation auto-invalidates (the recorded binding mismatches the folders → `inputs_changed` stale, never a fresh 0/0) and is announced; the formulas twin skips loudly when inputs moved after the values build. CT-6d reproduces the finding's exact raced-fresh setup green + demonstrates the red mechanism. The evidence-gate half stays with Stage 10. Suite 121/121 + ruff clean.

- **2026-07-14 — Wave 2: CMP-AUD-144 + 145 + 146 Resolved (normalizer source-claim batch; summaries' `normalization_version` 2→3).** `parse_tsn_source_claims` captures the print identity (required exactly-once via `compare_tsn_common.tsn_print_identity`), all 62 printed pre-fold rows, the J–P components behind the derived Signalized 2,648 (cross-checked in the normalizer AND the raw compare path), and the declared TSNR-bound CONTROL F correction (printed-descriptor drift refuses). Claims ride `producer_extra` into the library sidecar and surface as familiar-sheet notes (identity · derived-S composition · declared correction) with an explicit no-claims diagnostic for older normalizations. Verified on both real statewide PDFs; both oracles unchanged. Suite 121/121 + ruff clean.

- **2026-07-14 — Wave 2: CMP-AUD-183 Resolved (Intersection Summary route universe).** The consolidator now refuses blank/malformed route identities, excludes every claimant of a duplicated route (loud FAILED ×2 + PARTIAL, never a silent double-count), and persists the ordered `route_census` through the new generic `ConsolidateResult.producer_extra` → `write_outcome(extra=…)` path (all four drivers pass it through). The comparison loader always validates internal universe soundness and, with a census beside the workbook, requires an EXACT ordered match — dropped/extra/renamed/reordered/suffix-collapsed rows refuse with the first divergence named; the census status is a familiar-sheet note + log line (census-less legacy workbooks keep internal checks + an explicit diagnostic). Real-corpus positive control bound in the canary ledger: 217 routes (008U/010S/014U/058U/178S/210U suffixed; 170 absent), oracle unchanged (58/8/0 · 5/53), and the finding's exact 905-deleted / 001-duplicated mutations now REFUSE. Suite 121/121 + ruff clean.
- **2026-07-14 — Wave 2: CMP-AUD-184 Resolved (familiar-view note contract).** The shared familiar-sheet note no longer claims one-sided categories "show 0" and no longer cites Ramp P/V on every family's sheet — it now states the truth (structural absence stays BLANK with no Δ, listed under 'Only in …'; an explicit 0 is a real source zero), with family detail in each spec's own notes. New mutation sweep: all 8 TSMIS-only Intersection categories agree across familiar cells (value/BLANK/BLANK), both formulas+values workbooks, and the generic 'TSMIS only' statuses. Oracles unchanged on the real corpus. Suite 121/121 + ruff clean.
- **2026-07-14 — Wave 2: CMP-AUD-020 + 021 + 022 + 023 Resolved (aggregate Summary loader correctness).** One strict count parser (`summary_layout.parse_count`) now feeds every aggregate read path (numeric text parses; fractions/booleans/negatives refuse with file+category context); duplicate exact normalized keys and duplicated consolidated columns refuse (distinct stale J–P/S keys still fold); the Rural/Urban parent binds from the LABEL (a count-less U parent no longer misfiles `-O` to Rural; a counted orphan refuses); and both `_load_pair`s independently validate each side against a **censused partition contract** (`SectionRule` + `reconcile_counts`) measured on the real corpus before encoding — exact blocks must reconcile, bounded blocks may only run SHORT with their residual EXPOSED as familiar-sheet notes (TSMIS ramp P/V residual 22; IS Highway Group −676; TSN IS untabulated classes −40/−40/−30/−3/−3), and all-zero-categories-under-a-total refuses even when both sides agree. Absent-vs-zero preserved end to end (the TSN normalizers no longer write fabricated `[key, 0]` rows). 12 defects probed RED pre-fix → all green post-fix; **both real-corpus oracles reproduce exactly** (Ramp 29/0/2·5·24, totals 15,216/15,410; IS 58/8/0·5·53, totals 16,459/16,626); ars-prod 7.9 re-consolidation 217/217 byte-identical. Suite 121/121 + ruff clean.
- **2026-07-14 — Wave 2: CMP-AUD-024 + CMP-AUD-025 Resolved (Ramp Summary vs TSN).** The `Ramp Points w/out linework` footnote is now display-only (out-of-band channel, never a compared row) and P/V are `Only in TSN` (not fabricated TSMIS zeros), mirroring the Intersection Summary recipe with no `compare_core` change. Proved red→green in the hermetic check **and verified on the real 7.9 SSOR-prod corpus — reproduces the accepted oracle exactly: 29 shared / 2 TSN-only / 0 TSMIS-only / 5 identical / 24 differing.** This is the first fully data-verified semantic fix; the Ramp Summary vs TSN comparison now represents the data correctly.
- **2026-07-14 — Wave 1: CMP-AUD-035 type-exactness fixed.** `version`/`member_count`/`byte_length`/`schema_version` now require exact `int` (rejecting `1.0`/`True` aliases) in the raw-manifest, normalized-identity, and certificate validators. Verified on 726 persisted objects + a real canonical manifest; guarded red→green in `check_tsn_district_source_contract`. The direct-builder post-`os.replace` TOCTOU recheck (part 2) remains open. Suite 121/121.
- **2026-07-14 — Wave 1: CMP-AUD-115 typed-contract invariants added.** Enforced `differing_cells <= asserted_cells` and "a complete diff must carry a difference" in `comparison_contract.py` (verified on 198 real persisted counts; 6 unrealistic test fixtures corrected). Declined Codex's trace-index-bound sub-claim — trace indices are global ordinals, not population-bounded. The finding's core (workbook-artifact schema enforcement) remains open. Suite 121/121.
- **2026-07-14 — Wave 1: CMP-AUD-238 Resolved.** Hardened the public comparison-contract decoder (rejects `NaN`/`Infinity`, duplicate keys, unknown envelope fields) and made the five frozen-contract mappings immutable via a `FrozenMap` `dict` subclass (asdict/json/deepcopy safe). Both halves proved red→green; suite 121/121, ruff clean, CI green.
- **2026-07-14 — Codex adversarial review complete.** Verified 4 actionable findings against code; added CMP-AUD-238, reopened CMP-AUD-035; disproved the lease-leak hypothesis. CI made green (fixed a cross-drive test bug + 3 ruff F401s the recovered work carried in).
- **2026-07-14 — Evidence base backed up + verified.** Two locations → `Desktop\AI Workspace\Claude\comparison-audit-evidence\` (`.codex` 4.28 GB / 19,017 files + repo `tmp/` 2.31 GB / 2,045 files), each with a SHA-256 manifest, 0 missing.
- **2026-07-14 — Stage 8 confirmed 7/7 on disk.** Owner unlocked the ACL-locked Highway Sequence gate roots; both replays hash byte-for-byte to the recorded values.
- **2026-07-14 — Batch 0 (custodial).** Rescued the ~11k-line uncommitted engine rewrite + 3 load-bearing modules + audit tooling + docs onto branch `comparison-perfection`. First gate run was red (11/140) → fixed 2 real bugs (`tsn_district_contract` missing from `APP_MODULES`; 14 silent swallows) + de-polluted the gate (19 audit instruments out of the blocking glob) → **121/121 green**. Frozen manifest `df7bb8fc…` deliberately superseded → source-only boundary `d87951b2…`.
- **≤2026-07-14 — Recovered audit (prior sessions).** Stages 0–8 as above; the full record is in [archive/reconciliation-report.md](archive/reconciliation-report.md) and the reference ledgers.
