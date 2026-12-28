"""Serves the page. Plain Python, nothing to install. python app.py"""
import functools, http.server, sys
from pathlib import Path

PORT = 8044


class Page(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        name = self.path.split("?")[0]
        if name == "/":
            self.path = "/page.html"
        elif name not in ("/data.json", "/rubik.woff"):
            return self.send_error(404)
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Page, directory=str(Path(__file__).parent / "app"))).serve_forever()
