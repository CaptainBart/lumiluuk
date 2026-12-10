# Wokwi Simulator is a first-class dev target

`diagram.json` and `wokwi.toml` describe the **Board** wiring and firmware so **Apps** can run in the **Simulator** (`deploy.py --sim`) without hardware. In simulation, `lib/` is mounted via `mpremote mount` instead of copied, so the app code is identical on both targets. We keep `diagram.json` in sync with the real wiring; if they diverge, the simulator stops being a trustworthy stand-in.
