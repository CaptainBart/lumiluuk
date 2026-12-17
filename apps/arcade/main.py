from time import sleep_ms, ticks_diff, ticks_ms

from animations import Rainbow, Twinkle
from dial import Dial
from games import FourInARow, MasterMind, PillPop, Pong, RickRacer, Snake
from passcode import PasscodeGate
from strip import Strip

LEFT_DIAL = {"state_machine_id": 0, "clk_pin": 2, "dt_pin": 3, "button_pin": 4}
RIGHT_DIAL = {"state_machine_id": 1, "clk_pin": 6, "dt_pin": 7, "button_pin": 8}

MENU_FRAME_MS = 40
EXIT_HOLD_MS = 1500
EXIT_FLASH_MS = 250
EXIT_FLASH_COLOR = (255, 255, 255)
REPLAY_GRACE_MS = 500
UNLOCK_CELEBRATION_MS = 3000

STATE_STARTUP = "startup"
STATE_PASSCODE = "passcode"
STATE_UNLOCK_CELEBRATION = "unlock_celebration"
STATE_MENU = "menu"
STATE_GAME = "game"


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
    """Startup Animation, MasterMind passcode gate, then browse and play Games on the Grid."""

    def __init__(self, strip, left_dial, right_dial):
        self._strip = strip
        self._left_dial = left_dial
        self._right_dial = right_dial
        self._startup_animation = Twinkle()
        self._passcode = PasscodeGate()
        self._celebration = Rainbow()
        self._games = (Snake(), FourInARow(), Pong(), PillPop(), RickRacer(), MasterMind())
        self._selected = 0
        self._state = STATE_STARTUP
        self._menu_tick = 0
        self._exit_hold_ms = 0
        self._game_over_ms = 0
        self._celebration_ms = 0
        self._wait_for_release = False
        self._announce_startup()

    def run(self):
        while True:
            frame_started_at = ticks_ms()
            frame_ms = self._step()
            wait_until_frame_is_over(frame_started_at, frame_ms)

    @property
    def _active_game(self):
        return self._games[self._selected]

    def _step(self):
        if self._state == STATE_STARTUP:
            self._step_startup()
            return self._startup_animation.frame_ms
        if self._state == STATE_PASSCODE:
            self._step_passcode()
            return self._passcode.frame_ms
        if self._state == STATE_UNLOCK_CELEBRATION:
            self._step_unlock_celebration()
            return self._celebration.frame_ms
        if self._state == STATE_MENU:
            self._step_menu()
            return MENU_FRAME_MS
        self._step_game()
        return self._active_game.frame_ms

    def _step_startup(self):
        self._left_dial.clicks()
        self._right_dial.clicks()
        left_pressed = self._left_dial.was_pressed()
        right_pressed = self._right_dial.was_pressed()

        if self._wait_for_release:
            if not self._any_button_held():
                self._wait_for_release = False
        elif left_pressed or right_pressed:
            self._enter_passcode()
            return

        self._startup_animation.draw(self._strip)
        self._strip.show()

    def _step_passcode(self):
        left_clicks = self._left_dial.clicks()
        right_clicks = self._right_dial.clicks()
        left_pressed = self._left_dial.was_pressed()
        right_pressed = self._right_dial.was_pressed()

        if self._both_buttons_held_long_enough(self._passcode.frame_ms):
            self._return_to_startup()
            return

        if self._left_dial.is_pressed() and self._right_dial.is_pressed():
            left_pressed = False
            right_pressed = False

        self._passcode.update(left_clicks, left_pressed, right_clicks, right_pressed)
        if self._passcode.is_unlocked:
            self._start_unlock_celebration()
            return

        self._passcode.draw(self._strip)
        self._strip.show()

    def _step_unlock_celebration(self):
        self._drain_dials()
        self._celebration.draw(self._strip)
        self._strip.show()
        self._celebration_ms += self._celebration.frame_ms
        if self._celebration_ms >= UNLOCK_CELEBRATION_MS:
            self._enter_menu()

    def _step_menu(self):
        left_clicks = self._left_dial.clicks()
        right_clicks = self._right_dial.clicks()
        left_pressed = self._left_dial.was_pressed()
        right_pressed = self._right_dial.was_pressed()

        if self._wait_for_release:
            if not self._any_button_held():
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

    def _any_button_held(self):
        return self._left_dial.is_pressed() or self._right_dial.is_pressed()

    def _drain_dials(self):
        self._left_dial.clicks()
        self._right_dial.clicks()
        self._left_dial.was_pressed()
        self._right_dial.was_pressed()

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

    def _enter_passcode(self):
        self._state = STATE_PASSCODE
        self._exit_hold_ms = 0
        self._passcode.reset()
        print("Enter passcode: left dial moves, right dial picks color, press to submit.")

    def _return_to_startup(self):
        self._flash_exit()
        self._state = STATE_STARTUP
        self._exit_hold_ms = 0
        self._wait_for_release = True
        self._announce_startup()

    def _start_unlock_celebration(self):
        self._state = STATE_UNLOCK_CELEBRATION
        self._celebration = Rainbow()
        self._celebration_ms = 0

    def _enter_menu(self):
        self._state = STATE_MENU
        self._wait_for_release = self._any_button_held()
        self._announce_menu()

    def _start_selected_game(self):
        self._state = STATE_GAME
        self._exit_hold_ms = 0
        self._game_over_ms = 0
        self._active_game.reset()
        print(f"Playing: {self._active_game.name}")

    def _restart_game(self):
        self._game_over_ms = 0
        self._active_game.reset()
        print(f"Replay: {self._active_game.name}")

    def _return_to_menu(self):
        self._flash_exit()
        self._state = STATE_MENU
        self._exit_hold_ms = 0
        self._game_over_ms = 0
        self._wait_for_release = True
        self._announce_menu()

    def _flash_exit(self):
        self._strip.fill(EXIT_FLASH_COLOR)
        self._strip.show()
        sleep_ms(EXIT_FLASH_MS)

    def _announce_startup(self):
        print("Press either dial button to enter the passcode.")

    def _announce_menu(self):
        print("Turn either dial to pick a game, press to start. Hold both dials to exit.")
        print(f"Menu: {self._active_game.name}")


def wait_until_frame_is_over(frame_started_at, frame_ms):
    remaining_ms = frame_ms - ticks_diff(ticks_ms(), frame_started_at)
    if remaining_ms > 0:
        sleep_ms(remaining_ms)


main()
