from random import randint

from colors import OFF, ORANGE, RED, YELLOW
from grid import COLS, ROWS

from games.score_display import ScoreDisplay

FRAME_MS = 40
CAR_ROW = 0
BARRIER_SPACING = 4

WIDE_GAP = 2
NARROW_GAP = 1
NARROW_AFTER_GATES = 12

INITIAL_STEP_MS = 380
SPEEDUP_PER_GATE_MS = 10
MIN_STEP_MS = 130

CRASH_FLASH_MS = 900
FLASH_BLINK_MS = 150

CAR_COLOR = (0, 220, 255)
BARRIER_COLOR = ORANGE
NARROW_BARRIER_COLOR = YELLOW
CRASH_COLOR = RED

PREVIEW_STEP_TICKS = 4
PREVIEW_GATES = ((1, 2), (3, 2), (2, 2))


class RickRacer:
    """Endless portrait racer. Turn either Dial to steer through scrolling barriers."""

    name = "Rick Racer"
    frame_ms = FRAME_MS

    def __init__(self):
        self.is_over = False
        self.reset()

    def reset(self):
        self._car_x = COLS // 2 - 1
        self._barriers = []
        self._rows_since_spawn = BARRIER_SPACING - 1
        self._score = 0
        self._step_timer_ms = 0
        self._end_timer_ms = 0
        self._score_display = None
        self.is_over = False

    def update(self, left_clicks, left_pressed, right_clicks, right_pressed):
        if self.is_over:
            self._advance_end_screen()
            return

        clicks = left_clicks + right_clicks
        if clicks:
            self._car_x = min(max(self._car_x + clicks, 0), COLS - 1)
            if self._car_hits_barrier():
                self._crash()
                return

        self._step_timer_ms += FRAME_MS
        if self._step_timer_ms >= self._step_interval_ms():
            self._step_timer_ms = 0
            self._advance_road()

    def draw(self, strip):
        if self.is_over:
            self._draw_end_screen(strip)
            return

        strip.fill(OFF)
        for barrier_y, gap_x, gap_width in self._barriers:
            color = NARROW_BARRIER_COLOR if gap_width == NARROW_GAP else BARRIER_COLOR
            for x in range(COLS):
                if not (gap_x <= x < gap_x + gap_width):
                    strip.set(x, barrier_y, color)
        strip.set(self._car_x, CAR_ROW, CAR_COLOR)

    def draw_preview(self, strip, tick):
        strip.fill(OFF)
        step = tick // PREVIEW_STEP_TICKS
        offset = step % BARRIER_SPACING
        for index in range(2):
            barrier_y = ROWS - 1 - offset - index * BARRIER_SPACING
            if 0 <= barrier_y < ROWS:
                gate_index = (step // BARRIER_SPACING + index) % len(PREVIEW_GATES)
                gap_x, gap_width = PREVIEW_GATES[gate_index]
                for x in range(COLS):
                    if not (gap_x <= x < gap_x + gap_width):
                        strip.set(x, barrier_y, BARRIER_COLOR)
        car_x = 1 + (step // BARRIER_SPACING) % 4
        strip.set(car_x, CAR_ROW, CAR_COLOR)

    def _step_interval_ms(self):
        return max(MIN_STEP_MS, INITIAL_STEP_MS - self._score * SPEEDUP_PER_GATE_MS)

    def _advance_road(self):
        remaining = []
        for barrier_y, gap_x, gap_width in self._barriers:
            next_y = barrier_y - 1
            if next_y < 0:
                self._score += 1
            else:
                remaining.append((next_y, gap_x, gap_width))
        self._barriers = remaining

        self._rows_since_spawn += 1
        if self._rows_since_spawn >= BARRIER_SPACING:
            self._rows_since_spawn = 0
            self._spawn_barrier()

        if self._car_hits_barrier():
            self._crash()

    def _spawn_barrier(self):
        gap_width = NARROW_GAP if self._score >= NARROW_AFTER_GATES else WIDE_GAP
        gap_x = randint(0, COLS - gap_width)
        self._barriers.append((ROWS - 1, gap_x, gap_width))

    def _car_hits_barrier(self):
        for barrier_y, gap_x, gap_width in self._barriers:
            if barrier_y == CAR_ROW and not (gap_x <= self._car_x < gap_x + gap_width):
                return True
        return False

    def _crash(self):
        self.is_over = True
        self._end_timer_ms = 0
        self._score_display = ScoreDisplay(self._score, CAR_COLOR)

    def _advance_end_screen(self):
        self._end_timer_ms += FRAME_MS
        if self._end_timer_ms >= CRASH_FLASH_MS:
            self._score_display.advance(FRAME_MS)

    def _draw_end_screen(self, strip):
        if self._end_timer_ms < CRASH_FLASH_MS:
            if (self._end_timer_ms // FLASH_BLINK_MS) % 2 == 0:
                strip.fill(CRASH_COLOR)
            else:
                strip.fill(OFF)
        else:
            self._score_display.draw(strip)
