import { api } from "./api.js";

const app = document.querySelector(".app");
const chat = document.getElementById("chat");
const statusText = document.getElementById("status");
const form = document.getElementById("chat-form");
const userInputText = document.getElementById("user-input");
const userInputBtn = document.getElementById("user-input-btn");

function addMessage(sender, text) {
    document.getElementById("empty-state")?.remove();
    const bubble = document.createElement("div");
    bubble.className = `message ${sender}`;
    bubble.textContent = text; // textContent, so replies are never run as HTML
    chat.appendChild(bubble);
    chat.scrollTop = chat.scrollHeight;
    return bubble;
}

function setThinking(isThinking) {
    app.classList.toggle("thinking", isThinking);
    statusText.textContent = isThinking ? "thinking..." : "online";
    userInputBtn.disabled = isThinking;
}

// a form submit covers both the button and the Enter key
form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = userInputText.value.trim();
    if (!message || userInputBtn.disabled) return;

    userInputText.value = "";
    addMessage("user", message);
    const reply = addMessage("jarvis pending", "...");
    setThinking(true);

    try {
        const response = await api("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message }),
        });
        reply.textContent = response;
        reply.classList.remove("pending");
    } catch (err) {
        reply.textContent = err.message;
        reply.className = "message jarvis error";
    } finally {
        setThinking(false);
        chat.scrollTop = chat.scrollHeight;
    }
});
