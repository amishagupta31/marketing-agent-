"""Serve the Control Room in OFFLINE TEST MODE. TEST USE ONLY.

Mimics control-room/vercel.json (/m/* -> /media/*, cleanUrls) and swaps /cr-shim.js for tests/ui/mock-shim.js,
which reads data/export/*.json and keeps every change in the browser tab. /api/* calls are faked in the browser.
/_blob/* is answered with 404 so no request reaches Supabase.

Run by hand:  python tests/ui/serve_mock.py [port]     (default 8081) then open http://127.0.0.1:8081/
Used by:      tests/ui/test_baseline.py (starts it on a free port)
"""
import http.server, os, socketserver, sys, threading

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = os.path.join(REPO, "control-room")
SHIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mock-shim.js")
EXPORT = os.path.join(REPO, "data", "export")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=SITE, **k)

    def log_message(self, *a):
        pass

    def _file(self, path, ctype):
        with open(path, "rb") as f:
            b = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(b)
        return True

    def _route(self):
        path, _, q = self.path.partition("?")
        if path == "/cr-shim.js":
            return self._file(SHIM, "application/javascript")
        if path.startswith("/__export/"):
            f = os.path.join(EXPORT, os.path.basename(path))
            if os.path.isfile(f):
                return self._file(f, "application/json")
            self.send_error(404)
            return True
        if path.startswith("/_blob/") or path.startswith("/api/"):
            self.send_error(404)
            return True
        if path.startswith("/m/"):
            path = "/media/" + path[3:]
        if path != "/" and not os.path.splitext(path)[1] and os.path.isfile(os.path.join(SITE, path.lstrip("/") + ".html")):
            path += ".html"
        self.path = path + ("?" + q if q else "")
        return False

    def do_GET(self):
        if not self._route():
            super().do_GET()

    def do_HEAD(self):
        if not self._route():
            super().do_HEAD()


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def start(port=0):
    """Start in a background thread; returns (server, base_url)."""
    s = Server(("127.0.0.1", port), Handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_address[1]}/"


if __name__ == "__main__":
    s, url = start(int(sys.argv[1]) if len(sys.argv) > 1 else 8081)
    print(f"Control Room OFFLINE TEST MODE on {url}  (Ctrl+C to stop)")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        s.shutdown()
