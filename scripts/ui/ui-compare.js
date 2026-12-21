// Compare-tab module (S5 / FE-01, split from app.js — same global scope).
// Owns: the comparison-type groups/sub-tabs (incl. the by-day matrix group +
// body.matrix-wide), the file/folder pickers, and start_compare.
// ---- comparisons (files kind = TSMIS vs TSN; folders kind = env vs env) ----
const CMP = { tsmis: null, tsn: null };

function compareKind() {
  // Resolve by KEY (P3) — compareChoice() returns a `cmp:*` key, so the old
  // array[index] lookup always read undefined and defaulted every comparison to
  // "files", routing folder compares to the file path. currentCompareRep() finds
  // the row by key.
  return currentCompareRep().kind || "files";
}

// Switch the Compare sub-tab: highlight the button, show only that group's
// comparison-type rows, and keep exactly one VISIBLE row selected. Radios share a
// name, so seating a new pick natively drops the now-hidden previous one;
// renderCompareKind then swaps in the matching files/folders inputs.
const DAY_MATRIX_GROUP = "tsn_by_day";
const BASELINE_MATRIX_GROUP = "baseline_by_day";
const PVE_MATRIX_GROUP = "pdf_vs_excel_by_day";   // M2-B
const THREE_DAY_MATRIX_GROUP = "three_days";      // v0.52.0

// Full-width "matrix" layout is shared by the Everything comparison matrix and the
// Compare-tab day matrices. Compute it from the active tab/sub-tab in ONE place so
// every entry point (tab switch, Everything sub-tab, compare-group switch) stays in
// sync. body.matrix-wide drives the shared layout (grid fills the screen, activity
// log shrinks); body.mw-day / body.mw-bl additionally pick that matrix's config corner.
function applyMatrixWide() {
  const every = S.tab === "everything" && S.everySub === "matrix";
  const day = S.tab === "compare" && S.compareGroup === DAY_MATRIX_GROUP;
  const bl = S.tab === "compare" && S.compareGroup === BASELINE_MATRIX_GROUP;
  const pve = S.tab === "compare" && S.compareGroup === PVE_MATRIX_GROUP;
  const td = S.tab === "compare" && S.compareGroup === THREE_DAY_MATRIX_GROUP;
  // The ArcGIS tab's "Reports vs layers" sub-tab is a matrix too (2026-09-02);
  // its predicate lives in ui-arcgis.js beside the sub-tab state it reads.
  const ag = typeof arcgisMatrixActive === "function" && arcgisMatrixActive();
  const tw = typeof threeWayMatrixActive === "function" && threeWayMatrixActive();
  document.body.classList.toggle("matrix-wide", every || day || bl || pve || td || ag || tw);
  document.body.classList.toggle("mw-day", day);
  document.body.classList.toggle("mw-bl", bl);
  document.body.classList.toggle("mw-pve", pve);
  document.body.classList.toggle("mw-td", td);
  document.body.classList.toggle("mw-ag", ag);
  document.body.classList.toggle("mw-tw", tw);
  // Not a matrix: the ArcGIS tab's Layers / ArcGIS reports tables, which only
  // need the left column wider than half the window.
  document.body.classList.toggle("table-wide",
    typeof arcgisTableActive === "function" && arcgisTableActive());
}

// CMP-AUD-079: true when a COMPARE-TAB comparison is live, so the sub-tab strip
// must lock. Switching sub-tabs hides the section that owns the run's Cancel — the
// classic view holds the only btnCancelCompare, and the day/baseline grids show
// their Cancel only for task==="matrix" — so navigating away would strand a live
// run with NO visible Cancel. Locks for a classic compare AND for a day/baseline
// matrix comparison (which ∈ {day, baseline, pdf_vs_excel, three_day}); an Everything-tab matrix run
// (which==="env") is a DIFFERENT tab and never locks this strip. Pure predicate so
// it is unit-testable in isolation.
function compareSubtabsShouldLock(st) {
  if (!st) return false;
  if (st.task === "compare") return true;
  const cur = st.matrix_current;
  return st.task === "matrix" && !!cur
    && (cur.which === "day" || cur.which === "baseline" || cur.which === "pdf_vs_excel"
        || cur.which === "three_day");
}

function selectCompareGroup(groupId) {
  S.compareGroup = groupId;
  document.querySelectorAll("#compareSubtabs .subtab").forEach((b) => {
    const on = b.dataset.group === groupId;
    b.classList.toggle("active", on);
    b.setAttribute("aria-selected", String(on));
  });
  // The day matrices swap the whole classic picker out for their grid and go
  // full-width (same treatment as the Everything matrix).
  const dayMode = groupId === DAY_MATRIX_GROUP;
  const blMode = groupId === BASELINE_MATRIX_GROUP;
  const pveMode = groupId === PVE_MATRIX_GROUP;
  const tdMode = groupId === THREE_DAY_MATRIX_GROUP;
  $("compareClassic")?.classList.toggle("hidden", dayMode || blMode || pveMode || tdMode);
  $("dayMatrixSection")?.classList.toggle("hidden", !dayMode);
  $("baselineMatrixSection")?.classList.toggle("hidden", !blMode);
  $("pveMatrixSection")?.classList.toggle("hidden", !pveMode);
  $("threeDayMatrixSection")?.classList.toggle("hidden", !tdMode);
  applyMatrixWide();
  if (dayMode) { renderDayMatrix(); return; }
  if (blMode) { renderBaselineMatrix(); return; }
  if (pveMode) { renderPveMatrix(); return; }
  if (tdMode) { renderThreeDayMatrix(); return; }
  // family headers (W2) filter with their sub-tab, like the rows
  $("compareList").querySelectorAll(".option-group").forEach((h) => {
    h.classList.toggle("hidden", h.dataset.group !== groupId);
  });
  const rows = [...$("compareList").querySelectorAll(".option-row")];
  let firstVisible = null, checkedVisible = false;
  rows.forEach((r) => {
    const on = r.dataset.group === groupId;
    r.classList.toggle("hidden", !on);
    if (on) {
      firstVisible = firstVisible || r;
      if (r.querySelector("input").checked) checkedVisible = true;
    }
  });
  if (!checkedVisible && firstVisible) {
    rows.forEach((r) => r.classList.remove("checked"));
    firstVisible.querySelector("input").checked = true;
    firstVisible.classList.add("checked");
  }
  renderCompareKind();
}

function renderCompareFiles() {
  for (const [side, id] of [["tsmis", "cmpTsmisPath"], ["tsn", "cmpTsnPath"]]) {
    const el = $(id);
    el.textContent = CMP[side] || "— not picked —";
    el.title = CMP[side] || "";
    el.classList.toggle("unset", !CMP[side]);
  }
  syncCompareButton();
}

// File-kind day picker (roadmap item 15). The folder-kind recipes have filtered
// their run-folder dropdowns since v0.30.0; the FILE recipes still made you
// Browse to two workbooks the app could already locate. Pick a day and both
// sides fill in — the same day's other edition for a PDF-vs-Excel self-check,
// the TSN library's current dataset for a vs-TSN one. Browse still wins: using
// it drops the day back to the sentinel so the row never claims to be driving a
// path it isn't.
//
// Only days already CONSOLIDATED are offered (the endpoint resolves files, it
// never builds one), so a day with per-route exports but nothing consolidated
// is honestly absent — consolidating it is the Consolidate tab's job.
const CMP_BROWSE_OPT = "";              // the "browse instead" sentinel value
let compareDaysSeq = 0;
let compareDayOptions = [];             // [{day, file_a, file_b}] for the current recipe

function applyCompareDay(day) {
  const hit = compareDayOptions.find((o) => o.day === day);
  if (!hit) return;
  CMP.tsmis = hit.file_a || null;
  CMP.tsn = hit.file_b || null;         // null when the TSN side didn't resolve
  renderCompareFiles();
}

async function renderCompareDays() {
  const row = $("cmpDayRow"), sel = $("cmpDay");
  if (!row || !sel) return;
  const seq = ++compareDaysSeq;
  const key = compareChoice();
  // A previous recipe's options must disappear even while this lookup is
  // pending. The day-row's display:flex overrides the browser's [hidden].
  row.classList.add("hidden");
  S.compareDaysLoading = true;
  syncCompareButton();
  let res = null;
  try {
    res = await api.get_compare_days(key);
  } catch (e) {
    /* leave the row hidden — Browse still works */
  }
  if (seq !== compareDaysSeq || key !== compareChoice()) return;   // superseded
  S.compareDaysLoading = false;
  // Follow an automatic day pick across a refresh (such as a freshly
  // consolidated second edition), but never take over a manual Browse pair.
  const previous = compareDayOptions.find((o) => o.day === sel.value
    && o.file_a === CMP.tsmis && (o.file_b || null) === CMP.tsn);
  const days = (res && res.supported && Array.isArray(res.days)) ? res.days : [];
  compareDayOptions = days;
  row.hidden = !days.length;
  row.classList.toggle("hidden", row.hidden);
  sel.textContent = "";
  if (!days.length) {
    if (previous) CMP.tsmis = CMP.tsn = null;
    renderCompareFiles();
    return;
  }
  days.forEach((o) => {
    const opt = document.createElement("option");
    opt.value = o.day;
    opt.textContent = o.day + (o.file_b ? "" : " — this side only");
    sel.appendChild(opt);
  });
  const browse = document.createElement("option");
  browse.value = CMP_BROWSE_OPT; browse.textContent = "— browse for files instead —";
  sel.appendChild(browse);

  // Default to the newest day and APPLY it, so the common case needs no clicks.
  // Only when nothing is picked yet — never stomp a selection already made.
  if (previous) {
    // If the selected day disappeared, don't silently substitute another day.
    const same = days.find((o) => o.day === previous.day);
    sel.value = same ? same.day : CMP_BROWSE_OPT;
    if (same) applyCompareDay(same.day);
    else {
      CMP.tsmis = CMP.tsn = null;
      renderCompareFiles();
    }
  } else if (!CMP.tsmis && !CMP.tsn) {
    sel.value = days[0].day;
    applyCompareDay(days[0].day);
  } else {
    const match = days.find((o) => o.file_a === CMP.tsmis && (o.file_b || null) === CMP.tsn);
    sel.value = match ? match.day : CMP_BROWSE_OPT;
    syncCompareButton();
  }
  sel.onchange = () => {
    if (sel.value === CMP_BROWSE_OPT) return;   // the user will Browse; keep paths
    applyCompareDay(sel.value);
  };
  const hint = $("cmpDayHint");
  if (hint) {
    hint.textContent = (res && res.tsn_side && !res.tsn_resolved)
      ? "(newest first — no TSN file in the library yet, so browse for that side)"
      : "(newest first)";
  }
}

// Folder dropdowns: the known run folders (newest first) plus any custom
// path picked via Browse… (kept as an extra option per side).
const CMP_DIRS = { a: null, b: null };   // custom absolute paths from Browse…

// CMP-AUD-016: the file (CMP) and custom Browse folder (CMP_DIRS) selections are
// GLOBAL, so switching recipes used to carry a stale Ramp workbook — or a custom
// report subfolder — into an incompatible recipe with Start still enabled (only
// the deep adapter later rejected it). Bind the selections to the recipe they were
// picked under: whenever the recipe changes, drop BOTH the file paths and the
// custom folders so nothing stale can launch under a recipe that never accepted it.
let compareInputsRecipe = null;
function syncCompareInputsToRecipe() {
  const key = compareChoice();
  if (key === compareInputsRecipe) return false;   // same recipe -> keep selections
  compareInputsRecipe = key;
  CMP.tsmis = CMP.tsn = null;
  CMP_DIRS.a = CMP_DIRS.b = null;
  compareDayOptions = [];        // recipe-bound like the selections above
  return true;
}

function fillCompareDirSelect(sel, custom, preferred, days) {
  days = days || [];
  const prev = sel.value;
  sel.textContent = "";
  if (custom) {
    const o = document.createElement("option");
    o.value = custom; o.textContent = custom;
    sel.appendChild(o);
  }
  days.forEach((d) => {
    const o = document.createElement("option");
    o.value = d; o.textContent = d;
    sel.appendChild(o);
  });
  if (!days.length && !custom) {
    const o = document.createElement("option");
    o.value = ""; o.textContent = "— no export folders yet —";
    sel.appendChild(o);
  }
  const options = [...sel.options].map((o) => o.value);
  // The user's CURRENT selection survives every re-render; the Browse… path is
  // just an extra OPTION, not an override (it used to win here on every state
  // re-render, silently stomping a later dropdown pick — the comparison then
  // ran against the stale custom folder). Browse takes effect via
  // pickCompareFolder setting the value explicitly, once.
  if (prev && options.includes(prev)) sel.value = prev;
  else if (preferred && options.includes(preferred)) sel.value = preferred;
  else if (custom) sel.value = custom;
}

// CMP-AUD-072: folder discovery is async AND per-recipe. Without sequencing, a
// slow get_compare_folders response for a since-abandoned recipe arrives last and
// stomps the current recipe's folder lists (rapid A->B->A), so the wrong day
// choices can be launched through the newer adapter. Snapshot a generation token
// AND the recipe key (mirrors refreshConsDest's consDestSeq guard), discard any
// non-latest / recipe-changed response, and hold Start disabled while a discovery
// is unresolved so nothing launches against a stale/empty list.
let compareDirsSeq = 0;
let compareDirsLoading = false;

async function renderCompareDirs() {
  // A2: only offer run folders that actually contain the chosen report. Python
  // owns the membership test (api.get_compare_folders); fall back to all known
  // folders on any hiccup so the dropdowns are never empty by mistake.
  const seq = ++compareDirsSeq;
  const key = compareChoice();          // the recipe THIS discovery is for
  compareDirsLoading = true;
  syncCompareButton();                  // Start off while options load
  let days = (S.st && S.st.days) || [];
  try {
    const res = await api.get_compare_folders(key);
    if (seq !== compareDirsSeq) return;         // a newer discovery superseded this
    if (res && Array.isArray(res.folders)) days = res.folders;
  } catch (e) {
    if (seq !== compareDirsSeq) return;         // stale failure — the newer render owns the UI
    /* keep the unfiltered list */
  }
  if (key !== compareChoice()) return;          // recipe changed under us (belt + suspenders)
  compareDirsLoading = false;
  // sensible defaults: baseline = newest ssor-prod run (any TSMIS site tag),
  // other side = the newest folder that differs from the baseline
  const baseline = days.find((d) => / ssor-prod(?: [a-z]+-site)?$/.test(d)) || days[0] || "";
  fillCompareDirSelect($("cmpDirA"), CMP_DIRS.a, baseline, days);
  const other = days.find((d) => d !== $("cmpDirA").value) || days[0] || "";
  fillCompareDirSelect($("cmpDirB"), CMP_DIRS.b, other, days);
  syncCompareButton();
}

function renderCompareKind() {
  // CMP-AUD-016: drop stale file/Browse selections the moment the recipe changes.
  syncCompareInputsToRecipe();
  const folders = compareKind() === "folders";
  $("cmpFilesSection").classList.toggle("hidden", folders);
  $("cmpFoldersSection").classList.toggle("hidden", !folders);
  if (folders) {
    const dayRow = $("cmpDayRow");
    if (dayRow) dayRow.hidden = true;
    renderCompareDirs();
  } else {
    renderCompareFiles();     // reflect the current (possibly cleared) file paths
    renderCompareDays();      // item 15: offer the day dropdown for this recipe
    // Label the two file pickers from the selected comparison so a
    // PDF-vs-Excel comparison doesn't say "TSN" for a TSMIS Excel file.
    const rep = currentCompareRep();
    const a = rep.file_a_label || "TSMIS", b = rep.file_b_label || "TSN";
    $("cmpTsmisLabel").textContent = a + " file";
    $("cmpTsnLabel").textContent = b + " file";
    // CMP-AUD-074: the per-side shape is registry-owned (report_catalog input
    // profiles) — only the 3 Highway Log recipes accept a per-route file, and the
    // 2 Summary-vs-TSN recipes take a raw statewide TSN PDF on the TSN side. Fall
    // back to the consolidated shape if the payload predates the profile.
    const consolidated = "a consolidated workbook (all routes)";
    const shapeA = rep.file_a_shape || consolidated;
    const shapeB = rep.file_b_shape || consolidated;
    $("cmpFilesHint").textContent = (shapeA === shapeB)
      ? `Pick the ${a} file and the ${b} file — each ${shapeA}.`
      : `Pick the ${a} file: ${shapeA}. And the ${b} file: ${shapeB}.`;
  }
  syncCompareButton();
}

function syncCompareButton() {
  const locked = S.st && S.st.task != null;
  const anyOut = $("cmpWantValues").checked || $("cmpWantFormulas").checked;
  // CMP-AUD-072: while a folder discovery is unresolved the run-folder options
  // aren't trustworthy yet, so a folder comparison is NOT ready (Start disabled).
  const folders = compareKind() === "folders";
  const loading = folders ? compareDirsLoading : S.compareDaysLoading;
  const ready = folders
    ? (!loading && $("cmpDirA").value && $("cmpDirB").value
       && $("cmpDirA").value !== $("cmpDirB").value)
    : (!loading && CMP.tsmis && CMP.tsn && CMP.tsmis !== CMP.tsn);
  $("btnStartCompare").disabled = locked || !ready || !anyOut;
  // A disabled primary button always says WHY (hover) — never a mystery grey.
  $("btnStartCompare").title = locked
    ? "Another task is running — it finishes (or you cancel it) first."
    : !anyOut ? "Tick at least one output format above first."
    : loading ? "Finding inputs for this report…"
    : !ready ? (folders
        ? "Pick two different run folders above first."
        : "Pick two different input files above first.")
    : "";
  $("cmpOutHint").textContent = anyOut
    ? "Pick one or both. With both, the values copy is saved next to the other as “… (values).xlsx”."
    : "Tick at least one output to enable the comparison.";
  renderPreflight();
}

async function pickCompareFile(side) {
  // CMP-AUD-073: pass the selected recipe key so the native dialog offers the
  // extensions this recipe/side actually accepts (a raw TSN PDF for the two
  // Summary-vs-TSN recipes' TSN side; Excel elsewhere).
  const key = compareChoice();
  const res = await api.pick_compare_file(side.toUpperCase(), key);
  if (key !== compareChoice()) return;
  if (res && res.error) { showMessage("error", "Can't choose a file", res.error); return; }
  if (res && res.path) {
    CMP[side] = res.path;
    // Several export days can share the same TSN workbook. Match the
    // complete pair so a manual change cannot leave the wrong day visible.
    const sel = $("cmpDay");
    const hit = compareDayOptions.find((o) =>
      o.file_a === CMP.tsmis && (o.file_b || null) === CMP.tsn);
    if (sel) sel.value = hit ? hit.day : CMP_BROWSE_OPT;
    renderCompareFiles();
  }
}

async function pickCompareFolder(side) {
  const key = compareChoice();
  const res = await api.pick_compare_folder(side.toUpperCase());
  if (key !== compareChoice()) return;
  if (res && res.error) { showMessage("error", "Can't choose a folder", res.error); return; }
  if (res && res.path) {
    CMP_DIRS[side] = res.path;
    await renderCompareDirs();
    if (key !== compareChoice() || CMP_DIRS[side] !== res.path) return;
    // Browsing IS an explicit selection (once) — later dropdown picks stick.
    $(side === "a" ? "cmpDirA" : "cmpDirB").value = res.path;
    syncCompareButton();
  }
}

async function startCompare() {
  let res;
  if (compareKind() === "folders") {
    res = await api.start_compare_env(compareChoice(),
                                      $("cmpDirA").value, $("cmpDirB").value,
                                      $("cmpWantFormulas").checked,
                                      $("cmpWantValues").checked);
  } else {
    res = await api.start_compare(compareChoice(), CMP.tsmis, CMP.tsn,
                                  $("cmpWantFormulas").checked,
                                  $("cmpWantValues").checked);
  }
  if (res && res.confirm_required) {
    const accepted = await showConfirm({
      title: "Overwrite the values workbook?",
      message: res.message ||
        `The automatically created values workbook already exists:\n\n${res.path}\n\nOverwrite this exact file?`,
      confirmLabel: "Overwrite values copy",
      cancelLabel: "Keep existing file",
      danger: true,
    });
    // The follow-up carries only the opaque token + decision. Inputs, output,
    // and mode remain bound to the operation retained by the Python bridge.
    res = await api.confirm_compare_overwrite(res.confirm_token, accepted);
  }
  if (res && res.error) showMessage("error", "Could not start", res.error);
}
