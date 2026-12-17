# Lumiluuk

A present for Luuk: a board with 48 LEDs in a 6×8 grid and two rotary buttons, driven by a Raspberry Pi Pico running MicroPython. It plays a custom MasterMind game and shows animations (rainbow, fire, …). More games may follow.

Domain vocabulary is in [GLOSSARY.md](GLOSSARY.md); design decisions are in [docs/adr/](docs/adr/).

## Hardware

| Part | Pico pins |
| --- | --- |
| WS2812 LED strip (serpentine grid) | GP15 (data) |
| Left dial (CLK / DT / SW) | GP2 / GP3 / GP4 |
| Right dial (CLK / DT / SW) | GP6 / GP7 / GP8 |

Full wiring: [diagram.json](diagram.json) (Wokwi).

## Power

The board runs from USB and 48 LEDs can draw about 2.9 A at full white, so brightness is capped by a configurable power budget (default: USB 2.0, 500 mA). See [ADR-0004](docs/adr/0004-led-power-budget.md).

## Conventions

No automated tests: each feature is verified by hand on a real board or in the simulator. Code should be plain, readable Python. See [AGENTS.md](AGENTS.md).

## Layout

- `apps/<name>/main.py`: a standalone app (`blinker`, `lightshow`, `arcade`).
- `lib/`: code shared by apps: `grid.py` maps (x, y) to strip index, `strip.py` lights the strip within the power budget, `dial.py` reads a dial, `colors.py` has the game colors, `animations/` has the reusable Animations, `games/` has the playable Games, `leds.py` drives the onboard LED.
- `scripts/deploy.py`: deploy or simulate an app.
- `firmware/`: MicroPython UF2 for the Pico, also used by the simulator.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+.

```
uv sync
```

## Usage

```
uv run poe deploy <app>   # copy lib/ and the app to a Pico over USB, then reset
uv run poe sim <app>      # run the app in the Wokwi simulator (nothing copied)
uv run poe lint           # ruff
```

Pass `--no-reset` to `deploy` to skip the reset. The simulator needs the Wokwi VS Code extension running (RFC2217 port 4000, see `wokwi.toml`).
