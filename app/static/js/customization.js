
const chatbotSelect = document.getElementById("chatbotSelect");
const saveBtn = document.getElementById("saveBtn");
const messageBox = document.getElementById("message");
const setupContinue = document.getElementById("setup-continue");
const pageParams = new URLSearchParams(window.location.search);
const setupFlow = pageParams.get("setup") === "1";
const requestedChatbotId = pageParams.get("chatbot_id");

const fields = {
    botName: document.getElementById("botName"),
    headerText: document.getElementById("headerText"),
    primaryColor: document.getElementById("primaryColor"),
    theme: document.getElementById("theme"),
    fontFamily: document.getElementById("fontFamily"),
    welcomeMessage: document.getElementById("welcomeMessage"),
    widgetPosition: document.getElementById("widgetPosition"),
    widgetSize: document.getElementById("widgetSize"),
    launcherIcon: document.getElementById("launcherIcon")
};

const previewName = document.getElementById("previewName");
const previewWelcome = document.getElementById("previewWelcome");
const chatWidget = document.getElementById("chatWidget");
const previewArea = document.getElementById("previewArea");
const launcherPreview = document.getElementById("launcherPreview");
const colorValue = document.getElementById("colorValue");

let chatbots = [];

function showMessage(text, type = "success") {
    messageBox.textContent = text;
    messageBox.className = `message ${type}`;
    messageBox.style.display = "block";
}

function clearMessage() {
    messageBox.textContent = "";
    messageBox.className = "message";
    messageBox.style.display = "none";
}

function getSelectedChatbotId() {
    return chatbotSelect.value;
}

function updatePreview() {
    const name = fields.botName.value.trim() || "KINZO Assistant";
    const welcome = fields.welcomeMessage.value.trim() ||
        "Hello! How can I help you today?";
    const color = fields.primaryColor.value;

    previewName.textContent = name;
    previewWelcome.textContent = welcome;
    previewName.parentElement.style.fontFamily = fields.fontFamily.value;
    chatWidget.style.fontFamily = fields.fontFamily.value;

    document.querySelector(".chat-header").style.backgroundColor = color;
    document.querySelector(".user-message").style.backgroundColor = color;
    document.querySelector(".chat-input-preview button").style.backgroundColor = color;
    launcherPreview.style.backgroundColor = color;

    colorValue.textContent = color.toUpperCase();

    chatWidget.classList.remove("theme-dark", "size-small", "size-large");
    chatWidget.classList.add(`size-${fields.widgetSize.value}`);

    if (fields.theme.value === "dark") {
        chatWidget.classList.add("theme-dark");
    }

    previewArea.classList.toggle(
        "position-left",
        fields.widgetPosition.value === "left"
    );

    const icons = {
        chat: "●",
        message: "✉",
        help: "?"
    };

    launcherPreview.textContent = icons[fields.launcherIcon.value] || "●";
}

async function loadChatbots() {
    chatbotSelect.innerHTML = '<option value="">Loading...</option>';

    try {
        const response = await fetch("/api/chatbots", {
            credentials: "same-origin"
        });

        if (!response.ok) {
            throw new Error("Unable to load chatbots.");
        }

        const data = await response.json();
        chatbots = data.chatbots || [];

        chatbotSelect.innerHTML = "";

        if (chatbots.length === 0) {
            chatbotSelect.innerHTML =
                '<option value="">No chatbots available</option>';
            showMessage("Create a chatbot before customizing it.", "error");
            return;
        }

        chatbots.forEach(bot => {
            const option = document.createElement("option");
            option.value = bot.chatbot_id || bot.id;
            option.textContent = bot.chatbot_name || bot.name;
            chatbotSelect.appendChild(option);
        });

        if (setupFlow && requestedChatbotId) {
            const requestedChatbot = chatbots.find(bot =>
                String(bot.chatbot_id || bot.id) === requestedChatbotId
            );

            if (!requestedChatbot) {
                showMessage(
                    "The selected chatbot is not available in this workspace.",
                    "error"
                );
                return;
            }

            chatbotSelect.value = String(
                requestedChatbot.chatbot_id || requestedChatbot.id
            );
        }

        await loadSettings();

    } catch (error) {
        chatbotSelect.innerHTML =
            '<option value="">Could not load chatbots</option>';
        showMessage(error.message, "error");
    }
}

function applySettings(settings) {
    fields.botName.value = settings.bot_name || "";
    fields.headerText.value = settings.header_text || "";
    fields.primaryColor.value = settings.primary_color || "#10b981";
    fields.theme.value = settings.theme || "light";
    fields.fontFamily.value = settings.font_family || "Arial";
    fields.welcomeMessage.value = settings.welcome_message || "";
    fields.widgetPosition.value = settings.widget_position || "right";
    fields.widgetSize.value = settings.widget_size || "medium";
    fields.launcherIcon.value = settings.launcher_icon || "chat";

    updatePreview();
}

async function loadSettings() {
    const chatbotId = getSelectedChatbotId();

    if (!chatbotId) return;

    clearMessage();

    try {
        const response = await fetch(
            `/api/chatbots/${chatbotId}/customization`,
            { credentials: "same-origin" }
        );

        if (!response.ok) {
            throw new Error("Unable to load customization settings.");
        }

        const data = await response.json();
        applySettings(data.settings || {});

    } catch (error) {
        showMessage(
            "Customization API is not connected yet. You can still preview changes.",
            "error"
        );
        applySettings({});
    }
}

function getSettings() {
    return {
        bot_name: fields.botName.value.trim(),
        header_text: fields.headerText.value.trim(),
        primary_color: fields.primaryColor.value,
        theme: fields.theme.value,
        font_family: fields.fontFamily.value,
        welcome_message: fields.welcomeMessage.value.trim(),
        widget_position: fields.widgetPosition.value,
        widget_size: fields.widgetSize.value,
        launcher_icon: fields.launcherIcon.value
    };
}

async function saveSettings() {
    const chatbotId = getSelectedChatbotId();

    if (!chatbotId) {
        showMessage("Please select a chatbot first.", "error");
        return;
    }

    saveBtn.disabled = true;
    saveBtn.textContent = "Saving...";
    clearMessage();

    try {
        const response = await fetch(
            `/api/chatbots/${chatbotId}/customization`,
            {
                method: "PUT",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(getSettings())
            }
        );

        const data = await response.json();

        if (!response.ok || data.success === false) {
            throw new Error(data.message || "Could not save settings.");
        }

        if (setupFlow && setupContinue) {
            setupContinue.href =
                `/publishing?setup=1&chatbot_id=${encodeURIComponent(chatbotId)}`;
            setupContinue.hidden = false;
        }

        showMessage("Customization settings saved successfully.");

    } catch (error) {
        showMessage(
            error.message || "Customization API is not connected yet.",
            "error"
        );
    } finally {
        saveBtn.disabled = false;
        saveBtn.textContent = "Save changes";
    }
}

Object.values(fields).forEach(field => {
    field.addEventListener("input", updatePreview);
    field.addEventListener("change", updatePreview);
});

chatbotSelect.addEventListener("change", loadSettings);
saveBtn.addEventListener("click", saveSettings);

updatePreview();
loadChatbots();
