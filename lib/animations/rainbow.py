from colors import HUE_STEPS, wheel
from grid import COLS, ROWS


class Rainbow:
    """Diagonal bands of color that drift across the Grid.

    speed: hue steps per frame; negative runs the other way.
    spread: hue steps between neighbouring diagonals; 0 shows one color on the whole Grid.
    """

    frame_ms = 15

    def __init__(self, speed=6, spread=20):
        self.speed = speed
        self.spread = spread
        self._offset = 0

    def draw(self, strip):
        for x in range(COLS):
            for y in range(ROWS):
                strip.set(x, y, self.color_at(x, y))
        self.advance()

    def color_at(self, x, y):
        return wheel((x + y) * self.spread - self._offset)

    def advance(self):
        self._offset = (self._offset + self.speed) % HUE_STEPS
