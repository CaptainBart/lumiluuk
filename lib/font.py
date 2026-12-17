from grid import COLS, ROWS

CHARACTER_WIDTH = 4
CHARACTER_HEIGHT = 6
CHARACTER_ORIGIN_X = (COLS - CHARACTER_WIDTH) // 2
CHARACTER_ORIGIN_Y = (ROWS - CHARACTER_HEIGHT) // 2

# 4x6 bitmaps ordered top row to bottom row, centered on the 6x8 Grid.
CHARACTER_PATTERNS = {
    "I": (
        ".##.",
        "..#.",
        "..#.",
        "..#.",
        "..#.",
        ".##.",
    ),
    "K": (
        "#..#",
        "#.#.",
        "##..",
        "##..",
        "#.#.",
        "#..#",
    ),
    "L": (
        "#...",
        "#...",
        "#...",
        "#...",
        "#...",
        "####",
    ),
    "M": (
        "#..#",
        "####",
        "####",
        "#..#",
        "#..#",
        "#..#",
    ),
    "U": (
        "#..#",
        "#..#",
        "#..#",
        "#..#",
        "#..#",
        ".##.",
    ),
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


def character_cells(character):
    """The (x, y) Cells that light up when showing a character centered on the Grid."""
    pattern = CHARACTER_PATTERNS[character]
    for row_index, row in enumerate(pattern):
        y = CHARACTER_ORIGIN_Y + CHARACTER_HEIGHT - 1 - row_index
        for column_index, pixel in enumerate(row):
            if pixel == "#":
                yield CHARACTER_ORIGIN_X + column_index, y
