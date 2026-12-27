(() => {
    const widget = document.getElementById("public-chat-widget");
    const messages = document.getElementById("chat-messages");
    const status = document.getElementById("chat-status");
    const form = document.getElementById("chat-form");
    const input = document.getElementById("chat-input");
    const sendButton = document.getElementById("send-button");
    let conversationId = null;

    function appendMessage(text, sender) {
        const message = document.createElement("p");
        message.className = `message ${sender}`;
        message.textContent = text;
        messages.appendChild(message);
        messages.scrollTop = messages.scrollHeight;
    }

    form.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = input.value.trim();
        if (!message || sendButton.disabled) {
            return;
        }

        appendMessage(message, "visitor");
        input.value = "";
        sendButton.disabled = true;
        status.dataset.state = "loading";
        status.textContent = "Sending...";

        try {
            const body = { message };
            if (conversationId) {
                body.conversation_id = conversationId;
            }

            const response = await fetch(
                `/api/public/${encodeURIComponent(widget.dataset.token)}/chat`,
                {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(body)
                }
            );
            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(result.message || "Unable to send message.");
            }

            conversationId = result.conversation_id;
            appendMessage(
                typeof result.response === "string"
                    ? result.response
                    : "I could not prepare a response.",
                "assistant"
            );
            status.dataset.state = "";
            status.textContent = "";
        } catch (error) {
            status.dataset.state = "error";
            status.textContent = error.message || "Unable to send message.";
        } finally {
            sendButton.disabled = false;
            input.focus();
        }
    });
})();
