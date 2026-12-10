"""Deploy an app to a Pico.

uv run scripts/deploy.py <app> [--no-reset]   copy lib/ and the app to a real Pico over USB
uv run scripts/deploy.py <app> --sim          run the app in the Wokwi simulator (nothing is copied)
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIM_PORT = "port:rfc2217://localhost:4000"  # rfc2217ServerPort in wokwi.toml


def mpremote(*args, connect="auto", check=True):
    subprocess.run(["mpremote", "connect", connect, *args], check=check, cwd=ROOT)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit("usage: deploy.py <app> [--no-reset] [--sim]")
    app = ROOT / "apps" / args[0]
    if not app.is_dir():
        apps = ", ".join(p.name for p in (ROOT / "apps").iterdir() if p.is_dir())
        sys.exit(f"unknown app '{args[0]}'. available: {apps}")

    if "--sim" in sys.argv:
        # mount makes lib/ importable by the app
        mpremote("mount", "lib", "run", f"apps/{app.name}/main.py", connect=SIM_PORT)
        return

    mpremote("fs", "mkdir", ":lib", check=False)  # fails harmlessly if it exists
    mpremote("fs", "cp", "-r", "lib/.", ":lib/")
    mpremote("fs", "cp", "-r", f"apps/{app.name}/.", ":")
    if "--no-reset" not in sys.argv:
        mpremote("reset")


if __name__ == "__main__":
    main()
