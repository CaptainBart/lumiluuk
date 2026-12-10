from machine import Pin
from neopixel import NeoPixel
from time import sleep_ms

COLUMNS = 6
ROWS = 8
BRIGHTNESS = 115
FRAME_MS = 10
HUE_STEP = 6
DIAGONAL_SPREAD = 20
OFF = (0, 0, 0)


def wheel(hue):
    hue &= 255
    segment, offset = divmod(hue * 3, 256)
    rising = offset * BRIGHTNESS // 255
    falling = BRIGHTNESS - rising
    if segment == 0:
        return (falling, rising, 0)
    if segment == 1:
        return (0, falling, rising)
    return (rising, 0, falling)


def pixel_index(column, row):
    return column * ROWS + (row if column % 2 == 0 else ROWS - 1 - row)


def main():
    pixels = NeoPixel(Pin(15), COLUMNS * ROWS)
    offset = 0
    print("Rainbow running; Ctrl+C: stop.")
    try:
        while True:
            for column in range(COLUMNS):
                for row in range(ROWS):
                    hue = (column + row) * DIAGONAL_SPREAD - offset
                    pixels[pixel_index(column, row)] = wheel(hue)
            pixels.write()
            offset = (offset + HUE_STEP) & 255
            sleep_ms(FRAME_MS)
    except KeyboardInterrupt:
        print("Rainbow stopped.")
    finally:
        pixels.fill(OFF)
        pixels.write()


if __name__ == "__main__":
    main()
