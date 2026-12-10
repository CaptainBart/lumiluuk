from math import cos, pi

from colors import FULL_LEVEL, scale, wheel
from grid import COLS, ROWS

EMBER = (255, 40, 0)
OCEAN = (0, 120, 255)
VIOLET = (160, 40, 255)
MINT = (0, 255, 140)
WARM_WHITE = (255, 150, 60)
BREATH_COLORS = (EMBER, OCEAN, VIOLET, MINT, WARM_WHITE)
RAINBOW = len(BREATH_COLORS)
COLOR_MODE_COUNT = len(BREATH_COLORS) + 1  # each single color, then rainbow

PHASE_STEPS = 65536
# A speed of 1 is one breath every 8 seconds at 20 ms per frame.
PHASE_PER_SPEED_STEP = 164
# Each row lags a bit behind the one below, so every breath rises from the bottom.
ROW_LAG = 1500
MIN_LEVEL = 6
HUE_STEP_PER_BREATH = 40


class Breath:
    """The whole Grid slowly brightens and dims, like breathing.

    speed: 1 (slow) to 10 (fast).
    color_mode: index into BREATH_COLORS, or RAINBOW to take a new hue every breath.
    """

    frame_ms = 20

    def __init__(self, speed=2, color_mode=0):
        self.speed = speed
        self.color_mode = color_mode
        self._phase = 0
        self._hue = 0

    def draw(self, strip):
        color = self._current_color()
        for y in range(ROWS):
            shade = scale(color, level_at(self._phase - y * ROW_LAG))
            for x in range(COLS):
                strip.set(x, y, shade)
        self._advance()

    def _current_color(self):
        if self.color_mode == RAINBOW:
            return wheel(self._hue)
        return BREATH_COLORS[self.color_mode]

    def _advance(self):
        self._phase += self.speed * PHASE_PER_SPEED_STEP
        if self._phase >= PHASE_STEPS:
            self._phase -= PHASE_STEPS
            self._hue += HUE_STEP_PER_BREATH


def level_at(phase):
    wave = (1 - cos(2 * pi * (phase % PHASE_STEPS) / PHASE_STEPS)) / 2
    # Squaring the wave makes the dim end look smoother to the eye.
    return MIN_LEVEL + int((FULL_LEVEL - 1 - MIN_LEVEL) * wave * wave)
