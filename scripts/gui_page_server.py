"""Serve the bundled window assets on a loopback socket we already own.

pywebview's default server returns a URL before its thread binds. If another
program has that port the thread fails but WebView2 still opens the URL.
Use pywebview's server hook to bind first, without a probe/close/rebind race.
WebView2 calls Python via its native postMessage bridge, not an HTTP endpoint.
"""
import logging
import socket
import threading
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server

from bottle import Bottle, static_file
from webview.http import BottleServer

log = logging.getLogger("tsmis.gui")


class PageServerError(RuntimeError):
    """The window could not get a local listener, even on an assigned port."""


class _Listener(ThreadingMixIn, WSGIServer):
    # WebView2 opens six connections at a time. The stock queue of five
    # dropped a script on cold starts whenever accept() was a few ms late.
    request_queue_size = max(128, WSGIServer.request_queue_size)
    daemon_threads = True
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):  # Windows
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class _QuietHandler(WSGIRequestHandler):
    def log_request(self, *args):
        pass  # Windowed builds have no console for per-file request logs.


class PageServer(BottleServer):
    @classmethod
    def start_server(cls, urls, http_port):
        index, = urls  # one local entry point, in ui/
        server = cls()
        server.root_path = server.common_path = str(Path(index).parent)
        app = Bottle()

        @app.get(r"/<name:re:[a-zA-Z0-9_-]+\.(?:js|css|html)>")
        def asset(name):
            return static_file(name, root=server.root_path,
                               headers={"Cache-Control": "no-cache, no-store, must-revalidate"})

        # Keep the persistent profile's usual origin (and its saved theme)
        # when possible. Port zero asks Windows to assign a free one.
        ports = (http_port, 0) if http_port else (0,)
        for port in ports:
            try:
                listener = make_server("127.0.0.1", port, app, server_class=_Listener,
                                       handler_class=_QuietHandler)
                break
            except OSError as exc:
                if not port:
                    raise PageServerError(str(exc)) from exc
                log.info("window port %d unavailable (%s: %s), requesting a free port",
                         port, type(exc).__name__, str(exc).partition("\n")[0])
        server.port = listener.server_port
        server.address = f"http://127.0.0.1:{server.port}/"
        server.thread = threading.Thread(target=listener.serve_forever,
                                         name="gui-pages", daemon=True)
        server.thread.start()
        server.running = True
        log.info("serving the window on %s", server.address)
        return server.address, server.common_path, server
