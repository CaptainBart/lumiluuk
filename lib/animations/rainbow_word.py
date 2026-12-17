from colors import OFF
from font import character_cells

from animations.rainbow import Rainbow

FULL_RAINBOW_MS = 1000
LETTER_SHOW_MS = 300
LETTER_GAP_MS = 50
LETTER_SLOT_MS = LETTER_SHOW_MS + LETTER_GAP_MS


class RainbowWord:
    """Full rainbow, then a word spelled letter by letter in rainbow colors, then full rainbow."""

    frame_ms = Rainbow.frame_ms

    def __init__(self, word):
        self._word = word
        self._rainbow = Rainbow()
        self._elapsed_ms = 0

    @property
    def _word_ends_ms(self):
        return FULL_RAINBOW_MS + len(self._word) * LETTER_SLOT_MS

    @property
    def is_finished(self):
        return self._elapsed_ms >= self._word_ends_ms + FULL_RAINBOW_MS

    def draw(self, strip):
        if FULL_RAINBOW_MS <= self._elapsed_ms < self._word_ends_ms:
            self._draw_current_letter(strip)
            self._rainbow.advance()
        else:
            self._rainbow.draw(strip)
        self._elapsed_ms += self.frame_ms

    def _draw_current_letter(self, strip):
        strip.fill(OFF)
        position_in_word_ms = self._elapsed_ms - FULL_RAINBOW_MS
        if position_in_word_ms % LETTER_SLOT_MS >= LETTER_SHOW_MS:
            return
        letter = self._word[position_in_word_ms // LETTER_SLOT_MS]
        for x, y in character_cells(letter):
            strip.set(x, y, self._rainbow.color_at(x, y))
