"""P6 (R1-N02) -- persistence hardening: settings writer dedup + atomicity, atomic
auth-at-rest write + owner ACL, and the support-bundle settings allowlist.

  * SETTINGS -- the four legacy writers (`update` / `set_site_url` / `set_batch_dest`
    / `set_matrix_baseline`) now route through the single `_atomic_write`; unknown
    keys round-trip; a failed `os.replace` raises and leaves the prior config intact
    with no `.tmp` sibling (F9-style: never truncate a good config).
  * AUTH -- `save_auth_state` writes atomically (failed `os.replace` -> prior session
    kept, no temp) and best-effort tightens the file ACL to the owner via `icacls`
    (Windows); the content stays portable plaintext JSON; an ACL failure never breaks
    the save (NOT DPAPI -- portability preserved).
  * SUPPORT BUNDLE -- `support_bundle_settings()` is an explicit allowlist (subset of
    DEFAULTS), so a future sensitive setting is NOT auto-shared; the bundle manifest
    uses it, not `all_settings()`.

Offline / no product side effects: CONFIG_FILE + AUTH are redirected to a temp dir,
`subprocess.run` (icacls) is stubbed. Run from the repo root:
    build\\.venv\\Scripts\\python.exe build\\check_persistence.py
"""
import contextlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]

import settings                            # noqa: E402
import edge_device                         # noqa: E402
import auth_nav                            # noqa: E402  (P8b: the auth-file lifecycle moved common -> auth_nav)

_fail = []


def check(name, cond):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}")
    if not cond:
        _fail.append(name)


@contextlib.contextmanager
def _patch(obj, name, value):
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


def _boom(*a, **k):
    raise OSError(13, "destination locked")


_VALID_URL = "https://tsmis.dot.ca.gov/?env=prod&src=ssor"


class _Completed:
    """Minimal subprocess.CompletedProcess stand-in for the icacls stub (the real
    _restrict_to_owner reads .returncode and, on failure, .stdout)."""
    def __init__(self, returncode=0, stdout=""):
        self.returncode = returncode
        self.stdout = stdout


def test_settings_dedup_and_atomicity():
    print("settings: the 4 legacy writers route through _atomic_write; unknown-key round-trip; atomic:")
    tmp = Path(tempfile.mkdtemp(prefix="tsmis_p6_"))
    with _patch(settings, "CONFIG_FILE", tmp / "config.json"):
        settings._cache = settings._cache_mtime = None
        # all four legacy writers route through the single _atomic_write
        calls = []
        orig = settings._atomic_write

        def _rec(data):
            calls.append(dict(data))
            orig(data)
        with _patch(settings, "_atomic_write", _rec):
            settings.update({"fast_workers": 7})
            settings.set_site_url("ssor", "prod", _VALID_URL)
            out1 = tempfile.mkdtemp(prefix="tsmis_out1_", dir=tmp)
            settings.set_batch_dest(out1)
            settings.set_matrix_baseline("ars-test")
        check("update + set_site_url + set_batch_dest + set_matrix_baseline all call _atomic_write",
              len(calls) == 4)
        # unknown-key round-trip: a key the app doesn't know survives every writer
        settings.CONFIG_FILE.write_text(json.dumps({"unknown_future": "KEEP"}), encoding="utf-8")
        settings._cache = settings._cache_mtime = None
        settings.update({"debug_logging": True})
        settings.set_site_url("ssor", "prod", _VALID_URL)
        out2 = tempfile.mkdtemp(prefix="tsmis_out2_", dir=tmp)
        settings.set_batch_dest(out2)
        settings.set_matrix_baseline("ssor-prod")
        data = json.loads(settings.CONFIG_FILE.read_text(encoding="utf-8"))
        check("unknown keys survive all four writers (round-trip preserved)",
              data.get("unknown_future") == "KEEP")
        check("...and the writers' own values persisted",
              data.get("debug_logging") is True and data.get("batch_dest") == out2
              and data.get("matrix_baseline") == "ssor-prod" and "site_urls" in data)
        selection = {
            "version": 1, "path": r"C:\TSN\picked.xlsx",
            "identity": {"sha256": "a" * 64, "size": 123,
                         "mtime_ns": 456, "file_id": "1:2"},
        }
        settings.set_matrix_tsn_selection("highway_log", selection)
        check("versioned TSN selection identity round-trips atomically",
              settings.get_matrix_tsn_selections()["highway_log"] == selection
              and settings.get_matrix_tsn_files()["highway_log"] == selection["path"])
        settings.set_matrix_tsn_file("ramp_detail_pdf", r"C:\TSN\legacy.xlsx")
        check("legacy path-only settings remain distinguishable for fail-closed migration",
              settings.get_matrix_tsn_selections()["ramp_detail_pdf"]
              == r"C:\TSN\legacy.xlsx")
        check("counts-only defaults OFF when the setting is absent",
              settings.get_matrix_preview_only() is False)
        settings.set_matrix_preview_only(True)
        persisted_preview = json.loads(
            settings.CONFIG_FILE.read_text(encoding="utf-8"))
        settings.set_matrix_preview_only(False)
        check("counts-only persists on and clears back to the safe default",
              persisted_preview.get("matrix_preview_only") is True
              and settings.get_matrix_preview_only() is False)
        # atomic: a failed os.replace raises, leaves the prior config intact, no .tmp sibling
        before = settings.CONFIG_FILE.read_bytes()
        settings._cache = settings._cache_mtime = None
        raised = False
        with _patch(settings.os, "replace", _boom):
            try:
                settings.set_batch_dest(tempfile.mkdtemp(prefix="tsmis_noland_", dir=tmp))
            except OSError:
                raised = True
        tmps = [p.name for p in settings.CONFIG_FILE.parent.iterdir() if p.suffix == ".tmp"]
        check("a failed os.replace raises, prior config intact, no .tmp left",
              raised and settings.CONFIG_FILE.read_bytes() == before and tmps == [])
    settings._cache = settings._cache_mtime = None
    shutil.rmtree(tmp, ignore_errors=True)


def test_auth_atomic_and_acl():
    print("auth: atomic write + best-effort owner ACL on new files and profiles:")
    cookie = {"name": "fixture", "value": "x", "domain": "example.test", "path": "/",
              "expires": -1, "secure": True, "httpOnly": True, "sameSite": "Lax"}
    state = {"cookies": [cookie], "origins": []}
    sid = "S-1-12-1-123-456-789-101"  # Azure AD format, no name lookup
    exe = r"C:\Windows\System32\icacls.exe"
    recorded = []

    def _rec_run(cmd, **kwargs):
        target = Path(cmd[1])
        recorded.append((cmd, kwargs, target.stat().st_size))
        return _Completed()

    with (tempfile.TemporaryDirectory(prefix="tsmis_p6auth_") as tmp,
          _patch(auth_nav, "AUTH", Path(tmp) / "tsmis_auth.json"),
          _patch(edge_device, "EDGE_LOGIN_PROFILE_DIR", Path(tmp) / "edge"),
          _patch(auth_nav, "_icacls_for_current_user", lambda: (exe, sid)),
          _patch(auth_nav.subprocess, "run", _rec_run)):
        # A large value flushes to disk even before the file closes, so the
        # size check catches accidentally writing before applying permissions.
        initial = {"cookies": [dict(cookie, value="x" * 20000)], "origins": []}
        with _patch(auth_nav.os, "environ", {"USERNAME": "UnrelatedAccount"}):
            auth_nav.save_auth_state(initial)
        check("saved session round-trips as portable JSON",
              json.loads(auth_nav.AUTH.read_text(encoding="utf-8")) == initial)
        for unusable in ({"cookies": [], "origins": []},
                         {"cookies": [dict(cookie, expires=1)], "origins": []}):
            try:
                auth_nav.save_auth_state(unusable)
            except auth_nav.AuthError:
                preserved = json.loads(auth_nav.AUTH.read_text(encoding="utf-8")) == initial
            else:
                preserved = False
            check("a non-reusable capture keeps the last usable session", preserved)
        with _patch(auth_nav.os, "environ", {}):
            edge_device._ensure_profile_dir()
            edge_device._ensure_profile_dir()
        if os.name == "nt":
            check("ACL: exactly one grant per new file or directory", len(recorded) == 2)
            cmd, kwargs, size = recorded[0]
            pending = Path(cmd[1])
            check("ACL: numeric user SID on the EMPTY temporary file, ignoring USERNAME",
                  pending.parent == auth_nav.AUTH.parent and pending.suffix == ".tmp"
                  and not pending.exists() and size == 0
                  and cmd == [exe, str(pending), "/inheritance:r", "/grant:r", f"*{sid}:F"])
            check("ACL: no console, no shell and bounded wait",
                  kwargs["creationflags"] == auth_nav.subprocess.CREATE_NO_WINDOW
                  and kwargs["stdin"] == auth_nav.subprocess.DEVNULL
                  and not kwargs.get("shell") and 0 < kwargs["timeout"] <= 10)
            check("ACL: new Edge profile inherits from numeric SID without USERNAME",
                  recorded[1][0] == [exe, str(edge_device.EDGE_LOGIN_PROFILE_DIR),
                                     "/inheritance:r", "/grant:r", f"*{sid}:(OI)(CI)F"])
            with _patch(auth_nav, "_icacls_for_current_user", _boom):
                auth_nav.save_auth_state(state)
            check("denied token lookup never falls back to granting a name",
                  len(recorded) == 2 and json.loads(auth_nav.AUTH.read_text()) == state)

            def timed_out(cmd, **kwargs):
                raise auth_nav.subprocess.TimeoutExpired(cmd, kwargs["timeout"])

            logged = []
            with _patch(auth_nav.log, "info", lambda m, *a: logged.append(m % a)):
                with _patch(auth_nav.subprocess, "run", _boom):
                    auth_nav.save_auth_state(state)
                with _patch(auth_nav.subprocess, "run", timed_out):
                    auth_nav.save_auth_state(state)
                with _patch(auth_nav.subprocess, "run",
                            lambda *a, **k: _Completed(5, f"{sid}: Access is denied.\n")):
                    auth_nav.save_auth_state(state)
            check("policy refusal or failed icacls is logged and does not prevent saving",
                  any("ACL tighten skipped" in m for m in logged)
                  and any("TimeoutExpired" in m for m in logged)
                  and all(sid not in m for m in logged)
                  and any("non-zero icacls result" in m and "rc=5" in m for m in logged)
                  and json.loads(auth_nav.AUTH.read_text()) == state)
        else:
            check("ACL: no-op off Windows", recorded == [])

        def interrupted_write(_state, handle):
            handle.write('{"cookies":')
            raise KeyboardInterrupt

        before = auth_nav.AUTH.read_bytes()
        for name, module, method, fail, exc in [
                ("interrupted write", auth_nav.json, "dump", interrupted_write, KeyboardInterrupt),
                ("locked destination", auth_nav.os, "replace", _boom, OSError)]:
            with _patch(module, method, fail):
                try:
                    auth_nav.save_auth_state(initial)
                except exc:
                    pass
                else:
                    raise AssertionError(f"{name} was ignored")
            check(f"{name} preserves the prior session and removes the temporary file",
                  auth_nav.AUTH.read_bytes() == before and not list(Path(tmp).glob("*.tmp")))


def test_support_bundle_allowlist():
    print("support bundle: settings allowlist (subset of DEFAULTS; future keys excluded):")
    check("support_bundle_settings() == the explicit allowlist",
          set(settings.support_bundle_settings()) == set(settings._SUPPORT_BUNDLE_KEYS))
    check("allowlist is a subset of DEFAULTS (every key is a real setting)",
          set(settings._SUPPORT_BUNDLE_KEYS) <= set(settings.DEFAULTS))
    check("allowlist excludes the non-DEFAULTS keys (site_urls / batch_dest / matrix_*)",
          "site_urls" not in settings.support_bundle_settings()
          and "batch_dest" not in settings.support_bundle_settings())
    # a future DEFAULTS key NOT added to the allowlist is NOT auto-shared
    with _patch(settings, "DEFAULTS", {**settings.DEFAULTS, "future_secret_token": "leak-me"}):
        check("a future DEFAULTS key is NOT auto-included in the bundle (allowlist gates it)",
              "future_secret_token" not in settings.support_bundle_settings())
    # [neg] the import-time subset guard catches a bogus allowlist entry
    check("[neg] an allowlist key not in DEFAULTS fails the subset guard",
          not (set(settings._SUPPORT_BUNDLE_KEYS + ("bogus_key",)) <= set(settings.DEFAULTS)))
    # The bundle manifest uses the allowlist, not all_settings(). Every trigger (the
    # Settings button, validate-and-package, --collect-evidence) now writes its
    # manifest in ONE place, so the property is asserted where it lives.
    src = (ROOT / "scripts" / "evidence.py").read_text(encoding="utf-8")
    check("the bundle manifest uses support_bundle_settings(), never all_settings()",
          "settings.support_bundle_settings()" in src
          and "settings.all_settings()" not in src)
    gui = (ROOT / "scripts" / "gui_settings_api.py").read_text(encoding="utf-8")
    check("...and the Settings button no longer writes a manifest of its own",
          "manifest.txt" not in gui)


def main():
    test_settings_dedup_and_atomicity()
    test_auth_atomic_and_acl()
    test_support_bundle_allowlist()
    print()
    if _fail:
        print(f"FAILED: {len(_fail)} check(s): {_fail}")
        return 1
    print("ALL PERSISTENCE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
