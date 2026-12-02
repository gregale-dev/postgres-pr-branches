"""A private demo API with fixed, synthetic marker operations."""
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, value):
        encoded = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        if self.path == "/healthcheck":
            self.send_json(200, {"health": "up"})
            return
        self.marker(write=False)

    def do_POST(self):
        self.marker(write=True)

    def marker(self, *, write):
        match = re.fullmatch(r"/markers/([a-z0-9-]{1,48})", self.path)
        if not match:
            self.send_json(404, {"error": "unknown_route"})
            return
        name = match.group(1)
        try:
            with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=30, prepare_threshold=None) as connection:
                with connection.cursor() as cursor:
                    if write:
                        cursor.execute(
                            "INSERT INTO pr_markers (name) VALUES (%s) ON CONFLICT DO NOTHING", (name,)
                        )
                    cursor.execute("SELECT 1 FROM pr_markers WHERE name = %s", (name,))
                    present = cursor.fetchone() is not None
        except (KeyError, psycopg.Error):
            self.send_json(503, {"error": "database_unavailable"})
            return
        self.send_json(
            201 if write else 200,
            {
                "fixture": "gregale-postgres-pr-database",
                "marker": name,
                "present": present,
                "migration_credential_visible": "MIGRATION_DATABASE_URL" in os.environ,
            },
        )


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
