"""Export Everything recovery with real temporary stores, no browser or site.

Only the network-facing group producer and the active address are simulated.
The manifest, stage cleanup, journaled promotion and content checks are real.
"""
import os
import sys
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]

import batch_manifest as bm  # noqa: E402
import gui_export_api as api  # noqa: E402
import gui_worker_export as worker  # noqa: E402
import outcome  # noqa: E402
import owned_dir  # noqa: E402
from events import RunResult  # noqa: E402


class Queue:
    def __init__(self):
        self.site = ("ars", "test")
        self.terminals = []
        self.messages = []

    def set_site(self, src, env):
        self.site = (src, env)

    def put(self, message):
        self.messages.append(message)
        if message[0] in {"error", "batch_done", "export_done", "cancelled"}:
            self.terminals.append((self.site, message))


def verify(root):
    dest, path = root / "store", root / "batch_job.json"
    keys = ["ramp_summary", "highway_log", "highway_log_pdf", "ramp_detail"]
    combos = [("ars", "prod"), ("ssor", "prod")]
    manifest = bm.build(keys, combos, False, 1, False, dest=str(dest))
    bm.save(manifest, path)
    base = dest / "ars-prod"
    owned_dir.ensure_owned_dir(base, kind="store")
    for key in keys[1:]:
        (base / key).mkdir()
        (base / key / "old.xlsx").write_bytes(b"last good")

    q = Queue()
    actions = {"highway_log": worker.ReportUnavailableError("disabled here"), "ramp_detail": "partial"}
    attempts = []
    modes = []
    targets = {"ars": "first", "ssor": "second"}
    save, load, clear = bm.save, bm.load, bm.clear

    def produce(self, group, preps, events, fast):
        src = q.site[0]
        attempts.extend((src, s.subdir) for s in group)
        modes.append((group[0].subdir, fast))
        action = actions.get(group[0].subdir) if src == "ars" else None
        if action == "reject" and fast:
            raise worker.SavedSignInError("expired before route selection")
        if isinstance(action, Exception):
            raise action
        events.on_signin("file" if fast else "device")
        results = []
        for _, stage, spec, _ in preps:
            if action != "missing":
                (stage / spec.filename("1")).write_bytes(b"" if action == "zero_saved" else b"new file")
            if action in ("unexpected_zero", "unexpected_saved"):
                (stage / spec.filename("2")).write_bytes(b"" if action == "unexpected_zero" else b"stray file")
            result = RunResult(saved=1, per_route=[("1", "saved")])
            if action == "partial":
                result.failed.append("2")
                result.per_route.append(("2", "failed"))
            elif action == "skip":
                result.user_skipped.append("2")
                result.per_route.append(("2", "skipped"))
            elif action != "unreported":
                result.empty.append("2")
                result.per_route.append(("2", "empty"))
            results.append(result)
        if action == "cancel":
            self.cancel.set()
        return results

    def run(kind="batch_done"):
        q.terminals.clear()
        q.messages.clear()
        attempts.clear()
        modes.clear()
        worker.BatchWorker(bm.load(), q, threading.Event(), threading.Event(), threading.Event()).run()
        assert len(q.terminals) == 1, q.terminals
        site, (terminal, payload) = q.terminals[0]
        assert site == ("ars", "test") and terminal == kind, q.terminals
        assert not list(dest.rglob("*.staging")), "orphaned staging"
        return payload

    with (patch.object(bm, "save", lambda m, *_: save(m, path)),
          patch.object(bm, "load", lambda: load(path)),
          patch.object(bm, "clear", lambda: clear(path)),
          patch.object(worker, "get_site", lambda: q.site),
          patch.object(worker, "set_site", q.set_site),
          patch.object(worker, "combo_url", lambda src, env: targets[src]),
          patch.object(worker, "host_kind_for", lambda *_: worker.HOST_MAIN),
          patch.object(worker, "has_valid_auth", lambda: False),
          patch.object(worker, "ROUTES", ["1", "2"]),
          patch.object(worker.ExportWorker, "_dispatch_export", produce)):
        # Even a caller bypassing load() and the GUI must not dispatch a
        # missing store as an ordinary dated export.
        with patch.object(worker, "ExportWorker") as export:
            for invalid in (None, "", "  ", "relative"):
                q.terminals.clear()
                broken = dict(manifest, dest=invalid)
                worker.BatchWorker(broken, q, threading.Event(), threading.Event(),
                                   threading.Event()).run()
                assert len(q.terminals) == 1 and q.terminals[0][1][0] == "error"
                assert "destination" in q.terminals[0][1][1][1]
            export.assert_not_called()
        assert bm.load() == manifest
        print("  [OK] Bad destinations cannot dispatch a dated export or change saved progress")

        first = run()
        assert first["completion"] == outcome.PARTIAL and first["done"] == 1
        progress = [p for k, p in q.messages if k == "batch_progress"]
        assert [(p["position"], p["done"]) for p in progress] == [(1, 0), (2, 0)]
        assert attempts == [(src, key) for src, _ in combos for key in keys]
        saved = bm.load()
        assert saved["reports"] == keys and bm.pending(saved) == [combos[0]]
        step = saved["steps"][0]
        assert step["unavailable"] == keys[1:3] and bm.pending_reports(saved, step) == keys[1:]
        assert all((base / key / "old.xlsx").read_bytes() == b"last good" for key in keys[1:])
        assert any("development site" in text for k, text in q.messages if k == "log")
        gui = api.GuiExportMixin()
        gui._lock = threading.RLock()
        gui._task = None
        resume = gui._pending_batch()
        assert resume["pending"] == 1 and len(resume["steps"][0]["unavailable"]) == 2
        request = gui.start_batch_export(keys, ["ars-prod"], False, 1)
        assert request["confirm_replace"] == resume["revision"] and bm.load() == saved
        print("  [OK] Unavailable pair and partial export keep last-good, later reports continue")

        actions.pop("ramp_detail")
        assert run()["completion"] == outcome.PARTIAL
        assert attempts == [("ars", key) for key in keys[1:]], attempts
        assert run()["completion"] == outcome.PARTIAL
        assert attempts == [("ars", key) for key in keys[1:3]], attempts
        print("  [OK] Restart skips only proven promotions, including earlier complete environments")

        # Same-length byte edit with original mtime, deletion in a done
        # environment, and a site address switch all invalidate prior proof.
        report = next((base / keys[0]).glob("*.pdf"))
        st = report.stat()
        report.write_bytes(b"new edit")
        os.utime(report, ns=(st.st_atime_ns, st.st_mtime_ns))
        next((dest / "ssor-prod" / keys[2]).glob("*.pdf")).unlink()
        assert run()["completion"] == outcome.PARTIAL
        assert attempts == [("ars", key) for key in keys[:3]] + [("ssor", keys[2])], attempts
        targets["ars"] = "different"
        actions.clear()
        assert run()["completion"] == outcome.COMPLETE and bm.is_complete(bm.load())
        assert attempts == [("ars", key) for key in keys], attempts
        print("  [OK] Edited, missing and changed-site results are refreshed")

        # A saved sign-in rejection before the first route reuses the same
        # empty stage and goes through Edge once. Following reports run serially.
        actions["ramp_summary"] = "reject"
        actions["highway_log"] = worker.ReportUnavailableError("disabled")
        bm.save(bm.build(keys, combos[:1], True, 3, False, dest=str(dest)))
        with patch.object(worker, "reject_saved_signin") as rejected:
            assert run()["completion"] == outcome.PARTIAL
        rejected.assert_called_once()
        assert modes == [(keys[0], True), (keys[0], False), (keys[1], False), (keys[3], False)]
        assert [p[1:] for k, p in q.messages if k == "signin_status"][:3] == [
            ("file", "no_signin", 2), ("device", "trying", 1), ("device", "ok", 1)]
        assert bm.pending_reports(bm.load(), bm.load()["steps"][0]) == keys[1:3]
        print("  [OK] Saved sign-in rejection retries once, then skips unavailable reports on Edge")

        actions.clear()
        for action in ("skip", "missing", "unreported"):
            marker = next((base / keys[0]).glob("*.pdf"))
            marker.write_bytes(b"prior")
            actions[keys[0]] = action
            bm.save(bm.build(keys, combos[:1], False, 1, False, dest=str(dest)))
            assert run()["completion"] == outcome.PARTIAL
            assert marker.read_bytes() == b"prior"
            assert bm.pending_reports(bm.load(), bm.load()["steps"][0]) == [keys[0]]
            actions.clear()
            assert run()["completion"] == outcome.COMPLETE
            assert attempts == [("ars", keys[0])]
        print("  [OK] Manual skip, missing staged file and interrupted route list all retain prior files")

        # A second file for an "empty" route must stop the swap, even
        # when that file is zero bytes and the saved route looks valid.
        key = "ramp_detail"
        for action in ("unexpected_zero", "unexpected_saved", "zero_saved"):
            marker = next((base / key).glob("*.xlsx"))
            marker.write_bytes(b"last good workbook")
            actions[key] = action
            bm.save(bm.build([key], combos[:1], False, 1, False, dest=str(dest)))
            with patch.object(worker, "_swap_store_dir", wraps=worker._swap_store_dir) as swap:
                assert run()["completion"] == outcome.PARTIAL
                swap.assert_not_called()
            assert list((base / key).glob("*.xlsx")) == [marker]
            assert marker.read_bytes() == b"last good workbook"
            assert bm.pending_reports(bm.load(), bm.load()["steps"][0]) == [key]
            actions.clear()
            assert run()["completion"] == outcome.COMPLETE
            assert attempts == [("ars", key)]
        print("  [OK] Zero-byte or extra route files block the swap and preserve every prior byte")

        for action, expected in [(worker.AuthError("expired"), "error"),
                                 (worker.BrowserNotFoundError("missing"), "error"),
                                 (worker.SiteUnreachableError("network"), "error"),
                                 (worker.PreflightError("ambiguous"), "batch_done"),
                                 (worker.AccessDeniedError("denied"), "batch_done"),
                                 (worker.WrongSiteError("wrong site"), "batch_done"),
                                 ("cancel", "batch_done")]:
            bm.save(bm.build(keys, combos[:1], False, 1, False, dest=str(dest)))
            actions["highway_log"] = action
            result = run(expected)
            if expected == "batch_done":
                assert result["completion"] == (outcome.CANCELLED if action == "cancel" else outcome.PARTIAL)
            assert attempts == [("ars", key) for key in keys[:3]], attempts
            step = bm.load()["steps"][0]
            assert not step["unavailable"] and bm.pending_reports(bm.load(), step) == keys[1:]
        print("  [OK] Fatal, preflight and cancelled paths restore the site before their one terminal")

        # Even a stored progress record cannot authorize a retired app key.
        bad = bm.load()
        bad["reports"].append("__removed__")
        bm.save(bad)
        run("error")
        assert not attempts and bm.load() == bad
        actions["highway_log"] = worker.ReportUnavailableError("disabled here")
        attempts.clear()
        q.terminals.clear()
        q.site = combos[0]
        single = worker.ExportWorker(worker.BatchWorker(manifest, q, None, None, None)._specs()[1:],
                                     q, threading.Event(), threading.Event(), out_base=base)
        single.run()
        assert len(q.terminals) == 1 and q.terminals[0][1][0] == "error"
        assert attempts == [("ars", key) for key in keys[1:3]], attempts
        print("  [OK] Invalid selections abort intact and regular exports still stop on unavailable")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        verify(Path(temp))
