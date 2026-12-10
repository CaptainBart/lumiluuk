from time import sleep

from leds import Led

led = Led()

while True:
    led.toggle()
    sleep(0.5)
