import subprocess
import threading
import time
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

AUDIO_FILE = BASE_DIR / "HAMR.m4a"
LED_FILE = BASE_DIR / "led_test.py"

START_DELAY = 9.2

audio_process = None
led_process = None

stop_event = threading.Event()
lock = threading.RLock()


def is_playing():

    return (
        audio_process is not None
        and audio_process.poll() is None
    )


def start_audio():

    global audio_process

    with lock:

        if is_playing():
            return True

        stop_audio()

        if not AUDIO_FILE.is_file():
            print("ERROR: Audio file not found")
            return False

        if not LED_FILE.is_file():
            print("ERROR: LED file not found")
            return False

        stop_event.clear()

        try:

            audio_process = subprocess.Popen([
                "mpv",
                "--no-video",
                "--no-input-terminal",
                str(AUDIO_FILE)
            ])

            print("Audio started")
            print("Waiting 9.7 seconds before starting LEDs")

            threading.Thread(
                target=start_leds,
                args=(audio_process,),
                daemon=True
            ).start()

            return True

        except Exception as error:

            print("HAMR ERROR:", error)
            stop_audio()
            return False


def start_leds(session_audio):

    global led_process

    # Wait without blocking the website
    if stop_event.wait(START_DELAY):
        return

    with lock:

        if stop_event.is_set():
            return

        if audio_process is not session_audio:
            return

        if not is_playing():

            print("ERROR: Audio failed to start")
            print("Please restart the HAMR session")
            return

        try:

            led_process = subprocess.Popen([
                sys.executable,
                "-u",
                str(LED_FILE)
            ])

            print("Countdown complete")
            print("LEDs started")

        except Exception as error:

            print("LED ERROR:", error)
            stop_audio()


def stop_audio():

    global audio_process
    global led_process

    with lock:

        stop_event.set()

        if led_process is not None:

            if led_process.poll() is None:

                led_process.send_signal(2)

                try:
                    led_process.wait(timeout=3)

                except subprocess.TimeoutExpired:
                    led_process.kill()
                    led_process.wait()

            led_process = None

        if audio_process is not None:

            if audio_process.poll() is None:

                audio_process.terminate()

                try:
                    audio_process.wait(timeout=3)

                except subprocess.TimeoutExpired:
                    audio_process.kill()
                    audio_process.wait()

            audio_process = None

        print("HAMR stopped")


def reset_audio():

    stop_audio()
    print("HAMR reset")


def main():

    print("==============================")
    print("        HAMR TRAINER")
    print("==============================")

    print("LED count: 15")
    print("Track length: 20 meters")
    print("LED start delay: 9.7 seconds")
    print("Web port: 5000")

    import web

    # Connect existing website controls
    # to the functions in main.py
    web.start_audio = start_audio
    web.stop_audio = stop_audio
    web.reset_audio = reset_audio
    web.is_playing = is_playing

    print("System ready")
    print("Waiting for Bluetooth connection")

    try:
        web.start_web_server()

    finally:
        stop_audio()


if __name__ == "__main__":
    main()