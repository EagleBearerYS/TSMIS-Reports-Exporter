"""Persisted user settings (config.json under the app's private data dir).

The reliability / debugging knobs the GUI's Settings tab edits. Consumers
read through accessor functions at RUN time (not import time), so a change
applies to the next run without restarting:

  * common.py        -> the per-route / county timeout ceilings
  * exporter_parallel-> the default fast-mode worker count
  * logging_setup    -> verbose (DEBUG) file logging
  * gui_api          -> open DevTools on the next launch

The console flow gets the same overrides automatically because common.py
reads through here. Precedence stays: explicit function arguments and
TSMIS_* environment variables (where one exists) win over this file, which
wins over the built-in defaults.

Console-free and dependency-free (stdlib + paths only — common.py imports
this, so this module must never import common). Tolerant by design: a
missing or broken config.json silently means "defaults" (with a log line),
unknown keys survive round-trips, and writes go through a temp file so a
crash mid-write can't leave half a JSON file.
"""
from functools import wraps
import json
import threading
from pathlib import Path
import logging
import os
import secrets
import tempfile
from urllib.parse import parse_qs, urlsplit

from paths import CONFIG_FILE, OUTPUT_ROOT, probe_writable, qualify_day_source

log = logging.getLogger("tsmis.settings")

# Built-in defaults. Timeout values mirror the documented constants in
# common.py (minutes/seconds here — the file stays human-editable).
DEFAULTS = {
    "report_timeout_min": 6,     # per-route ceiling, sequential flow
    "fast_timeout_min": 10,      # per-route ceiling, fast mode
    "retry_timeout_min": 15,     # per-route ceiling, end-of-run retry pass
    "county_timeout_s": 60,      # county dropdown enable wait
    "download_start_timeout_s": 60,  # max wait for the Export download to START
    "fast_workers": 3,           # default fast-mode browser count
    "debug_logging": False,      # verbose (DEBUG) file logging
    "ui_devtools": False,        # open WebView2 DevTools on the next launch
    "env_check_after_signin": True,   # auto-run the env-access scan after sign-in
    "env_check_after_start": False,    # ...and after app start (off by default)
    "notify_on_finish": True,    # flash the taskbar when a run/batch finishes
}

# Validation: (min, max) for the numeric knobs; values outside are clamped.
# 30 mirrors exporter_parallel.MAX_WORKERS (not imported — that would pull
# the whole engine, and through it Playwright, into every settings read).
_RANGES = {
    "report_timeout_min": (1, 120),
    "fast_timeout_min": (1, 120),
    "retry_timeout_min": (1, 180),
    "county_timeout_s": (10, 600),
    "download_start_timeout_s": (10, 600),
    "fast_workers": (1, 30),
}

_cache = None          # parsed file content
_cache_mtime = None    # path, file identity, mtime and size at last good read


# Bridge methods run on separate threads. Atomic replacement alone cannot
# stop concurrent read-modify-write cycles from losing unrelated preferences.
_config_lock = threading.RLock()


def _serialized(fn):
    @wraps(fn)
    def locked(*args, **kwargs):
        with _config_lock:
            return fn(*args, **kwargs)
    return locked


@_serialized
def _read_file(*, for_update=False):
    """Cache successful reads. Never write defaults over an unreadable file."""
    global _cache, _cache_mtime
    try:
        info = CONFIG_FILE.stat()
        revision = (CONFIG_FILE, info.st_ino, info.st_mtime_ns, info.st_size)
        if not for_update and _cache is not None and revision == _cache_mtime:
            return _cache
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("expected a settings object")
    except FileNotFoundError:  # silent-ok: new installations have no config yet
        _cache, _cache_mtime = None, None
        return {}
    except (ValueError, RecursionError) as exc:
        log.warning("settings: unreadable content in %s (%s)", CONFIG_FILE, type(exc).__name__)
        _cache, _cache_mtime = None, None
        try:
            _backup_corrupt_config()
        except OSError as error:
            log.warning("settings: unable to preserve corrupt settings (%s)", type(error).__name__)
            if for_update:
                raise
        return {}
    except OSError as exc:
        # An antivirus scan or transient file lock can block one read. A
        # settings change must retry from disk, even at an unchanged mtime.
        log.warning("settings: could not read %s (%s)", CONFIG_FILE, type(exc).__name__)
        if for_update:
            raise
        if _cache_mtime and _cache_mtime[0] == CONFIG_FILE:
            return _cache or {}
        return {}
    _cache, _cache_mtime = data, revision
    return _cache


def _backup_corrupt_config():
    """Preserve bad content before allowing any fresh settings write."""
    bad = CONFIG_FILE.with_name(CONFIG_FILE.name + ".corrupt")
    if bad.exists():
        # An earlier recovery copy may still be needed.
        bad = bad.with_name(bad.name + "." + secrets.token_hex(6))
    os.replace(CONFIG_FILE, bad)
    log.warning("settings: corrupt config moved to %s for recovery", bad)


def _atomic_write(data):
    """Persist the settings dict atomically (temp file + ``os.replace``) and bust
    the cache. The ONE writer every setter routes through (R1-N02 dedup): a crash
    or lock mid-write can't truncate the prior good config, and on a write error the
    temp is removed and the original error re-raised so the prior file is untouched."""
    global _cache, _cache_mtime
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(CONFIG_FILE.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=True)
        os.replace(tmp, CONFIG_FILE)
    except OSError:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    _cache, _cache_mtime = None, None


def _clamp(key, value):
    """Coerce + clamp a numeric setting; None when the value is unusable."""
    lo, hi = _RANGES[key]
    try:
        v = int(float(value))
    except (TypeError, ValueError, OverflowError):
        return None
    return max(lo, min(v, hi))


def get(key):
    """The effective value of one setting (file value validated, else its
    default). Unknown keys raise KeyError — a typo'd key is a bug, not a
    user state."""
    default = DEFAULTS[key]
    raw = _read_file().get(key, default)
    if key in _RANGES:
        v = _clamp(key, raw)
        return default if v is None else v
    return bool(raw) if isinstance(default, bool) else raw


def all_settings():
    """Every known setting at its effective value (for the Settings tab)."""
    return {k: get(k) for k in DEFAULTS}


# Settings safe to put in a shareable diagnostic support bundle. An explicit
# ALLOWLIST (not all_settings()) so adding a future DEFAULTS key that holds
# something sensitive (a path with PII, a token, a username, ...) does NOT silently
# leak into a bundle the user emails out: a new key must be listed here, after a
# review, before it appears in the bundle (support-bundle-settings-future-leak,
# R1-N02). The asymmetry (allowlist ⊆ DEFAULTS, not ==) is the safeguard.
_SUPPORT_BUNDLE_KEYS = (
    "report_timeout_min", "fast_timeout_min", "retry_timeout_min",
    "county_timeout_s", "download_start_timeout_s", "fast_workers",
    "debug_logging", "ui_devtools", "env_check_after_signin",
    "env_check_after_start", "notify_on_finish",
)
assert set(_SUPPORT_BUNDLE_KEYS) <= set(DEFAULTS), \
    "settings: support-bundle allowlist names an unknown setting"


def support_bundle_settings():
    """The allowlisted subset of settings safe to include in a shareable support
    bundle (the reliability/debug knobs), each at its effective value. Excludes
    site_urls / batch_dest / matrix_* and anything not explicitly allowlisted, so a
    future sensitive setting is not auto-shared — the bundle calls THIS, never
    all_settings()."""
    return {k: get(k) for k in _SUPPORT_BUNDLE_KEYS}


@_serialized
def update(changes):
    """Validate + persist `changes` (a dict of known keys), returning the new
    effective settings. Unknown keys are ignored with a log line; numeric
    values are clamped into range. The write goes through `_atomic_write`
    (temp file + os.replace) so a crash can't truncate the config."""
    data = dict(_read_file(for_update=True))
    for key, value in (changes or {}).items():
        if key not in DEFAULTS:
            log.info("settings: ignoring unknown key %r", key)
            continue
        if key in _RANGES:
            v = _clamp(key, value)
            if v is None:
                log.info("settings: ignoring unusable value %r for %s", value, key)
                continue
            data[key] = v
        elif isinstance(DEFAULTS[key], bool):
            data[key] = bool(value)
        else:
            data[key] = value
    _atomic_write(data)
    log.info("settings: saved %s -> %s", dict(changes or {}), CONFIG_FILE)
    return all_settings()


def get_site_selection():
    """Last explicit GUI choice. Batch steps and the console never write it."""
    pair = _read_file().get("export_site")
    return tuple(pair) if isinstance(pair, list) and len(pair) == 2 else (None, None)


@_serialized
def set_site_selection(source, environment):
    """Store the validated header pair as one preference, separate from URLs."""
    data = dict(_read_file(for_update=True))
    data["export_site"] = [source, environment]
    _atomic_write(data)


# ---- per-site URL overrides -------------------------------------------------
# Stored under the "site_urls" key as {"<src>-<env>": "https://…", ...} —
# a stopgap for "the site moved before an app update shipped". common.get_url()
# consults these on every navigation, so a change applies immediately. NOT part
# of DEFAULTS/all_settings (those stay scalar); the Settings tab edits these
# through gui_api.set_site_url.
#
# An override is VALIDATED against the combo it overrides (not just "is it a
# URL"): it must be https, point at a California state host (*.ca.gov), and carry
# matching ?env=/?src= query params. Without the param check a custom address
# missing ?env=/?src= would default the site to prod/ars and could silently
# mislabel output as the wrong environment; the host + scheme limits keep a
# typo / misdirection from pointing the app (with its saved session) at an
# arbitrary off-network origin. An invalid stored value is ignored on read (the
# app falls back to the built-in URL) rather than trusted.


def _host_is_ca_gov(host):
    host = (host or "").lower()
    return host == "ca.gov" or host.endswith(".ca.gov")


def _override_problem(url, src, env):
    """A user-safe reason `url` is unusable as the override for (src, env), or
    None when it's valid. Enforces https + a *.ca.gov host + matching
    ?env=/?src= params."""
    try:
        parts = urlsplit(url)
        # A malformed port is only detected when it is read.
        parts.port
    except (TypeError, ValueError):
        return "That doesn't look like a usable web address."
    if (not parts.netloc or "\\" in url or any(c.isspace() or ord(c) < 32 for c in url)
            or "%" in parts.netloc or parts.netloc.endswith(":")):
        return "That doesn't look like a usable web address."
    if parts.username is not None or parts.password is not None or parts.fragment:
        return "Use the report page address without credentials or a sign-in fragment."
    if parts.scheme != "https":
        return "The address must start with https://."
    if not _host_is_ca_gov(parts.hostname):
        return ("The address must be a California state site "
                "(a .ca.gov web address).")
    q = parse_qs(parts.query, keep_blank_values=True)
    if any(len(q.get(name, ())) > 1 for name in ("src", "env")):
        return "Include each source and environment only once in the address."
    got_env = (q.get("env") or [""])[0].lower()
    got_src = (q.get("src") or [""])[0].lower()
    if got_env != env or got_src != src:
        return (f"The address must include ?env={env}&src={src} so it matches "
                f"this environment (found env={got_env or '—'}, "
                f"src={got_src or '—'}).")
    return None


def get_site_url(src, env):
    """The override URL for one (src, env), or None when unset/unusable."""
    urls = _read_file().get("site_urls")
    if not isinstance(urls, dict):
        return None
    url = urls.get(f"{src}-{env}")
    if not isinstance(url, str) or _override_problem(url, src, env) is not None:
        return None
    return url


def all_site_urls():
    """Every VALID saved override, {"src-env": url} (invalid ones omitted)."""
    urls = _read_file().get("site_urls")
    if not isinstance(urls, dict):
        return {}
    out = {}
    for key, v in urls.items():
        if not isinstance(v, str):
            continue
        try:
            src, env = key.split("-", 1)
        except ValueError:
            continue
        if _override_problem(v, src, env) is None:
            out[key] = v
    return out


def set_site_url(src, env, url):
    """Save one address, or clear it with a blank value."""
    return set_site_urls({(src, env): url})


@_serialized
def set_site_urls(changes):
    """Validate and write a whole preset together. A failure keeps all old URLs."""
    data = dict(_read_file(for_update=True))
    stored = data.get("site_urls")
    urls = dict(stored) if isinstance(stored, dict) else {}
    for (src, env), value in changes.items():
        key = f"{src}-{env}"
        url = (value or "").strip()
        if url:
            problem = _override_problem(url, src, env)
            if problem:
                raise ValueError(problem)
            urls[key] = url
        else:
            urls.pop(key, None)
    if urls:
        data["site_urls"] = urls
    else:
        data.pop("site_urls", None)
    _atomic_write(data)
    log.info("settings: updated %d site address(es)", len(changes))
    return all_site_urls()


# ---- Export Everything destination (B3) -------------------------------------
# The always-current folder Export Everything refreshes into (a single string
# path under the "batch_dest" key). Empty/unset -> the default below. A plain
# local folder path the user picks from a dialog, so it isn't URL-validated.

def default_batch_dest():
    return str(OUTPUT_ROOT / "All Reports (current)")


def get_batch_dest():
    """The configured Export-Everything destination, or the default folder."""
    raw = _read_file().get("batch_dest")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return default_batch_dest()


@_serialized
def set_batch_dest(path):
    """Save (or, with an empty path, reset to default) the Export-Everything
    destination. Returns the new effective destination.

    SEC-06 (v0.19.0): the destination is validated AT THE BOUNDARY — it must be
    an existing, writable local directory. Device paths (`\.\`, CON/NUL-style
    names) are rejected outright; UNC shares are rejected because the store
    swap/ownership machinery assumes one local volume (atomic os.replace).
    Raises ValueError with a user-safe message."""
    path = (path or "").strip()
    if path:
        norm = path.replace("/", "\\")
        if norm.startswith("\\\\"):
            raise ValueError("Network (UNC) paths can't be the Export Everything "
                             "destination — pick a folder on this PC.")
        base = Path(path).name.split(".")[0].upper()
        if base in ("CON", "PRN", "AUX", "NUL") or base.startswith(("COM", "LPT")) and base[3:].isdigit():
            raise ValueError("That name is reserved by Windows — pick a normal folder.")
        p = Path(path)
        if not p.is_dir():
            raise ValueError("That folder doesn't exist — create it first, then "
                             "pick it again.")
        try:
            probe_writable(p)
        except OSError:
            raise ValueError("That folder isn't writable — pick one you can "
                             "save files into.")
    data = dict(_read_file(for_update=True))
    if path:
        data["batch_dest"] = path
    else:
        data.pop("batch_dest", None)
    _atomic_write(data)
    log.info("settings: batch_dest %s", "set" if path else "reset to default")
    return get_batch_dest()


# ---- Comparison-matrix baseline --------------------------------------------
# The environment the matrix compares every other env against (a "src-env" key
# like "ssor-prod"). Empty/unset -> the default. The caller (gui_api) validates
# the key against the known combos before saving (like batch_dest, this stores a
# plain string and isn't validated here, so settings stays common-free).

_DEFAULT_MATRIX_BASELINE = "ssor-prod"


def get_matrix_baseline():
    """The configured matrix baseline env key, or the default."""
    raw = _read_file().get("matrix_baseline")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return _DEFAULT_MATRIX_BASELINE


@_serialized
def set_matrix_baseline(key):
    """Save (or, with an empty key, reset to default) the matrix baseline.
    Returns the new effective baseline."""
    key = (key or "").strip()
    data = dict(_read_file(for_update=True))
    if key:
        data["matrix_baseline"] = key
    else:
        data.pop("matrix_baseline", None)
    _atomic_write(data)
    log.info("settings: matrix_baseline -> %s", key or "(default)")
    return get_matrix_baseline()


# ---- Export browser (which Chromium-class browser does the work) ------------
# Edge stays the implicit one-click / device sign-in path and the ultimate
# fallback; this pins which CHROMIUM-CLASS browser normal exports, fast-mode
# workers and the login capture prefer. "" / absent = auto (Chrome when
# installed, else Built-in Chromium). NOT in DEFAULTS: the right auto depends on
# what's installed, so a hardcoded default would mislead all_settings()/resolver.

def get_export_browser():
    """The pinned export browser ('chrome' or 'chromium'), or '' for auto
    (Chrome-first). Any other stored value is treated as unset."""
    raw = _read_file().get("export_browser")
    return raw if raw in ("chrome", "chromium") else ""


@_serialized
def set_export_browser(channel):
    """Pin the export browser to 'chrome'/'chromium', or clear it (any other
    value, including 'msedge' or '', means auto). Returns the new effective
    value."""
    data = dict(_read_file(for_update=True))
    if channel in ("chrome", "chromium"):
        data["export_browser"] = channel
    else:
        data.pop("export_browser", None)
    _atomic_write(data)
    log.info("settings: export_browser -> %s", get_export_browser() or "(auto)")
    return get_export_browser()


# ---- Comparison-matrix report visibility -----------------------------------
# Which report ROWS the matrix shows (and refreshes). Stored as the set of HIDDEN
# row keys so any report type added later defaults to VISIBLE. Validation (key is
# a known matrix row) lives in gui_api; settings just stores the list.

def get_matrix_hidden_reports():
    """The list of matrix row keys the user has hidden (default: none hidden)."""
    return _get_str_list("matrix_hidden_reports")


def set_matrix_hidden_reports(keys):
    """Persist the hidden matrix row keys. Empty -> cleared."""
    return _set_str_list("matrix_hidden_reports", keys)


# ---- Comparison-matrix modes / env visibility / TSN files ------------------
# Per-row comparison MODE (env / tsn / vs-format), the hidden ENV columns, and the
# TSN file the user explicitly picked per subdir (else the matrix auto-finds one in
# <dest>/_tsn_input/<subdir>/). Validation lives in gui_api.

def get_matrix_row_modes():
    """{row_key: mode_id} — the comparison mode chosen per row (default: 'env',
    omitted from the map)."""
    raw = _read_file().get("matrix_row_modes")
    if isinstance(raw, dict):
        return {k: v for k, v in raw.items()
                if isinstance(k, str) and isinstance(v, str) and v}
    return {}


@_serialized
def set_matrix_row_mode(row_key, mode_id):
    """Set one row's comparison mode. 'env' (the default) clears the entry.
    Returns the new {row_key: mode_id} map."""
    data = dict(_read_file(for_update=True))
    modes = dict(get_matrix_row_modes())
    mode_id = (mode_id or "").strip()
    if mode_id and mode_id != "env":
        modes[row_key] = mode_id
    else:
        modes.pop(row_key, None)
    if modes:
        data["matrix_row_modes"] = modes
    else:
        data.pop("matrix_row_modes", None)
    _atomic_write(data)
    log.info("settings: matrix_row_mode[%s] -> %s", row_key, mode_id or "env")
    return get_matrix_row_modes()


def get_matrix_hidden_envs():
    """Env (column) keys the user has hidden on the matrix (default: none)."""
    return _get_str_list("matrix_hidden_envs")


def set_matrix_hidden_envs(keys):
    """Persist the hidden env-column keys. Empty -> cleared."""
    return _set_str_list("matrix_hidden_envs", keys)


# ---- Matrix ROW / COLUMN ORDER (drag-to-reorder) ---------------------------
# A user-chosen display order for the matrix rows (reports) and columns (envs on
# the Everything matrix, days on the by-day matrix). Unlike the hidden lists these
# PRESERVE order (no sort). The list is a PREFERENCE, not the source of truth:
# apply_order() (matrix.py) treats it as a sort key over the ACTUAL rows/columns,
# so a report/env/day added or removed later degrades gracefully (unknown keys fall
# to the end in their natural order; stale keys are ignored).

def _get_order(name):
    """A de-duplicated, order-preserving list of string keys for `name` (or [])."""
    raw = _read_file().get(name)
    if not isinstance(raw, list):
        return []
    seen, out = set(), []
    for k in raw:
        if isinstance(k, str) and k not in seen:
            seen.add(k)
            out.append(k)
    return out


@_serialized
def _set_order(name, keys):
    """Persist an order list (de-duplicated, order preserved). Empty -> cleared."""
    data = dict(_read_file(for_update=True))
    seen, clean = set(), []
    for k in (keys or []):
        if isinstance(k, str) and k not in seen:
            seen.add(k)
            clean.append(k)
    if clean:
        data[name] = clean
    else:
        data.pop(name, None)
    _atomic_write(data)
    log.info("settings: %s -> %s", name, clean or "(none)")
    return _get_order(name)


def get_matrix_row_order():
    """Preferred row (report) order for the Everything matrix."""
    return _get_order("matrix_row_order")


def set_matrix_row_order(keys):
    return _set_order("matrix_row_order", keys)


def get_matrix_env_order():
    """Preferred env-column order for the Everything matrix."""
    return _get_order("matrix_env_order")


def set_matrix_env_order(keys):
    return _set_order("matrix_env_order", keys)


def get_day_matrix_row_order():
    """Preferred row (report) order for the by-day matrix."""
    return _get_order("day_matrix_row_order")


def set_day_matrix_row_order(keys):
    return _set_order("day_matrix_row_order", keys)


def _clean_tsn_selection(value):
    """A persisted explicit-selection record, a legacy path string, or None."""
    if isinstance(value, str):
        return value.strip() or None             # legacy v0 path-only record
    if not isinstance(value, dict):
        return None
    path = value.get("path")
    if not isinstance(path, str) or not path.strip():
        return None
    out = dict(value)
    out["path"] = path.strip()
    if "identity" in out and not isinstance(out["identity"], dict):
        out["identity"] = None
    return out


def get_matrix_tsn_selections():
    """{dataset_key: selection record|legacy path} for explicit TSN choices.

    Versioned records carry the content/file identity captured at pick time.
    Historical string values are deliberately retained as strings so the resolver
    can fail closed with a re-pick migration message instead of silently trusting
    a path whose target may have changed.
    """
    raw = _read_file().get("matrix_tsn_files")
    if isinstance(raw, dict):
        out = {}
        for key, value in raw.items():
            cleaned = _clean_tsn_selection(value)
            if isinstance(key, str) and key.strip() and cleaned is not None:
                out[key.strip()] = cleaned
        return out
    return {}


def get_matrix_tsn_files():
    """Back-compatible {dataset_key: selected path} view for UI/diagnostics."""
    out = {}
    for key, selection in get_matrix_tsn_selections().items():
        path = selection if isinstance(selection, str) else selection.get("path")
        if path:
            out[key] = path
    return out


@_serialized
def set_matrix_tsn_selections(selections):
    """Atomically replace the explicit TSN-selection map (migration/internal API)."""
    cleaned = {}
    if isinstance(selections, dict):
        for key, value in selections.items():
            selection = _clean_tsn_selection(value)
            if isinstance(key, str) and key.strip() and selection is not None:
                cleaned[key.strip()] = selection
    data = dict(_read_file(for_update=True))
    if cleaned:
        data["matrix_tsn_files"] = cleaned
    else:
        data.pop("matrix_tsn_files", None)
    _atomic_write(data)
    return get_matrix_tsn_selections()


@_serialized
def set_matrix_tsn_selection(subdir, selection):
    """Set/clear one versioned selection record without disturbing other reports."""
    files = dict(get_matrix_tsn_selections())
    cleaned = _clean_tsn_selection(selection)
    if cleaned is None:
        files.pop(subdir, None)
    else:
        files[subdir] = cleaned
    result = set_matrix_tsn_selections(files)
    path = cleaned if isinstance(cleaned, str) else (
        cleaned.get("path") if isinstance(cleaned, dict) else None)
    log.info("settings: matrix_tsn_selection[%s] -> %s", subdir, path or "(default)")
    return result


def set_matrix_tsn_file(subdir, path):
    """Legacy path-only setter; non-empty values require re-pick before use.

    The GUI uses ``set_matrix_tsn_selection`` with a verified identity. This shim
    remains for old callers/config migration and intentionally does not manufacture
    trust from a bare path.
    """
    path = (path or "").strip()
    set_matrix_tsn_selection(subdir, path or None)
    return get_matrix_tsn_files()


# ---- Comparison-matrix fast (parallel) mode --------------------------------
# Whether the matrix's live re-exports run in fast mode (N browsers per env). A
# matrix-local toggle, NOT a Settings-tab knob — it reuses the global
# "fast_workers" count for N, so it lives here (not in DEFAULTS/all_settings).

def _get_flag(key):
    """A boolean toggle (stored only when on; default off)."""
    return bool(_read_file().get(key, False))


@_serialized
def _set_flag(key, on):
    """Persist a boolean toggle (cleared when off — T1: the shape every toggle
    pair hand-rolled). Returns the new effective value."""
    data = dict(_read_file(for_update=True))
    if on:
        data[key] = True
    else:
        data.pop(key, None)
    _atomic_write(data)
    log.info("settings: %s -> %s", key, bool(on))
    return _get_flag(key)


def _get_str_list(key):
    """A stored list of strings (default empty; non-strings dropped)."""
    raw = _read_file().get(key)
    if isinstance(raw, list):
        return [k for k in raw if isinstance(k, str)]
    return []


@_serialized
def _set_str_list(key, keys):
    """Persist a de-duplicated, sorted string list (empty -> cleared — T1: the
    shape every hidden-keys pair hand-rolled). Returns the new effective list."""
    data = dict(_read_file(for_update=True))
    keys = [k for k in (keys or []) if isinstance(k, str)]
    if keys:
        data[key] = sorted(set(keys))
    else:
        data.pop(key, None)
    _atomic_write(data)
    log.info("settings: %s -> %s", key, keys or "(none)")
    return _get_str_list(key)


def get_matrix_fast():
    """Whether matrix re-exports run in fast (parallel) mode (default off)."""
    return _get_flag("matrix_fast")


def set_matrix_fast(on):
    """Persist the matrix fast-mode toggle (cleared when off)."""
    return _set_flag("matrix_fast", on)


def get_matrix_preview_only():
    """Whether a matrix Build refreshes COUNTS ONLY, writing no workbook (off).

    A preview runs the whole comparison and skips only the serialization, so its
    numbers are the build's numbers — but it publishes no artifact, so it can
    never certify a cell. Deliberately off by default: the workbook is the
    deliverable, and a user who forgot this was on would find no file."""
    return _get_flag("matrix_preview_only")


def set_matrix_preview_only(on):
    """Persist the counts-only matrix option (cleared when off)."""
    return _set_flag("matrix_preview_only", on)


def get_matrix_formulas():
    """Whether matrix comparisons ALSO write a live-formulas workbook beside the
    values copy (default off; the values copy always wins for the offline counts)."""
    return _get_flag("matrix_formulas")


def set_matrix_formulas(on):
    """Persist the matrix formulas-workbook toggle (cleared when off)."""
    return _set_flag("matrix_formulas", on)


def get_matrix_lite():
    """Whether matrix comparisons ALSO write a lite copy beside the values
    workbook — the deliverable version without the Spot Check, Notes and
    Provenance sheets (v0.55.0; default off). Each matrix has its own toggle."""
    return _get_flag("matrix_lite")


def set_matrix_lite(on):
    """Persist the matrix lite-copy toggle (cleared when off)."""
    return _set_flag("matrix_lite", on)


def get_evidence_images():
    """Whether vs-TSN comparisons of evidence-capable reports ALSO render the
    visual-evidence set (highlighted PDF snippets per differing column; default
    off). One toggle shared by the Everything matrix and the by-day matrix."""
    return _get_flag("evidence_images")


def set_evidence_images(on):
    """Persist the visual-evidence toggle (cleared when off)."""
    return _set_flag("evidence_images", on)


def get_evidence_examples():
    """The persisted per-column example count for the evidence set. Read raw
    (default 2) — visual_evidence.clamp_examples is the authoritative 1–10
    clamp and every consumer applies it, so this getter stays import-light for
    the state snapshot."""
    try:
        return int(_read_file().get("evidence_examples"))
    except (TypeError, ValueError):  # silent-ok: absent/garbage -> the default
        return 2


@_serialized
def set_evidence_examples(n):
    """Persist the per-column example count (engine-clamped; default clears)."""
    import visual_evidence                    # lazy: only on a settings change
    n = visual_evidence.clamp_examples(n)
    data = dict(_read_file(for_update=True))
    if n == visual_evidence.DEFAULT_EXAMPLES:
        data.pop("evidence_examples", None)
    else:
        data["evidence_examples"] = n
    _atomic_write(data)
    log.info("settings: evidence_examples -> %s", n)
    return n


def get_evidence_layout():
    """The evidence-workbook image layout: 'pair' (side-by-side, the default),
    'stacked', or 'both'. Import-light for the state snapshot — the literal set
    mirrors visual_evidence.LAYOUTS (pinned by check_visual_evidence)."""
    raw = _read_file().get("evidence_layout")
    return raw if raw in ("pair", "stacked", "both") else "pair"


@_serialized
def set_evidence_layout(layout):
    """Persist the evidence image layout ('pair'/'stacked'/'both'); the default
    'pair' clears the key. Returns the new effective value."""
    data = dict(_read_file(for_update=True))
    if layout in ("stacked", "both"):
        data["evidence_layout"] = layout
    else:
        data.pop("evidence_layout", None)
    _atomic_write(data)
    log.info("settings: evidence_layout -> %s", get_evidence_layout())
    return get_evidence_layout()


def get_day_matrix_formulas():
    """Whether the by-day matrix ALSO writes a live-formulas workbook (its own
    toggle, independent of the Everything matrix's; default off)."""
    return _get_flag("day_matrix_formulas")


def set_day_matrix_formulas(on):
    """Persist the by-day matrix formulas-workbook toggle (cleared when off)."""
    return _set_flag("day_matrix_formulas", on)


def get_day_matrix_lite():
    """Whether the vs-TSN (by-day) matrix ALSO writes a lite copy (its own
    toggle; default off)."""
    return _get_flag("day_matrix_lite")


def set_day_matrix_lite(on):
    return _set_flag("day_matrix_lite", on)


# ---- Compare-tab "TSN by day" matrix ---------------------------------------
# The data source (a "src-env" key), the picked day-columns (date strings), and
# the hidden report rows. The TSN file reuses matrix_tsn_files (one TSN dataset).
# Validation (known source / real run-folder dates) lives in gui_api.

_DEFAULT_DAY_MATRIX_SOURCE = "ssor-prod"


def get_day_matrix_source():
    """The saved source in its explicit '<src>-<env> <host>-site' form
    (paths.qualify_day_source): a bare v0.49.0 'ssor-prod' means the site that
    pair points at now."""
    raw = _read_file().get("day_matrix_source")
    raw = raw.strip() if isinstance(raw, str) else ""
    return qualify_day_source(raw, _DEFAULT_DAY_MATRIX_SOURCE)


@_serialized
def set_day_matrix_source(key):
    """Save (or, empty, reset) the by-day matrix source. Returns the new value."""
    data = dict(_read_file(for_update=True))
    key = (key or "").strip()
    if key:
        data["day_matrix_source"] = key
    else:
        data.pop("day_matrix_source", None)
    _atomic_write(data)
    log.info("settings: day_matrix_source -> %s", key or "(default)")
    return get_day_matrix_source()


def get_day_matrix_days():
    """The ordered day-column date strings the user added (default: none)."""
    raw = _read_file().get("day_matrix_days")
    if isinstance(raw, list):
        return [d for d in raw if isinstance(d, str) and d]
    return []


@_serialized
def set_day_matrix_days(days):
    """Persist the ordered day-column list. Empty -> cleared. Returns the new list."""
    data = dict(_read_file(for_update=True))
    days = [d for d in (days or []) if isinstance(d, str) and d]
    if days:
        data["day_matrix_days"] = days
    else:
        data.pop("day_matrix_days", None)
    _atomic_write(data)
    log.info("settings: day_matrix_days -> %s", days or "(none)")
    return get_day_matrix_days()


def get_day_matrix_hidden():
    """Hidden report-row keys on the by-day matrix (default: none)."""
    return _get_str_list("day_matrix_hidden")


def set_day_matrix_hidden(keys):
    """Persist the hidden by-day report rows. Empty -> cleared."""
    return _set_str_list("day_matrix_hidden", keys)


# ---- Compare-tab "PDF vs Excel" matrix (M2-B) ------------------------------
# Same shape as the by-day matrix (a source, ordered day-columns, hidden family
# rows, a drag row order, a formulas toggle) but no TSN dataset — the cell self-
# compares two exported editions from one run folder.

_DEFAULT_PVE_MATRIX_SOURCE = "ssor-prod"


def get_pve_matrix_source():
    """The saved source in its explicit '<src>-<env> <host>-site' form
    (paths.qualify_day_source): a bare v0.49.0 'ssor-prod' means the site that
    pair points at now."""
    raw = _read_file().get("pve_matrix_source")
    raw = raw.strip() if isinstance(raw, str) else ""
    return qualify_day_source(raw, _DEFAULT_PVE_MATRIX_SOURCE)


@_serialized
def set_pve_matrix_source(key):
    """Save (or, empty, reset) the PDF-vs-Excel matrix source. Returns the new value."""
    data = dict(_read_file(for_update=True))
    key = (key or "").strip()
    if key:
        data["pve_matrix_source"] = key
    else:
        data.pop("pve_matrix_source", None)
    _atomic_write(data)
    log.info("settings: pve_matrix_source -> %s", key or "(default)")
    return get_pve_matrix_source()


def get_pve_matrix_days():
    """The ordered day-column date strings the user added (default: none)."""
    raw = _read_file().get("pve_matrix_days")
    if isinstance(raw, list):
        return [d for d in raw if isinstance(d, str) and d]
    return []


@_serialized
def set_pve_matrix_days(days):
    """Persist the ordered PDF-vs-Excel day-column list. Empty -> cleared."""
    data = dict(_read_file(for_update=True))
    days = [d for d in (days or []) if isinstance(d, str) and d]
    if days:
        data["pve_matrix_days"] = days
    else:
        data.pop("pve_matrix_days", None)
    _atomic_write(data)
    log.info("settings: pve_matrix_days -> %s", days or "(none)")
    return get_pve_matrix_days()


def get_pve_matrix_hidden():
    """Hidden family-row keys on the PDF-vs-Excel matrix (default: none)."""
    return _get_str_list("pve_matrix_hidden")


def set_pve_matrix_hidden(keys):
    """Persist the hidden PDF-vs-Excel family rows. Empty -> cleared."""
    return _set_str_list("pve_matrix_hidden", keys)


def get_pve_matrix_row_order():
    """The user's drag-to-reorder family-row order (default: none = registry order)."""
    return _get_order("pve_matrix_row_order")


def set_pve_matrix_row_order(keys):
    """Persist the PDF-vs-Excel family-row drag order. Empty -> cleared."""
    return _set_order("pve_matrix_row_order", keys)


def get_pve_matrix_formulas():
    """Whether the PDF-vs-Excel matrix ALSO writes a live-formulas workbook
    (its own toggle; default off)."""
    return _get_flag("pve_matrix_formulas")


def set_pve_matrix_formulas(on):
    """Persist the PDF-vs-Excel matrix formulas-workbook toggle (cleared when off)."""
    return _set_flag("pve_matrix_formulas", on)


def get_pve_matrix_lite():
    """Whether the PDF-vs-Excel matrix ALSO writes a lite copy (its own toggle;
    default off)."""
    return _get_flag("pve_matrix_lite")


def set_pve_matrix_lite(on):
    return _set_flag("pve_matrix_lite", on)


# ---- ArcGIS-tab "Reports vs ArcGIS" matrix ---------------------------------
# Same shape as the PDF-vs-Excel matrix (a source, ordered day-columns, hidden
# rows, a drag row order, a formulas toggle): the other side of every cell is
# the report's single ArcGIS build, which has no per-matrix setting. Rows are
# export editions since v0.47.0; a report's own key is still the key of its
# established row, so hidden/order lists saved before then keep applying.

_DEFAULT_ARCGIS_MATRIX_SOURCE = "ssor-prod"


def get_arcgis_matrix_source():
    """The saved source in its explicit '<src>-<env> <host>-site' form
    (paths.qualify_day_source): a bare v0.49.0 'ssor-prod' means the site that
    pair points at now."""
    raw = _read_file().get("arcgis_matrix_source")
    raw = raw.strip() if isinstance(raw, str) else ""
    return qualify_day_source(raw, _DEFAULT_ARCGIS_MATRIX_SOURCE)


@_serialized
def set_arcgis_matrix_source(key):
    """Save (or, empty, reset) the Reports-vs-ArcGIS matrix source."""
    data = dict(_read_file(for_update=True))
    key = (key or "").strip()
    if key:
        data["arcgis_matrix_source"] = key
    else:
        data.pop("arcgis_matrix_source", None)
    _atomic_write(data)
    log.info("settings: arcgis_matrix_source -> %s", key or "(default)")
    return get_arcgis_matrix_source()


def get_arcgis_matrix_days():
    """The ordered day-column date strings the user added (default: none)."""
    raw = _read_file().get("arcgis_matrix_days")
    if isinstance(raw, list):
        return [d for d in raw if isinstance(d, str) and d]
    return []


@_serialized
def set_arcgis_matrix_days(days):
    """Persist the ordered Reports-vs-ArcGIS day-column list. Empty -> cleared."""
    data = dict(_read_file(for_update=True))
    days = [d for d in (days or []) if isinstance(d, str) and d]
    if days:
        data["arcgis_matrix_days"] = days
    else:
        data.pop("arcgis_matrix_days", None)
    _atomic_write(data)
    log.info("settings: arcgis_matrix_days -> %s", days or "(none)")
    return get_arcgis_matrix_days()


def get_arcgis_matrix_hidden():
    """Hidden report-row keys on the Reports-vs-ArcGIS matrix (default: none)."""
    return _get_str_list("arcgis_matrix_hidden")


def set_arcgis_matrix_hidden(keys):
    return _set_str_list("arcgis_matrix_hidden", keys)


def get_arcgis_matrix_row_order():
    """The user's drag-to-reorder row order (default: none = registry order)."""
    return _get_order("arcgis_matrix_row_order")


def set_arcgis_matrix_row_order(keys):
    return _set_order("arcgis_matrix_row_order", keys)


def get_arcgis_matrix_formulas():
    """Whether the Reports-vs-ArcGIS matrix ALSO writes a live-formulas workbook
    (its own toggle; default off)."""
    return _get_flag("arcgis_matrix_formulas")


def set_arcgis_matrix_formulas(on):
    return _set_flag("arcgis_matrix_formulas", on)


def get_arcgis_matrix_lite():
    """Whether the Reports-vs-ArcGIS matrix ALSO writes a lite copy (its own
    toggle; default off)."""
    return _get_flag("arcgis_matrix_lite")


def set_arcgis_matrix_lite(on):
    return _set_flag("arcgis_matrix_lite", on)


# ---- ArcGIS-tab "Three-way" matrix (v0.51.0) -------------------------------
# A source, ordered day-columns, hidden rows and a drag row order, like the
# Reports-vs-ArcGIS matrix. Its TSN side honours the vs-TSN matrices' TSN pick
# (`matrix_tsn_files`) and its ArcGIS side is the report's one build, so neither
# has a setting of its own. Values workbooks only, so no formulas toggle.

_DEFAULT_THREE_WAY_MATRIX_SOURCE = "ssor-prod"


def get_three_way_matrix_source():
    """The saved source in its explicit '<src>-<env> <host>-site' form."""
    raw = _read_file().get("three_way_matrix_source")
    raw = raw.strip() if isinstance(raw, str) else ""
    return qualify_day_source(raw, _DEFAULT_THREE_WAY_MATRIX_SOURCE)


@_serialized
def set_three_way_matrix_source(key):
    """Save (or, empty, reset) the three-way matrix source."""
    data = dict(_read_file(for_update=True))
    key = (key or "").strip()
    if key:
        data["three_way_matrix_source"] = key
    else:
        data.pop("three_way_matrix_source", None)
    _atomic_write(data)
    log.info("settings: three_way_matrix_source -> %s", key or "(default)")
    return get_three_way_matrix_source()


def get_three_way_matrix_days():
    """The ordered day-column date strings the user added (default: none)."""
    raw = _read_file().get("three_way_matrix_days")
    if isinstance(raw, list):
        return [d for d in raw if isinstance(d, str) and d]
    return []


@_serialized
def set_three_way_matrix_days(days):
    """Persist the ordered three-way day-column list. Empty -> cleared."""
    data = dict(_read_file(for_update=True))
    days = [d for d in (days or []) if isinstance(d, str) and d]
    if days:
        data["three_way_matrix_days"] = days
    else:
        data.pop("three_way_matrix_days", None)
    _atomic_write(data)
    log.info("settings: three_way_matrix_days -> %s", days or "(none)")
    return get_three_way_matrix_days()


def get_three_way_matrix_hidden():
    """Hidden edition rows on the three-way matrix (default: none)."""
    return _get_str_list("three_way_matrix_hidden")


def set_three_way_matrix_hidden(keys):
    return _set_str_list("three_way_matrix_hidden", keys)


def get_three_way_matrix_row_order():
    """The user's drag-to-reorder row order (default: none = registry order)."""
    return _get_order("three_way_matrix_row_order")


def set_three_way_matrix_row_order(keys):
    return _set_order("three_way_matrix_row_order", keys)


# ---- Compare-tab "Three Days" matrix (v0.52.0) ------------------------------
# A source, the SETS of three days the user added (each '<oldest>_<middle>_
# <newest>', validated by three_day_matrix), hidden rows, a drag row order and
# its own live-formulas toggle.

_DEFAULT_THREE_DAY_MATRIX_SOURCE = "ssor-prod"


def get_three_day_matrix_source():
    """The saved source in its explicit '<src>-<env> <host>-site' form."""
    raw = _read_file().get("three_day_matrix_source")
    raw = raw.strip() if isinstance(raw, str) else ""
    return qualify_day_source(raw, _DEFAULT_THREE_DAY_MATRIX_SOURCE)


@_serialized
def set_three_day_matrix_source(key):
    """Save (or, empty, reset) the Three Days matrix source."""
    data = dict(_read_file(for_update=True))
    key = (key or "").strip()
    if key:
        data["three_day_matrix_source"] = key
    else:
        data.pop("three_day_matrix_source", None)
    _atomic_write(data)
    log.info("settings: three_day_matrix_source -> %s", key or "(default)")
    return get_three_day_matrix_source()


def get_three_day_matrix_sets():
    """The sets of three days the user added, as set ids (default: none)."""
    return _get_order("three_day_matrix_sets")


def set_three_day_matrix_sets(set_ids):
    return _set_order("three_day_matrix_sets", set_ids)


def get_three_day_matrix_hidden():
    """Hidden edition rows on the Three Days matrix (default: none)."""
    return _get_str_list("three_day_matrix_hidden")


def set_three_day_matrix_hidden(keys):
    return _set_str_list("three_day_matrix_hidden", keys)


def get_three_day_matrix_row_order():
    """The user's drag-to-reorder row order (default: none = registry order)."""
    return _get_order("three_day_matrix_row_order")


def set_three_day_matrix_row_order(keys):
    return _set_order("three_day_matrix_row_order", keys)


def get_three_day_matrix_formulas():
    """Whether the Three Days matrix ALSO writes a live-formulas copy of each
    comparison (its own toggle, independent of the other matrices'; default
    off)."""
    return _get_flag("three_day_matrix_formulas")


def set_three_day_matrix_formulas(on):
    """Persist the Three Days matrix live-formulas toggle (cleared when off)."""
    return _set_flag("three_day_matrix_formulas", on)


def get_arcgis_python():
    """ArcGIS Pro's python.exe as chosen on the ArcGIS ▸ Layers tab ("" = find
    it automatically). Used only when the file still exists."""
    raw = _read_file().get("arcgis_python")
    return raw.strip() if isinstance(raw, str) else ""


@_serialized
def set_arcgis_python(path):
    data = dict(_read_file(for_update=True))
    path = (path or "").strip()
    if path:
        data["arcgis_python"] = path
    else:
        data.pop("arcgis_python", None)
    _atomic_write(data)
    log.info("settings: arcgis_python -> %s", path or "(detect)")
    return get_arcgis_python()


# ---- Compare-tab "vs Baseline" matrix ---------------------------------------
# Same shape as the by-day matrix: a source, picked day-columns, hidden rows, a
# row order, and its own formulas toggle — plus the picked BASELINE id
# ("store" or "day:<date>"). Validation (known source / real run-folder dates /
# known baseline) lives in gui_api via baseline_matrix.

_DEFAULT_BASELINE_MATRIX_SOURCE = "ssor-prod"


def get_baseline_matrix_source():
    """The saved source in its explicit '<src>-<env> <host>-site' form
    (paths.qualify_day_source): a bare v0.49.0 'ssor-prod' means the site that
    pair points at now."""
    raw = _read_file().get("baseline_matrix_source")
    raw = raw.strip() if isinstance(raw, str) else ""
    return qualify_day_source(raw, _DEFAULT_BASELINE_MATRIX_SOURCE)


@_serialized
def set_baseline_matrix_source(key):
    """Save (or, empty, reset) the vs-Baseline matrix source. Returns the new value."""
    data = dict(_read_file(for_update=True))
    key = (key or "").strip()
    if key:
        data["baseline_matrix_source"] = key
    else:
        data.pop("baseline_matrix_source", None)
    _atomic_write(data)
    log.info("settings: baseline_matrix_source -> %s", key or "(default)")
    return get_baseline_matrix_source()


def get_baseline_matrix_days():
    """The ordered day-column date strings the user added (default: none)."""
    raw = _read_file().get("baseline_matrix_days")
    if isinstance(raw, list):
        return [d for d in raw if isinstance(d, str) and d]
    return []


@_serialized
def set_baseline_matrix_days(days):
    """Persist the ordered day-column list. Empty -> cleared. Returns the new list."""
    data = dict(_read_file(for_update=True))
    days = [d for d in (days or []) if isinstance(d, str) and d]
    if days:
        data["baseline_matrix_days"] = days
    else:
        data.pop("baseline_matrix_days", None)
    _atomic_write(data)
    log.info("settings: baseline_matrix_days -> %s", days or "(none)")
    return get_baseline_matrix_days()


def get_baseline_matrix_baseline():
    """The picked baseline id ("store" / "day:<date>"), or "" when unset."""
    raw = _read_file().get("baseline_matrix_baseline")
    return raw.strip() if isinstance(raw, str) else ""


@_serialized
def set_baseline_matrix_baseline(key):
    """Persist (or, empty, clear) the vs-Baseline matrix baseline id."""
    data = dict(_read_file(for_update=True))
    key = (key or "").strip()
    if key:
        data["baseline_matrix_baseline"] = key
    else:
        data.pop("baseline_matrix_baseline", None)
    _atomic_write(data)
    log.info("settings: baseline_matrix_baseline -> %s", key or "(unset)")
    return get_baseline_matrix_baseline()


def get_baseline_matrix_hidden():
    """Hidden report-row keys on the vs-Baseline matrix (default: none)."""
    return _get_str_list("baseline_matrix_hidden")


def set_baseline_matrix_hidden(keys):
    """Persist the hidden vs-Baseline report rows. Empty -> cleared."""
    return _set_str_list("baseline_matrix_hidden", keys)


def get_baseline_matrix_row_order():
    """Preferred row (report) order for the vs-Baseline matrix."""
    return _get_order("baseline_matrix_row_order")


def set_baseline_matrix_row_order(keys):
    return _set_order("baseline_matrix_row_order", keys)


def get_baseline_matrix_formulas():
    """Whether the vs-Baseline matrix ALSO writes a live-formulas workbook (its
    own toggle, independent of the other matrices'; default off)."""
    return _get_flag("baseline_matrix_formulas")


def set_baseline_matrix_formulas(on):
    """Persist the vs-Baseline matrix formulas-workbook toggle (cleared when off)."""
    return _set_flag("baseline_matrix_formulas", on)


def get_baseline_matrix_lite():
    """Whether the vs-Baseline matrix ALSO writes a lite copy (its own toggle;
    default off)."""
    return _get_flag("baseline_matrix_lite")


def set_baseline_matrix_lite(on):
    return _set_flag("baseline_matrix_lite", on)


@_serialized
def reset():
    """Delete the settings file (back to all defaults). Returns True if a
    file was removed."""
    global _cache, _cache_mtime
    _cache, _cache_mtime = None, None
    try:
        CONFIG_FILE.unlink()
        log.info("settings: reset (deleted %s)", CONFIG_FILE)
        return True
    except FileNotFoundError:
        return False
