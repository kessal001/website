"""Serve a local copy with the same /website/ prefix as GitHub Pages."""

import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/website/"
PUBLIC_DIRS = {"assets", "CV", "files"}
PUBLIC_TYPES = {".html", ".js", ".css", ".webmanifest", ".txt", ".xml"}


class PreviewHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        request = unquote(urlsplit(path).path)
        relative = request.removeprefix(PREFIX) or "index.html"
        if (not request.startswith(PREFIX) or relative.startswith("/") or
                any(c in relative for c in ("\\", ":", "\0")) or ".." in relative.split("/")):
            return str(ROOT / "_not_found")
        target = (ROOT / relative).resolve()
        if target.is_relative_to(ROOT):
            parts = target.relative_to(ROOT).parts
            if parts and not any(part.startswith(".") for part in parts):
                if parts[0] in PUBLIC_DIRS or (len(parts) == 1 and target.suffix in PUBLIC_TYPES):
                    return str(target)
        return str(ROOT / "_not_found")

    def send_head(self):
        if urlsplit(self.path).path in ("/", PREFIX.rstrip("/")):
            self.send_response(302)
            self.send_header("Location", PREFIX)
            self.end_headers()
            return None
        if not Path(self.translate_path(self.path)).is_file():
            page = ROOT / "404.html"
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(page.stat().st_size))
            self.end_headers()
            return page.open("rb")
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=4173)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), PreviewHandler) as server:
        print(f"Preview available at http://127.0.0.1:{server.server_port}{PREFIX}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
