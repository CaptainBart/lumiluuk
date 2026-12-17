from colors import OFF
from grid import COLS, ROWS

DIGIT_WIDTH = 4
DIGIT_HEIGHT = 6
DIGIT_ORIGIN_X = (COLS - DIGIT_WIDTH) // 2
DIGIT_ORIGIN_Y = (ROWS - DIGIT_HEIGHT) // 2

DIGIT_SHOW_MS = 650
DIGIT_GAP_MS = 200
LOOP_PAUSE_MS = 700

# 4x6 bitmaps ordered top row to bottom row, centered on the 6x8 Grid.
DIGIT_PATTERNS = {
    "0": (
        ".##.",
        "#..#",
        "#..#",
        "#..#",
        "#..#",
        ".##.",
    ),
    "1": (
        "..#.",
        ".##.",
        "..#.",
        "..#.",
        "..#.",
        ".###",
    ),
    "2": (
        ".##.",
        "#..#",
        "..#.",
        ".#..",
        "#...",
        "####",
    ),
    "3": (
        "###.",
        "...#",
        ".##.",
        "...#",
        "...#",
        "###.",
    ),
    "4": (
        "#..#",
        "#..#",
        "####",
        "...#",
        "...#",
        "...#",
    ),
    "5": (
        "####",
        "#...",
        "###.",
        "...#",
        "...#",
        "###.",
    ),
    "6": (
        ".##.",
        "#...",
        "###.",
        "#..#",
        "#..#",
        ".##.",
    ),
    "7": (
        "####",
        "...#",
        "..#.",
        ".#..",
        ".#..",
        ".#..",
    ),
    "8": (
        ".##.",
        "#..#",
        ".##.",
        "#..#",
        "#..#",
        ".##.",
    ),
    "9": (
        ".##.",
        "#..#",
        ".###",
        "...#",
        "...#",
        ".##.",
    ),
}


def draw_digit(strip, digit, color):
    """Draw a single character ('0'-'9') centered on the 6x8 Grid."""
    strip.fill(OFF)
    pattern = DIGIT_PATTERNS[digit]
    for row_index, row in enumerate(pattern):
        y = DIGIT_ORIGIN_Y + DIGIT_HEIGHT - 1 - row_index
        for col_index, cell in enumerate(row):
            if cell == "#":
                strip.set(DIGIT_ORIGIN_X + col_index, y, color)


class ScoreDisplay:
    """Shows a non-negative integer score one digit at a time on the Grid."""

    def __init__(self, score, color):
        self._digits = str(max(0, score))
        self._color = color
        self._elapsed_ms = 0

    def advance(self, delta_ms):
        self._elapsed_ms += delta_ms

    def draw(self, strip):
        slot_ms = DIGIT_SHOW_MS + DIGIT_GAP_MS
        cycle_ms = len(self._digits) * slot_ms + LOOP_PAUSE_MS
        position = self._elapsed_ms % cycle_ms
        digit_index = position // slot_ms
        if digit_index >= len(self._digits):
            strip.fill(OFF)
            return
        if position % slot_ms < DIGIT_SHOW_MS:
            draw_digit(strip, self._digits[digit_index], self._color)
        else:
            strip.fill(OFF)
