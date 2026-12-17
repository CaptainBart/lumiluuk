from random import randint

from animations.rainbow import Rainbow
from animations.red_cross import RedCross
from colors import GAME_COLORS, OFF, scale
from grid import ROWS

FRAME_MS = 40
CODE_LENGTH = 4
BOARD_LEFT_COL = 1
MAX_ATTEMPTS = ROWS

FEEDBACK_CYCLE_MS = 4000
EXACT_PEG_COLOR = (255, 255, 255)
# Distinct from all 6 GAME_COLORS and from white even under the USB 2.0 power budget.
MISPLACED_PEG_COLOR = (200, 0, 255)

CURSOR_BLINK_MS = 250
CURSOR_BLANK_COLOR = (60, 60, 60)
CURSOR_PULSE_LEVEL = 110

WIN_FLASH_MS = 1000
WIN_BLINK_MS = 150
LOSE_CROSS_MS = 1000
REVEAL_ROWS = (3, 4)
REVEAL_PULSE_MS = 450
REVEAL_DIM_LEVEL = 140

PREVIEW_CYCLE_TICKS = 35
PREVIEW_ROWS = (
    (2, (0, 1, 2, 3), 1, 1),
    (3, (0, 4, 2, 5), 2, 1),
    (4, (0, 4, 5, 2), 3, 0),
    (5, (0, 4, 5, 1), 4, 0),
)


class MasterMind:
    """Classic 4-peg, 6-color MasterMind on the 6x8 Grid.

    Left Dial moves the cursor across the 4 pegs; Right Dial cycles the 6 colors;
    pressing either Dial submits a full row. Submitted rows auto-cycle every 4 seconds
    between the entered colors and classic unordered feedback pegs.
    """

    name = "MasterMind"
    frame_ms = FRAME_MS

    def __init__(self):
        self._red_cross = RedCross()
        self._celebration = Rainbow()
        self.is_over = False
        self.reset()

    def reset(self):
        self._secret = generate_secret_code()
        self._history = []
        self._guess = [None] * CODE_LENGTH
        self._cursor = 0
        self._tick_ms = 0
        self._cycle_ms = 0
        self._end_timer_ms = 0
        self._won = False
        self.is_over = False

    def update(self, left_clicks, left_pressed, right_clicks, right_pressed):
        self._tick_ms += FRAME_MS
        if self.is_over:
            self._end_timer_ms += FRAME_MS
            return

        if self._history:
            self._cycle_ms = (self._cycle_ms + FRAME_MS) % (2 * FEEDBACK_CYCLE_MS)

        if left_clicks:
            self._cursor = (self._cursor + left_clicks) % CODE_LENGTH

        if right_clicks:
            self._cycle_selected_color(right_clicks)

        if (left_pressed or right_pressed) and row_is_complete(self._guess):
            self._submit_guess()

    def draw(self, strip):
        if self.is_over:
            self._draw_end_screen(strip)
            return

        strip.fill(OFF)
        show_feedback = self._cycle_ms < FEEDBACK_CYCLE_MS
        for row_y, (guess, exact_count, misplaced_count) in enumerate(self._history):
            if show_feedback:
                draw_feedback_row(strip, row_y, exact_count, misplaced_count)
            else:
                draw_guess_row(strip, row_y, guess)

        active_row = len(self._history)
        if active_row < MAX_ATTEMPTS:
            blink_on = (self._tick_ms // CURSOR_BLINK_MS) % 2 == 0
            draw_active_row(strip, active_row, self._guess, self._cursor, blink_on)

    def draw_preview(self, strip, tick):
        strip.fill(OFF)
        show_feedback = (tick // PREVIEW_CYCLE_TICKS) % 2 == 1
        for row_y, guess, exact_count, misplaced_count in PREVIEW_ROWS:
            if show_feedback:
                draw_feedback_row(strip, row_y, exact_count, misplaced_count)
            else:
                draw_guess_row(strip, row_y, guess)

    def _cycle_selected_color(self, clicks):
        current = self._guess[self._cursor]
        color_count = len(GAME_COLORS)
        if current is None:
            # First clockwise click picks color 0; counter-clockwise picks the last color.
            step = clicks - 1 if clicks > 0 else clicks
            self._guess[self._cursor] = step % color_count
        else:
            self._guess[self._cursor] = (current + clicks) % color_count

    def _submit_guess(self):
        guess = tuple(self._guess)
        exact_count, misplaced_count = score_guess(guess, self._secret)
        self._history.append((guess, exact_count, misplaced_count))
        self._cycle_ms = 0

        if exact_count == CODE_LENGTH:
            self._won = True
            self._end_timer_ms = 0
            self._celebration = Rainbow()
            self.is_over = True
            print(f"MasterMind solved in {len(self._history)} tries!")
            return

        if len(self._history) >= MAX_ATTEMPTS:
            self._won = False
            self._end_timer_ms = 0
            self._red_cross.reset()
            self.is_over = True
            print("MasterMind out of tries! Revealing secret code.")
            return

        self._guess = [None] * CODE_LENGTH
        self._cursor = 0
        print(
            f"Guess {len(self._history)}/{MAX_ATTEMPTS}: "
            f"{exact_count} exact, {misplaced_count} misplaced."
        )

    def _draw_end_screen(self, strip):
        if self._won:
            if self._end_timer_ms < WIN_FLASH_MS:
                self._draw_win_flash(strip)
            else:
                self._celebration.draw(strip)
            return

        if self._end_timer_ms < LOSE_CROSS_MS:
            self._red_cross.draw(strip)
        else:
            self._draw_secret_reveal(strip)

    def _draw_win_flash(self, strip):
        strip.fill(OFF)
        winning_row = len(self._history) - 1
        blink_on = (self._end_timer_ms // WIN_BLINK_MS) % 2 == 0
        for row_y, (guess, _exact, _misplaced) in enumerate(self._history):
            if row_y == winning_row and not blink_on:
                continue
            draw_guess_row(strip, row_y, guess)

    def _draw_secret_reveal(self, strip):
        strip.fill(OFF)
        pulse_bright = (self._end_timer_ms // REVEAL_PULSE_MS) % 2 == 0
        for peg_index, color_index in enumerate(self._secret):
            color = GAME_COLORS[color_index]
            if not pulse_bright:
                color = scale(color, REVEAL_DIM_LEVEL)
            for row_y in REVEAL_ROWS:
                strip.set(BOARD_LEFT_COL + peg_index, row_y, color)


def generate_secret_code():
    max_index = len(GAME_COLORS) - 1
    return tuple(randint(0, max_index) for _ in range(CODE_LENGTH))


def row_is_complete(guess):
    return all(color_index is not None for color_index in guess)


def score_guess(guess, secret):
    """Return (exact_count, misplaced_count) using classic MasterMind duplicate rules."""
    exact_count = 0
    unmatched_guess = []
    unmatched_secret = []

    for peg_index, secret_color in enumerate(secret):
        guessed_color = guess[peg_index]
        if guessed_color == secret_color:
            exact_count += 1
        else:
            unmatched_guess.append(guessed_color)
            unmatched_secret.append(secret_color)

    misplaced_count = 0
    for guessed_color in unmatched_guess:
        if guessed_color in unmatched_secret:
            misplaced_count += 1
            unmatched_secret.remove(guessed_color)

    return exact_count, misplaced_count


def draw_guess_row(strip, row_y, guess):
    for peg_index, color_index in enumerate(guess):
        strip.set(BOARD_LEFT_COL + peg_index, row_y, GAME_COLORS[color_index])


def draw_feedback_row(strip, row_y, exact_count, misplaced_count):
    for peg_index in range(CODE_LENGTH):
        if peg_index < exact_count:
            color = EXACT_PEG_COLOR
        elif peg_index < exact_count + misplaced_count:
            color = MISPLACED_PEG_COLOR
        else:
            color = OFF
        strip.set(BOARD_LEFT_COL + peg_index, row_y, color)


def draw_active_row(strip, row_y, guess, cursor, blink_on):
    for peg_index, color_index in enumerate(guess):
        if color_index is None:
            color = CURSOR_BLANK_COLOR if (peg_index == cursor and blink_on) else OFF
        else:
            color = GAME_COLORS[color_index]
            if peg_index == cursor and not blink_on:
                color = scale(color, CURSOR_PULSE_LEVEL)
        strip.set(BOARD_LEFT_COL + peg_index, row_y, color)
