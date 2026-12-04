"""Checks the C++ kernel of an installed wheel: it loads, and draws a small Mandelbrot set right. No window, no server.

    python tests/check_kernel.py
"""
import ctypes
import sys
from importlib.resources import files

import numpy as np

WIDTH, HEIGHT, MAX_ITER = 64, 48, 100


def main() -> None:
    page = files("mandelbench") / "page"
    name = "mandel_kernel_prebuilt" + (".dll" if sys.platform == "win32" else ".so")
    kernel = ctypes.CDLL(str(page / name))
    pixel_size = 3.0 / WIDTH
    left, top = -2.25, HEIGHT / 2 * pixel_size
    for function in (kernel.mandelbrot, kernel.mandelbrot_lanes):
        function.argtypes = [ctypes.c_double] * 3 + [ctypes.c_int] * 4 + [ctypes.c_void_p] * 2
        iterations = np.zeros((HEIGHT, WIDTH), dtype=np.int32)
        last_abs_z = np.zeros((HEIGHT, WIDTH), dtype=np.float32)
        function(left, top, pixel_size, WIDTH, 0, HEIGHT, MAX_ITER, iterations.ctypes.data, last_abs_z.ctypes.data)
        in_set = (iterations == MAX_ITER).mean()
        print(f"{function.__name__}: {in_set:.0%} of the pixels in the set, corner {iterations[0, 0]} iterations")
        assert 0.1 < in_set < 0.4 and iterations[0, 0] < 5, "not a Mandelbrot set"
    print("OK")


if __name__ == "__main__":
    main()
