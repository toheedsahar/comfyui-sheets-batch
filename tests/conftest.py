import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class FakeComfy(BaseHTTPRequestHandler):
    """Tiny stand-in for the ComfyUI HTTP API. Settings live on the class."""

    mode = "ok"          # ok | reject | job_error
    queued = []
    uploads = []

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/system_stats"):
            return self._send(200, {"system": {}})
        if self.path.startswith("/history/"):
            pid = self.path.rsplit("/", 1)[1]
            if FakeComfy.mode == "job_error":
                return self._send(200, {pid: {"status": {"status_str": "error"}, "outputs": {}}})
            outputs = {n: {"images": [{"filename": f"node{n}_00001_.png",
                                       "subfolder": "", "type": "output"}]}
                       for n in ("93", "123")}
            return self._send(200, {pid: {"status": {"status_str": "success"},
                                          "outputs": outputs}})
        if self.path.startswith("/view"):
            return self._send(200, b"\x89PNG-fake-bytes", "image/png")
        self._send(404, {})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        if self.path == "/prompt":
            if FakeComfy.mode == "reject":
                return self._send(400, {
                    "error": {"type": "prompt_outputs_failed_validation",
                              "message": "Prompt outputs failed validation", "details": ""},
                    "node_errors": {"6": {"errors": [{"message": "Required input is missing",
                                                      "details": "text"}]}}})
            FakeComfy.queued.append(json.loads(body)["prompt"])
            return self._send(200, {"prompt_id": f"job-{len(FakeComfy.queued)}"})
        if self.path == "/upload/image":
            FakeComfy.uploads.append(body)
            return self._send(200, {"name": "uploaded_input.png"})
        self._send(404, {})


@pytest.fixture
def comfy(monkeypatch, tmp_path):
    FakeComfy.mode, FakeComfy.queued, FakeComfy.uploads = "ok", [], []
    server = HTTPServer(("127.0.0.1", 0), FakeComfy)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"
    import comfyui_api, workflow_runner
    monkeypatch.setattr(comfyui_api, "COMFYUI_URL", url)
    monkeypatch.setattr(workflow_runner, "OUTPUT_FOLDER", str(tmp_path))
    monkeypatch.setattr(workflow_runner, "WORKFLOWS_DIR", os.path.join(ROOT, "workflows"))
    yield FakeComfy
    server.shutdown()
