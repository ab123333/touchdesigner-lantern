"""Rebuild the four portable world files without a Grape installation.

Bake in a separate directory so opening a .toe during a build cannot load half
of a new scene. Regenerate the Grape source caches only when the art changes.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUNDLE = ("Kingdom.site", "Region.npz", "World.clumps", "World.stands")


def run(tool, *args):
    subprocess.run([sys.executable, "-u", str(HERE / tool), *map(str, args)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for the rebuilt Court files")
    parser.add_argument("--data", type=Path, default=HERE / "data")
    parser.add_argument("--haven", type=Path, default=ROOT / "unreal" / "haven")
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists():
        parser.error(f"Choose a new directory. Already present: {out}")
    if not (args.haven / "gothic_statue" / "gothic_statue.gltf").exists():
        parser.error("Prepare the original glTF inputs with unreal/prepare.py first")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cairn-", dir=out.parent) as work:
        scratch = Path(work)
        for file in args.data.iterdir():
            if file.is_file() and file.suffix in (".npz", ".json"):
                shutil.copyfile(file, scratch / file.name)
        run("stands.py", scratch)
        run("heathers.py", scratch)
        run("build.py", scratch / "Kingdom.site", "--grape", scratch / "grape.npz",
            "--haven", args.haven.resolve(), "--coast")
        run("specimens.py", scratch, "--soil")
        run("crossings.py", scratch, "--hz", 30)
        out.mkdir()
        for name in BUNDLE:
            (scratch / name).replace(out / name)
        # Keep statistics and colliders separate from the portable game.
        (out / "reports").mkdir()
        for name in ("World.json", "Grass.json", "Recruitment.json", "Wilds.npz"):
            (scratch / name).replace(out / "reports" / name)
    print("Verified scene files in", out)


if __name__ == "__main__":
    main()
