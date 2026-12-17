"""Small standard-library HTTP helpers for a local development application."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import mimetypes
import os
from urllib.parse import urlsplit, parse_qs


class LocalHandler(BaseHTTPRequestHandler):
    static_dir = Path(__file__).resolve().parent / "static"

    def respond(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def body(self, max_bytes=16 * 1024 * 1024):
        size = int(self.headers.get("Content-Length", "0"))
        if size < 0 or size > max_bytes:
            raise ValueError("Request is too large.")
        return self.rfile.read(size)

    def json_body(self):
        data = json.loads(self.body(128 * 1024))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    def path_parts(self):
        parsed = urlsplit(self.path)
        return parsed.path, {k: v[0] for k, v in parse_qs(parsed.query).items()}

    def serve_static(self, path):
        name = "index.html" if path == "/" else path.removeprefix("/")
        if name not in {"index.html", "style.css", "app.js"}:
            self.respond({"error": "Not found."}, 404)
            return
        file = self.static_dir / name
        content = file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'")
        self.send_header("Content-Length", len(content))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        path, query = self.path_parts()
        try:
            if path.startswith("/api/"):
                self.api_get(path, query)
            else:
                self.serve_static(path)
        except ValueError as e:
            self.respond({"error": str(e)}, 400)
        except Exception:
            self.respond({"error": "Unexpected server error. See terminal."}, 500)
            raise

    def do_POST(self):
        # These applications are deliberately local, not authenticated public servers.
        # Refuse cross-origin browser requests that could change local data.
        origin = self.headers.get("Origin")
        if origin and urlsplit(origin).netloc != self.headers.get("Host"):
            self.respond({"error": "Cross-origin requests are not allowed."}, 403)
            return
        try:
            self.api_post(self.path_parts()[0])
        except (ValueError, KeyError) as e:
            self.respond({"error": str(e)}, 400)
        except Exception:
            self.respond({"error": "Unexpected server error. See terminal."}, 500)
            raise


def run(handler, default_port):
    port = int(os.environ.get("PORT", default_port))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"Open http://127.0.0.1:{port} in your browser", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
