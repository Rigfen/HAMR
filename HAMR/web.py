
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json

from bluetooth.speaker import (
    scan_speakers,
    connect_speaker,
    disconnect_speaker,
    get_status
)

from audio import (
    start_audio,
    stop_audio,
    reset_audio,
    is_playing
)

BASE_DIR = Path(__file__).resolve().parent

HOST = "0.0.0.0"
PORT = 5000


class HAMRServer(BaseHTTPRequestHandler):

    # ==============================
    # FILE RESPONSES
    # ==============================

    def send_file(self, file_path, content_type):

        if not file_path.is_file():
            self.send_error(404, "File not found")
            return

        content = file_path.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        self.wfile.write(content)

    # ==============================
    # JSON RESPONSES
    # ==============================

    def send_json(self, data, status=200):

        content = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        self.wfile.write(content)

    # ==============================
    # GET REQUESTS
    # ==============================

    def do_GET(self):

        path = urlsplit(self.path).path

        # Bluetooth webpage
        if path in ("/", "/bluetooth"):

            self.send_file(
                BASE_DIR / "templates" / "bluetooth.html",
                "text/html; charset=utf-8"
            )

        # HAMR control webpage
        elif path == "/hamr":

            self.send_file(
                BASE_DIR / "templates" / "hamr.html",
                "text/html; charset=utf-8"
            )

        # CSS stylesheet
        elif path == "/static/style.css":

            self.send_file(
                BASE_DIR / "static" / "style.css",
                "text/css"
            )

        # Bluetooth JavaScript
        elif path == "/static/bluetooth.js":

            self.send_file(
                BASE_DIR / "static" / "bluetooth.js",
                "application/javascript"
            )

        # HAMR JavaScript
        elif path == "/static/hamr.js":

            self.send_file(
                BASE_DIR / "static" / "hamr.js",
                "application/javascript"
            )

        # Scan Bluetooth devices
        elif path == "/scan":

            try:
                devices = scan_speakers()

                self.send_json({
                    "devices": devices
                })

            except Exception as error:

                self.send_json({
                    "error": str(error)
                }, 500)

        # Bluetooth connection status
        elif path == "/status":

            try:
                self.send_json(get_status())

            except Exception as error:

                self.send_json({
                    "error": str(error)
                }, 500)

        # HAMR audio status
        elif path == "/hamr-status":

            self.send_json({
                "playing": is_playing()
            })

        # Unknown page
        else:
            self.send_error(404, "Page not found")

    # ==============================
    # POST REQUESTS
    # ==============================

    def do_POST(self):

        path = urlsplit(self.path).path

        try:

            # ==========================
            # START HAMR
            # ==========================

            if path == "/start":

                print("Starting HAMR...")

                start_audio()

                self.send_json({
                    "playing": is_playing()
                })

            # ==========================
            # STOP HAMR
            # ==========================

            elif path == "/stop":

                print("Stopping HAMR...")

                stop_audio()

                self.send_json({
                    "playing": False
                })

            # ==========================
            # RESET HAMR
            # ==========================

            elif path == "/reset":

                print("Resetting HAMR...")

                reset_audio()

                self.send_json({
                    "playing": False
                })

            # ==========================
            # BLUETOOTH CONTROLS
            # ==========================

            elif path in ("/connect", "/disconnect"):

                length = int(
                    self.headers.get("Content-Length", 0)
                )

                if length <= 0 or length > 4096:

                    self.send_json({
                        "error": "Invalid request size"
                    }, 400)

                    return

                data = json.loads(
                    self.rfile.read(length).decode("utf-8")
                )

                mac = data.get("mac", "")

                if not mac:

                    self.send_json({
                        "error": "No Bluetooth device selected"
                    }, 400)

                    return

                # Connect Bluetooth speaker
                if path == "/connect":

                    print("Connecting to:", mac)

                    result = connect_speaker(mac)

                    self.send_json(result)

                # Disconnect Bluetooth speaker
                elif path == "/disconnect":

                    print("Disconnecting from:", mac)

                    result = disconnect_speaker(mac)

                    self.send_json(result)

            else:

                self.send_json({
                    "error": "Unknown request"
                }, 404)

        except Exception as error:

            print("Error:", error)

            self.send_json({
                "error": str(error)
            }, 500)


# ==============================
# START WEB SERVER
# ==============================

def start_web_server():

    server = ThreadingHTTPServer(
        (HOST, PORT),
        HAMRServer
    )

    print("=" * 40)
    print("        HAMR TRAINER SERVER")
    print("=" * 40)
    print("Server running on port", PORT)
    print("Bluetooth page: /bluetooth")
    print("HAMR control page: /hamr")
    print("=" * 40)

    try:

        server.serve_forever()

    except KeyboardInterrupt:

        print("Stopping HAMR server...")

    finally:

        stop_audio()
        server.server_close()


if __name__ == "__main__":
    start_web_server()
