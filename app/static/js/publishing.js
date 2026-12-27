
document.addEventListener("DOMContentLoaded", () => {
    const chatbotSelect = document.getElementById("chatbotSelect");
    const message = document.getElementById("message");

    const statusBadge = document.getElementById("statusBadge");
    const statusDescription = document.getElementById("statusDescription");
    const botName = document.getElementById("botName");
    const publicationDate = document.getElementById("publicationDate");
    const publicToken = document.getElementById("publicToken");
    const tokenNote = document.getElementById("tokenNote");
    const embedCodeSection = document.getElementById("embedCodeSection");
    const embedCode = document.getElementById("embedCode");
    const embedUnavailable = document.getElementById("embedUnavailable");

    const publishBtn = document.getElementById("publishBtn");
    const unpublishBtn = document.getElementById("unpublishBtn");
    const copyTokenBtn = document.getElementById("copyTokenBtn");
    const copyEmbedBtn = document.getElementById("copyEmbedBtn");
    const requestedChatbotId =
        new URLSearchParams(window.location.search).get("chatbot_id");

    let selectedChatbotId = null;
    let currentToken = null;
    let isPublished = false;
    let isLoading = false;

    function showMessage(text, type) {
        message.textContent = text;
        message.className = "message " + type;
    }

    function clearMessage() {
        message.textContent = "";
        message.className = "message";
    }

    async function request(url, options = {}) {
        const response = await fetch(url, {
            credentials: "same-origin",
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...(options.headers || {})
            }
        });

        let data;

        try {
            data = await response.json();
        } catch {
            throw new Error("The server returned an invalid response.");
        }

        if (!response.ok || data.success === false) {
            throw new Error(data.message || data.error || "Request failed.");
        }

        return data;
    }

    function setButtons() {
        publishBtn.disabled = !selectedChatbotId || isPublished || isLoading;
        unpublishBtn.disabled = !selectedChatbotId || !isPublished || isLoading;
        copyTokenBtn.disabled = !currentToken || isLoading;
        copyEmbedBtn.disabled = !isPublished || !currentToken || isLoading;

        publishBtn.textContent = isLoading ? "Please wait..." : "Publish chatbot";
        unpublishBtn.textContent = isLoading ? "Please wait..." : "Unpublish";
    }

    function updateEmbedCode() {
        const ready = isPublished && Boolean(currentToken);
        embedCodeSection.hidden = !ready;
        embedUnavailable.hidden = ready;
        embedCode.value = "";

        if (ready) {
            const scriptUrl = new URL(
                "/static/embed.js",
                window.location.origin
            ).href;
            embedCode.value =
                `<script src="${scriptUrl}" data-token="${currentToken}"></script>`;
        }
    }

    function resetDetails() {
        selectedChatbotId = null;
        currentToken = null;
        isPublished = false;

        statusBadge.textContent = "Unpublished";
        statusBadge.className = "status-badge unpublished";

        statusDescription.textContent = "Select a chatbot to view its publishing status.";
        botName.textContent = "—";
        publicationDate.textContent = "—";
        publicToken.textContent = "Not generated";
        tokenNote.textContent = "Publish your chatbot to generate its public token.";

        updateEmbedCode();
        setButtons();
    }

    async function loadChatbots() {
        clearMessage();
        chatbotSelect.disabled = true;
        chatbotSelect.innerHTML = '<option value="">Loading chatbots...</option>';

        try {
            const data = await request("/api/chatbots");
            const chatbots = data.chatbots || [];

            chatbotSelect.innerHTML = "";

            if (chatbots.length === 0) {
                chatbotSelect.innerHTML = '<option value="">No chatbots found</option>';
                resetDetails();
                return;
            }

            chatbotSelect.innerHTML = '<option value="">Choose a chatbot</option>';

            chatbots.forEach((bot) => {
                const option = document.createElement("option");
                option.value = bot.chatbot_id;
                option.textContent = bot.chatbot_name || bot.name || `Chatbot ${bot.chatbot_id}`;
                chatbotSelect.appendChild(option);
            });

            chatbotSelect.disabled = false;

            const requestedChatbot = chatbots.find((bot) =>
                String(bot.chatbot_id) === requestedChatbotId
            );

            if (requestedChatbotId && !requestedChatbot) {
                chatbotSelect.value = "";
                resetDetails();
                showMessage(
                    "The selected chatbot is not available in this workspace.",
                    "error"
                );
                return;
            }

            const chatbotToLoad = requestedChatbot || chatbots[0];
            chatbotSelect.value = String(chatbotToLoad.chatbot_id);
            await loadPublishingDetails(chatbotToLoad.chatbot_id);

        } catch (error) {
            chatbotSelect.innerHTML = '<option value="">Unable to load chatbots</option>';
            resetDetails();
            showMessage(error.message, "error");
        } finally {
            chatbotSelect.disabled = false;
        }
    }

    async function loadPublishingDetails(chatbotId) {
        clearMessage();
        selectedChatbotId = chatbotId;
        currentToken = null;
        isPublished = false;
        isLoading = true;
        updateEmbedCode();
        setButtons();

        try {
            const data = await request(`/api/publishing/${chatbotId}`);
            const bot = data.chatbot;

            if (!bot) {
                throw new Error("Chatbot details were not returned by the server.");
            }

            selectedChatbotId = bot.chatbot_id;
            currentToken = bot.public_token || null;
            isPublished = Boolean(bot.is_published);

            botName.textContent = bot.chatbot_name || "Unnamed chatbot";

            statusBadge.textContent = isPublished ? "Published" : "Unpublished";
            statusBadge.className = isPublished
                ? "status-badge published"
                : "status-badge unpublished";

            statusDescription.textContent = isPublished
                ? "Your chatbot has been published."
                : "Your chatbot is not currently published.";

            publicToken.textContent = currentToken || "Not generated";

            tokenNote.textContent = currentToken
                ? "This is the unique public token assigned to this chatbot."
                : "Publish your chatbot to generate its public token.";

            publicationDate.textContent = "Managed through KINZO";
            updateEmbedCode();

        } catch (error) {
            resetDetails();
            selectedChatbotId = chatbotId;
            showMessage(error.message, "error");
        } finally {
            isLoading = false;
            setButtons();
        }
    }

    async function changePublishingStatus(action) {
        if (!selectedChatbotId || isLoading) {
            return;
        }

        clearMessage();
        isLoading = true;
        setButtons();

        try {
            const data = await request(
                `/api/publishing/${selectedChatbotId}/${action}`,
                {
                    method: "POST"
                }
            );

            await loadPublishingDetails(selectedChatbotId);

            showMessage(
                data.message || (
                    action === "publish"
                        ? "Chatbot published successfully."
                        : "Chatbot unpublished successfully."
                ),
                "success"
            );

        } catch (error) {
            showMessage(error.message, "error");
        } finally {
            isLoading = false;
            setButtons();
        }
    }

    chatbotSelect.addEventListener("change", async () => {
        const chatbotId = chatbotSelect.value;

        if (!chatbotId) {
            resetDetails();
            return;
        }

        await loadPublishingDetails(chatbotId);
    });

    publishBtn.addEventListener("click", () => {
        changePublishingStatus("publish");
    });

    unpublishBtn.addEventListener("click", () => {
        changePublishingStatus("unpublish");
    });

    copyTokenBtn.addEventListener("click", async () => {
        if (!currentToken) {
            return;
        }

        try {
            await navigator.clipboard.writeText(currentToken);
            showMessage("Public token copied successfully.", "success");
        } catch {
            showMessage("Unable to copy the token. Please copy it manually.", "error");
        }
    });

    copyEmbedBtn.addEventListener("click", async () => {
        if (!isPublished || !currentToken || !embedCode.value) {
            return;
        }

        try {
            await navigator.clipboard.writeText(embedCode.value);
            showMessage("Embed code copied successfully.", "success");
        } catch {
            showMessage("Unable to copy the embed code. Please copy it manually.", "error");
        }
    });

    resetDetails();
    loadChatbots();
});
