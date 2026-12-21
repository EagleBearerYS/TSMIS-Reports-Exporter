"""Offline release checks for a responsive, truthful sign-in and target selection."""
import json
import os
from pathlib import Path
from queue import Queue
import sys
import tempfile
from threading import Event, Thread
from types import SimpleNamespace
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
import auth_nav
import exporter
import exporter_parallel
import gui_api
import gui_worker_maint
import paths
import gui_worker_env as env
import gui_worker_export as jobs
import settings
import site_target
from check_fake_site import _launch, sync_playwright
from errors import AuthError, PreflightError, SavedSignInError
from events import Events, RunResult


def host():
    with patch("tsn_library.ensure_layout"), patch("arcgis_layers.ensure_layout"), \
            patch.object(Thread, "start"):
        api = gui_api.GuiApi()
    api._push_state = Mock()
    return api


def write_login(cookies, origins=None):
    auth_nav.AUTH.write_text(json.dumps({"cookies": cookies, "origins": origins or []}),
                             encoding="utf-8")


def check_selection():
    site_target.restore_gui_site()
    assert site_target.get_site() == ("ssor", "prod")
    a = host()
    assert a.set_site("ars", "prod") == {"ok": True}
    site_target.set_site("ssor", "test")  # internal batch step
    assert settings.get_site_selection() == ("ars", "prod")
    settings.update({"notify_on_finish": False})
    settings._cache = None
    site_target.restore_gui_site()
    assert site_target.get_site() == ("ars", "prod")
    with patch.dict(os.environ, {"TSMIS_ENV": "dev"}):
        site_target.restore_gui_site()
        assert site_target.get_site() == ("ars", "dev")
    site_target.restore_gui_site()
    assert "error" in a.set_site("invalid", "test")
    with patch("settings._atomic_write", side_effect=OSError("read-only")):
        assert "error" in a.set_site("ssor", "dev")
    assert site_target.get_site() == ("ars", "prod")
    assert a._claim_task_error("export") is None
    assert "error" in a.set_site("ssor", "prod")
    assert "error" in a.apply_site_preset("dev")
    assert "error" in a.set_site_url("ars", "prod", "")
    a._release_task()
    a._last_export_target = ("ssor", "prod", site_target.combo_url("ssor", "prod"))
    a._last_results = [(Mock(), SimpleNamespace(failed=["5"]))]
    assert "Switch back" in a.retry_failed()["error"]
    assert a._task is None
    print("  OK: persisted selection, environment overrides, rejected changes and retry target")


def check_storage():
    a = host()
    url = site_target.dev_site_url("ars", "prod")
    for invalid in (url + "&src=ssor", url + "&env=", url + "#fragment",
                    url.replace("https://", "https://user@"),
                    url.replace(".gov/", ".gov:bad/"), url.replace(".gov/", ".gov:70000/")):
        assert "error" in a.set_site_url("ars", "prod", invalid)
    assert not settings.all_site_urls()
    with patch.object(settings, "_atomic_write", wraps=settings._atomic_write) as save:
        assert a.apply_site_preset("dev")["ok"]
        assert save.call_count == 1
    before = settings.all_site_urls()
    assert len(before) == 6
    with patch.object(settings, "_atomic_write", side_effect=OSError("locked")):
        assert "error" in a.apply_site_preset("prod")
        assert "error" in a.set_site_url("ars", "prod", "")
    assert settings.all_site_urls() == before
    assert a.apply_site_preset("prod")["ok"] and not settings.all_site_urls()
    dest = settings.CONFIG_FILE.parent / "output"
    dest.mkdir(exist_ok=True)
    names = (".write_test", f".write_test-{os.getpid()}", ".tsmis_write_test")
    for name in names:
        (dest / name).write_bytes(b"keep this")
    with patch.object(gui_worker_maint, "OUTPUT_ROOT", dest):
        assert gui_worker_maint._check_output()[0] == "ok"
    assert paths._writable(dest)
    settings.set_batch_dest(str(dest))
    assert sorted(p.name for p in dest.iterdir()) == sorted(names)
    assert all((dest / name).read_bytes() == b"keep this" for name in names)
    before = settings.CONFIG_FILE.read_bytes()
    settings._cache = settings._cache_mtime = None
    with patch.object(settings, "open", create=True, side_effect=PermissionError("busy")):
        assert settings._read_file() == {}
        assert "error" in a.set_site("ssor", "dev")
        assert settings.CONFIG_FILE.read_bytes() == before
    assert settings.get_batch_dest() == str(dest)
    settings.set_site_selection("ars", "prod")
    assert settings.get_batch_dest() == str(dest)
    with patch.object(settings, "CONFIG_FILE", dest / "corrupt.json"):
        settings.CONFIG_FILE.write_bytes(b"{broken")
        with patch("settings.os.replace", side_effect=PermissionError("backup blocked")):
            assert "error" in a.set_site("ssor", "test")
            assert settings.CONFIG_FILE.read_bytes() == b"{broken"
        settings.set_site_selection("ars", "prod")
        assert settings.CONFIG_FILE.with_name("corrupt.json.corrupt").read_bytes() == b"{broken"
    print("  OK: denied reads never lose settings, atomic presets, non-destructive write checks")


def check_status():
    a = host()
    assert auth_nav.saved_login_status() == "missing"
    auth_nav.AUTH.write_bytes(b"\xff")
    assert auth_nav.saved_login_status() == "unreadable"
    for bad in ([], [{}], [{"expires": 10}], [{"expires": "-1"}]):
        write_login(bad)
        assert auth_nav.saved_login_status() == "unreadable"
    cookie = dict(name="fake", value="test", domain="example.test", path="/", expires=10)
    for change in ({"sameSite": "bad"}, {"httpOnly": "yes"}, {"secure": 1}):
        write_login([dict(cookie, **change)])
        assert auth_nav.saved_login_status() == "unreadable"
    write_login([], [{"origin": "https://example.test", "localStorage": []}])
    assert auth_nav.saved_login_status() == "unreadable"
    write_login([], [{"origin": "https://example.test", "localStorage": [
        {"name": "test-entry", "value": "test"}]}])
    assert auth_nav.saved_login_status() == "saved"
    write_login([cookie])
    assert auth_nav.saved_login_status() == "expired"
    write_login([cookie, dict(cookie, expires=-1)])
    assert auth_nav.saved_login_status() == "saved"
    write_login([cookie], [{"origin": "https://example.test", "localStorage": []}])
    assert auth_nav.saved_login_status() == "expired"
    write_login([cookie], [{"origin": "https://example.test", "localStorage": [
        {"name": "test-entry", "value": "test"}]}])
    assert auth_nav.saved_login_status() == "saved"
    a._refresh_auth()
    assert a._authed and "result" not in a._login_states()["file"]
    with patch.object(gui_api, "ActiveEnvCheckWorker") as worker:
        worker.return_value.device = False
        worker.return_value.scan_all = True
        assert a._maybe_autoscan("login")
        assert not a._task and a._login_states()["checking"] == "file"
        assert worker.call_args.kwargs["scan_all"]
        seq = a._active_check_seq
        assert a._claim_task_error("compare") is None
        a._on_active_env_done(dict(seq=seq, had_file=True, status="unreachable",
                                   signed_in=False, reason="Offline"))
        assert a._task == "compare" and a._login_states()["file"]["result"] == "unreachable"
        assert auth_nav.AUTH.exists() and auth_nav.has_valid_auth()
        a._release_task()
        assert a.retry_edge_signin()["ok"] and worker.call_args.kwargs["device"]
        seq = a._active_check_seq
        assert a.set_site("ssor", "test")["ok"]
        assert a.set_site("ars", "dev")["ok"]
        a._on_env_access(dict(seq=seq, key="ars-prod", status="ok", quiet=True, device=True))
        a._on_active_env_done(dict(seq=seq, had_file=False, signed_in=True, via_device=True, status="ok"))
        assert not a._device_ok and "ars-prod" not in a._env_access
        assert a._active_check and worker.call_args.args[1:3] == ("ars", "dev")
        assert a._active_check_seq == seq + 1
        assert not a._active_check_supersede.is_set()
        a._on_active_env_done(dict(seq=seq + 1, had_file=True, signed_in=True, status="ok"))
        assert a._login_states()["file"]["result"] == "ok"
        assert not a._device_ok
    print("  OK: missing, expired, unreadable, unverified, offline and live sign-in states")
    print("  OK: automatic six-site check never claims or ends a job, last site switch wins")


def check_handoff():
    for device, stop in [(False, False), (True, False), (True, True)]:
        a = host()
        release = Event()
        launched = Event()
        probe = Thread(target=lambda: release.wait(5), daemon=True)
        probe.device = device
        probe.start()
        worker = SimpleNamespace(start=launched.set)
        a._active_check = True
        a._active_worker = probe
        try:
            with patch("gui_export_api.ExportWorker", return_value=worker):
                assert a.start_export(["highway_log"], "5", False, 1)["ok"]
            assert a._task == "export" and a._active_check_supersede.is_set()
            assert launched.is_set() != device
            if stop:
                a.cancel_event.set()
                msg = a._q.get(timeout=3)
                assert msg[0] == "cancelled" and not launched.is_set()
                a._handle(*msg)
                assert a._task is None
            else:
                release.set()
                assert launched.wait(3)
        finally:
            release.set()
            probe.join(3)
    a = host()
    assert not a._claim_task_error("export")
    a._start_browser_worker(Mock(start=Mock(side_effect=RuntimeError("test"))))
    terminal = a._q.get(timeout=1)
    assert terminal[0] == "error" and terminal[2] == a._coord.current_epoch()
    a._handle(*terminal)
    assert not a._task
    print("  OK: one click starts export, exclusive Edge handoff, stop and launch failure release")


def check_manual_handoff():
    for fail in (False, True):
        a = host()
        release = Event()
        probe = Thread(target=lambda: release.wait(5), daemon=True)
        probe.device = True
        if not fail:
            probe.start()
            a._active_check = True
            a._active_worker = probe
        try:
            with patch("gui_auth_api.EnvScanWorker") as worker:
                if fail:
                    worker.return_value.start.side_effect = RuntimeError("test launch failure")
                assert a.check_environments()["ok"]
                assert a._task == "envscan" and len(a._env_access) == 6
                if not fail:
                    a.cancel_run()
                msg = a._q.get(timeout=3)
                assert msg[0] == ("error" if fail else "cancelled"), msg
                a._handle(*msg)
                assert not a._task and not a._env_access
        finally:
            release.set()
            if not fail:
                probe.join(3)
    print("  OK: no stale environment spinners after cancellation or launch failure")


def check_cancel_launch():
    for fails in (False, True):
        browser, cancel = Mock(), Event()
        login = env.LoginWorker(Queue(), Event(), cancel)

        def launch(**kwargs):
            cancel.set()
            if fails:
                raise RuntimeError("launch interrupted")
            return browser

        with patch("playwright.sync_api.sync_playwright") as pw, \
                patch.object(login, "_try_edge_persistent_login") as edge, \
                patch.object(login, "_run_login_in_browser") as signin:
            launcher = pw.return_value.__enter__.return_value.chromium.launch
            launcher.side_effect = launch
            login.run()
            assert launcher.call_count == 1 and not edge.called and not signin.called
            assert browser.close.called != fails
            assert list(login.q.queue) == [("cancelled", None)]
    for stage in ("unusable", "permissions"):
        prior = auth_nav.AUTH.read_bytes()
        cancel, done, ctx = Event(), Event(), Mock()
        done.set()
        state = {"cookies": [], "origins": []}
        if stage == "permissions":
            state["cookies"] = [dict(name="test", value="test", domain="example.test",
                                     path="/", expires=-1)]
        ctx.storage_state.return_value = state
        login = env.LoginWorker(Queue(), done, cancel)
        with patch("playwright.sync_api.sync_playwright"), \
                patch.object(env, "new_login_context", return_value=ctx), \
                patch.object(login, "_any_logged_in", return_value=True), \
                patch.object(auth_nav, "_restrict_to_owner", side_effect=lambda *_: cancel.set()):
            login.run()
            expected = "cancelled" if stage == "permissions" else "login_failed"
            assert list(login.q.queue)[-1][0] == expected
            assert auth_nav.AUTH.read_bytes() == prior
            assert not list(auth_nav.AUTH.parent.glob("*.tmp"))
    print("  OK: cancelled launches, empty captures and interrupted saves preserve prior sign-in")


def check_preview_and_close():
    a = host()
    assert a._claim_task_error("batch") is None
    worker = jobs.ExportWorker(Mock(), Queue(), Event(), Event(), workers=5, routes=["5", "80"])
    a._set_export_worker(worker)
    assert a.request_preview(2)["ok"] and worker._shot_wanted(2)
    assert "error" in a.request_preview(3)
    assert "error" in a.request_preview(0)
    assert a.request_preview(2)["ok"]
    worker._set_preview_count(1)
    assert "error" in a.request_preview(2) and worker.q.get(timeout=1)[0] == "preview_shot"
    a._set_export_worker(None)
    assert "error" in a.request_preview(1)
    a._release_task()
    assert a._claim_task_error("matrix") is None
    a._emit = Mock()
    with patch.object(a, "_matrix_export_running", return_value=True):
        a._on_signin_status((a._selected_site, "device", "ok", 1))
        a._emit.assert_called_with({"t": "worker_count", "workers": 1})
        assert not a._fast_run
    a._release_task()
    done, cancel, browser, ctx = Event(), Event(), Mock(), Mock()
    done.set()
    browser.close.side_effect = cancel.set
    login = env.LoginWorker(Queue(), done, cancel)
    login._save_state = Mock()
    with patch.object(env, "new_login_context", return_value=ctx), \
            patch.object(login, "_any_logged_in", return_value=True):
        login._run_login_in_browser(browser, "Test", Mock())
        assert not login._save_state.called and list(login.q.queue)[-1][0] == "cancelled"
    print("  OK: preview bounds, batch and matrix handoff, cancel during browser teardown")


def check_advisory():
    a = host()
    key = "-".join(a._selected_site)
    a._env_access[key] = {"status": "ok", "method": "device"}
    a._active_check = True
    a._on_active_env_done({"seq": a._active_check_seq, "had_file": False, "status": "unreachable"})
    assert key not in a._env_access and a._login_states()["device"]["result"] == "unreachable"
    page = Mock(url="https://example.test/")
    specs = [("Highway Log", "Highway Log", "1")]
    def evaluate(code, *args):
        if code == env._CONFIG_JS:
            return ["prod", "ars"]
        return {"Highway Log": {"state": "ok"}}
    page.evaluate.side_effect = evaluate
    with patch.object(env, "is_logged_in", return_value=True), patch.object(env, "preflight") as pre:
        status = env.EnvScanWorker.check_one(page, "ars", "prod", specs,
                                             already_signed_in=True, advisory=True)
        assert not pre.called and status["status"] == "listed", status
        status = env.EnvScanWorker.check_one(page, "ars", "prod", specs, already_signed_in=True)
        assert pre.call_count == 1 and status["status"] == "ok"
    cancel = Event()
    cancel.set()
    auth_nav.navigate_with_auth(page, should_cancel=cancel.is_set)
    assert not page.goto.called
    def stop(*args, **kwargs):
        cancel.set()
        raise TimeoutError("stopped")
    page.goto.side_effect = stop
    for budget in (60, 20):
        cancel.clear()
        auth_nav.navigate_with_auth(page, budget_s=budget, should_cancel=cancel.is_set)
        assert cancel.is_set()
    assert page.goto.call_args.kwargs["timeout"] <= 8000
    print("  OK: lightweight access checks and navigation cancellation before/during a timeout")


def check_scans():
    a = host()
    for device in (False, True):
        probe = env.ActiveEnvCheckWorker(a._q, "ars", "prod", 17, Event(),
                                         device=device, scan_all=True)
        browser = Mock()
        seen = []

        def verdict(page, src, environment, specs, **kwargs):
            assert site_target.get_site() == (src, environment)
            assert all("Route History" not in label for label, _, _ in specs)
            seen.append((src, environment))
            return dict(key=f"{src}-{environment}", status="ok", detail="OK")

        with patch("playwright.sync_api.sync_playwright"), \
                patch.object(env, "EnvScanWorker", check_one=verdict), \
                patch.object(env, "open_edge_device_context", return_value=(browser, Mock())) as edge, \
                patch.object(env, "new_authed_browser", return_value=(browser, Mock(), Mock())) as saved:
            probe.run()
            assert seen[0] == ("ars", "prod") and len(set(seen)) == 6
            assert edge.called == device and saved.called != device
            assert device or saved.call_args.kwargs["saved_only"]
            assert browser.close.call_count == 1
            msgs = [a._q.get(timeout=1) for _ in range(7)]
            assert all(k == "env_access" and v["seq"] == 17 for k, v in msgs[:-1])
            assert msgs[-1][0] == "active_env_done" and msgs[-1][1]["via_device"] == device
    print("  OK: selected target first, six checks share one browser, explicit Edge bypasses file")


def check_export():
    # Use the actual export orchestration. Only the browser/engine boundary is fake.
    site_target.set_site("ars", "prod")
    spec = SimpleNamespace(label="Highway Log", subdir="highway_log")
    initial = auth_nav.AUTH.read_bytes()
    for fast in (False, True):
        auth_nav._rejected_logins.clear()
        worker = jobs.ExportWorker(spec, Queue(), Event(), Event(), workers=3 if fast else 1,
                                   routes=["5"])
        calls = []

        def run(spec, events, **kw):
            calls.append((auth_nav.has_valid_auth(), kw["routes"]))
            if len(calls) == 1:
                raise SavedSignInError("rejected")
            return RunResult(output_dir="unused")

        with patch.object(jobs, "run_export", run), patch.object(exporter_parallel, "run_export_parallel", run):
            results = worker._run_specs(worker._build_events(), [])
            assert len(results) == 1 and calls == [(True, ["5"]), (False, ["5"])]
        assert auth_nav.AUTH.read_bytes() == initial
        site_target.set_site("ssor", "prod")
        assert auth_nav.has_valid_auth()
        site_target.set_site("ars", "prod")
    for error in [PreflightError("wrong site"), AuthError("mid-run")]:
        auth_nav._rejected_logins.clear()
        worker = jobs.ExportWorker(spec, Queue(), Event(), Event(), routes=["5"])
        with patch.object(jobs, "run_export", side_effect=error) as call:
            try:
                worker._run_specs(worker._build_events(), [])
            except type(error):
                pass
            else:
                raise AssertionError("expected export refusal")
            assert call.call_count == 1 and auth_nav.has_valid_auth()
    with patch.object(exporter, "require_signed_in", side_effect=AuthError("no sign-in")):
        try:
            exporter._confirm_initial_signin(Mock(), False, Events())
        except SavedSignInError:
            pass
        else:
            raise AssertionError("missing initial rejection")
    with patch.object(exporter, "require_signed_in"), \
            patch.object(exporter, "require_site_params", side_effect=PreflightError("wrong site")), \
            patch.object(exporter_parallel, "sync_playwright"), \
            patch.object(exporter_parallel, "new_authed_browser", return_value=(Mock(), Mock(), Mock())), \
            patch.object(exporter_parallel, "navigate_with_auth"), \
            patch.object(exporter_parallel, "preflight") as form:
        try:
            exporter_parallel._preflight_once(spec, Events())
        except PreflightError:
            pass
        else:
            raise AssertionError("wrong-site fast export")
        form.assert_not_called()
    print("  OK: saved sign-in rejection retries once, never on denial, wrong site or mid-run")


def check_ui(browser):
    page = browser.new_page(viewport={"width": 1164, "height": 741}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((ROOT / "scripts/ui/index.html").as_uri() + "#mock")
    page.wait_for_function("window.__tsmis && S.st && S.init")
    page.evaluate("""async () => {
      function check(ok, msg) { if (!ok) throw Error(msg); }
      const st = S.st, logins = st.logins;
      st.authed = false;
      logins.file = { status: "expired", valid: false };
      logins.device = { ok: true };
      renderState();
      check($("pfFile").textContent === "Expired" && $("pfEdge").textContent === "Verified",
            "Expired file and working Edge");
      check($("exportBrowserText").textContent === "Microsoft Edge", "Device-mode browser");
      check(!$("btnStartExport").disabled && $("fastMode").disabled, "No saved file needed");
      $("btnSigninDetails").click();
      check($("authChip").getAttribute("aria-expanded") === "true", "Details open");
      check(!$("btnCheckSaved").offsetWidth, "No unavailable saved check button");
      closeAllPopovers();
      logins.file = {valid: true, status: "saved"};
      st.authed = true;
      renderState();
      check($("pfFile").textContent === "Saved", "Unproven file not verified");
      logins.checking = "file"; renderState();
      check($("pfFile").textContent.startsWith("Checking") && !$("btnStartExport").disabled,
            "Check does not block export");
      const targets = [];
      api.set_site = async (s, e) => {
        await new Promise((r) => setTimeout(r, e === "prod" ? 80 : 1));
        targets.push(s + "-" + e);
        return {ok:true};
      };
      api.start_export = async () => { targets.push("export"); return {ok:true}; };
      $("selSource").value = "ars"; $("selSource").onchange();
      $("selEnv").value = "test"; $("selEnv").onchange();
      await startExport();
      check(targets.join() === "ars-prod,ars-test,export", "Export must await the newest pair");
      let release;
      const wait = new Promise(resolve => { release = resolve; });
      api.set_site = async () => { await wait; return {ok:true}; };
      $("selSource").value = "ssor"; $("selSource").onchange();
      const starting = startExport();
      check($("selSource").disabled && $("selEnv").disabled, "Freeze selection during handoff");
      release();
      await starting;
      check(targets.pop() === "export" && !$("selEnv").disabled, "Release selection after start");
      for (const [id, method] of [["btnSiteCapture", "capture_site_source"], ["btnCheckEnvs", "check_environments"]]) {
        const log = [];
        api.set_site = async (s,e) => {
          await new Promise(r => setTimeout(r,10)); log.push(s+"-"+e); return {ok:true};
        };
        api[method] = async () => { log.push(method); return {ok:true}; };
        $("selSource").value = "ars"; $("selSource").onchange();
        $("selEnv").value = "test"; $("selEnv").onchange();
        $(id).click();
        await siteSaved;
        await new Promise(r => setTimeout(r,0));
        check(log.length === 3 && log[1] === "ars-test" && log[2] === method, method+" waits for site");
      }
      api.set_site = async () => ({error:"unwritable"});
      $("selEnv").value = "prod"; $("selEnv").onchange();
      await startExport();
      check(targets.length === 3 && $("selEnv").value === "test", "Unwritable selection restores UI");
    }""")
    assert not errors, errors
    print("  OK: visible sign-in methods, fast-mode rules and rapid header changes in Chromium")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d, patch.object(settings, "CONFIG_FILE", Path(d) / "config.json"), \
            patch.object(auth_nav, "AUTH", Path(d) / "auth.json"), \
            patch.object(gui_api, "EDGE_LOGIN_PROFILE_DIR", Path(d) / "edge"), \
            patch.dict(os.environ, TSMIS_SRC="", TSMIS_ENV=""):
        check_selection()
        check_storage()
        check_status()
        check_handoff()
        check_manual_handoff()
        check_cancel_launch()
        check_preview_and_close()
        check_advisory()
        check_scans()
        check_export()
    with sync_playwright() as pw:
        browser = _launch(pw)
        if browser:
            try:
                check_ui(browser)
            finally:
                browser.close()
        else:
            print("  SKIPPED UI only: no drivable browser")
