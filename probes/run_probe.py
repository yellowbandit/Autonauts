"""Single entry point for every throwaway probe in `probes/`.

    python -m probes.run_probe                 # list
    python -m probes.run_probe act1            # runs probes/probe_act1.py
    python -m probes.run_probe probe_act1      # same thing

Probes are archaeology, not product code. `bot/` is the product code.
The runner puts the repo root on sys.path so `import bot.*` works from any probe.
"""

import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv):
    if len(argv) < 2:
        names = sorted(p.stem for p in (ROOT / "probes").glob("*.py") if p.stem != "run_probe")
        print(f"{len(names)} probes in probes/:")
        for n in names:
            print(" ", n)
        return 1

    name = argv[1]
    stem = name if name.startswith("probe_") else "probe_" + name
    path = ROOT / "probes" / (stem if stem.endswith(".py") else stem + ".py")
    if not path.exists():
        print(f"no such probe: {path.name}")
        return 2

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    sys.argv = [str(path)] + argv[2:]
    runpy.run_path(str(path), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
