COLS = 6
ROWS = 8


def index(x, y):
    """Strip index for column x (0 = left), row y (0 = top).

    Columns run bottom-to-top when x is even, top-to-bottom when x is odd.
    """
    if not (0 <= x < COLS and 0 <= y < ROWS):
        raise ValueError("out of range")
    return x * ROWS + (ROWS - 1 - y if x % 2 == 0 else y)
