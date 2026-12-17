# ruff: noqa: F821
# pyright: reportUndefinedVariable=false
# The PIO assembler names (jmp, mov, ...) are injected by rp2.asm_pio.

import rp2
from machine import Pin

PIO_FREQUENCY_HZ = 1_000_000
# Measured on the real Board: these encoders give 2 quadrature transitions per detent click.
TRANSITIONS_PER_CLICK = 2
COUNTER_SPAN = 1 << 32
COUNTER_HALF_SPAN = COUNTER_SPAN // 2


@rp2.asm_pio(in_shiftdir=rp2.PIO.SHIFT_LEFT)
def count_rotation():
    # Jump table: previous DT/CLK bits followed by current DT/CLK bits.
    jmp("publish")
    jmp("increment")
    jmp("decrement")
    jmp("publish")
    jmp("decrement")
    jmp("publish")
    jmp("publish")
    jmp("increment")
    jmp("increment")
    jmp("publish")
    jmp("publish")
    jmp("decrement")
    jmp("publish")
    jmp("decrement")
    jmp("increment")
    jmp("publish")

    label("decrement")
    jmp(y_dec, "publish")
    label("publish")
    mov(isr, y)
    push(noblock)
    label("sample")
    mov(isr, null)
    in_(pins, 2)
    mov(x, isr)
    mov(isr, osr)
    in_(x, 2)
    mov(osr, x)
    mov(pc, isr)

    label("increment")
    mov(y, invert(y))
    jmp(y_dec, "increment_done")
    label("increment_done")
    mov(y, invert(y))
    jmp("publish")
    # Fill all 32 slots so the computed jump table is loaded at address zero.
    nop()
    nop()


class Dial:
    """A rotary encoder with push button. Each Dial needs its own state machine id."""

    def __init__(self, state_machine_id, clk_pin, dt_pin, button_pin):
        if dt_pin != clk_pin + 1:
            raise ValueError("the PIO reader needs DT right after CLK")
        clk = Pin(clk_pin, Pin.IN, Pin.PULL_UP)
        Pin(dt_pin, Pin.IN, Pin.PULL_UP)
        self._button = Pin(button_pin, Pin.IN, Pin.PULL_UP)
        self._button_was_down = False
        self._state_machine = rp2.StateMachine(
            state_machine_id, count_rotation, freq=PIO_FREQUENCY_HZ, in_base=clk
        )
        self._start_counting_from_current_position()
        self._last_count = 0
        self._leftover_transitions = 0

    def clicks(self):
        """Whole clicks turned since the last call, clockwise positive."""
        self._leftover_transitions += self._transitions_since_last_call()
        whole_clicks = abs(self._leftover_transitions) // TRANSITIONS_PER_CLICK
        if self._leftover_transitions < 0:
            whole_clicks = -whole_clicks
        self._leftover_transitions -= whole_clicks * TRANSITIONS_PER_CLICK
        return whole_clicks

    def is_pressed(self):
        """True while the button is held down."""
        return self._button.value() == 0

    def was_pressed(self):
        """True once per press, when the button goes down since the last call."""
        button_is_down = self.is_pressed()
        just_pressed = button_is_down and not self._button_was_down
        self._button_was_down = button_is_down
        return just_pressed

    def close(self):
        self._state_machine.active(0)

    def _start_counting_from_current_position(self):
        machine = self._state_machine
        machine.exec("set(y, 0)")
        machine.exec("mov(isr, null)")
        machine.exec("in_(pins, 2)")
        machine.exec("mov(osr, isr)")
        machine.active(1)

    def _transitions_since_last_call(self):
        machine = self._state_machine
        # The PIO program keeps pushing its count; skip the stale ones.
        for _ in range(machine.rx_fifo()):
            machine.get()
        count = machine.get()
        # The count wraps around at 32 bits, so take the shortest way round.
        difference = (count - self._last_count + COUNTER_HALF_SPAN) % COUNTER_SPAN
        self._last_count = count
        return difference - COUNTER_HALF_SPAN
