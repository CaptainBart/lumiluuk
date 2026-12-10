# Standalone Apps share code through lib/

Each **App** under `apps/` is a standalone program with its own `main.py`. Shared code lives in `lib/`, which deploy copies to `:lib` on the Pico, so apps import it by bare module name (`from leds import Led`). We chose this over duplicating code per app or a package layout to keep the device filesystem flat and imports simple. Consequence: a deploy replaces the app at the device root, so one **Board** runs one **App** at a time.
