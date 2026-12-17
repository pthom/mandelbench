"""Copies the speed page's files from Dear ImGui Bundle into src/mandelbench/page/, at one commit of the bundle.

    python sync_page.py [BUNDLE_FOLDER] [COMMIT]
    BUNDLE_FOLDER: a clone of imgui_bundle (default: ../../imgui_bundle, beside _Explorables)
    COMMIT: the bundle's commit to copy from (default: HEAD)

The page is written in the bundle, where the playground runs it in a browser: never edit the copy. The commit it came
from goes to page/SYNCED_FROM.

The challenge files of the page's "Your turn" (Python, GPU, C++) also go to challenge/, at the repository's root: a
visitor clones and runs them there.
"""
import io
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).parent
PAGE = HERE / "src" / "mandelbench" / "page"
PAGE_IN_BUNDLE = "bindings/imgui_bundle/demos_python/playground/examples/explorables/mandelbench"
BROWSER_ONLY = {"manifest.json", "bench_kernel.wasm", "bench_kernel_standalone.wasm"}  # the playground's own files
CHALLENGE = HERE / "challenge"
# Also copied to challenge/
CHALLENGE_SCRIPTS = ["mandelbench_challenge.py", "mandelbench_challenge_gpu.py", "mandelbench_challenge.cpp"]


def git(bundle: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(bundle), *args], check=True, capture_output=True).stdout


def main() -> None:
    bundle = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / "imgui_bundle"
    commit = git(bundle, "rev-parse", sys.argv[2] if len(sys.argv) > 2 else "HEAD").decode().strip()
    archive = tarfile.open(fileobj=io.BytesIO(git(bundle, "archive", commit, PAGE_IN_BUNDLE)))
    shutil.rmtree(PAGE, ignore_errors=True)
    PAGE.mkdir(parents=True)
    for member in archive.getmembers():
        name = Path(member.name).name
        if member.isfile() and name not in BROWSER_ONLY:
            (PAGE / name).write_bytes(archive.extractfile(member).read())  # type: ignore[union-attr]
    (PAGE / "SYNCED_FROM").write_text(f"{commit}\n")
    CHALLENGE.mkdir(exist_ok=True)
    for name in CHALLENGE_SCRIPTS:
        shutil.copyfile(PAGE / name, CHALLENGE / name)
    on_remote = git(bundle, "branch", "-r", "--contains", commit).strip()
    print(f"Synced {len(list(PAGE.iterdir())) - 1} files from imgui_bundle {commit[:8]}")
    if not on_remote:
        print("Warning: that commit is on no remote branch: push the bundle before releasing.")


if __name__ == "__main__":
    main()
