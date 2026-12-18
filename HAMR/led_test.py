import spidev
import time
import math

# ==========================================
# LED SETTINGS
# ==========================================

LED_COUNT = 15
BRIGHTNESS = 0.1
FPS = 30
FLASH_DURATION = 0.15

# Wait for audio countdown to finish
START_TIME = 9.90

# Additional synchronization adjustment
SYNC_OFFSET = 0.0

# ==========================================
# HAMR TIMESTAMPS
# Already adjusted by -0.2 seconds
# ==========================================

BEEP_TIMES = [
    9.71, 18.92, 27.89, 36.86, 45.79,
    54.75, 63.72, 72.54, 80.92, 88.86,
    96.82, 104.79, 112.76, 120.72, 128.66,
    136.61, 144.36, 151.89, 159.39, 166.96,
    174.49, 182.02, 189.59, 197.11, 204.38,
    211.54, 218.71, 225.88, 233.04, 240.21,
    247.34, 254.51, 261.63, 268.58, 275.41,
    282.18, 289.04, 295.81, 302.64, 309.48,
    316.31, 323.09, 329.71, 336.21, 342.68,
    349.18, 355.68, 362.18, 368.71, 375.18,
    381.66, 388.04, 394.21, 400.41, 406.61,
    412.81, 419.04, 425.24, 431.44, 437.64,
    443.86, 449.94, 455.88, 461.84, 467.78,
    473.74, 479.71, 485.68, 491.61, 497.54,
    503.53, 509.31, 515.04, 520.74, 526.48,
    532.18, 537.88, 543.58, 549.34, 555.04,
    560.74, 566.46, 572.04, 577.54, 583.04,
    588.54, 594.04, 599.51, 604.98, 610.44,
    615.94, 621.44, 626.93, 632.31, 637.58,
    642.88, 648.14, 653.44, 658.71, 663.98,
    669.28, 674.51, 679.81, 685.11, 690.43,
    695.91, 701.01, 706.08, 711.18, 716.28,
    721.38, 726.48, 731.54, 736.64, 741.74,
    746.81, 751.89, 756.94, 761.88, 766.78,
    771.71, 776.61, 781.54, 786.48, 791.38,
    796.31, 801.18, 806.08, 811.01, 815.96,
    820.78, 825.54, 830.34, 835.08, 839.84,
    844.58, 849.34, 854.08, 858.84, 863.58,
    868.34, 873.08, 877.83, 882.51, 887.11,
    891.71, 896.31, 900.91, 905.51, 910.11,
    914.71, 919.28, 923.88, 928.51, 933.08,
    937.66, 942.21, 946.71, 951.14, 955.61,
    960.04, 964.54, 968.98, 973.38, 977.84,
    982.31, 986.74, 991.21, 995.64, 1000.09,
    1004.54, 1008.84, 1013.18, 1017.51, 1021.81,
    1026.18, 1030.44, 1034.74, 1039.08, 1043.41,
    1047.71, 1052.04, 1056.34, 1060.63, 1064.94,
    1069.14, 1073.31, 1077.51, 1081.68, 1085.84,
    1090.01, 1094.18, 1098.38, 1102.58, 1106.74,
    1110.94, 1115.14, 1119.31, 1123.46, 1127.68,
    1131.74, 1135.84, 1139.91, 1143.98, 1148.04,
    1152.08, 1156.18, 1160.21, 1164.24, 1168.34,
    1172.41, 1176.51, 1180.51, 1184.56, 1188.78,
    1192.71, 1196.68, 1200.64, 1204.58, 1208.58,
    1212.54, 1216.48, 1220.44, 1224.38, 1228.34,
    1232.28, 1236.21, 1240.18, 1244.11, 1248.03,
    1251.98, 1255.81, 1259.64, 1263.48, 1267.34,
    1271.21, 1275.04, 1278.88, 1282.74, 1286.58,
    1290.41, 1294.24, 1298.08, 1301.94, 1305.78
]

# ==========================================
# COLORS
# ==========================================

GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
OFF = (0, 0, 0)

# Two LEDs per color
COLORS = [
    GREEN,
    GREEN,
    YELLOW,
    YELLOW,
    RED,
    RED
]

# ==========================================
# SPI SETUP
# ==========================================

spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 2400000
spi.mode = 0

# ==========================================
# SEND DATA TO LED STRIP
# ==========================================

def show(pixels):

    data = bytearray()

    for red, green, blue in pixels:

        for channel in (green, red, blue):

            value = int(channel * BRIGHTNESS)
            encoded = 0

            for bit in range(7, -1, -1):

                if value & (1 << bit):
                    encoded = (encoded << 3) | 0b110
                else:
                    encoded = (encoded << 3) | 0b100

            data.extend(encoded.to_bytes(3, "big"))

    spi.xfer2(
        [0] * 150 +
        list(data) +
        [0] * 150
    )

    time.sleep(0.001)


# ==========================================
# DRAW AND FADE MOVING LEDS
# ==========================================

def draw(progress, direction):

    pixels = [
        [0, 0, 0]
        for _ in range(LED_COUNT)
    ]

    if direction == 1:
        start = 0
    else:
        start = LED_COUNT - 1

    # Ensure the trailing red LED reaches the end
    distance = LED_COUNT - 1 + len(COLORS) - 1

    head = start + direction * distance * progress

    for offset, color in enumerate(COLORS):

        position = head - offset * direction

        lower = math.floor(position)
        fraction = position - lower

        # Smooth fading between adjacent LEDs
        fade_positions = [
            (lower, 1 - fraction),
            (lower + 1, fraction)
        ]

        for index, weight in fade_positions:

            if 0 <= index < LED_COUNT:

                for channel in range(3):

                    pixels[index][channel] = min(
                        255,
                        pixels[index][channel]
                        + color[channel] * weight
                    )

    show(pixels)


# ==========================================
# SINGLE BLUE ARRIVAL FLASH
# ==========================================

def flash_blue(flash_end, direction):

    pixels = [OFF] * LED_COUNT

    # Flash the opposite side from the arrival
    if direction == 1:

        # Finished on the right
        # Flash the leftmost LED
        pixels[0] = BLUE

    else:

        # Finished on the left
        # Flash the rightmost LED
        pixels[LED_COUNT - 1] = BLUE

    show(pixels)

    # Maintain absolute timing
    time.sleep(
        max(0, flash_end - time.monotonic())
    )


# ==========================================
# HAMR TIMING AND DIRECTION CONTROL
# ==========================================

def start_hamr():

    session_start = time.monotonic()

    # Skip the first timestamp because it is
    # the starting cue, not an arrival beep
    arrival_times = BEEP_TIMES[1:]

    total_shuttles = len(arrival_times)

    print("==============================")
    print("       HAMR LED SYSTEM")
    print("==============================")

    print(f"Total shuttles: {total_shuttles}")
    print(f"Countdown ends: {START_TIME}")
    print(f"Sync offset: {SYNC_OFFSET}")

    previous_beep = START_TIME
    direction = 1

    # ======================================
    # WAIT FOR AUDIO COUNTDOWN
    # ======================================

    print("Waiting for audio countdown...")

    # Keep all LEDs completely off
    show([OFF] * LED_COUNT)

    countdown_end = (
        session_start
        + START_TIME
        + SYNC_OFFSET
    )

    time.sleep(
        max(
            0,
            countdown_end - time.monotonic()
        )
    )

    print("COUNTDOWN COMPLETE - START RUNNING!")

    # ======================================
    # START SHUTTLE ANIMATION
    # ======================================

    for number, arrival in enumerate(arrival_times, 1):

        # Account for previous blue flash
        if number == 1:

            travel_start = START_TIME

        else:

            travel_start = (
                previous_beep + FLASH_DURATION
            )

        duration = arrival - travel_start

        # Prevent invalid travel times
        if duration <= 0:

            raise ValueError(
                f"Invalid shuttle duration: {duration}"
            )

        print(
            f"Shuttle {number}/{total_shuttles} | "
            f"Travel time: {duration:.2f} seconds"
        )

        while True:

            elapsed = (
                time.monotonic()
                - session_start
                - SYNC_OFFSET
            )

            progress = (
                elapsed - travel_start
            ) / duration

            progress = min(
                1.0,
                max(0.0, progress)
            )

            # Check whether arrival time has been reached
            if progress >= 1.0:

                # Finish movement at the endpoint
                draw(1.0, direction)

                # Flash one LED on the opposite side
                flash_blue(
                    session_start
                    + arrival
                    + SYNC_OFFSET
                    + FLASH_DURATION,
                    direction
                )

                print("BEEP - REVERSE DIRECTION")

                break

            # Display moving green, yellow and red LEDs
            draw(progress, direction)

            remaining = (
                session_start
                + arrival
                + SYNC_OFFSET
                - time.monotonic()
            )

            time.sleep(
                max(
                    0,
                    min(1 / FPS, remaining)
                )
            )

        # Save current timestamp
        previous_beep = arrival

        # Reverse direction
        direction *= -1

    print("HAMR test complete")


# ==========================================
# MAIN PROGRAM
# ==========================================

try:

    # Clear all LEDs at startup
    show([OFF] * LED_COUNT)

    # Start HAMR animation
    start_hamr()

except KeyboardInterrupt:

    print("HAMR test stopped")

finally:

    # Turn off all LEDs
    show([OFF] * LED_COUNT)

    spi.close()

    print("LEDs turned off")