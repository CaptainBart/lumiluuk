from colors import FULL_LEVEL, OFF, scale
from grid import CELL_COUNT, index
from machine import Pin
from neopixel import NeoPixel

STRIP_PIN = 15

# Power budget in mA for the whole Board, see docs/adr/0004-led-power-budget.md.
USB2_BUDGET_MA = 500
USB3_BUDGET_MA = 900
POWERBANK_BUDGET_MA = 1500
POWER_BUDGET_MA = USB2_BUDGET_MA

PICO_MA = 30
IDLE_MA_PER_CELL = 1
MA_PER_FULL_CHANNEL = 20  # one of red, green or blue at 255
FULL_CHANNEL = 255
CELL_BUDGET_MA = POWER_BUDGET_MA - PICO_MA - IDLE_MA_PER_CELL * CELL_COUNT
CHANNEL_SUM_LIMIT = CELL_BUDGET_MA * FULL_CHANNEL // MA_PER_FULL_CHANNEL

# Full range is too bright and too hungry for this Board, so never go above this level.
MAX_LEVEL = 116


class Strip:
    """The WS2812 strip, addressed by Grid position. Call show() to light it."""

    def __init__(self, pin=STRIP_PIN):
        self._pixels = NeoPixel(Pin(pin), CELL_COUNT)
        self._cells = [OFF] * CELL_COUNT

    def set(self, x, y, color):
        self._cells[index(x, y)] = color

    def fill(self, color):
        for cell in range(CELL_COUNT):
            self._cells[cell] = color

    def show(self):
        level = level_within_power_budget(self._cells)
        for cell, color in enumerate(self._cells):
            self._pixels[cell] = scale(color, level)
        self._pixels.write()

    def clear(self):
        self._pixels.fill(OFF)
        self._pixels.write()


def level_within_power_budget(cells):
    """The brightest level (up to MAX_LEVEL) at which these cells stay within the budget."""
    channel_sum = sum(red + green + blue for red, green, blue in cells)
    if channel_sum * MAX_LEVEL <= CHANNEL_SUM_LIMIT * FULL_LEVEL:
        return MAX_LEVEL
    return CHANNEL_SUM_LIMIT * FULL_LEVEL // channel_sum
