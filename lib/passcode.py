from time import ticks_ms

from animations.red_cross import RedCross
from colors import BLUE, BROWN, GAME_COLORS, GREEN, OFF, ORANGE, RED, YELLOW, scale
from grid import COLS, ROWS

SECRET_CODE = GAME_COLORS
# Scrambled dial order so cycling colors doesn't give away SECRET_CODE.
DIAL_COLORS = (BLUE, YELLOW, RED, BROWN, GREEN, ORANGE)
MAX_ATTEMPTS = ROWS

# Keeps even the darkest color (BROWN) visible under the Strip's power budget.
WRONG_POSITION_LEVEL = 64

CURSOR_BLINK_MS = 250
CURSOR_BLANK_COLOR = (60, 60, 60)
CURSOR_PULSE_LEVEL = 110

DENIED_GRACE_MS = 500
PASSCODE_FRAME_MS = 35


class PasscodeGate:
    """MasterMind-style 6-color passcode lock for Arcade.

    Left Dial moves the cursor across columns; Right Dial picks one of the 6 GAME_COLORS;
    either button submits a full row. Wrong positions dim in place. After 8 wrong rows,
    plays the RedCross animation until a button press starts a clean attempt.
    """

    frame_ms = PASSCODE_FRAME_MS

    def __init__(self):
        self._denied_animation = RedCross()
        self.reset()

    def reset(self):
        self._history = []
        self._guess = [None] * COLS
        self._cursor = 0
        self._denied = False
        self._denied_ms = 0
        self.is_unlocked = False

    def update(self, left_clicks, left_pressed, right_clicks, right_pressed):
        if self.is_unlocked:
            return

        if self._denied:
            self._update_denied(left_pressed, right_pressed)
            return

        if left_clicks:
            self._cursor = (self._cursor + left_clicks) % COLS

        if right_clicks:
            self._cycle_selected_color(right_clicks)

        if (left_pressed or right_pressed) and row_is_complete(self._guess):
            self._submit_guess()

    def draw(self, strip):
        if self._denied:
            self._denied_animation.draw(strip)
            return

        strip.fill(OFF)
        for row_index, guess in enumerate(self._history):
            draw_submitted_row(strip, row_index, guess)

        active_row = len(self._history)
        if active_row < MAX_ATTEMPTS:
            draw_active_row(strip, active_row, self._guess, self._cursor)

    def _cycle_selected_color(self, clicks):
        current = self._guess[self._cursor]
        color_count = len(DIAL_COLORS)
        if current is None:
            # First clockwise click picks index 0; counter-clockwise picks the last color.
            step = clicks - 1 if clicks > 0 else clicks
            self._guess[self._cursor] = step % color_count
        else:
            self._guess[self._cursor] = (current + clicks) % color_count

    def _submit_guess(self):
        chosen_colors = tuple(DIAL_COLORS[index] for index in self._guess)
        if guess_matches_code(chosen_colors, SECRET_CODE):
            self.is_unlocked = True
            print("Passcode accepted!")
            return

        self._history.append(tuple(self._guess))
        if len(self._history) >= MAX_ATTEMPTS:
            self._denied = True
            self._denied_ms = 0
            self._denied_animation.reset()
            print("You shall not pass! Press a button to try again.")
            return

        self._guess = [None] * COLS
        self._cursor = 0
        print(f"Wrong code ({len(self._history)}/{MAX_ATTEMPTS}). Try again.")

    def _update_denied(self, left_pressed, right_pressed):
        self._denied_ms += self.frame_ms
        if self._denied_ms >= DENIED_GRACE_MS and (left_pressed or right_pressed):
            self.reset()
            print("Passcode reset. Enter the 6-color code.")


def row_is_complete(guess):
    return all(color_index is not None for color_index in guess)


def guess_matches_code(guess, code):
    return guess == code


def draw_submitted_row(strip, row_y, guess):
    for x, color_index in enumerate(guess):
        color = DIAL_COLORS[color_index]
        if color != SECRET_CODE[x]:
            color = scale(color, WRONG_POSITION_LEVEL)
        strip.set(x, row_y, color)


def draw_active_row(strip, row_y, guess, cursor):
    blink_on = cursor_blink_is_on()
    for x, color_index in enumerate(guess):
        if color_index is None:
            color = CURSOR_BLANK_COLOR if (x == cursor and blink_on) else OFF
        else:
            color = DIAL_COLORS[color_index]
            if x == cursor and not blink_on:
                color = scale(color, CURSOR_PULSE_LEVEL)
        strip.set(x, row_y, color)


def cursor_blink_is_on():
    return (ticks_ms() // CURSOR_BLINK_MS) % 2 == 0
