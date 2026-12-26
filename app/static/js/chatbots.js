document.addEventListener("DOMContentLoaded", function () {

    const grid = document.getElementById("chatbot-list");
    const emptyState = document.getElementById("empty-state");
    const messageBox = document.getElementById("chatbot-message");

    const modal = document.getElementById("chatbot-modal");
    const form = document.getElementById("chatbot-form");

    const nameInput = document.getElementById("chatbot-name");
    const descriptionInput = document.getElementById("chatbot-description");
    const idInput = document.getElementById("chatbot-id");

    const searchInput = document.getElementById("search-chatbots");
    const filterInput = document.getElementById("filter-status");

    const saveButton = document.getElementById("save-chatbot");
    const formError = document.getElementById("form-error");

    let chatbots = [];


    // SIDEBAR

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menu-toggle");
    const overlay = document.getElementById("sidebar-overlay");

    function closeSidebar() {
        sidebar?.classList.remove("open");
        overlay?.classList.remove("visible");
    }

    menuToggle?.addEventListener("click", function () {
        sidebar?.classList.toggle("open");
        overlay?.classList.toggle("visible");
    });

    overlay?.addEventListener("click", closeSidebar);


    // API HELPER

    async function apiRequest(url, options = {}) {

        const response = await fetch(url, {
            credentials: "same-origin",
            ...options,
            headers: {
                "Accept": "application/json",
                ...(options.body
                    ? { "Content-Type": "application/json" }
                    : {}),
                ...options.headers
            }
        });

        let result = {};

        try {
            result = await response.json();
        } catch {
            result = {};
        }

        if (response.status === 401) {
            window.location.href = "/login";
            throw new Error("Please log in again.");
        }

        if (!response.ok || result.success === false) {
            throw new Error(
                result.message || "The requested operation failed."
            );
        }

        return result;
    }


    // HELPERS

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, function (character) {
            return {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#039;"
            }[character];
        });
    }

    function showMessage(text) {
        messageBox.textContent = text;
        messageBox.hidden = false;
    }

    function hideMessage() {
        messageBox.textContent = "";
        messageBox.hidden = true;
    }

    function formatDate(value) {
        if (!value) return "Date unavailable";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) {
            return "Date unavailable";
        }

        return date.toLocaleDateString("en-US", {
            day: "numeric",
            month: "short",
            year: "numeric"
        });
    }


    // MODAL

    function openModal(bot = null) {

        form.reset();
        formError.textContent = "";
        idInput.value = "";

        if (bot) {
            document.getElementById("modal-title").textContent =
                "Edit Chatbot";

            saveButton.textContent = "Save Changes";

            idInput.value = bot.chatbot_id;
            nameInput.value = bot.name || "";
            descriptionInput.value = bot.description || "";

        } else {
            document.getElementById("modal-title").textContent =
                "Create New Chatbot";

            saveButton.textContent = "Create Chatbot";
        }

        modal.classList.add("open");
        nameInput.focus();
    }

    function closeModal() {
        modal.classList.remove("open");
        form.reset();
        formError.textContent = "";
    }

    document.getElementById("create-chatbot-btn")
        .addEventListener("click", () => openModal());

    document.getElementById("empty-create-btn")
        .addEventListener("click", () => openModal());

    document.getElementById("close-modal")
        .addEventListener("click", closeModal);

    document.getElementById("cancel-modal")
        .addEventListener("click", closeModal);

    modal.addEventListener("click", function (event) {
        if (event.target === modal) closeModal();
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") closeModal();
    });


    // STATISTICS

    function updateStats() {

        document.getElementById("total-chatbots").textContent =
            chatbots.length;

        document.getElementById("active-chatbots").textContent =
            chatbots.filter(bot => bot.status === "active").length;

        document.getElementById("draft-chatbots").textContent =
            chatbots.filter(bot => bot.status === "draft").length;
    }


    // DISPLAY CHATBOTS

    function displayChatbots() {

        const query = searchInput.value.trim().toLowerCase();
        const selectedStatus = filterInput.value;

        const filtered = chatbots.filter(function (bot) {

            const name = (bot.name || "").toLowerCase();
            const description = (bot.description || "").toLowerCase();

            const matchesSearch =
                name.includes(query) || description.includes(query);

            const matchesStatus =
                selectedStatus === "all" ||
                bot.status === selectedStatus;

            return matchesSearch && matchesStatus;
        });

        grid.replaceChildren();

        emptyState.hidden = filtered.length > 0;

        emptyState.querySelector("h2").textContent =
            chatbots.length === 0
                ? "No Chatbots Yet"
                : "No Matching Chatbots";

        emptyState.querySelector("p").textContent =
            chatbots.length === 0
                ? "Create your first AI assistant and start managing customer conversations."
                : "Try another search or status filter.";

        document.getElementById("empty-create-btn").hidden =
            chatbots.length > 0;

        filtered.forEach(function (bot) {

            const id = escapeHTML(bot.chatbot_id);
            const name = escapeHTML(bot.name || "Untitled Chatbot");
            const description = escapeHTML(
                bot.description || "No description provided."
            );

            const status = ["active", "draft", "paused"].includes(bot.status)
                ? bot.status
                : "draft";

            const card = document.createElement("article");
            card.className = "chatbot-card";

            card.innerHTML = `
                <div class="chatbot-card-top">

                    <div class="chatbot-card-icon">◈</div>

                    <div class="chatbot-card-info">
                        <h3>${name}</h3>
                        <p>${description}</p>
                    </div>

                    <span class="chatbot-status ${status}">
                        ${escapeHTML(status)}
                    </span>

                </div>

                <div class="chatbot-card-bottom">

                    <span class="chatbot-card-date">
                        Created ${formatDate(bot.created_at)}
                    </span>

                    <div class="chatbot-actions">

                        <button data-action="edit" data-id="${id}">
                            Edit
                        </button>

                        <button data-action="toggle" data-id="${id}">
                            ${status === "active" ? "Pause" : "Activate"}
                        </button>

                        <button class="delete-btn"
                                data-action="delete"
                                data-id="${id}">
                            Delete
                        </button>

                    </div>

                </div>
            `;

            grid.appendChild(card);
        });

        updateStats();
    }


    // LOAD CHATBOTS

    async function loadChatbots() {

        hideMessage();

        try {

            const result = await apiRequest("/api/chatbots");

            chatbots = Array.isArray(result.chatbots)
                ? result.chatbots
                : [];

            displayChatbots();

        } catch (error) {

            console.error("Chatbot loading error:", error);

            showMessage(
                error.message ||
                "Unable to connect to Chatbot Management."
            );
        }
    }


    // CREATE AND EDIT

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        const name = nameInput.value.trim();

        if (!name) {
            formError.textContent = "Please enter a chatbot name.";
            return;
        }

        const id = idInput.value;

        const url = id
            ? `/api/chatbots/${encodeURIComponent(id)}`
            : "/api/chatbots";

        const method = id ? "PUT" : "POST";

        saveButton.disabled = true;

        try {

            await apiRequest(url, {
                method: method,
                body: JSON.stringify({
                    name: name,
                    description: descriptionInput.value.trim()
                })
            });

            closeModal();
            await loadChatbots();

        } catch (error) {

            formError.textContent = error.message;

        } finally {

            saveButton.disabled = false;
            saveButton.textContent =
                id ? "Save Changes" : "Create Chatbot";
        }
    });


    // EDIT, ACTIVATE, PAUSE AND DELETE

    grid.addEventListener("click", async function (event) {

        const button = event.target.closest("button[data-action]");

        if (!button) return;

        const id = button.dataset.id;
        const action = button.dataset.action;

        const bot = chatbots.find(
            item => String(item.chatbot_id) === String(id)
        );

        if (!bot) return;

        try {

            if (action === "edit") {
                openModal(bot);
                return;
            }

            if (action === "toggle") {

                const newStatus =
                    bot.status === "active" ? "paused" : "active";

                await apiRequest(
                    `/api/chatbots/${encodeURIComponent(id)}/status`,
                    {
                        method: "PATCH",
                        body: JSON.stringify({
                            status: newStatus
                        })
                    }
                );
            }

            if (action === "delete") {

                if (!window.confirm(
                    `Delete "${bot.name}"? This cannot be undone.`
                )) {
                    return;
                }

                await apiRequest(
                    `/api/chatbots/${encodeURIComponent(id)}`,
                    { method: "DELETE" }
                );
            }

            await loadChatbots();

        } catch (error) {
            showMessage(error.message);
        }
    });


    // SEARCH AND FILTER

    searchInput.addEventListener("input", displayChatbots);
    filterInput.addEventListener("change", displayChatbots);


    // INITIAL LOAD

    loadChatbots();

});