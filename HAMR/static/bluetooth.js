
const scanButton = document.getElementById("scanButton");
const statusText = document.getElementById("status");
const speakerList = document.getElementById("speakerList");
const connectionStatus =
    document.getElementById("connectionStatus");


async function request(url, options = {}) {
    const response = await fetch(url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Request failed");
    }

    return data;
}


async function updateStatus() {
    try {
        const data = await request("/status");

        connectionStatus.replaceChildren();

        if (data.connected) {
            connectionStatus.className = "connected";

            data.devices.forEach(device => {
                const name = document.createElement("p");

                name.textContent =
                    "Connected: " + device.name;

                const button =
                    document.createElement("button");

                button.textContent = "Disconnect";

                button.onclick = () =>
                    changeConnection(device, false);

                connectionStatus.append(name, button);
            });

        } else {
            connectionStatus.className = "disconnected";
            connectionStatus.textContent =
                "No Bluetooth device connected";
        }

    } catch (error) {
        connectionStatus.textContent = error.message;
    }
}


async function changeConnection(device, connect) {
    const action = connect ? "connect" : "disconnect";

    scanButton.disabled = true;
    speakerList.replaceChildren();

    statusText.textContent =
        action + " : " + device.name + "...";

    try {
        await request("/" + action, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                mac: device.mac
            })
        });

        statusText.textContent = "Request completed";

    } catch (error) {
        statusText.textContent = error.message;
    } finally {
        scanButton.disabled = false;
        await updateStatus();
    }
}


scanButton.addEventListener("click", async () => {
    scanButton.disabled = true;
    speakerList.replaceChildren();

    statusText.textContent = "Scanning...";

    try {
        const data = await request("/scan");

        statusText.textContent =
            `Found ${data.devices.length} devices`;

        data.devices.forEach(device => {
            const button =
                document.createElement("button");

            button.textContent = "Connect: " + device.name;

            button.onclick = () =>
                changeConnection(device, true);

            speakerList.appendChild(button);
        });

    } catch (error) {
        statusText.textContent = error.message;
    } finally {
        scanButton.disabled = false;
    }
});


updateStatus();
setInterval(updateStatus, 5000);
