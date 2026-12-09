# mandelbench

How fast can Python and your computer be?

mandelbench speeds up one hot loop, from plain Python to the GPU. Each strategy draws the same Mandelbrot set, and is timed:

- Plain Python: the baseline, the others compare with it
- NumPy
- C++, called with ctypes
- Threads: the C++ on all the cores
- C++ tuned: all the cores, several pixels at once
- GPU: an OpenGL shader

A seventh strategy, JavaScript, runs only in the browser version.

Each strategy's track shows its speed against the baseline. A tap on it tells how it works, with its code.

## Run it

With [uv](https://docs.astral.sh/uv/):

```
uvx --python 3.15 mandelbench
```

uv downloads Python 3.15 and the package, then opens the app.

To compare:

```
uvx --python 3.13 mandelbench                  # another Python
PYTHON_JIT=1 uvx --python 3.15 mandelbench     # 3.15 with its JIT (macOS, Linux)
```

Without uv: `pip install mandelbench`, then `mandelbench`.

Free-threaded Python (3.15t) is not supported yet.

## Share your run

At the end of the benchmark, "Send my run" adds your results to a shared list, where you can compare machines. Nothing is sent without that click.

## Hack it

```
git clone https://github.com/pthom/mandelbench
cd mandelbench
uv run mandelbench
```

Edit the files, then run it again. A C++ compiler is needed: the C++ strategies compile `mandel_kernel.cpp` at the first run.

The code, in `src/mandelbench/page/`:

- `python_speed.py`: the page: its interface, the seven strategies, their timing, and its texts.
- `mandel_kernel.cpp`: the C++ loops, simple and tuned.
- `speed_shader.py`: the GPU strategy's shader.
- `speed_opengl.py`: runs the shader with OpenGL.
- `speed_runs.py`: the shared runs: sending yours, listing the others.

The browser's own files are there too: `mandel_loop.js` (the JavaScript strategy), `speed_web_workers.py` and `mandel_worker.js` (Threads, as Web Workers), `speed_webgl.py` (the shader with WebGL), `build_wasm.sh` (the C++ to WebAssembly).

`src/mandelbench/app.py` only runs the page.

## In a browser

The same program runs in a browser, on [Pyodide](https://pyodide.org). You can [edit and run it in the playground](https://imgui-bundle.pages.dev/playground/?demo=python_speed).

## Where it comes from

The page is part of [Dear ImGui Bundle](https://github.com/pthom/imgui_bundle), and is written there. This package holds a copy of its files (`src/mandelbench/page/`, with the bundle's commit in `SYNCED_FROM`), and the C++ kernel compiled for each platform.
