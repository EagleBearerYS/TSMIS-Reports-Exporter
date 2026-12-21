"""The window owns its loopback port and holds the page's initial connection burst.

pywebview serves ``ui/`` from a wsgiref server, and the page asks for its
stylesheet and twelve scripts six connections at a time. socketserver's stock
listen queue holds FIVE. Whenever this process was a few milliseconds late
accepting the first of them (the interpreter busy on another thread: a cold
start, a job, an on-access scan), the sixth connection was refused outright —
Chromium's net log named it, ``ERR_CONNECTION_REFUSED`` on the sixth file of the
page, 2 ms after it asked. That one script never ran, the page came up half
built, and nothing told the user why. `gui_page_server` widens just the
window's queue. This holds the behaviour rather than the number:

  * a server started the way pywebview starts it keeps a whole burst waiting
    while its accept loop is held, then serves every one of them;
  * the control — the same server on socketserver's stock queue — refuses part
    of the same burst, so the test is known to see the fault it guards against.

Run from the repo root:  build\\.venv\\Scripts\\python.exe build\\check_page_server_backlog.py
"""
from __future__ import annotations

import http.client
import socket
import sys
import threading
import wsgiref.simple_server as simple_server
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "build"), str(ROOT)]

STOCK_QUEUE = simple_server.WSGIServer.request_queue_size   # before the app is imported

import gui_api  # noqa: E402
from gui_page_server import _Listener  # noqa: E402
from webview import http as page_http  # noqa: E402

BURST = 24
_failures: list[str] = []


def check(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}")
    if not cond:
        if detail:
            print(f"       {detail}")
        _failures.append(name)


class _HeldAccept:
    """Stops the app's listener from ACCEPTING while closed — the state the
    window's process is in when another thread has the interpreter."""

    def __init__(self):
        self._open = threading.Event()
        self._open.set()
        real = _Listener.get_request
        gate = self._open

        def get_request(server):
            gate.wait(30)
            return real(server)

        _Listener.get_request = get_request

    def hold(self):
        self._open.clear()

    def release(self):
        self._open.set()

    def remove(self):
        self._open.set()
        del _Listener.get_request


def _get(port, path="/index.html", sock=None):
    """One GET; returns the status line."""
    own = sock is None
    if own:
        sock = socket.create_connection(("127.0.0.1", port), timeout=10)
    try:
        sock.settimeout(10)
        sock.sendall(f"GET {path} HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n".encode("ascii"))
        data = b""
        while b"\r\n" not in data:
            chunk = sock.recv(4096)
            if not chunk:
                break
            data += chunk
        return data.split(b"\r\n", 1)[0].decode("ascii", "replace")
    finally:
        sock.close()


def _start_server(index, preferred=None):
    """Same hook as the window. It must already be listening on return."""
    address, common, server = page_http.start_server(
        urls=[str(index)], http_port=preferred, server=gui_api.PageServer)
    assert address == f"http://127.0.0.1:{server.port}/" and common == str(index.parent)
    return server.port


def _check_collision(index):
    with socket.socket() as occupied:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            occupied.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        occupied.bind(("127.0.0.1", 0))
        occupied.listen()
        preferred = occupied.getsockname()[1]
        port = _start_server(index, preferred)
        check("an occupied port stays with its owner and the GUI gets another",
              port != preferred)
        if port == preferred:
            return

        def fetch(path):
            http_conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            try:
                http_conn.request("GET", path)
                response = http_conn.getresponse()
                return response.status, response.read()
            finally:
                http_conn.close()

        assets = [p for p in index.parent.iterdir() if p.is_file()]
        check("the alternate port serves every bundled UI file intact",
              all(fetch("/" + path.name) == (200, path.read_bytes()) for path in assets))
        check("files outside ui/ and arbitrary paths are unavailable",
              all(fetch(path)[0] == 404 for path in ("/../gui_api.py", "/%2e%2e%5capp.js",
                                                      "/js_api/anything", "/config.json")))


def _check_blocked(index):
    with patch("gui_page_server.make_server", side_effect=OSError("blocked")) as bind:
        try:
            _start_server(index, preferred=42001)
        except gui_api.PageServerError as exc:
            attempts = [call.args[:2] for call in bind.call_args_list]
            check("blocked loopback stops startup with a specific diagnostic",
                  attempts == [("127.0.0.1", 42001), ("127.0.0.1", 0)]
                  and str(exc) == "blocked")
        else:
            raise AssertionError("sent the window to a port we could not bind")


def _burst(port, count):
    """Open `count` connections at the same moment; returns (sockets, errors)."""
    connected, errors = [], []
    lock = threading.Lock()
    go = threading.Event()

    def one():
        go.wait()
        try:
            sock = socket.create_connection(("127.0.0.1", port), timeout=8)
        except OSError as e:
            with lock:
                errors.append(e)
        else:
            with lock:
                connected.append(sock)

    threads = [threading.Thread(target=one, daemon=True) for _ in range(count)]
    for t in threads:
        t.start()
    go.set()
    for t in threads:
        t.join(30)
    return connected, errors


def _held_burst(gate, port):
    """A burst against a server whose accept is held; then let it serve them.
    Returns (connected, refused, served_200)."""
    gate.hold()
    try:
        connected, errors = _burst(port, BURST)
    finally:
        gate.release()
    served = 0
    for sock in connected:
        try:
            served += "200" in _get(port, sock=sock)
        except OSError:  # silent-ok: counted as not served
            pass
    return len(connected), len(errors), served


def main():
    index = gui_api._ui_index_path()
    check("the UI entry page exists", index.exists(), str(index))
    widened = _Listener.request_queue_size
    check("only the app's listener has a wider queue",
          widened >= 128 and simple_server.WSGIServer.request_queue_size == STOCK_QUEUE,
          f"queue is {widened} (stock {STOCK_QUEUE})")
    _check_collision(index)
    _check_blocked(index)

    gate = _HeldAccept()
    try:
        port = _start_server(index)
        connected, refused, served = _held_burst(gate, port)
        check(f"a burst of {BURST} connections all wait while the accept loop is held",
              connected == BURST and refused == 0,
              f"{connected} connected, {refused} refused")
        check("and every one of them is then served the page",
              served == BURST, f"{served} of {BURST} answered 200")

        # Control: the same server on the stock queue must show the fault, or
        # the two checks above prove nothing on this machine.
        _Listener.request_queue_size = STOCK_QUEUE
        try:
            stock_port = _start_server(index)
        finally:
            _Listener.request_queue_size = widened
        connected, refused, _served = _held_burst(gate, stock_port)
        check(f"control: on the stock queue of {STOCK_QUEUE} the same burst is partly refused",
              refused > 0 and connected < BURST,
              f"{connected} connected, {refused} refused")
    finally:
        gate.remove()


if __name__ == "__main__":
    print("the page server keeps a burst of connections waiting:")
    main()
    if _failures:
        print(f"\n{len(_failures)} check(s) FAILED")
        raise SystemExit(1)
    print("all good")
