from colors import OFF, RED, YELLOW, scale
from grid import COLS, ROWS

FRAME_MS = 40
BOARD_ROWS = ROWS - 1
CURSOR_ROW = ROWS - 1
WIN_LENGTH = 4

DROP_STEP_MS = 55
FULL_COLUMN_BLINK_MS = 360
BLINK_PHASE_MS = 120
WIN_BLINK_MS = 220
DRAW_BLINK_MS = 350

EMPTY = 0
PLAYER_ONE = 1
PLAYER_TWO = 2
PLAYER_COLORS = {PLAYER_ONE: RED, PLAYER_TWO: YELLOW}
DIM_LEVEL = 70
FULL_WARNING_COLOR = (255, 255, 255)

LINE_DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1))

PREVIEW_DISCS = (
    (1, 0, PLAYER_ONE), (2, 0, PLAYER_TWO), (3, 0, PLAYER_TWO), (4, 0, PLAYER_ONE),
    (2, 1, PLAYER_ONE), (3, 1, PLAYER_ONE), (4, 1, PLAYER_TWO),
    (3, 2, PLAYER_ONE), (4, 2, PLAYER_TWO),
    (4, 3, PLAYER_ONE),
)
PREVIEW_WINNING_LINE = ((1, 0), (2, 1), (3, 2), (4, 3))
PREVIEW_BLINK_TICKS = 8


class FourInARow:
    """Two-player Four-in-a-Row on the bottom 6x7 Grid, with the top row as cursor.

    Player 1 (Red) uses the left Dial; Player 2 (Yellow) uses the right Dial.
    """

    name = "Four in a Row"
    frame_ms = FRAME_MS

    def __init__(self):
        self.is_over = False
        self.reset()

    def reset(self):
        self._board = [[EMPTY] * BOARD_ROWS for _ in range(COLS)]
        self._player = PLAYER_ONE
        self._cursor_x = COLS // 2
        self._dropping = None
        self._drop_timer_ms = 0
        self._warning_timer_ms = 0
        self._winning_cells = []
        self._is_draw = False
        self._end_timer_ms = 0
        self.is_over = False

    def update(self, left_clicks, left_pressed, right_clicks, right_pressed):
        if self.is_over:
            self._end_timer_ms += FRAME_MS
            return

        if self._warning_timer_ms > 0:
            self._warning_timer_ms = max(0, self._warning_timer_ms - FRAME_MS)

        if self._dropping is not None:
            self._advance_drop()
            return

        clicks, pressed = self._active_player_input(
            left_clicks, left_pressed, right_clicks, right_pressed
        )
        if clicks:
            self._cursor_x = min(max(self._cursor_x + clicks, 0), COLS - 1)
        if pressed:
            self._try_drop_disc()

    def draw(self, strip):
        strip.fill(OFF)
        if self._is_draw:
            self._draw_stalemate(strip)
            return

        self._draw_board(strip)
        if self._dropping is not None:
            col, row, _target = self._dropping
            strip.set(col, row, PLAYER_COLORS[self._player])
        elif not self.is_over:
            self._draw_cursor(strip)

    def draw_preview(self, strip, tick):
        strip.fill(OFF)
        highlight = (tick // PREVIEW_BLINK_TICKS) % 2 == 0
        for x, y, player in PREVIEW_DISCS:
            color = PLAYER_COLORS[player]
            if (x, y) in PREVIEW_WINNING_LINE and not highlight:
                color = scale(color, DIM_LEVEL)
            strip.set(x, y, color)

    def _active_player_input(self, left_clicks, left_pressed, right_clicks, right_pressed):
        if self._player == PLAYER_ONE:
            return left_clicks, left_pressed
        return right_clicks, right_pressed

    def _try_drop_disc(self):
        target_row = self._lowest_empty_row(self._cursor_x)
        if target_row is None:
            self._warning_timer_ms = FULL_COLUMN_BLINK_MS
            return
        self._dropping = [self._cursor_x, CURSOR_ROW, target_row]
        self._drop_timer_ms = 0

    def _lowest_empty_row(self, col):
        for row in range(BOARD_ROWS):
            if self._board[col][row] == EMPTY:
                return row
        return None

    def _advance_drop(self):
        self._drop_timer_ms += FRAME_MS
        if self._drop_timer_ms < DROP_STEP_MS:
            return
        self._drop_timer_ms = 0
        col, row, target_row = self._dropping
        if row > target_row:
            self._dropping[1] = row - 1
            return

        self._board[col][target_row] = self._player
        self._dropping = None
        self._check_after_landing(col, target_row)

    def _check_after_landing(self, col, row):
        winning_line = self._find_winning_line(col, row)
        if winning_line:
            self._winning_cells = winning_line
            self.is_over = True
            return
        if self._board_is_full():
            self._is_draw = True
            self.is_over = True
            return
        self._player = PLAYER_TWO if self._player == PLAYER_ONE else PLAYER_ONE

    def _find_winning_line(self, col, row):
        player = self._board[col][row]
        for dx, dy in LINE_DIRECTIONS:
            cells = [(col, row)]
            cells.extend(self._scan_direction(col, row, dx, dy, player))
            cells.extend(self._scan_direction(col, row, -dx, -dy, player))
            if len(cells) >= WIN_LENGTH:
                return cells
        return []

    def _scan_direction(self, col, row, dx, dy, player):
        matched = []
        x = col + dx
        y = row + dy
        while 0 <= x < COLS and 0 <= y < BOARD_ROWS and self._board[x][y] == player:
            matched.append((x, y))
            x += dx
            y += dy
        return matched

    def _board_is_full(self):
        return all(self._board[col][BOARD_ROWS - 1] != EMPTY for col in range(COLS))

    def _draw_board(self, strip):
        blink_on = (self._end_timer_ms // WIN_BLINK_MS) % 2 == 0
        for x in range(COLS):
            for y in range(BOARD_ROWS):
                owner = self._board[x][y]
                if owner == EMPTY:
                    continue
                color = PLAYER_COLORS[owner]
                if self._winning_cells:
                    if (x, y) in self._winning_cells:
                        color = color if blink_on else OFF
                    else:
                        color = scale(color, DIM_LEVEL)
                strip.set(x, y, color)

    def _draw_cursor(self, strip):
        if self._warning_timer_ms > 0 and (self._warning_timer_ms // BLINK_PHASE_MS) % 2 == 0:
            strip.set(self._cursor_x, CURSOR_ROW, FULL_WARNING_COLOR)
        else:
            strip.set(self._cursor_x, CURSOR_ROW, PLAYER_COLORS[self._player])

    def _draw_stalemate(self, strip):
        phase = (self._end_timer_ms // DRAW_BLINK_MS) % 2
        for x in range(COLS):
            for y in range(ROWS):
                color = RED if (x + y + phase) % 2 == 0 else YELLOW
                strip.set(x, y, color)
