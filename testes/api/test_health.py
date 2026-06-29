import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/status/200":
            self.send_response(200)
            self.end_headers()
            return

        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        return


def criar_api_local():
    server = HTTPServer(("127.0.0.1", 0), HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_api_healthcheck():
    server = None
    base_url = os.getenv("API_BASE_URL")

    if not base_url:
        server = criar_api_local()
        base_url = f"http://127.0.0.1:{server.server_port}"

    response = requests.get(f"{base_url}/status/200", timeout=10)

    assert response.status_code == 200

    if server:
        server.shutdown()
