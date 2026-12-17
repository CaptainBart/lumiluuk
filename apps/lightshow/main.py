from time import sleep_ms, ticks_diff, ticks_ms

from animations import Breath, Bursts, Fire, Rain, Rainbow, Twinkle
from animations.breath import COLOR_MODE_COUNT as BREATH_COLOR_MODES
from animations.bursts import COLOR_MODE_COUNT as BURSTS_COLOR_MODES
from animations.fire import PALETTE_COUNT as FIRE_PALETTES
from animations.rain import COLOR_MODE_COUNT as RAIN_COLOR_MODES
from animations.twinkle import PALETTE_COUNT as TWINKLE_PALETTES
from dial import Dial
from grid import ROWS
from strip import Strip

LEFT_DIAL = {"state_machine_id": 0, "clk_pin": 2, "dt_pin": 3, "button_pin": 4}
RIGHT_DIAL = {"state_machine_id": 1, "clk_pin": 6, "dt_pin": 7, "button_pin": 8}

SELECTION_MARKER_CELL = (0, ROWS - 1)  # top-left
SELECTION_MARKER_COLOR = (255, 255, 255)
SELECTION_MARKER_BLINK_MS = 300


def main():
    strip = Strip()
    left_dial = Dial(**LEFT_DIAL)
    right_dial = Dial(**RIGHT_DIAL)
    try:
        LightShow(strip, left_dial, right_dial).run()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        strip.clear()
        left_dial.close()
        right_dial.close()


class LightShow:
    """Pick an Animation with the right Dial, press it to select, then tweak with both Dials."""

    def __init__(self, strip, left_dial, right_dial):
        self._strip = strip
        self._left_dial = left_dial
        self._right_dial = right_dial
        self._choices = build_choices()
        self._current = 0
        self._is_selecting = True
        self._announce_selection_mode()

    def run(self):
        while True:
            frame_started_at = ticks_ms()
            self._handle_dials()
            self._draw_frame()
            wait_until_frame_is_over(frame_started_at, self._choice.animation.frame_ms)

    @property
    def _choice(self):
        return self._choices[self._current]

    def _handle_dials(self):
        left_clicks = self._left_dial.clicks()
        right_clicks = self._right_dial.clicks()
        if self._right_dial.was_pressed():
            self._toggle_selecting()
        elif self._is_selecting:
            self._preview_next_choice(right_clicks)
        else:
            self._choice.tweak_left(left_clicks)
            self._choice.tweak_right(right_clicks)

    def _toggle_selecting(self):
        self._is_selecting = not self._is_selecting
        if self._is_selecting:
            self._announce_selection_mode()
        else:
            print(f"Selected {self._choice.name}. {self._choice.help_text()}")

    def _preview_next_choice(self, clicks):
        if clicks:
            self._current = (self._current + clicks) % len(self._choices)
            print(f"Preview: {self._choice.name}")

    def _announce_selection_mode(self):
        print("Turn the right dial to preview, press it to select.")
        print(f"Preview: {self._choice.name}")

    def _draw_frame(self):
        self._choice.animation.draw(self._strip)
        if self._is_selecting and marker_is_lit():
            self._strip.set(*SELECTION_MARKER_CELL, SELECTION_MARKER_COLOR)
        self._strip.show()


def wait_until_frame_is_over(frame_started_at, frame_ms):
    remaining_ms = frame_ms - ticks_diff(ticks_ms(), frame_started_at)
    if remaining_ms > 0:
        sleep_ms(remaining_ms)


def marker_is_lit():
    return (ticks_ms() // SELECTION_MARKER_BLINK_MS) % 2 == 0


class Tweak:
    """What turning a Dial does: change one attribute of an Animation, within limits."""

    def __init__(self, label, attribute, low, high, step=1, wraps=False):
        self.label = label
        self.attribute = attribute
        self.low = low
        self.high = high
        self.step = step
        self.wraps = wraps

    def apply(self, animation, clicks):
        value = getattr(animation, self.attribute) + clicks * self.step
        if self.wraps:
            value = self.low + (value - self.low) % (self.high - self.low + 1)
        else:
            value = min(max(value, self.low), self.high)
        setattr(animation, self.attribute, value)


class Choice:
    """An Animation that can be selected, and what each Dial does to it."""

    def __init__(self, name, animation, left_tweak, right_tweak):
        self.name = name
        self.animation = animation
        self._left_tweak = left_tweak
        self._right_tweak = right_tweak

    def tweak_left(self, clicks):
        if clicks:
            self._left_tweak.apply(self.animation, clicks)

    def tweak_right(self, clicks):
        if clicks:
            self._right_tweak.apply(self.animation, clicks)

    def help_text(self):
        return f"Left dial: {self._left_tweak.label}. Right dial: {self._right_tweak.label}."


def build_choices():
    return (
        Choice(
            "Rainbow",
            Rainbow(),
            Tweak("speed and direction", "speed", low=-16, high=16),
            Tweak("band width", "spread", low=0, high=64, step=4),
        ),
        Choice(
            "Fire",
            Fire(),
            Tweak("flame height", "height", low=1, high=8),
            Tweak("flame color", "palette", low=0, high=FIRE_PALETTES - 1, wraps=True),
        ),
        Choice(
            "Rain",
            Rain(),
            Tweak("rain density", "density", low=1, high=10),
            Tweak("drop color", "color_mode", low=0, high=RAIN_COLOR_MODES - 1, wraps=True),
        ),
        Choice(
            "Breath",
            Breath(),
            Tweak("breathing speed", "speed", low=1, high=10),
            Tweak("color", "color_mode", low=0, high=BREATH_COLOR_MODES - 1, wraps=True),
        ),
        Choice(
            "Twinkle",
            Twinkle(),
            Tweak("number of stars", "density", low=1, high=10),
            Tweak("palette", "palette", low=0, high=TWINKLE_PALETTES - 1, wraps=True),
        ),
        Choice(
            "Bursts",
            Bursts(),
            Tweak("burst rate", "rate", low=1, high=10),
            Tweak("color palette", "color_mode", low=0, high=BURSTS_COLOR_MODES - 1, wraps=True),
        ),
    )


main()
