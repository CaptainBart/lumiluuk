from colors import FULL_LEVEL, OFF, RED, scale

CROSS_CELLS = (
    (0, 1),
    (5, 1),
    (1, 2),
    (4, 2),
    (2, 3),
    (3, 3),
    (2, 4),
    (3, 4),
    (1, 5),
    (4, 5),
    (0, 6),
    (5, 6),
)

MIN_PULSE_LEVEL = 64
MAX_PULSE_LEVEL = FULL_LEVEL
PULSE_STEP = 12


class RedCross:
    """A bold red X centered on the Grid that pulses to signal access denied."""

    frame_ms = 35

    def __init__(self):
        self.reset()

    def reset(self):
        self._level = MAX_PULSE_LEVEL
        self._direction = -1

    def draw(self, strip):
        strip.fill(OFF)
        color = scale(RED, self._level)
        for x, y in CROSS_CELLS:
            strip.set(x, y, color)
        self._advance_pulse()

    def _advance_pulse(self):
        self._level += self._direction * PULSE_STEP
        if self._level <= MIN_PULSE_LEVEL:
            self._level = MIN_PULSE_LEVEL
            self._direction = 1
        elif self._level >= MAX_PULSE_LEVEL:
            self._level = MAX_PULSE_LEVEL
            self._direction = -1
