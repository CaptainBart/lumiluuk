from time import sleep_ms, ticks_diff, ticks_ms

from dial import Dial
from games import FourInARow, PillPop, Pong, RickRacer, Snake
from strip import Strip

LEFT_DIAL = {"state_machine_id": 0, "clk_pin": 2, "dt_pin": 3, "button_pin": 4}
RIGHT_DIAL = {"state_machine_id": 1, "clk_pin": 6, "dt_pin": 7, "button_pin": 8}

MENU_FRAME_MS = 40
EXIT_HOLD_MS = 1500
EXIT_FLASH_MS = 250
EXIT_FLASH_COLOR = (255, 255, 255)
REPLAY_GRACE_MS = 500


def main():
    strip = Strip()
    left_dial = Dial(**LEFT_DIAL)
    right_dial = Dial(**RIGHT_DIAL)
    try:
        Arcade(strip, left_dial, right_dial).run()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        strip.clear()
        left_dial.close()
        right_dial.close()


class Arcade:
    """Browse Games on the Grid with either Dial, press to play, hold both to return."""

    def __init__(self, strip, left_dial, right_dial):
        self._strip = strip
        self._left_dial = left_dial
        self._right_dial = right_dial
        self._games = (Snake(), FourInARow(), Pong(), PillPop(), RickRacer())
        self._selected = 0
        self._in_menu = True
        self._menu_tick = 0
        self._exit_hold_ms = 0
        self._game_over_ms = 0
        self._wait_for_release = False
        self._announce_menu()

    def run(self):
        while True:
            frame_started_at = ticks_ms()
            if self._in_menu:
                self._step_menu()
                frame_ms = MENU_FRAME_MS
            else:
                self._step_game()
                frame_ms = self._active_game.frame_ms
            wait_until_frame_is_over(frame_started_at, frame_ms)

    @property
    def _active_game(self):
        return self._games[self._selected]

    def _step_menu(self):
        left_clicks = self._left_dial.clicks()
        right_clicks = self._right_dial.clicks()
        left_pressed = self._left_dial.was_pressed()
        right_pressed = self._right_dial.was_pressed()

        if self._wait_for_release:
            if not self._left_dial.is_pressed() and not self._right_dial.is_pressed():
                self._wait_for_release = False
        else:
            clicks = left_clicks + right_clicks
            if clicks:
                self._selected = (self._selected + clicks) % len(self._games)
                print(f"Menu: {self._active_game.name}")
            if left_pressed or right_pressed:
                self._start_selected_game()
                return

        self._active_game.draw_preview(self._strip, self._menu_tick)
        self._strip.show()
        self._menu_tick += 1

    def _step_game(self):
        game = self._active_game
        left_clicks = self._left_dial.clicks()
        right_clicks = self._right_dial.clicks()
        left_pressed = self._left_dial.was_pressed()
        right_pressed = self._right_dial.was_pressed()

        if self._both_buttons_held_long_enough(game.frame_ms):
            self._return_to_menu()
            return

        if game.is_over:
            self._game_over_ms += game.frame_ms
            if self._ready_to_replay(left_pressed, right_pressed):
                self._restart_game()
                return
        else:
            self._game_over_ms = 0

        game.update(left_clicks, left_pressed, right_clicks, right_pressed)
        game.draw(self._strip)
        self._strip.show()

    def _both_buttons_held_long_enough(self, frame_ms):
        if self._left_dial.is_pressed() and self._right_dial.is_pressed():
            self._exit_hold_ms += frame_ms
            return self._exit_hold_ms >= EXIT_HOLD_MS
        self._exit_hold_ms = 0
        return False

    def _ready_to_replay(self, left_pressed, right_pressed):
        if self._game_over_ms < REPLAY_GRACE_MS:
            return False
        if self._left_dial.is_pressed() and self._right_dial.is_pressed():
            return False
        return left_pressed or right_pressed

    def _start_selected_game(self):
        self._in_menu = False
        self._exit_hold_ms = 0
        self._game_over_ms = 0
        self._active_game.reset()
        print(f"Playing: {self._active_game.name}")

    def _restart_game(self):
        self._game_over_ms = 0
        self._active_game.reset()
        print(f"Replay: {self._active_game.name}")

    def _return_to_menu(self):
        self._strip.fill(EXIT_FLASH_COLOR)
        self._strip.show()
        sleep_ms(EXIT_FLASH_MS)
        self._in_menu = True
        self._exit_hold_ms = 0
        self._game_over_ms = 0
        self._wait_for_release = True
        self._announce_menu()

    def _announce_menu(self):
        print("Turn either dial to pick a game, press to start. Hold both dials to exit.")
        print(f"Menu: {self._active_game.name}")


def wait_until_frame_is_over(frame_started_at, frame_ms):
    remaining_ms = frame_ms - ticks_diff(ticks_ms(), frame_started_at)
    if remaining_ms > 0:
        sleep_ms(remaining_ms)


main()
