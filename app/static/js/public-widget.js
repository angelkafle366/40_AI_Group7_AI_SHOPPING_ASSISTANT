document.addEventListener("DOMContentLoaded", () => {
    const widget = document.getElementById("public-chat-widget");
    const token = widget.dataset.token;
    const chatMessages = document.getElementById("chat-messages");
    const userMessage = document.getElementById("user-message");
    const sendButton = document.getElementById("send-message-btn");
    const languageSelect = document.getElementById("language-select");
    const historyToggleButton = document.getElementById("history-toggle-btn");
    const historyPanel = document.getElementById("conversation-history-panel");
    const conversationHistoryList = document.getElementById(
        "conversation-history-list"
    );
    const newConversationButton = document.getElementById(
        "new-conversation-btn"
    );
    const status = document.getElementById("chat-status");
    const historyStorageKey = `kinzo-public-history:${token}`;
    const languageStorageKey = `kinzo-public-language:${token}`;
    const conversationPattern = /^[A-Za-z0-9_-]{43}$/;
    let conversationId = null;
    let conversationHistory = loadStoredHistory();
    let selectedLanguage = loadLanguage();

    languageSelect.value = selectedLanguage;

    function loadLanguage() {
        try {
            const value = localStorage.getItem(languageStorageKey);
            return value === "ne" ? "ne" : "en";
        } catch {
            return "en";
        }
    }

    function loadStoredHistory() {
        try {
            const items = JSON.parse(
                localStorage.getItem(historyStorageKey) || "[]"
            );
            if (!Array.isArray(items)) {
                return [];
            }

            return items.filter((item) =>
                item &&
                typeof item.id === "string" &&
                conversationPattern.test(item.id) &&
                typeof item.title === "string"
            ).slice(0, 30);
        } catch {
            return [];
        }
    }

    function saveStoredHistory() {
        try {
            localStorage.setItem(
                historyStorageKey,
                JSON.stringify(conversationHistory.slice(0, 30))
            );
        } catch {
            setStatus("Conversation history cannot be saved in this browser.", "error");
        }
    }

    function setStatus(message, state) {
        status.textContent = message;
        status.dataset.state = state || "";
    }

    function setHistoryPanelOpen(open) {
        historyPanel.hidden = !open;
        historyToggleButton.setAttribute("aria-expanded", String(open));
    }

    function appendMessage(message, sender) {
        const row = document.createElement("div");
        row.className = `message ${sender}-message`;

        if (sender === "bot") {
            const avatar = document.createElement("div");
            avatar.className = "message-avatar";
            avatar.textContent = "K";
            row.appendChild(avatar);
        }

        const content = document.createElement("div");
        content.className = "message-content";
        const paragraph = document.createElement("p");
        paragraph.textContent = message;
        content.appendChild(paragraph);
        row.appendChild(content);
        chatMessages.appendChild(row);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function resetConversationView() {
        chatMessages.replaceChildren();

        const welcome = document.createElement("div");
        welcome.className = "message bot-message";
        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "K";
        const content = document.createElement("div");
        content.className = "message-content";
        const paragraph = document.createElement("p");
        paragraph.textContent =
            "Hello! Welcome to KINZO. How can I help you shop today?";
        content.appendChild(paragraph);
        welcome.append(avatar, content);
        chatMessages.appendChild(welcome);

        const notice = document.createElement("section");
        notice.className = "public-catalog-notice";
        const noticeText = document.createElement("p");
        noticeText.textContent =
            "Product categories and feature suggestions will appear when " +
            "this chatbot has a business-specific product catalog.";
        notice.appendChild(noticeText);
        chatMessages.appendChild(notice);
    }

    function renderHistoryList() {
        conversationHistoryList.replaceChildren();

        if (!conversationHistory.length) {
            const empty = document.createElement("p");
            empty.textContent = "No previous conversations yet.";
            conversationHistoryList.appendChild(empty);
            return;
        }

        conversationHistory.forEach((item) => {
            const button = document.createElement("button");
            button.type = "button";
            button.className = "history-item";
            button.textContent = item.title;
            button.addEventListener("click", () => {
                loadConversation(item.id);
            });
            conversationHistoryList.appendChild(button);
        });
    }

    async function loadConversation(id) {
        setStatus("Loading conversation...", "loading");
        try {
            const response = await fetch(
                `/api/public/${encodeURIComponent(token)}/history/` +
                encodeURIComponent(id)
            );
            const result = await response.json();
            if (!response.ok || !result.success) {
                throw new Error(result.message || "Unable to load conversation.");
            }

            resetConversationView();
            (result.messages || []).forEach((item) => {
                appendMessage(
                    item.message_text,
                    item.sender === "user" ? "user" : "bot"
                );
            });
            conversationId = id;
            setStatus("", "");
            setHistoryPanelOpen(false);
        } catch (error) {
            setStatus(error.message || "Unable to load conversation.", "error");
        }
    }

    async function sendMessage() {
        const message = userMessage.value.trim();
        if (!message || sendButton.disabled) {
            return;
        }

        appendMessage(message, "user");
        userMessage.value = "";
        sendButton.disabled = true;
        sendButton.textContent = "Sending...";
        setStatus("Sending...", "loading");

        try {
            const body = {
                message,
                language: selectedLanguage
            };
            if (conversationId) {
                body.conversation_id = conversationId;
            }

            const response = await fetch(
                `/api/public/${encodeURIComponent(token)}/chat`,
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

            appendMessage(
                result.response || "I couldn't generate a response.",
                "bot"
            );
            conversationId = result.conversation_id;

            if (conversationId) {
                conversationHistory = conversationHistory.filter(
                    (item) => item.id !== conversationId
                );
                conversationHistory.unshift({
                    id: conversationId,
                    title: message.slice(0, 80)
                });
                conversationHistory = conversationHistory.slice(0, 30);
                saveStoredHistory();
                renderHistoryList();
            }
            setStatus("", "");
        } catch (error) {
            setStatus(error.message || "Unable to send message.", "error");
        } finally {
            sendButton.disabled = false;
            sendButton.textContent = "Send";
            userMessage.focus();
        }
    }

    languageSelect.addEventListener("change", () => {
        selectedLanguage = languageSelect.value === "ne" ? "ne" : "en";
        try {
            localStorage.setItem(languageStorageKey, selectedLanguage);
        } catch {
            setStatus("Language preference cannot be saved in this browser.", "error");
        }
    });

    historyToggleButton.addEventListener("click", () => {
        const open = historyPanel.hidden;
        renderHistoryList();
        setHistoryPanelOpen(open);
    });

    newConversationButton.addEventListener("click", () => {
        conversationId = null;
        resetConversationView();
        setStatus("", "");
        setHistoryPanelOpen(false);
        userMessage.focus();
    });

    sendButton.addEventListener("click", sendMessage);
    userMessage.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });

    renderHistoryList();
});
