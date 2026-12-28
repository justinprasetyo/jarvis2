import { api } from "./api.js";

const outputText = document.getElementById("jarvis-output");
const userInputText = document.getElementById("user-input");
const userInputBtn = document.getElementById("user-input-btn");

userInputBtn.addEventListener('click', async () => {
    console.log(userInputText.value)
    const response = await api('/api/chat', {
        method: 'POST',
        headers: {
            'Content-type': 'application/json'
        },
        body: JSON.stringify({
            'message': userInputText.value
            })
        })
    console.log(response);
})


