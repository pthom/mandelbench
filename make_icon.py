"""Draws the app's icon: the Mandelbrot set in the page's own colors, on a rounded square, with its steps' speeds.

    uv run --with imgui-bundle --with numpy --with pillow python make_icon.py

Writes, in src/mandelbench/assets/:
- app_settings/icon.png: the window's icon (Windows, Linux), the square filling the picture;
- dock_icon.png: the Dock's icon (macOS), with the margin of Apple's grid, as the icons beside it.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
SIZE = 1024  # pixels: hello_imgui asks for 256 at least, 512 or more is better
CENTER, WIDTH = (-0.75, 0.0), 2.9  # the part of the plane it shows: the whole set
MAX_ITER = 256
CORNER = 0.22  # the corners' radius, as a share of the side: as macOS draws its icons
# The desktop's six steps (Python, NumPy, C++, all the cores, C++ at its max, the GPU), in iterations/s: an M4 Max
STEP_SPEEDS = [24.6e6, 239e6, 538e6, 5.0e9, 19.4e9, 385e9]
BAR_COLOR, BAR_OUTLINE = (255, 170, 0, 235), (0, 7, 100, 255)  # the page's orange, and its darkest blue
DOCK_SQUARE = 824  # macOS's Dock: the rounded square inside the 1024 px canvas (Apple's grid), the rest transparent

sys.path.insert(0, str(HERE / "src"))
from mandelbench.page_module import load_page  # noqa: E402

speed = load_page()  # page/mandelbench.py


def main() -> None:
    pixel_size = WIDTH / SIZE
    columns = CENTER[0] + (np.arange(SIZE) - SIZE / 2 + 0.5) * pixel_size
    rows = CENTER[1] - (np.arange(SIZE) - SIZE / 2 + 0.5) * pixel_size
    c = columns[np.newaxis, :] + 1j * rows[:, np.newaxis]
    z = np.zeros_like(c)
    iterations = np.full(c.shape, MAX_ITER, dtype=np.int32)
    last_abs_z = np.zeros(c.shape, dtype=np.float32)
    active = np.ones(c.shape, dtype=bool)
    for n in range(MAX_ITER):
        z[active] = z[active] ** 2 + c[active]
        escaped = active & (np.abs(z) > speed.ESCAPE_RADIUS)
        iterations[escaped], last_abs_z[escaped] = n + 1, np.abs(z[escaped])
        active &= ~escaped
    picture = Image.fromarray(speed.colors(iterations, last_abs_z, MAX_ITER), "RGB").convert("RGBA")
    draw_bars(picture)
    assets = HERE / "src" / "mandelbench" / "assets"
    save(rounded(picture), assets / "app_settings" / "icon.png")
    dock_icon = Image.new("RGBA", picture.size, (0, 0, 0, 0))
    margin = (SIZE - DOCK_SQUARE) // 2
    dock_icon.paste(rounded(picture.resize((DOCK_SQUARE, DOCK_SQUARE), Image.Resampling.LANCZOS)), (margin, margin))
    save(dock_icon, assets / "dock_icon.png")


def draw_bars(picture: Image.Image) -> None:
    """The six steps' speeds, from Python to the GPU, as bars on a log scale, at the bottom left"""
    largest = math.log10(STEP_SPEEDS[-1] / STEP_SPEEDS[0])
    width, gap, left, bottom = 0.09 * SIZE, 0.025 * SIZE, 0.13 * SIZE, 0.92 * SIZE
    draw = ImageDraw.Draw(picture)
    for k, step_speed in enumerate(STEP_SPEEDS):
        height = (0.06 + 0.30 * math.log10(step_speed / STEP_SPEEDS[0]) / largest) * SIZE
        x = left + k * (width + gap)
        draw.rounded_rectangle((x, bottom - height, x + width, bottom), radius=0.2 * width, fill=BAR_COLOR,
                               outline=BAR_OUTLINE, width=6)


def rounded(picture: Image.Image) -> Image.Image:
    mask = Image.new("L", picture.size, 0)
    side = picture.size[0]
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, side - 1, side - 1), radius=int(CORNER * side), fill=255)
    picture = picture.copy()
    picture.putalpha(mask)
    return picture


def save(picture: Image.Image, path: Path) -> None:
    picture.save(path)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
