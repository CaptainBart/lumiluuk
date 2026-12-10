from machine import Pin


class Led:
    def __init__(self, pin="LED"):
        self._pin = Pin(pin, Pin.OUT)

    def on(self):
        self._pin.value(1)

    def off(self):
        self._pin.value(0)

    def toggle(self):
        self._pin.toggle()
