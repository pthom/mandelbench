"""mandelbench: the speed page of Dear ImGui Bundle, "How fast can Python and your computer be?", on the desktop.

The page's files are in page/, copied from the bundle (page/SYNCED_FROM tells its commit): this file only runs them.
"""
import ctypes
import json
import sys
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).parent
PAGE = HERE / "page"
DOCK_ICON = HERE / "assets" / "dock_icon.png"  # macOS: with the margin of Apple's grid (make_icon.py)
PYPI_URL = "https://pypi.org/pypi/mandelbench/json"  # its latest version: a newer one is told at the window's corner
INI_FILENAME = "mandelbench.ini"  # the settings, and the page's key for the shared runs, in the user's settings folder

sys.path.insert(0, str(PAGE))  # the page imports its modules by their names: speed_runs, speed_opengl...
import python_speed as speed  # noqa: E402
from imgui_bundle import ImVec2, hello_imgui, imgui, immapp, rich_md  # noqa: E402
from mandelbench.fit_window import fit_window  # noqa: E402


class NewerVersion:
    """The check for a newer mandelbench on PyPI, in the background. Silent when PyPI does not answer."""
    download: immapp.Download | None = None
    text = ""  # "mandelbench 0.2.0 is out: uvx mandelbench@latest", once known


def as_numbers(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split(".") if part.isdigit())


def follow_newer_version() -> None:
    if NewerVersion.download is None or not NewerVersion.download.done:
        return
    if not NewerVersion.download.error:
        try:
            latest = str(json.loads(NewerVersion.download.data)["info"]["version"])
            if as_numbers(latest) > as_numbers(version("mandelbench")):
                NewerVersion.text = f"mandelbench {latest} is out: uvx mandelbench@latest"
                print(NewerVersion.text, flush=True)
        except (ValueError, KeyError, TypeError):
            pass
    NewerVersion.download = None


def newer_version_note() -> None:
    """At the window's bottom right corner, above the page"""
    if not NewerVersion.text:
        return
    viewport = imgui.get_main_viewport()
    corner = ImVec2(viewport.work_pos.x + viewport.work_size.x, viewport.work_pos.y + viewport.work_size.y)
    imgui.set_next_window_pos(corner, imgui.Cond_.always, ImVec2(1.0, 1.0))
    flags = (imgui.WindowFlags_.no_decoration | imgui.WindowFlags_.always_auto_resize
             | imgui.WindowFlags_.no_focus_on_appearing | imgui.WindowFlags_.no_nav)
    imgui.begin("##newer version", None, flags)
    imgui.text(NewerVersion.text)
    imgui.end()


def gui() -> None:
    fit_window()  # a window bigger than the screen opens maximized
    if NewerVersion.download is None and not NewerVersion.text:
        NewerVersion.download = immapp.start_download(PYPI_URL)
    speed.gui()
    follow_newer_version()
    newer_version_note()


def set_macos_dock_icon() -> None:
    """macOS: the icon in the Dock and in Cmd-Tab. A window has no icon of its own there, so hello_imgui's icon.png
    shows nowhere: AppKit gets DOCK_ICON here, through the Objective-C runtime."""
    objc = ctypes.cdll.LoadLibrary("/usr/lib/libobjc.A.dylib")
    ctypes.cdll.LoadLibrary("/System/Library/Frameworks/AppKit.framework/AppKit")
    objc.objc_getClass.restype = objc.sel_registerName.restype = ctypes.c_void_p
    objc.objc_getClass.argtypes = objc.sel_registerName.argtypes = [ctypes.c_char_p]

    def send(receiver: int, selector: bytes, argument: int | bytes | None = None) -> int:
        argument_type = ctypes.c_char_p if isinstance(argument, bytes) else ctypes.c_void_p
        objc.objc_msgSend.restype = ctypes.c_void_p
        objc.objc_msgSend.argtypes = [ctypes.c_void_p, ctypes.c_void_p] + ([argument_type] if argument else [])
        arguments = [argument] if argument else []
        return objc.objc_msgSend(receiver, objc.sel_registerName(selector), *arguments)  # type: ignore[no-any-return]

    path = send(objc.objc_getClass(b"NSString"), b"stringWithUTF8String:", str(DOCK_ICON).encode())
    image = send(send(objc.objc_getClass(b"NSImage"), b"alloc"), b"initWithContentsOfFile:", path)
    application = send(objc.objc_getClass(b"NSApplication"), b"sharedApplication")
    if image:
        send(application, b"setApplicationIconImage:", image)


def main() -> None:
    """The page's own main() (page/python_speed.py: keep them alike at each sync), with mandelbench's settings
    folder and icons"""
    hello_imgui.add_assets_search_path(str(HERE / "assets"))  # its app_settings/icon.png: the window's icon
    params = hello_imgui.RunnerParams()
    params.callbacks.show_gui = gui
    params.callbacks.default_icon_font = hello_imgui.DefaultIconFont.font_awesome6  # the open book is not in version 4
    params.callbacks.setup_imgui_style = speed.tuned_theme
    if sys.platform == "darwin":
        params.callbacks.post_init = set_macos_dock_icon
    params.app_window_params.window_title = speed.TITLE
    params.app_window_params.window_geometry.size = (1600, 860)
    params.app_window_params.window_geometry.position_mode = hello_imgui.WindowPositionMode.monitor_center
    params.app_window_params.restore_previous_geometry = True  # the last size and place, in the ini
    params.ini_folder_type = hello_imgui.IniFolderType.app_user_config_folder  # never where the command was typed
    params.ini_filename = INI_FILENAME
    markdown = rich_md.MarkdownOptions()
    markdown.callbacks.on_wiki_link = speed.open_page_link  # [[numpy|NumPy]] opens a strategy's page, in place
    immapp.run(params, immapp.AddOnsParams(with_markdown=True, with_markdown_options=markdown, with_implot=True))


if __name__ == "__main__":
    main()
