from random import randint

from colors import GREEN, OFF, RED, scale
from grid import CELL_COUNT, COLS, ROWS

from games.score_display import ScoreDisplay

FRAME_MS = 40
INITIAL_STEP_MS = 420
SPEEDUP_PER_APPLE_MS = 12
MIN_STEP_MS = 160

GAME_OVER_FLASH_MS = 900
FLASH_BLINK_MS = 150

HEAD_COLOR = (120, 255, 80)
BODY_COLOR = scale(GREEN, 140)
APPLE_COLOR = RED
CRASH_COLOR = RED
VICTORY_COLOR = GREEN

# Clockwise headings: up, right, down, left.
DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))
START_DIRECTION = 0
START_BODY = ((2, 2), (2, 1), (2, 0))

PREVIEW_PATH = (
    (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6),
    (2, 6), (3, 6), (4, 6),
    (4, 5), (4, 4), (4, 3), (4, 2), (4, 1),
    (3, 1), (2, 1),
)
PREVIEW_SNAKE_LENGTH = 5
PREVIEW_APPLE_CELL = (2, 4)
PREVIEW_STEP_TICKS = 4


class Snake:
    """Classic Snake on the 6x8 Grid. Turn either Dial to steer 90 degrees left or right."""

    name = "Snake"
    frame_ms = FRAME_MS

    def __init__(self):
        self.is_over = False
        self.reset()

    def reset(self):
        self._body = list(START_BODY)
        self._direction = START_DIRECTION
        self._pending_turn = 0
        self._score = 0
        self._step_timer_ms = 0
        self._end_timer_ms = 0
        self._won = False
        self._score_display = None
        self.is_over = False
        self._apple = self._pick_apple()

    def update(self, left_clicks, left_pressed, right_clicks, right_pressed):
        if self.is_over:
            self._advance_end_screen()
            return

        self._record_turn(left_clicks + right_clicks)
        self._step_timer_ms += FRAME_MS
        if self._step_timer_ms >= self._step_interval_ms():
            self._step_timer_ms = 0
            self._move_snake()

    def draw(self, strip):
        if self.is_over:
            self._draw_end_screen(strip)
            return

        strip.fill(OFF)
        if self._apple is not None:
            strip.set(self._apple[0], self._apple[1], APPLE_COLOR)
        for x, y in self._body[1:]:
            strip.set(x, y, BODY_COLOR)
        head_x, head_y = self._body[0]
        strip.set(head_x, head_y, HEAD_COLOR)

    def draw_preview(self, strip, tick):
        strip.fill(OFF)
        head_index = (tick // PREVIEW_STEP_TICKS) % len(PREVIEW_PATH)
        for offset in range(PREVIEW_SNAKE_LENGTH - 1, -1, -1):
            x, y = PREVIEW_PATH[(head_index - offset) % len(PREVIEW_PATH)]
            color = HEAD_COLOR if offset == 0 else BODY_COLOR
            strip.set(x, y, color)
        if (tick // PREVIEW_STEP_TICKS) % 2 == 0:
            strip.set(PREVIEW_APPLE_CELL[0], PREVIEW_APPLE_CELL[1], APPLE_COLOR)

    def _record_turn(self, clicks):
        if clicks > 0:
            self._pending_turn = 1
        elif clicks < 0:
            self._pending_turn = -1

    def _step_interval_ms(self):
        return max(MIN_STEP_MS, INITIAL_STEP_MS - self._score * SPEEDUP_PER_APPLE_MS)

    def _move_snake(self):
        self._direction = (self._direction + self._pending_turn) % len(DIRECTIONS)
        self._pending_turn = 0

        dx, dy = DIRECTIONS[self._direction]
        head_x, head_y = self._body[0]
        next_cell = (head_x + dx, head_y + dy)
        ate_apple = next_cell == self._apple

        if self._hits_wall(next_cell) or self._hits_body(next_cell, ate_apple):
            self._finish(won=False)
            return

        self._body.insert(0, next_cell)
        if ate_apple:
            self._score += 1
            if len(self._body) == CELL_COUNT:
                self._apple = None
                self._finish(won=True)
            else:
                self._apple = self._pick_apple()
        else:
            self._body.pop()

    def _hits_wall(self, cell):
        x, y = cell
        return not (0 <= x < COLS and 0 <= y < ROWS)

    def _hits_body(self, cell, growing):
        occupied = self._body if growing else self._body[:-1]
        return cell in occupied

    def _pick_apple(self):
        free_cells = [
            (x, y)
            for x in range(COLS)
            for y in range(ROWS)
            if (x, y) not in self._body
        ]
        if not free_cells:
            return None
        return free_cells[randint(0, len(free_cells) - 1)]

    def _finish(self, won):
        self.is_over = True
        self._won = won
        self._end_timer_ms = 0
        self._score_display = ScoreDisplay(self._score, VICTORY_COLOR if won else HEAD_COLOR)

    def _advance_end_screen(self):
        self._end_timer_ms += FRAME_MS
        if self._end_timer_ms >= GAME_OVER_FLASH_MS:
            self._score_display.advance(FRAME_MS)

    def _draw_end_screen(self, strip):
        if self._end_timer_ms < GAME_OVER_FLASH_MS:
            flash_color = VICTORY_COLOR if self._won else CRASH_COLOR
            if (self._end_timer_ms // FLASH_BLINK_MS) % 2 == 0:
                strip.fill(flash_color)
            else:
                strip.fill(OFF)
        else:
            self._score_display.draw(strip)
