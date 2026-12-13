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
    // HANDLE CATEGORY SELECTION
    categoryOptions.addEventListener("click", function (event) {

        if (!event.target.classList.contains("category-btn")) {
            return;
        }

        const selectedCategory = event.target.dataset.category;

        displayMessage(selectedCategory, "user");

        displayMessage(
            "You're looking for products in " + selectedCategory +
            ". I'll help you explore this category!",
            "bot"
        );
    });

    // HANDLE TEXT MESSAGE
    function sendMessage() {

        const message = userMessage.value.trim();

        if (message === "") {
            return;
        }

        displayMessage(message, "user");

        displayMessage(
            "Thanks for sharing! I'll help you find relevant products.",
            "bot"
        );

        userMessage.value = "";
        userMessage.focus();
    }

    // SEND BUTTON
    sendButton.addEventListener("click", sendMessage);

    // ENTER KEY
    userMessage.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {
            sendMessage();
        }
    });

});
