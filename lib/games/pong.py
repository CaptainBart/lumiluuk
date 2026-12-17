from random import randint

from colors import BLUE, OFF, ORANGE, scale
from grid import COLS, ROWS

FRAME_MS = 40
PADDLE_WIDTH = 2
MAX_PADDLE_X = COLS - PADDLE_WIDTH
BOTTOM_ROW = 0
TOP_ROW = ROWS - 1

WIN_SCORE = 5
INITIAL_BALL_MS = 260
SPEEDUP_PER_HIT_MS = 10
MIN_BALL_MS = 110

SERVE_PAUSE_MS = 600
SERVE_BLINK_MS = 150
SCORE_SHOW_MS = 1000
WIN_BLINK_MS = 220

BOTTOM_COLOR = BLUE
TOP_COLOR = ORANGE
BALL_COLOR = (255, 255, 255)
DIM_LEVEL = 70

PREVIEW_STEP_TICKS = 3
PREVIEW_BALL_PATH = (
    (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (4, 6),
    (3, 5), (2, 4), (1, 3), (0, 2), (1, 1),
)


class Pong:
    """Two-player portrait Pong. Bottom paddle: left Dial. Top paddle: right Dial."""

    name = "Pong"
    frame_ms = FRAME_MS

    def __init__(self):
        self.is_over = False
        self.reset()

    def reset(self):
        self._bottom_x = (COLS - PADDLE_WIDTH) // 2
        self._top_x = (COLS - PADDLE_WIDTH) // 2
        self._bottom_score = 0
        self._top_score = 0
        self._winner = None
        self._end_timer_ms = 0
        self.is_over = False
        self._start_serve(toward_dy=1 if randint(0, 1) == 0 else -1)

    def update(self, left_clicks, left_pressed, right_clicks, right_pressed):
        if self.is_over:
            self._end_timer_ms += FRAME_MS
            return

        self._move_paddles(left_clicks, right_clicks)

        if self._score_timer_ms > 0:
            self._score_timer_ms = max(0, self._score_timer_ms - FRAME_MS)
            return

        if self._serve_timer_ms > 0:
            self._serve_timer_ms = max(0, self._serve_timer_ms - FRAME_MS)
            return

        self._ball_timer_ms += FRAME_MS
        if self._ball_timer_ms >= self._ball_interval_ms:
            self._ball_timer_ms = 0
            self._step_ball()

    def draw(self, strip):
        if self.is_over:
            self._draw_winner(strip)
            return

        if self._score_timer_ms > 0:
            self._draw_score(strip)
            return

        strip.fill(OFF)
        self._draw_paddle(strip, self._bottom_x, BOTTOM_ROW, BOTTOM_COLOR)
        self._draw_paddle(strip, self._top_x, TOP_ROW, TOP_COLOR)
        if self._serve_timer_ms == 0 or (self._serve_timer_ms // SERVE_BLINK_MS) % 2 == 0:
            strip.set(self._ball_x, self._ball_y, BALL_COLOR)

    def draw_preview(self, strip, tick):
        strip.fill(OFF)
        ball_x, ball_y = PREVIEW_BALL_PATH[(tick // PREVIEW_STEP_TICKS) % len(PREVIEW_BALL_PATH)]
        bottom_x = min(max(ball_x - 1, 0), MAX_PADDLE_X)
        top_x = min(max(COLS - 1 - ball_x, 0), MAX_PADDLE_X)
        self._draw_paddle(strip, bottom_x, BOTTOM_ROW, BOTTOM_COLOR)
        self._draw_paddle(strip, top_x, TOP_ROW, TOP_COLOR)
        strip.set(ball_x, ball_y, BALL_COLOR)

    def _move_paddles(self, left_clicks, right_clicks):
        if left_clicks:
            self._bottom_x = min(max(self._bottom_x + left_clicks, 0), MAX_PADDLE_X)
        if right_clicks:
            self._top_x = min(max(self._top_x + right_clicks, 0), MAX_PADDLE_X)

    def _start_serve(self, toward_dy):
        self._ball_x = COLS // 2 - (1 if randint(0, 1) == 0 else 0)
        self._ball_y = ROWS // 2 - (1 if toward_dy < 0 else 0)
        self._ball_dx = -1 if randint(0, 1) == 0 else 1
        self._ball_dy = toward_dy
        self._ball_interval_ms = INITIAL_BALL_MS
        self._ball_timer_ms = 0
        self._serve_timer_ms = SERVE_PAUSE_MS
        self._score_timer_ms = 0

    def _step_ball(self):
        next_x = self._ball_x + self._ball_dx
        if next_x < 0 or next_x >= COLS:
            self._ball_dx = -self._ball_dx
            next_x = self._ball_x + self._ball_dx

        next_y = self._ball_y + self._ball_dy
        if next_y == BOTTOM_ROW:
            if self._bounce_off_paddle(next_x, self._bottom_x, bounce_dy=1):
                return
            self._award_point(top_scored=True)
            return

        if next_y == TOP_ROW:
            if self._bounce_off_paddle(next_x, self._top_x, bounce_dy=-1):
                return
            self._award_point(top_scored=False)
            return

        self._ball_x = next_x
        self._ball_y = next_y

    def _bounce_off_paddle(self, next_x, paddle_x, bounce_dy):
        hit_x = None
        if paddle_x <= next_x < paddle_x + PADDLE_WIDTH:
            hit_x = next_x
        elif paddle_x <= self._ball_x < paddle_x + PADDLE_WIDTH:
            hit_x = self._ball_x

        if hit_x is None:
            return False

        self._ball_dx = -1 if hit_x == paddle_x else 1
        self._ball_dy = bounce_dy
        self._ball_interval_ms = max(MIN_BALL_MS, self._ball_interval_ms - SPEEDUP_PER_HIT_MS)
        self._ball_x = min(max(hit_x + self._ball_dx, 0), COLS - 1)
        self._ball_y += self._ball_dy
        return True

    def _award_point(self, top_scored):
        if top_scored:
            self._top_score += 1
            if self._top_score >= WIN_SCORE:
                self._winner = TOP_COLOR
                self.is_over = True
                return
            self._start_serve(toward_dy=-1)
        else:
            self._bottom_score += 1
            if self._bottom_score >= WIN_SCORE:
                self._winner = BOTTOM_COLOR
                self.is_over = True
                return
            self._start_serve(toward_dy=1)
        self._score_timer_ms = SCORE_SHOW_MS

    def _draw_paddle(self, strip, paddle_x, row, color):
        for offset in range(PADDLE_WIDTH):
            strip.set(paddle_x + offset, row, color)

    def _draw_score(self, strip):
        strip.fill(OFF)
        for index in range(self._bottom_score):
            strip.set(index, 1, BOTTOM_COLOR)
        for index in range(self._top_score):
            strip.set(index, ROWS - 2, TOP_COLOR)

    def _draw_winner(self, strip):
        blink_on = (self._end_timer_ms // WIN_BLINK_MS) % 2 == 0
        color = self._winner if blink_on else scale(self._winner, DIM_LEVEL)
        strip.fill(color)
