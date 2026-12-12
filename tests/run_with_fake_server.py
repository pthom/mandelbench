"""Runs mandelbench's benchmark, sends its run to a fake server, checks what arrived, and quits. Never the real server.

    uv run --python 3.15 --with dist/mandelbench-<version>-<tag>.whl python tests/run_with_fake_server.py

The fake server also answers PyPI's question, with a newer version: the window then tells it.
"""
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

os.environ.setdefault("HELLOIMGUI_TEST_HIDDEN_WINDOWS", "1")
from mandelbench import app  # noqa: E402
speed = app.speed  # the page's module (page/mandelbench.py)
import bench_runs  # noqa: E402
from imgui_bundle import hello_imgui  # noqa: E402

RECEIVED: list[dict] = []  # the runs the fake server got
SECONDS_PER_VIEW = 1.0  # after the send, each view shows this long: its widgets are drawn with the bundle installed
# The views after the send (the benchmark runs on home: the cards, the band and the comparison)
VIEWS = [lambda: speed.NAV.show(speed.BENCHMARK_PLACE, 0),  # the first strategy's page
         lambda: speed.NAV.show(speed.COMPARE_PLACE),  # the fake list: the plot, the table, the filters
         lambda: speed.NAV.show(speed.YOUR_TURN_PLACE),  # Your turn: its intro, then its editor and its rows
         lambda: speed.NAV.show(speed.CODE_PLACE), lambda: setattr(speed.NAV, "file", "bench_kernel.cpp"),
         lambda: speed.NAV.show(speed.ABOUT_PLACE), lambda: speed.NAV.show(speed.BENCHMARK_PLACE)]
# The list the fake server gives: the comparison then draws its table, its plot and its filters
FAKE_RUNS = [
    {"id": 1, "name": "", "tag": "", "device": "computer", "system": "macOS", "runs_in": "browser",
     "browser": "Chrome 143", "python": "3.14.2", "processor": "", "cores": 14, "threads": 13, "gpu": "Apple M4 Max",
     "python_speed": 9.1e6, "numpy_speed": 1.4e8, "javascript_speed": 4.1e8, "cpp_speed": 4.6e8, "threads_speed": 4.2e9,
     "cpp_max_speed": 1.6e10, "gpu_speed": 3.7e11, "created": "2026-12-04T18:00:00Z"},
    {"id": 2, "name": "", "tag": "lab-3", "device": "computer", "system": "Windows", "runs_in": "desktop",
     "browser": "", "python": "3.15.0 JIT", "processor": "13th Gen Intel(R) Core(TM) i5-13400F", "cores": 16,
     "threads": 16, "gpu": "NVIDIA GeForce RTX 4090/PCIe/SSE2", "python_speed": 1.34e7, "numpy_speed": 1.35e8,
     "javascript_speed": None, "cpp_speed": 4.6e8, "threads_speed": 5.1e9, "cpp_max_speed": None, "gpu_speed": 1.56e12,
     "created": "2026-12-04T17:00:00Z"},
]


class FakeServer(BaseHTTPRequestHandler):
    def reply(self, body: object) -> None:
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        self.reply({"info": {"version": "9.9.9"}} if self.path.startswith("/pypi") else FAKE_RUNS)

    def do_POST(self) -> None:
        RECEIVED.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.reply({"id": 999})

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002 (the base class's name)
        pass


class Test:
    sent = False
    answered_at = 0.0  # when the fake server's answer to the send arrived
    views_shown = 0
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
    elif speed.RUNS.sending is None and not Test.answered_at:
        Test.answered_at = time.time()
    elif Test.answered_at and Test.views_shown < len(VIEWS):
        if time.time() - Test.answered_at > SECONDS_PER_VIEW * (Test.views_shown + 1):
            VIEWS[Test.views_shown]()
            Test.views_shown += 1
    elif Test.answered_at and time.time() - Test.answered_at > SECONDS_PER_VIEW * (len(VIEWS) + 1):
        Test.outcome = {"run": run, "own_id": speed.RUNS.own_id, "send_error": speed.RUNS.send_error,
                        "newer_version": app.NewerVersion.text, "kernel": speed.KERNEL._name,
                        "listed_runs": len(speed.RUNS.runs)}
        hello_imgui.get_runner_params().app_shall_exit = True


server = ThreadingHTTPServer(("127.0.0.1", 0), FakeServer)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_address[1]}"
bench_runs.RUNS_API = f"{base}/speed_runs"  # never the real one
app.PYPI_URL = f"{base}/pypi/mandelbench/json"
print(f"Fake server: {base}", flush=True)
speed.TITLE += " [Claude]"
run_gui, app.gui = app.gui, gui
app.INI_FILENAME = "mandelbench_test.ini"  # the test's run id stays out of the user's settings
app.main()
test_ini = Path(hello_imgui.ini_folder_location(hello_imgui.IniFolderType.app_user_config_folder)) / app.INI_FILENAME
test_ini.unlink(missing_ok=True)
print(json.dumps(Test.outcome, indent=1))
print("Received by the fake server:", json.dumps(RECEIVED))
ok = (len(RECEIVED) == 1 and Test.outcome.get("own_id") == 999 and "9.9.9" in Test.outcome.get("newer_version", "")
      and "bench_kernel_prebuilt" in Test.outcome.get("kernel", "")  # the wheel's kernel: nothing compiled
      and Test.outcome.get("listed_runs", 0) >= len(FAKE_RUNS))
print("OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
