const button = document.getElementById("helloButton");
const message = document.getElementById("message");

button.addEventListener("click", async function() {
    message.textContent = "Connecting to Velto Backend...";

    try {
        const response = await fetch("/api/hello");

        if (!response.ok) {
            throw new Error("Request failed");
        }

        const data = await response.json();
        message.textContent = data.message;
    } catch (error) {
        message.textContent = "Unable to connect to Velto Backend";
    }
});
