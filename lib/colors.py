OFF = (0, 0, 0)

# The MasterMind colors, at full range. The Strip applies the power budget.
RED = (255, 0, 0)
ORANGE = (255, 55, 0)
YELLOW = (255, 188, 0)
GREEN = (0, 222, 22)
BLUE = (0, 71, 255)
BROWN = (84, 20, 2)
GAME_COLORS = (RED, ORANGE, YELLOW, GREEN, BLUE, BROWN)

HUE_STEPS = 256
FULL_LEVEL = 256


def scale(color, level):
    """Dim a color; level 0 is dark, FULL_LEVEL keeps it as it is."""
    red, green, blue = color
    return (red * level // FULL_LEVEL, green * level // FULL_LEVEL, blue * level // FULL_LEVEL)


def wheel(hue):
    """Fully saturated color for a hue, going red, green, blue and back to red."""
    hue %= HUE_STEPS
    third, rising = divmod(hue * 3, HUE_STEPS)
    falling = HUE_STEPS - 1 - rising
    if third == 0:
        return (falling, rising, 0)
    if third == 1:
        return (0, falling, rising)
    return (rising, 0, falling)
