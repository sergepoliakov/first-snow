"""Regenerate the principal meshes and the satin texture in a new directory."""

from pathlib import Path
import argparse
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        type=Path,
        help="New directory for glTF meshes, textures and intermediate arrays",
    )
    args = parser.parse_args()
    target = args.output.resolve()
    if target.exists():
        parser.error(
            f"Output already exists. Pick a new directory to keep existing files intact: {target}"
        )
    target.mkdir(parents=True)
    here = Path(__file__).resolve().parent
    for script in ("fir", "rig", "accent", "stellar", "silkworm"):
        print(f"Running {script}.py", flush=True)
        subprocess.run([sys.executable, str(here / (script + ".py"))], cwd=target, check=True)
    print(f"Saved the model in {target}")


if __name__ == "__main__":
    main()
