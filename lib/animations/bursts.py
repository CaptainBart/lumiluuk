from random import choice, randint

from colors import HUE_STEPS, OFF, scale, wheel
from grid import CELL_COUNT, COLS, ROWS

NEON_COLORS = ((255, 0, 128), (0, 255, 220), (255, 220, 0), (130, 0, 255), (0, 255, 70))
WARM_COLORS = ((255, 30, 0), (255, 110, 0), (255, 210, 0), (255, 60, 120))
COOL_COLORS = ((0, 140, 255), (0, 255, 200), (120, 60, 255), (180, 230, 255))
COLOR_MODE_NAMES = ("rainbow", "neon", "warm", "cool")
COLOR_MODE_COUNT = len(COLOR_MODE_NAMES)

FLASH_COLOR = (255, 255, 255)
MAX_CHANNEL = 255
MAX_ACTIVE_BURSTS = 4
MAX_BURST_RADIUS = 5
FRAMES_PER_RING_STEP = 2
TRAIL_DECAY_LEVEL = 195
SPAWN_PERCENT_PER_RATE = 5
SPARKLE_PERCENT = 18


class Bursts:
    """Sparkling color bursts that expand outward and fade into glowing trails.

    rate: 1 (calm bursts) to 10 (rapid-fire fireworks).
    color_mode: index into COLOR_MODE_NAMES.
    """

    frame_ms = 35

    def __init__(self, rate=6, color_mode=0):
        self.rate = rate
        self.color_mode = color_mode
        self._canvas = [OFF] * CELL_COUNT
        self._bursts = []

    def draw(self, strip):
        self._fade_canvas()
        self._maybe_launch_burst()
        self._advance_bursts()
        for cell, color in enumerate(self._canvas):
            strip.set(cell % COLS, cell // COLS, color)

    def _fade_canvas(self):
        for cell in range(CELL_COUNT):
            self._canvas[cell] = scale(self._canvas[cell], TRAIL_DECAY_LEVEL)

    def _maybe_launch_burst(self):
        if len(self._bursts) >= MAX_ACTIVE_BURSTS:
            return
        should_launch = not self._bursts or randint(0, 99) < self.rate * SPAWN_PERCENT_PER_RATE
        if should_launch:
            center_x = randint(0, COLS - 1)
            center_y = randint(0, ROWS - 1)
            self._bursts.append(_Burst(center_x, center_y, self._pick_color()))

    def _advance_bursts(self):
        remaining = []
        for burst in self._bursts:
            self._paint_burst(burst)
            burst.advance()
            if not burst.is_done:
                remaining.append(burst)
        self._bursts = remaining

    def _paint_burst(self, burst):
        radius = burst.radius
        for x in range(COLS):
            for y in range(ROWS):
                if ring_distance(x, y, burst.x, burst.y) != radius:
                    continue
                color = FLASH_COLOR if radius == 0 else sparkle_color(burst.color)
                cell = y * COLS + x
                self._canvas[cell] = brighten(self._canvas[cell], color)

    def _pick_color(self):
        mode = COLOR_MODE_NAMES[self.color_mode]
        if mode == "rainbow":
            return wheel(randint(0, HUE_STEPS - 1))
        if mode == "neon":
            return choice(NEON_COLORS)
        if mode == "warm":
            return choice(WARM_COLORS)
        return choice(COOL_COLORS)


class _Burst:
    """One expanding firework ring centered on a Grid Cell."""

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self._tick = 0

    @property
    def radius(self):
        return self._tick // FRAMES_PER_RING_STEP

    @property
    def is_done(self):
        return self.radius > MAX_BURST_RADIUS

    def advance(self):
        self._tick += 1


def ring_distance(x, y, center_x, center_y):
    return max(abs(x - center_x), abs(y - center_y))


def sparkle_color(color):
    if randint(0, 99) < SPARKLE_PERCENT:
        return blend_with_white(color)
    return color


def blend_with_white(color):
    red, green, blue = color
    return (
        (red + MAX_CHANNEL) // 2,
        (green + MAX_CHANNEL) // 2,
        (blue + MAX_CHANNEL) // 2,
    )


def brighten(base, added):
    return (
        min(MAX_CHANNEL, base[0] + added[0]),
        min(MAX_CHANNEL, base[1] + added[1]),
        min(MAX_CHANNEL, base[2] + added[2]),
    )
