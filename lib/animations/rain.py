from random import choice, randint

from colors import OFF, scale
from grid import COLS, ROWS

ICE_BLUE = (120, 180, 255)
CYAN = (0, 200, 255)
VIOLET = (150, 60, 255)
MINT = (60, 255, 160)
PINK = (255, 80, 160)
DROP_COLORS = (ICE_BLUE, CYAN, VIOLET, MINT, PINK)
MIXED = 0
COLOR_MODE_COUNT = len(DROP_COLORS) + 1  # mixed, then each single color

# Drops move in 1/SUBSTEPS of a row so they can fall slower than one row per frame.
SUBSTEPS = 256
MIN_DROP_SPEED = 48
MAX_DROP_SPEED = 96
SPAWN_PERCENT_PER_DENSITY = 8
TRAIL_LEVEL = 150
SPLASH_LEVEL = 90


class Rain:
    """Drops falling from the top row, leaving a fading trail.

    density: 1 (drizzle) to 10 (downpour).
    color_mode: MIXED for random colors, or 1 and up for one color of DROP_COLORS.
    """

    frame_ms = 25

    def __init__(self, density=4, color_mode=MIXED):
        self.density = density
        self.color_mode = color_mode
        self._trail = [[OFF] * ROWS for _ in range(COLS)]
        self._drops = []  # each drop is [x, position in SUBSTEPS from the bottom, speed, color]

    def draw(self, strip):
        self._fade_trail()
        self._maybe_add_drop()
        self._move_drops()
        for x in range(COLS):
            for y in range(ROWS):
                strip.set(x, y, self._trail[x][y])

    def _fade_trail(self):
        for x in range(COLS):
            for y in range(ROWS):
                self._trail[x][y] = scale(self._trail[x][y], TRAIL_LEVEL)

    def _maybe_add_drop(self):
        if randint(0, 99) < self.density * SPAWN_PERCENT_PER_DENSITY:
            speed = randint(MIN_DROP_SPEED, MAX_DROP_SPEED)
            top = ROWS * SUBSTEPS - 1
            self._drops.append([randint(0, COLS - 1), top, speed, self._pick_color()])

    def _pick_color(self):
        if self.color_mode == MIXED:
            return choice(DROP_COLORS)
        return DROP_COLORS[self.color_mode - 1]

    def _move_drops(self):
        still_falling = []
        for drop in self._drops:
            x, position, speed, color = drop
            position -= speed
            if position < 0:
                self._splash(x, color)
                continue
            drop[1] = position
            self._trail[x][position // SUBSTEPS] = color
            still_falling.append(drop)
        self._drops = still_falling

    def _splash(self, x, color):
        for side in (x - 1, x + 1):
            if 0 <= side < COLS:
                self._trail[side][0] = scale(color, SPLASH_LEVEL)
