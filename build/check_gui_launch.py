"""Only one interactive Windows app may write to a data folder.

Exercise the real process boundary without opening a window or touching the
developer's install. Diagnostic, update and child-process modes must still run.
"""
import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]

import gui_main  # noqa: E402


def launch(data_root, args=()):
    """Run the real entry point with only effects on disk and screen replaced."""
    calls = []
    fake = {
        "paths": SimpleNamespace(DATA_ROOT=data_root, OUTPUT_ROOT=data_root / "output"),
        "logging_setup": SimpleNamespace(setup_logging=lambda **kw: calls.append("log")),
        "gui_api": SimpleNamespace(run=lambda: calls.append("window")),
        "output_state": SimpleNamespace(
            organize_tree=lambda _: calls.append("organize") or {}),
        "updater": SimpleNamespace(
            SWAP_FLAG="--apply-update",
            run_swap_mode=lambda _: sys.exit(calls.append("swap") or 0),
            cleanup_leftovers=lambda: calls.append("cleanup")),
    }
    with (patch.dict(sys.modules, fake),
          patch.object(sys, "argv", ["app", *args]),
          patch.object(gui_main, "_message_box", calls.append),
          patch.object(gui_main, "_unblock_dotnet_assemblies", lambda: calls.append("unblock")),
          patch.object(gui_main, "_run_self_test", lambda: calls.append("test") or 0),
          patch.object(gui_main, "_run_collect_evidence", lambda: calls.append("evidence") or 0)):
        try:
            gui_main.main()
        except SystemExit as exit_info:
            assert exit_info.code == 0, exit_info
    return calls


def check_modes(root):
    normal = ["log", "unblock", "cleanup", "organize", "window"]
    assert launch(root) == normal
    with gui_main._claim_window(root) as first:
        assert first
        second = launch(root)
        assert len(second) == 1 and "already open" in second[0], second
        assert launch(root / "other") == normal
        assert launch(root, ["--self-test"]) == ["log", "unblock", "test"]
        assert launch(root, ["--collect-evidence"]) == ["log", "unblock", "evidence"]
        assert launch(root, ["--apply-update"]) == ["swap"]
        # A frozen multiprocessing child exits in freeze_support before main.
        with (patch("multiprocessing.freeze_support", side_effect=SystemExit(37)),
              patch.dict(sys.modules, {"updater": None}),  # never run the real app
              patch.object(sys, "path", sys.path.copy())):
            try:
                runpy.run_path(gui_main.__file__, run_name="__main__")
            except SystemExit as exit_info:
                assert exit_info.code == 37
            else:
                raise AssertionError("worker launch reached normal startup")
    assert launch(root) == normal, "the relaunched app was refused"
    print("  OK  duplicate before housekeeping, other folders, update/relaunch, "
          "self-test, evidence and worker")


def check_processes(root):
    def child(path):
        # Return from the child by terminating without running Python cleanup.
        return subprocess.run([sys.executable, __file__, "--child", str(path)],
                              timeout=15, check=False).returncode

    with gui_main._claim_window(root) as claimed:
        assert claimed
        assert child(str(root).upper()) == 21, "same root opened twice"
        assert child(root / "other") == 20, "independent copy blocked"
    assert child(root) == 20, "release on normal exit failed"
    assert child(root) == 20, "a killed app left a stale lock"
    print("  OK  Windows cross-process exclusion, case variants, crash recovery")


def check_messages(root):
    messages = []

    def capture(text, *flags):
        messages.append(text)

    fake = {
        "gui_api": None,
        "updater": SimpleNamespace(cleanup_leftovers=lambda: None),
        "output_state": SimpleNamespace(organize_tree=lambda _: {}),
        "paths": SimpleNamespace(OUTPUT_ROOT=root / "output"),
        "evidence": SimpleNamespace(collect=lambda **kw: {"ok": True, "path": "test.zip"}),
    }
    with (patch.dict(sys.modules, fake), patch.object(gui_main, "_message_box", capture),
          patch.object(sys, "frozen", True, create=True), patch.object(sys, "stderr", None),
          patch.object(sys, "argv", ["app", "--collect-evidence", "--evidence-dir", str(root)])):
        try:
            gui_main._run_window()
        except SystemExit as exit_info:
            assert exit_info.code == 1
        assert "release zip" in messages[-1] and ".bat" not in messages[-1]
        assert gui_main._run_collect_evidence() == 0
        assert "evidence folder" in messages[-1] and "Review" in messages[-1]
    print("  OK  packaged recovery and optional evidence disclosure")


if __name__ == "__main__":
    if sys.platform != "win32":
        print("Windows-only GUI instance check skipped")
    elif sys.argv[1:2] == ["--child"]:
        with gui_main._claim_window(Path(sys.argv[2])) as primary:
            os._exit(20 if primary else 21)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            (data / "other").mkdir()
            check_modes(data)
            check_processes(data)
            check_messages(data)
