document.addEventListener("DOMContentLoaded", function () {

    const chatMessages = document.getElementById("chat-messages");
    const userMessage = document.getElementById("user-message");
    const sendButton = document.getElementById("send-message-btn");
    const categoryOptions = document.getElementById("category-options");

    // DISPLAY A MESSAGE
    function displayMessage(message, sender) {

        const messageDiv = document.createElement("div");
        messageDiv.className = "message " + sender + "-message";

        if (sender === "bot") {
            const avatar = document.createElement("div");
            avatar.className = "message-avatar";
            avatar.textContent = "K";
            messageDiv.appendChild(avatar);
        }

        const content = document.createElement("div");
        content.className = "message-content";

        const paragraph = document.createElement("p");
        paragraph.textContent = message;

        content.appendChild(paragraph);
        messageDiv.appendChild(content);

        chatMessages.appendChild(messageDiv);

        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
