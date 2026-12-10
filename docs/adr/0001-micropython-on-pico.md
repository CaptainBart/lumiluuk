# MicroPython on the Pico, managed with uv and poe

The **Board** runs MicroPython on a Raspberry Pi Pico, with `uv` for the dev environment, `mpremote` for deploying and `poethepoet` for tasks. We chose it over C/C++ or CircuitPython for fast iteration (no compile or flash step per change) and because Wokwi can simulate the same firmware. The cost is less performance and a runtime that only loosely matches the CPython stubs used for linting.
