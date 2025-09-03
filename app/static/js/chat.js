document.addEventListener("DOMContentLoaded", () => {
    const chatLog = document.getElementById("chat-log");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");

    sendBtn.addEventListener("click", async () => {
        const question = userInput.value.trim();
        if (!question) return;

        // Pokaż pytanie użytkownika
        addMessage("🧑 Ty", question, false);

        // Placeholder dla odpowiedzi
        const botMsg = addMessage("🧠 LLM", "Trwa generowanie odpowiedzi...", true);

        userInput.value = "";

        try {
            const response = await fetch("/chat/ask-stream", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ question })
            });

            if (!response.ok) {
                updateMessage(botMsg, "❌ Błąd podczas generowania odpowiedzi.");
                return;
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let answer = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                answer += decoder.decode(value, { stream: true });
                updateMessage(botMsg, answer + " ⏳");
            }

            updateMessage(botMsg, answer + " ✅");
        } catch (error) {
            updateMessage(botMsg, "❌ Błąd podczas połączenia.");
            console.error(error);
        }
    });

    function addMessage(sender, text, isBot = false) {
        const wrapper = document.createElement("div");
        wrapper.classList.add("mb-2", "d-flex");

        const messageBox = document.createElement("div");
        messageBox.classList.add("chat-msg");
        messageBox.classList.add(isBot ? "assistant" : "user");

        messageBox.innerHTML = `<strong>${sender}:</strong><br><pre class="m-0 d-inline">${text}</pre>`;

        if (isBot) {
            wrapper.appendChild(messageBox); // left-aligned
        } else {
            wrapper.classList.add("justify-content-end");
            wrapper.appendChild(messageBox); // right-aligned
        }

        chatLog.appendChild(wrapper);
        chatLog.scrollTop = chatLog.scrollHeight;

        return messageBox.querySelector("pre"); // aby móc aktualizować tokeny
    }

    function updateMessage(preElem, newText) {
        preElem.textContent = newText;
        chatLog.scrollTop = chatLog.scrollHeight;
    }
});
