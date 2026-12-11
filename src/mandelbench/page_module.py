"""The page's main module, page/mandelbench.py, loaded from its file under another name: its own name is the
package's, so `import mandelbench` would give this package"""
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

PAGE = Path(__file__).parent / "page"
MODULE_NAME = "mandelbench_page"


def load_page() -> ModuleType:
    """The page's module, loaded once. Its folder goes on sys.path: the page imports its modules by their names
    (bench_runs, bench_opengl...)."""
    if MODULE_NAME in sys.modules:
        return sys.modules[MODULE_NAME]
    sys.path.insert(0, str(PAGE))
    spec = importlib.util.spec_from_file_location(MODULE_NAME, PAGE / "mandelbench.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[MODULE_NAME] = module  # before it runs: its dataclasses look their module up there
    spec.loader.exec_module(module)
    return module
