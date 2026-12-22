// Where the Flask backend lives: same origin by default; the GitHub Pages build
// sets window.MEDIBOT_API_BASE to the Render URL.
const API_BASE = window.MEDIBOT_API_BASE || "";

async function sendMessage() {

    let input = document.getElementById("userInput");

    let message = input.value;

    if(message.trim() === ""){
        return;
    }

    let chatBox = document.getElementById("chatBox");

    // USER MESSAGE

    let userMessage = document.createElement("div");

    userMessage.classList.add("message", "user");

    userMessage.innerText = message;

    chatBox.appendChild(userMessage);

    // CLEAR INPUT

    input.value = "";

    // BOT LOADING MESSAGE

    let botMessage = document.createElement("div");

    botMessage.classList.add("message", "bot");

    botMessage.innerText = "Typing...";

    chatBox.appendChild(botMessage);

    // AUTO SCROLL

    chatBox.scrollTop = chatBox.scrollHeight;

    try {

        // API CALL

        // free hosting sleeps when idle: tell the user if the first reply is slow
        const slowTimer = setTimeout(() => {
            botMessage.innerText = "Waking up the server, this can take up to a minute...";
        }, 5000);

        const response = await fetch(API_BASE + "/get", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        clearTimeout(slowTimer);

        if (!response.ok) {
            throw new Error("Server returned " + response.status);
        }

        const data = await response.json();

        // SHOW RESPONSE

        botMessage.innerText = data.response;

    }

    catch(error){

        botMessage.innerText = "Error connecting to backend.";

        console.log(error);
    }

    chatBox.scrollTop = chatBox.scrollHeight;
}