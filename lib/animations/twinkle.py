from random import choice, randint

from colors import FULL_LEVEL, HUE_STEPS, OFF, scale, wheel
from grid import CELL_COUNT, COLS

CANDY = ((255, 60, 150), (0, 220, 255), (255, 220, 0), (120, 255, 0))
ICE = ((120, 180, 255), (60, 120, 255), (200, 230, 255))
WARM = ((255, 150, 60),)
PALETTE_NAMES = ("candy", "rainbow", "warm", "ice")
PALETTE_COUNT = len(PALETTE_NAMES)

MAX_LEVEL = FULL_LEVEL - 1
FADE_IN_PER_FRAME = 24
FADE_OUT_PER_FRAME = 6
SPAWN_PERCENT_PER_DENSITY = 6
DENSITY_PER_EXTRA_SPAWN_TRY = 4


class Twinkle:
    """Stars that fade in and slowly out at random Cells.

    density: 1 (a few stars) to 10 (a sky full of them).
    palette: index into PALETTE_NAMES.
    """

    frame_ms = 25

    def __init__(self, density=4, palette=0):
        self.density = density
        self.palette = palette
        self._levels = [0] * CELL_COUNT
        self._is_rising = [False] * CELL_COUNT
        self._colors = [OFF] * CELL_COUNT

    def draw(self, strip):
        self._light_new_stars()
        for cell in range(CELL_COUNT):
            self._fade(cell)
            level = self._levels[cell]
            # Squaring the level makes the fade look even to the eye.
            star_color = scale(self._colors[cell], level * level // FULL_LEVEL)
            strip.set(cell % COLS, cell // COLS, star_color)

    def _light_new_stars(self):
        for _ in range(1 + self.density // DENSITY_PER_EXTRA_SPAWN_TRY):
            if randint(0, 99) < self.density * SPAWN_PERCENT_PER_DENSITY:
                cell = randint(0, CELL_COUNT - 1)
                if self._levels[cell] == 0:
                    self._is_rising[cell] = True
                    self._colors[cell] = self._pick_color()

    def _fade(self, cell):
        if self._is_rising[cell]:
            self._levels[cell] += FADE_IN_PER_FRAME
            if self._levels[cell] >= MAX_LEVEL:
                self._levels[cell] = MAX_LEVEL
                self._is_rising[cell] = False
        else:
            self._levels[cell] = max(0, self._levels[cell] - FADE_OUT_PER_FRAME)

    def _pick_color(self):
        name = PALETTE_NAMES[self.palette]
        if name == "rainbow":
            return wheel(randint(0, HUE_STEPS - 1))
        if name == "candy":
            return choice(CANDY)
        if name == "warm":
            return choice(WARM)
        return choice(ICE)
