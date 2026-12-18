import time
from rpi_ws281x import PixelStrip, Color

LED_COUNT = 10
LED_PIN = 18
LED_BRIGHTNESS = 25

strip = PixelStrip(
    LED_COUNT,
    LED_PIN,
    brightness=LED_BRIGHTNESS
)

strip.begin()

def set_color(red, green, blue):
    for i in range(LED_COUNT):
        strip.setPixelColor(i, Color(red, green, blue))
    strip.show()

try:
    while True:
        set_color(0, 255, 0)
        time.sleep(2)

        set_color(255, 255, 0)
        time.sleep(2)

        set_color(255, 0, 0)
        time.sleep(2)

        set_color(0, 0, 255)
        time.sleep(2)

        set_color(0, 0, 0)
        time.sleep(2)

except KeyboardInterrupt:
    set_color(0, 0, 0)