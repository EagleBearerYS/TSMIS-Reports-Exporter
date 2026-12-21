"""Exercise first-run and changing-input states without a site login.

The real bridge runs on a private temporary folder. A headless #mock render
uses the same browser fallback as check_fake_site and never starts a job.
"""
import queue
import sys
import tempfile
import threading
from pathlib import Path
from unittest.mock import Mock, patch

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]

import consolidate_ramp_detail as rd  # noqa: E402
import gui_api  # noqa: E402
import gui_compare_api  # noqa: E402
import paths  # noqa: E402
from check_fake_site import _launch, sync_playwright  # noqa: E402
from gui_worker import ConsolidateWorker  # noqa: E402


def check_consolidation(root):
    # Bypass __init__ (it creates the library folders beside the app).
    host = gui_api.GuiApi.__new__(gui_api.GuiApi)
    for name in ("_emit", "_emit_log", "_push_state", "_set_dot", "_gated_queue",
                 "_claim_task_error", "_end_task"):
        setattr(host, name, Mock(return_value=None))
    host.cancel_event = threading.Event()
    key = "cons:ramp_detail"
    day = "2026-12-20 ars-prod dev-site"
    with (patch.object(paths, "OUTPUT_ROOT", root),
          patch.object(rd, "INPUT_DIR", root / rd.SUBDIR),
          patch.object(rd, "OUT_PATH", root / "consolidated" / rd.FILENAME),
          patch.object(gui_compare_api, "ConsolidateWorker") as worker):
        # An empty report folder, a log and a lock file are not exports.
        dated = rd.input_dir_for(day)
        dated.mkdir(parents=True)
        (dated / "notes.txt").touch()
        (dated / "~$copy.xlsx").touch()
        (dated / "other.pdf").touch()
        empty = host.consolidate_info(key, None)
        assert empty["days"] == [] and not empty["legacy"], empty
        assert host.get_compare_folders("cmp:ramp_detail:env")["folders"] == []
        assert "error" in host.start_consolidate(key, None)
        assert not host._claim_task_error.called

        # A legacy folder must not silently target a different, newer run.
        rd.INPUT_DIR.mkdir()
        source = Workbook()
        source.active.title = rd.SHEET_NAME
        source.active.append(["Location", "PRE", "PM", "Date of Record", "HG",
                              "Area 4", "City Code", "R/U", "OF", "TY", "Description"])
        source.active.append(["Test", "", 1, "", "", "", "", "", "", "", "Synthetic row"])
        source.save(rd.INPUT_DIR / "ramp_detail_route_1.xlsx")
        source.close()
        legacy = host.consolidate_info(key, None)
        assert legacy["legacy"] and not legacy["days"]
        assert host.start_consolidate(key, None).get("ok")
        run, _, cancel, confirm = worker.call_args.args
        assert not confirm(rd.OUT_PATH), "file appearing after preview never approved"
        events = queue.Queue()
        ConsolidateWorker(run, events, cancel, confirm, **worker.call_args.kwargs).run()
        terminal, result = list(events.queue)[-1]
        assert terminal == "consolidate_done" and result.status == "ok", (terminal, result)
        assert Path(result.output_path) == rd.OUT_PATH and rd.OUT_PATH.is_file()
        assert not rd.out_path_for(day).exists(), "legacy input saved to a newer run"

        route = dated / "ramp_detail_route_1.xlsx"
        route.touch()
        assert host.consolidate_info(key, None)["days"] == [day]
        assert host.get_compare_folders("cmp:ramp_detail:env")["folders"] == [day]
        assert "same file" in host.start_compare("cmp:ramp_detail:tsn", str(route), str(route))["error"]
        assert "same folder" in host.start_compare_env(
            "cmp:ramp_detail:env", str(dated), str(dated))["error"]
        out = rd.out_path_for(day)
        out.parent.mkdir()
        out.write_bytes(b"keep this")
        assert "error" in host.start_consolidate(key, day)
        assert "error" in host.start_consolidate(key, day, str(rd.OUT_PATH))
        assert host.start_consolidate(key, day, str(out)).get("ok")
        confirm = worker.call_args.args[3]
        assert confirm(out) and not confirm(rd.OUT_PATH)
        worker.return_value.start.side_effect = RuntimeError("synthetic failure")
        with patch.object(gui_compare_api.logging, "getLogger"):
            assert "error" in host.start_consolidate(key, day, str(out))
        host._end_task.assert_called_once()
        assert out.read_bytes() == b"keep this"
    print("  [OK] Consolidation has real inputs and binds overwrite to the selected output")


def check_page(page):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((ROOT / "scripts/ui/index.html").as_uri() + "#mock")
    page.wait_for_function("window.__tsmis && S.st && S.init")
    page.evaluate("""async () => {
      const check = (ok, msg) => { if (!ok) throw new Error(msg); };
      const cons = {days: [], dest_dir: 'output', out_path: 'output/report.xlsx'};
      api.consolidate_info = async () => cons;
      $('tabConsolidate').click();
      await refreshConsDest();
      const start = $('btnStartCons'), day = $('selDay');
      check(start.disabled && day.disabled && /No exports/.test(day.textContent),
            'Fresh copy must not advertise older exports');
      check(!/Ready/.test($('preflightTitle').textContent), 'No premature Ready');
      applyLockState(true); applyLockState(false);
      check(start.disabled && day.disabled, 'Lock release must keep no-input guard');
      cons.legacy = true;
      await refreshConsDest();
      check(!start.disabled && /older exports/.test(day.textContent), 'Legacy layout');
      cons.days = ['2026-12-20 ars-prod dev-site'];
      await refreshConsDest();
      check(!start.disabled && day.value === cons.days[0], 'Dated layout');
      const launches = [];
      api.start_consolidate = async (...args) => launches.push(args);
      showConfirm = async () => true;
      cons.exists = true;
      await startConsolidate();
      check(launches.length === 1 && launches[0][2] === cons.out_path, 'Explicit overwrite');
      api.consolidate_info = async () => ({input_note: 'Drop PDFs', input_dir: 'raw', dest_dir: 'out'});
      await refreshConsDest();
      check(!start.disabled && $('consDaySection').classList.contains('hidden'), 'TSN drop folder');

      const resume = {revision: 'saved', total: 2, pending: 1, dest: 'test-store', steps: [
        {environment: 'ARS-PROD', remaining: ['Highway Log'], unavailable: ['Highway Log']}
      ]};
      renderBatchResume(resume);
      const banner = $('batchResume');
      check(/Highway Log/.test(banner.textContent) && /ARS-PROD/.test(banner.textContent)
            && /test-store/.test(banner.textContent), 'Show pending report, site and destination');
      const [retry, discard] = banner.querySelectorAll('button');
      const sent = [];
      api.resume_batch = async (revision) => sent.push(revision);
      api.discard_batch = async (revision) => sent.push(revision);
      await retry.onclick();
      await discard.onclick();
      check(sent.join() === 'saved,saved', 'Resume and discard bound to the displayed batch');
      $('batchEnvList').querySelector('input').checked = true;
      api.start_batch_export = async (...args) => {
        sent.push(args[5]);
        return args[5] ? {ok: true} : {confirm_replace: 'replace'};
      };
      showConfirm = async () => false;
      await startBatch(['ramp_summary']);
      check(sent.length === 3 && !sent[2], 'Cancel replacement keeps pending reports');
      showConfirm = async () => true;
      await startBatch(['ramp_summary']);
      check(sent.length === 5 && sent[4] === 'replace', 'Confirm before replacing batch');
      renderBatchResume(null);
      check(banner.hidden && !banner.textContent, 'No stale batch banner');

      $('tabCompare').click();
      api.get_compare_folders = async () => ({folders: cons.days});
      selectCompareGroup('env');
      await renderCompareDirs();
      check($('btnStartCompare').disabled && !/Ready/.test($('preflightTitle').textContent),
            'A single folder is not ready for comparison');
      const pair = {day: cons.days[0], file_a: 'a.xlsx', file_b: null};
      api.get_compare_days = async () => ({supported: true, days: [pair]});
      selectCompareGroup('self');
      await renderCompareDays();
      check($('cmpDay').value === pair.day && $('btnStartCompare').disabled, 'Missing second edition');
      api.get_compare_days = async () => ({supported: true, days: [{...pair, file_b: 'b.xlsx'}]});
      await renderCompareDays();
      check(CMP.tsn === 'b.xlsx' && !$('btnStartCompare').disabled, 'Newly consolidated second edition');
      const older = {day: "2026-10-01", file_a: "older.xlsx", file_b: "b.xlsx"};
      api.get_compare_days = async () => ({supported:true, days:[{...pair, file_b:"b.xlsx"}, older]});
      await renderCompareDays();
      api.pick_compare_file = async () => ({path: older.file_a});
      await pickCompareFile("tsmis");
      check($("cmpDay").value === older.day, "Switching files updates the displayed day");
      $("cmpDay").value = pair.day;
      $("cmpDay").onchange();
      api.pick_compare_file = async () => ({path: 'manual.xlsx'});
      await pickCompareFile('tsn');
      await renderCompareDays();
      check(CMP.tsn === 'manual.xlsx' && !$('cmpDay').value, 'Manual second file stays manual');
      api.pick_compare_file = async () => ({path: 'a.xlsx'});
      await pickCompareFile('tsn');
      check($('btnStartCompare').disabled, 'Same file twice');
      $('cmpDay').value = pair.day;
      $('cmpDay').onchange();
      api.get_compare_days = async () => ({supported: true, days: []});
      await renderCompareDays();
      check(!$('cmpDayRow').offsetWidth && !$('cmpDay').options.length && !CMP.tsmis && !CMP.tsn,
            'A missing day must no longer show its picker or retain automatic inputs');

      const ag = await api.arcgis_reports_info();
      const reports = ag.reports.filter((b) => b.available);
      ag.staged = 0;
      reports.forEach((b) => { b.missing_layers = ['a layer']; });
      api.arcgis_reports_info = async () => ag;
      const all = $('btnAgBuildsAll');
      await renderArcgisBuilds();
      check(all.disabled, 'No layers');
      ag.staged = 5;
      reports[0].missing_layers = [];
      let queued;
      api.refresh_arcgis_reports = async (keys) => { queued = keys; };
      await renderArcgisBuilds();
      check(!all.disabled, 'One ready report');
      await all.onclick();
      check(queued?.length === 1 && queued[0] === reports[0].key, 'Only ready reports');
      const partial = {available: true, built: true, completion: 'partial'};
      for (const line of [agbStatus(partial), agBuildLine(partial), agRowSideLine('', partial, true)]) {
        check(line.cls === 'warn' && /partial/.test(line.text), 'Partial ArcGIS build is not green');
      }

      const unbound = {built: true, reason: 'outcome_missing', stale: true};
      const days = ['2026-12-01', '2026-12-02', '2026-12-03'];
      for (const render of [tdCellContent, twCellContent]) {
        const old = render(unbound, days);
        check(old.cls === 'mx-stale' && old.unverified && /Rebuild/.test(old.main)
              && /verify/.test(old.sub), 'Unverified comparison needs a rebuild');
        const bad = render({built: true, completion: 'complete', three_day: {}, three_way: {}}, days);
        check(bad.unverified, 'Empty counts never imply a match');
      }

      const checks = [
        ['matrix_info', renderMatrix, null, 'MatrixRefreshAll'],
        ['day_matrix_info', renderDayMatrix, 'Day'],
        ['baseline_matrix_info', renderBaselineMatrix, 'Baseline'],
        ['pve_matrix_info', renderPveMatrix, 'Pve'],
        ['three_day_matrix_info', renderThreeDayMatrix, 'ThreeDay'],
        ['arcgis_matrix_info', renderArcgisMatrix, 'AgMx'],
        ['three_way_matrix_info', renderThreeWayMatrix, 'TwMx'],
      ];
      for (const [method, render, prefix, stale] of checks) {
        const snap = await api[method]();
        const buttons = prefix ? [$(`btn${prefix}BuildAll`), $(`btn${prefix}RebuildAll`)]
                               : [$('btn' + stale)];
        api[method] = async () => ({...snap, rows: []});
        await render();
        check(buttons.every(b => b.disabled && b.title), method + ' without reports');
        api[method] = async () => ({...snap, days: [], sets: [], envs: []});
        await render();
        check(buttons.every(b => b.disabled && b.title), method + ' without columns');
      }
      api.matrix_info = makeMockApi().matrix_info;
      api.recompute_matrix = async () => ({ok: true, nothing: true});
      let note;
      showMessage = (kind, title, message) => { note = title + ' ' + message; };
      await renderMatrix();
      check(!$('btnMatrixRefreshAll').disabled, 'Build enabled again after adding rows');
      await $('btnMatrixRefreshAll').onclick();
      check(note && !/every.*current|up to date/i.test(note), 'Missing cells never imply current');
    }""")
    assert not errors, errors
    print("  [OK] First-run, legacy, ArcGIS and seven matrix controls in the real UI")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        check_consolidation(Path(directory))
    with sync_playwright() as p:
        browser = _launch(p)
        if browser:
            try:
                check_page(browser.new_page())
            finally:
                browser.close()
        else:
            print("  SKIPPED UI only: no drivable Chromium, Edge or Chrome")
