# mandelbench

> [!NOTE]
> A draft: mandelbench is not on PyPI yet.

How fast can Python and your computer be?

mandelbench draws the same Mandelbrot set in seven ways, and times each one:

- plain Python
- NumPy
- C++, called with ctypes
- C++ on all the cores
- C++ at its max: all the cores, several pixels at once
- the GPU, with an OpenGL shader

Each card explains its step, and shows its code.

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

At the end of the benchmark, a button sends your results to a shared list, where you can compare machines. Nothing is sent without that click.

## In a browser

The same program runs in a browser, on [Pyodide](https://pyodide.org): [the speed page](https://imgui-bundle.pages.dev/playground/?demo=python_speed).

## Where it comes from

The page is part of [Dear ImGui Bundle](https://github.com/pthom/imgui_bundle), and is written there. This package holds a copy of its files (`src/mandelbench/page/`, with the bundle's commit in `SYNCED_FROM`), and the C++ kernel compiled for each platform.
