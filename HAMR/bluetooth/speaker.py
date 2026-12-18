
import subprocess
import re
import threading

bluetooth_lock = threading.RLock()


# ==============================
# BLUETOOTH COMMANDS
# ==============================

def bluetooth_command(*args):
    result = subprocess.run(
        ["bluetoothctl", *args],
        capture_output=True,
        text=True,
        timeout=50
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip()
            or result.stdout.strip()
            or "Bluetooth command failed"
        )

    return result.stdout


# ==============================
# VALIDATE DEVICE ADDRESS
# ==============================

def validate_mac(mac):
    if not re.fullmatch(
        r"([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}",
        mac
    ):
        raise ValueError("Invalid Bluetooth address")


# ==============================
# READ DEVICE LIST
# ==============================

def parse_devices(output):
    devices = []

    for line in output.splitlines():
        if line.startswith("Device "):
            parts = line.split(" ", 2)

            if len(parts) == 3:
                devices.append({
                    "mac": parts[1],
                    "name": parts[2]
                })

    return devices


# ==============================
# SCAN FOR BLUETOOTH DEVICES
# ==============================

def scan_speakers():
    with bluetooth_lock:
        bluetooth_command("power", "on")

        print("Scanning for Bluetooth devices...")

        bluetooth_command(
            "--timeout", "10",
            "scan", "on"
        )

        output = bluetooth_command("devices")

        devices = parse_devices(output)

        print("Devices found:", len(devices))

        return devices


# ==============================
# CONNECT BLUETOOTH SPEAKER
# ==============================

def connect_speaker(mac):
    validate_mac(mac)

    with bluetooth_lock:
        bluetooth_command("power", "on")

        print("Connecting to:", mac)

        info = bluetooth_command("info", mac)

        if "Paired: yes" not in info:
            print("Pairing device...")

            bluetooth_command(
                "--agent", "NoInputNoOutput",
                "--timeout", "40",
                "pair", mac
            )

        print("Trusting device...")
        bluetooth_command("trust", mac)

        info = bluetooth_command("info", mac)

        if "Connected: yes" not in info:
            bluetooth_command("connect", mac)

        info = bluetooth_command("info", mac)

        if "Connected: yes" not in info:
            raise RuntimeError(
                "Speaker failed to connect"
            )

        print("Bluetooth connected!")

        return get_status()


# ==============================
# DISCONNECT BLUETOOTH SPEAKER
# ==============================

def disconnect_speaker(mac):
    validate_mac(mac)

    with bluetooth_lock:
        bluetooth_command("disconnect", mac)

        print("Bluetooth disconnected")

        return get_status()


# ==============================
# BLUETOOTH CONNECTION STATUS
# ==============================

def get_status():
    output = bluetooth_command(
        "devices", "Connected"
    )

    devices = parse_devices(output)

    return {
        "connected": bool(devices),
        "devices": devices
    }
