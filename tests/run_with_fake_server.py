"""Runs mandelbench's benchmark, sends its run to a fake server, checks what arrived, and quits. Never the real server.

    uv run --python 3.15 --with dist/mandelbench-<version>-<tag>.whl python tests/run_with_fake_server.py

The fake server also answers PyPI's question, with a newer version: the window then tells it.
"""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

os.environ.setdefault("HELLOIMGUI_TEST_HIDDEN_WINDOWS", "1")
from mandelbench import app  # noqa: E402
import python_speed as speed  # noqa: E402  (app put the page's folder on sys.path)
import speed_runs  # noqa: E402
from imgui_bundle import hello_imgui  # noqa: E402

RECEIVED: list[dict] = []  # the runs the fake server got


class FakeServer(BaseHTTPRequestHandler):
    def reply(self, body: object) -> None:
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        self.reply({"info": {"version": "9.9.9"}} if self.path.startswith("/pypi") else [])

    def do_POST(self) -> None:
        RECEIVED.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.reply({"id": 999})

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 (the base class's name)
        pass


class Test:
    sent = False
    outcome: dict = {}


def gui() -> None:
    run_gui()
    run = speed.own_run()
    if run is None:
        return
    if not Test.sent:
        speed.RUNS.name, speed.RUNS.tag = "mandelbench test", "test"
        speed.RUNS.send(run)
        Test.sent = True
    elif speed.RUNS.sending is None:
        Test.outcome = {"run": run, "own_id": speed.RUNS.own_id, "send_error": speed.RUNS.send_error,
                        "newer_version": app.NewerVersion.text, "kernel": speed.KERNEL._name}
        hello_imgui.get_runner_params().app_shall_exit = True


server = ThreadingHTTPServer(("127.0.0.1", 0), FakeServer)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_address[1]}"
speed_runs.RUNS_API = f"{base}/speed_runs"  # never the real one
app.PYPI_URL = f"{base}/pypi/mandelbench/json"
print(f"Fake server: {base}", flush=True)
speed.AUTOMATION.drives = True  # the benchmark starts without waiting for the welcome page
speed.TITLE += " [Claude]"
run_gui, app.gui = app.gui, gui
app.INI_FILENAME = "mandelbench_test.ini"  # the test's run id stays out of the user's settings
app.main()
test_ini = Path(hello_imgui.ini_folder_location(hello_imgui.IniFolderType.app_user_config_folder)) / app.INI_FILENAME
test_ini.unlink(missing_ok=True)
print(json.dumps(Test.outcome, indent=1))
print("Received by the fake server:", json.dumps(RECEIVED))
ok = (len(RECEIVED) == 1 and Test.outcome.get("own_id") == 999 and "9.9.9" in Test.outcome.get("newer_version", "")
      and "mandel_kernel_prebuilt" in Test.outcome.get("kernel", ""))  # the wheel's kernel: nothing compiled
print("OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
