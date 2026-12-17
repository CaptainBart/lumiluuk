from colors import OFF
from font import character_cells

DIGIT_SHOW_MS = 650
DIGIT_GAP_MS = 200
LOOP_PAUSE_MS = 700


class ScoreDisplay:
    """Shows a non-negative integer score one digit at a time on the Grid."""

    def __init__(self, score, color):
        self._digits = str(max(0, score))
        self._color = color
        self._elapsed_ms = 0

    def advance(self, delta_ms):
        self._elapsed_ms += delta_ms

    def draw(self, strip):
        strip.fill(OFF)
        slot_ms = DIGIT_SHOW_MS + DIGIT_GAP_MS
        cycle_ms = len(self._digits) * slot_ms + LOOP_PAUSE_MS
        position = self._elapsed_ms % cycle_ms
        digit_index = position // slot_ms
        if digit_index >= len(self._digits):
            return
        if position % slot_ms < DIGIT_SHOW_MS:
            for x, y in character_cells(self._digits[digit_index]):
                strip.set(x, y, self._color)
