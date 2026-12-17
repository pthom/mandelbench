# mandelbench

How fast can Python and your computer be? Climb the ladder from plain Python to the GPU, then try to make it even faster.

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

## Your turn

"Your turn" asks: can you make it faster? Edit the code in the app, run it: your version is checked against the official one, and timed beside it. Three tracks:

- Python, plain or NumPy
- GLSL, the GPU's shader
- C++, on all the cores. On the desktop, it compiles with your machine's own compiler: `c++` (clang or gcc), or Visual Studio on Windows.

"Post my result" opens a discussion in [this repository](https://github.com/pthom/mandelbench/discussions), where you can compare your versions with others'.

The same challenges come as standalone files in `challenge/`, to run and profile on your machine: `mandelbench_challenge.py` (Python), `mandelbench_challenge_gpu.py` (the shader), `mandelbench_challenge.cpp` (C++). Their first lines say how to run them.

## Hack it

```
git clone https://github.com/pthom/mandelbench
cd mandelbench
uv run mandelbench
```

Edit the files, then run it again. A C++ compiler is needed: the C++ strategies compile `bench_kernel.cpp` at the first run.

The code, in `src/mandelbench/page/`:

- `mandelbench.py`: the page: its interface, the seven strategies, their timing, and its texts.
- `bench_kernel.cpp`: the C++ loops, simple and tuned.
- `bench_shader.py`: the GPU strategy's shader.
- `bench_opengl.py`: runs the shader with OpenGL.
- `bench_runs.py`: the shared runs: sending yours, listing the others.
- `bench_challenge.py`, `bench_challenge_cpp.py`: Your turn: runs your version, checks its picture, and times it.

The browser's own files are there too: `bench_loop.js` (the JavaScript strategy), `bench_web_workers.py` and `bench_worker.js` (Threads, as Web Workers), `bench_webgl.py` (the shader with WebGL), `build_wasm.sh` (the C++ to WebAssembly), `bench_cpp_web.py`, `bench_cpp_compiler.js` and `bench_cpp_worker.js` (Your turn's C++, compiled by clang in the browser).

`src/mandelbench/app.py` only runs the page.

## In a browser

The same program runs in a browser, on [Pyodide](https://pyodide.org): [codeballads.studio/mandelbench](https://codeballads.studio/mandelbench/). You can also [edit and run it in the playground](https://imgui-bundle.pages.dev/playground/?demo=mandelbench).

What did the first runs reveal? [Read the article](https://codeballads.studio/how-fast-can-python-and-your-computer-be/).

## Where it comes from

The page is part of [Dear ImGui Bundle](https://github.com/pthom/imgui_bundle), and is written there. This package holds a copy of its files (`src/mandelbench/page/`, with the bundle's commit in `SYNCED_FROM`), and the C++ kernel compiled for each platform.
