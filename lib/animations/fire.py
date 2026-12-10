from random import randint

from grid import COLS, ROWS

# How each flame palette orders the classic red, green, blue channels.
CHANNEL_ORDERS = (
    (0, 1, 2),  # classic fire
    (2, 1, 0),  # blue gas flame
    (1, 0, 2),  # green flame
)
PALETTE_COUNT = len(CHANNEL_ORDERS)

MAX_HEAT = 255
HEAT_SECTIONS = 3  # red, then yellow, then white
SECTION_STEPS = 64
MAX_SECTION_POSITION = HEAT_SECTIONS * SECTION_STEPS - 1
COLOR_STEPS_PER_SECTION_STEP = 4

BASE_COOLING = 120
COOLING_PER_HEIGHT = 12
BASE_SPARKING = 80
SPARKING_PER_HEIGHT = 20
SPARK_ROWS = 2
MIN_SPARK_HEAT = 160
SPARK_CHANCE_STEPS = 256


class Fire:
    """Flames rising from the bottom row.

    height: 1 (low embers) to 8 (flames reach the top).
    palette: index into CHANNEL_ORDERS.
    """

    frame_ms = 30

    def __init__(self, height=4, palette=0):
        self.height = height
        self.palette = palette
        self._heat = [[0] * ROWS for _ in range(COLS)]

    def draw(self, strip):
        for x in range(COLS):
            column = self._heat[x]
            self._cool(column)
            self._rise(column)
            self._spark(column)
            for y in range(ROWS):
                strip.set(x, y, self._color_of(column[y]))

    def _cool(self, column):
        cooling = BASE_COOLING - COOLING_PER_HEIGHT * self.height
        for y in range(ROWS):
            column[y] = max(0, column[y] - randint(0, cooling))

    def _rise(self, column):
        # Each cell takes its heat from the cells below it.
        for y in range(ROWS - 1, SPARK_ROWS - 1, -1):
            column[y] = (column[y - 1] + 2 * column[y - 2]) // 3

    def _spark(self, column):
        sparking = BASE_SPARKING + SPARKING_PER_HEIGHT * self.height
        if randint(0, SPARK_CHANCE_STEPS - 1) < sparking:
            y = randint(0, SPARK_ROWS - 1)
            column[y] = min(MAX_HEAT, column[y] + randint(MIN_SPARK_HEAT, MAX_HEAT))

    def _color_of(self, heat):
        red, green, blue = heat_to_color(heat)
        channels = (red, green, blue)
        order = CHANNEL_ORDERS[self.palette]
        return (channels[order[0]], channels[order[1]], channels[order[2]])


def heat_to_color(heat):
    position = heat * MAX_SECTION_POSITION // MAX_HEAT
    section, step = divmod(position, SECTION_STEPS)
    glow = step * COLOR_STEPS_PER_SECTION_STEP
    if section == 0:
        return (glow, 0, 0)
    if section == 1:
        return (255, glow, 0)
    return (255, 255, glow)
