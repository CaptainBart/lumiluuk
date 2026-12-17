from random import randint

from colors import BLUE, GREEN, OFF, RED, YELLOW, scale
from grid import COLS, ROWS

from games.score_display import ScoreDisplay

FRAME_MS = 40
INITIAL_FALL_MS = 560
FALL_SPEEDUP_PER_LEVEL_MS = 45
MIN_FALL_MS = 200

CASCADE_STEP_MS = 100
CLEAR_FLASH_MS = 240
LEVEL_CLEAR_MS = 1000
GAME_OVER_FLASH_MS = 900
FLASH_BLINK_MS = 150

VIRUS_PULSE_STEP_MS = 280
VIRUS_DIM_LEVEL = 85

PILL_COLORS = (RED, BLUE, YELLOW)
FLASH_COLOR = (255, 255, 255)
MATCH_LENGTH = 4

SPAWN_X = 2
SPAWN_Y = ROWS - 1

INITIAL_VIRUSES = 3
VIRUSES_PER_LEVEL = 2
MAX_VIRUSES = 18
MAX_VIRUS_ROW = 4

VIRUS = "virus"
PILL = "pill"

STATE_FALLING = "falling"
STATE_CLEARING = "clearing"
STATE_CASCADING = "cascading"
STATE_LEVEL_CLEAR = "level_clear"

PREVIEW_VIRUSES = ((1, 0, 0), (4, 1, 1), (2, 2, 2))
PREVIEW_STEP_TICKS = 6


class PillPop:
    """Dr. Mario-style pill matching on the 6x8 Grid.

    Left Dial: turn to move, press to hard-drop.
    Right Dial: turn or press to rotate.
    """

    name = "Pill Pop"
    frame_ms = FRAME_MS

    def __init__(self):
        self.is_over = False
        self.reset()

    def reset(self):
        self._level = 1
        self._viruses_cleared = 0
        self._next_pair_id = 1
        self._tick_ms = 0
        self._end_timer_ms = 0
        self._score_display = None
        self.is_over = False
        self._start_level()

    def update(self, left_clicks, left_pressed, right_clicks, right_pressed):
        self._tick_ms += FRAME_MS
        if self.is_over:
            self._advance_end_screen()
            return

        if self._state == STATE_LEVEL_CLEAR:
            self._advance_level_clear()
        elif self._state == STATE_CLEARING:
            self._advance_clearing()
        elif self._state == STATE_CASCADING:
            self._advance_cascading()
        else:
            self._update_falling_pill(left_clicks, left_pressed, right_clicks, right_pressed)

    def draw(self, strip):
        if self.is_over:
            self._draw_end_screen(strip)
            return

        if self._state == STATE_LEVEL_CLEAR:
            blink = (self._state_timer_ms // FLASH_BLINK_MS) % 2 == 0
            strip.fill(GREEN if blink else OFF)
            return

        strip.fill(OFF)
        self._draw_board(strip)
        if self._state == STATE_FALLING and self._pill is not None:
            for x, y, color_index in self._pill_cells():
                strip.set(x, y, PILL_COLORS[color_index])

    def draw_preview(self, strip, tick):
        strip.fill(OFF)
        pulse_bright = (tick // PREVIEW_STEP_TICKS) % 2 == 0
        for x, y, color_index in PREVIEW_VIRUSES:
            color = PILL_COLORS[color_index]
            strip.set(x, y, color if pulse_bright else scale(color, VIRUS_DIM_LEVEL))

        pill_y = ROWS - 1 - ((tick // PREVIEW_STEP_TICKS) % 4)
        strip.set(2, pill_y, RED)
        strip.set(3, pill_y, YELLOW)

    def _start_level(self):
        self._board = [[None] * ROWS for _ in range(COLS)]
        self._matches = []
        self._pill = None
        self._state = STATE_FALLING
        self._state_timer_ms = 0
        self._fall_timer_ms = 0
        virus_count = min(MAX_VIRUSES, INITIAL_VIRUSES + (self._level - 1) * VIRUSES_PER_LEVEL)
        self._place_viruses(virus_count)
        self._spawn_pill()

    def _place_viruses(self, count):
        placed = 0
        attempts = 0
        while placed < count and attempts < count * 20:
            attempts += 1
            x = randint(0, COLS - 1)
            y = randint(0, MAX_VIRUS_ROW)
            if self._board[x][y] is not None:
                continue
            color_index = randint(0, len(PILL_COLORS) - 1)
            self._board[x][y] = (VIRUS, color_index, 0)
            if self._find_matches():
                self._board[x][y] = None
            else:
                placed += 1

    def _spawn_pill(self):
        spawn_blocked = (
            self._board[SPAWN_X][SPAWN_Y] is not None
            or self._board[SPAWN_X + 1][SPAWN_Y] is not None
        )
        if spawn_blocked:
            self._finish_game()
            return
        colors = [randint(0, len(PILL_COLORS) - 1), randint(0, len(PILL_COLORS) - 1)]
        self._pill = {
            "x": SPAWN_X,
            "y": SPAWN_Y,
            "horizontal": True,
            "colors": colors,
        }
        self._fall_timer_ms = 0
        self._state = STATE_FALLING

    def _fall_interval_ms(self):
        return max(MIN_FALL_MS, INITIAL_FALL_MS - (self._level - 1) * FALL_SPEEDUP_PER_LEVEL_MS)

    def _update_falling_pill(self, left_clicks, left_pressed, right_clicks, right_pressed):
        if left_clicks:
            self._shift_pill(left_clicks)
        if right_clicks:
            self._rotate_pill(clockwise=right_clicks > 0)
        elif right_pressed:
            self._rotate_pill(clockwise=True)

        if left_pressed:
            self._hard_drop_pill()
            return

        self._fall_timer_ms += FRAME_MS
        if self._fall_timer_ms >= self._fall_interval_ms():
            self._fall_timer_ms = 0
            if not self._try_move_pill(0, -1):
                self._lock_pill()

    def _shift_pill(self, clicks):
        step = 1 if clicks > 0 else -1
        for _ in range(abs(clicks)):
            if not self._try_move_pill(step, 0):
                break

    def _try_move_pill(self, dx, dy):
        new_x = self._pill["x"] + dx
        new_y = self._pill["y"] + dy
        if not self._fits(new_x, new_y, self._pill["horizontal"]):
            return False
        self._pill["x"] = new_x
        self._pill["y"] = new_y
        return True

    def _rotate_pill(self, clockwise):
        x = self._pill["x"]
        y = self._pill["y"]
        c0, c1 = self._pill["colors"]
        if self._pill["horizontal"]:
            new_colors = [c1, c0] if clockwise else [c0, c1]
            for kick_y in (0, -1):
                if self._fits(x, y + kick_y, False):
                    self._pill["y"] = y + kick_y
                    self._pill["horizontal"] = False
                    self._pill["colors"] = new_colors
                    return
        else:
            new_colors = [c0, c1] if clockwise else [c1, c0]
            for kick_x in (0, -1):
                if self._fits(x + kick_x, y, True):
                    self._pill["x"] = x + kick_x
                    self._pill["horizontal"] = True
                    self._pill["colors"] = new_colors
                    return

    def _hard_drop_pill(self):
        while self._try_move_pill(0, -1):
            pass
        self._lock_pill()

    def _lock_pill(self):
        pair_id = self._next_pair_id
        self._next_pair_id += 1
        for x, y, color_index in self._pill_cells():
            self._board[x][y] = (PILL, color_index, pair_id)
        self._pill = None
        self._check_matches_or_continue()

    def _check_matches_or_continue(self):
        matches = self._find_matches()
        if matches:
            self._matches = matches
            self._state = STATE_CLEARING
            self._state_timer_ms = 0
        elif not self._has_viruses():
            self._state = STATE_LEVEL_CLEAR
            self._state_timer_ms = 0
        else:
            self._spawn_pill()

    def _advance_clearing(self):
        self._state_timer_ms += FRAME_MS
        if self._state_timer_ms < CLEAR_FLASH_MS:
            return
        for x, y in self._matches:
            cell = self._board[x][y]
            if cell is not None and cell[0] == VIRUS:
                self._viruses_cleared += 1
            self._board[x][y] = None
        self._matches = []
        self._state = STATE_CASCADING
        self._state_timer_ms = 0

    def _advance_cascading(self):
        self._state_timer_ms += FRAME_MS
        if self._state_timer_ms < CASCADE_STEP_MS:
            return
        self._state_timer_ms = 0
        if not self._drop_unsupported_pills():
            self._check_matches_or_continue()

    def _advance_level_clear(self):
        self._state_timer_ms += FRAME_MS
        if self._state_timer_ms >= LEVEL_CLEAR_MS:
            self._level += 1
            self._start_level()

    def _drop_unsupported_pills(self):
        moved = False
        for y in range(1, ROWS):
            x = 0
            while x < COLS:
                cell = self._board[x][y]
                if cell is None or cell[0] != PILL:
                    x += 1
                    continue
                if self._has_right_partner(x, y, cell[2]):
                    if self._board[x][y - 1] is None and self._board[x + 1][y - 1] is None:
                        self._board[x][y - 1] = cell
                        self._board[x + 1][y - 1] = self._board[x + 1][y]
                        self._board[x][y] = None
                        self._board[x + 1][y] = None
                        moved = True
                    x += 2
                else:
                    if self._board[x][y - 1] is None:
                        self._board[x][y - 1] = cell
                        self._board[x][y] = None
                        moved = True
                    x += 1
        return moved

    def _has_right_partner(self, x, y, pair_id):
        if x + 1 >= COLS:
            return False
        neighbor = self._board[x + 1][y]
        return neighbor is not None and neighbor[0] == PILL and neighbor[2] == pair_id

    def _find_matches(self):
        matched = set()
        for y in range(ROWS):
            self._scan_run([(x, y) for x in range(COLS)], matched)
        for x in range(COLS):
            self._scan_run([(x, y) for y in range(ROWS)], matched)
        return list(matched)

    def _scan_run(self, positions, matched):
        run = []
        run_color = None
        for x, y in positions:
            cell = self._board[x][y]
            color = cell[1] if cell is not None else None
            if color is not None and color == run_color:
                run.append((x, y))
            else:
                if len(run) >= MATCH_LENGTH:
                    matched.update(run)
                run = [(x, y)] if color is not None else []
                run_color = color
        if len(run) >= MATCH_LENGTH:
            matched.update(run)

    def _has_viruses(self):
        for x in range(COLS):
            for y in range(ROWS):
                cell = self._board[x][y]
                if cell is not None and cell[0] == VIRUS:
                    return True
        return False

    def _fits(self, x, y, horizontal):
        second_x = x + 1 if horizontal else x
        second_y = y if horizontal else y + 1
        for cell_x, cell_y in ((x, y), (second_x, second_y)):
            if not (0 <= cell_x < COLS and 0 <= cell_y < ROWS):
                return False
            if self._board[cell_x][cell_y] is not None:
                return False
        return True

    def _pill_cells(self):
        x = self._pill["x"]
        y = self._pill["y"]
        c0, c1 = self._pill["colors"]
        if self._pill["horizontal"]:
            return ((x, y, c0), (x + 1, y, c1))
        return ((x, y, c0), (x, y + 1, c1))

    def _draw_board(self, strip):
        virus_bright = (self._tick_ms // VIRUS_PULSE_STEP_MS) % 2 == 0
        for x in range(COLS):
            for y in range(ROWS):
                cell = self._board[x][y]
                if cell is None:
                    continue
                if (x, y) in self._matches:
                    strip.set(x, y, FLASH_COLOR)
                else:
                    color = PILL_COLORS[cell[1]]
                    if cell[0] == VIRUS and not virus_bright:
                        color = scale(color, VIRUS_DIM_LEVEL)
                    strip.set(x, y, color)

    def _finish_game(self):
        self.is_over = True
        self._end_timer_ms = 0
        self._score_display = ScoreDisplay(self._viruses_cleared, YELLOW)

    def _advance_end_screen(self):
        self._end_timer_ms += FRAME_MS
        if self._end_timer_ms >= GAME_OVER_FLASH_MS:
            self._score_display.advance(FRAME_MS)

    def _draw_end_screen(self, strip):
        if self._end_timer_ms < GAME_OVER_FLASH_MS:
            if (self._end_timer_ms // FLASH_BLINK_MS) % 2 == 0:
                strip.fill(RED)
            else:
                strip.fill(OFF)
        else:
            self._score_display.draw(strip)
