import subprocess
import sys
import signal
import time
from pathlib import Path

# ==========================================
# FILE LOCATIONS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

AUDIO_FILE = BASE_DIR / "HAMR.m4a"
LED_FILE = BASE_DIR / "led_test.py"

# Running processes
audio_process = None
led_process = None


# ==========================================
# CHECK PLAYBACK STATUS
# ==========================================

def is_playing():

    return (
        audio_process is not None
        and audio_process.poll() is None
    )


# ==========================================
# START AUDIO AND LEDS
# ==========================================

def start_audio():

    global audio_process
    global led_process

    # Prevent multiple sessions
    if is_playing():
        print("HAMR is already running")
        return True

    print("Starting HAMR...")
    print("Audio file:", AUDIO_FILE)
    print("LED file:", LED_FILE)

    # Check audio file
    if not AUDIO_FILE.is_file():
        print("ERROR: Audio file not found!")
        return False

    # Check LED file
    if not LED_FILE.is_file():
        print("ERROR: LED file not found!")
        return False

    # Clear any previous processes
    stop_audio()

    try:

        # Start audio playback
        audio_process = subprocess.Popen([
            "mpv",
            "--no-video",
            "--no-input-terminal",
            str(AUDIO_FILE)
        ])

        # Start LED animation
        led_process = subprocess.Popen([
            sys.executable,
            "-u",
            str(LED_FILE)
        ])

        # Check that both processes started
        time.sleep(0.5)

        if audio_process.poll() is not None:
            print("ERROR: Audio stopped unexpectedly")
            print("Exit code:", audio_process.returncode)
            stop_audio()
            return False

        if led_process.poll() is not None:
            print("ERROR: LED program stopped unexpectedly")
            print("Exit code:", led_process.returncode)
            stop_audio()
            return False

        print("Audio started successfully!")
        print("LEDs started successfully!")
        print("HAMR is running!")

        return True

    except Exception as error:

        print("HAMR START ERROR:", error)

        stop_audio()

        return False


# ==========================================
# STOP AUDIO AND LEDS
# ==========================================

def stop_audio():

    global audio_process
    global led_process

    # Stop audio playback
    if audio_process is not None:

        if audio_process.poll() is None:

            audio_process.terminate()

            try:
                audio_process.wait(timeout=3)

            except subprocess.TimeoutExpired:
                audio_process.kill()
                audio_process.wait()

        audio_process = None

    # Stop LED animation
    if led_process is not None:

        if led_process.poll() is None:

            # Allow LED program to clear the strip
            led_process.send_signal(signal.SIGINT)

            try:
                led_process.wait(timeout=3)

            except subprocess.TimeoutExpired:

                led_process.terminate()

                try:
                    led_process.wait(timeout=2)

                except subprocess.TimeoutExpired:
                    led_process.kill()
                    led_process.wait()

        led_process = None


# ==========================================
# RESET HAMR
# ==========================================

def reset_audio():

    stop_audio()

    print("HAMR reset")


# ==========================================
# CHECK PROCESS STATUS
# ==========================================

def check_status():

    print(
        "Audio status:",
        audio_process.poll()
        if audio_process is not None
        else "Not started"
    )

    print(
        "LED status:",
        led_process.poll()
        if led_process is not None
        else "Not started"
    )


# ==========================================
# STANDALONE THONNY TEST
# ==========================================

if __name__ == "__main__":

    print("HAMR audio and LED test")
    print("-----------------------")

    try:

        if start_audio():

            while True:

                if not is_playing():
                    print("Audio playback ended")
                    break

                if led_process.poll() is not None:
                    print("LED program ended")
                    break

                time.sleep(1)

    except KeyboardInterrupt:

        print("Test stopped by user")

    finally:

        stop_audio()

        print("HAMR STOPPED")