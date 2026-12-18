
// ==============================
// PAGE ELEMENTS
// ==============================

const connectionStatus = document.getElementById("connectionStatus");
const runStatus = document.getElementById("runStatus");

const startButton = document.getElementById("startButton");
const stopButton = document.getElementById("stopButton");
const resetButton = document.getElementById("resetButton");


// ==============================
// BLUETOOTH STATUS
// ==============================

async function checkBluetoothStatus() {
    try {
        const response = await fetch("/status");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        if (data.connected) {
            connectionStatus.textContent =
                "Connected: " + data.devices[0].name;

            connectionStatus.className = "status connected";

        } else {
            connectionStatus.textContent =
                "No Bluetooth speaker connected";

            connectionStatus.className = "status disconnected";
        }

    } catch (error) {
        connectionStatus.textContent =
            "Unable to check Bluetooth status";

        connectionStatus.className = "status disconnected";
    }
}


// ==============================
// HAMR CONTROLS
// ==============================

async function controlHAMR(action) {

    startButton.disabled = true;
    stopButton.disabled = true;
    resetButton.disabled = true;

    try {
        const response = await fetch("/" + action, {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        if (action === "start") {
            runStatus.textContent = data.playing
                ? "HAMR running"
                : "Audio failed to start";
        }

        if (action === "stop") {
            runStatus.textContent = "HAMR stopped";
        }

        if (action === "reset") {
            runStatus.textContent = "Ready to start";

            document.getElementById("timer").textContent =
                "00:00";
        }

    } catch (error) {
        runStatus.textContent = "Error: " + error.message;

    } finally {
        startButton.disabled = false;
        stopButton.disabled = false;
        resetButton.disabled = false;
    }
}


// ==============================
// BUTTON EVENTS
// ==============================

startButton.addEventListener("click", () => {
    controlHAMR("start");
});

stopButton.addEventListener("click", () => {
    controlHAMR("stop");
});

resetButton.addEventListener("click", () => {
    controlHAMR("reset");
});


// ==============================
// INITIALIZE PAGE
// ==============================

checkBluetoothStatus();

setInterval(checkBluetoothStatus, 5000);
