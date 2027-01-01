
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
    const urlParams = new URLSearchParams(window.location.search);
    const setupFlow = urlParams.get("setup") === "1";
    const setupChatbotId = urlParams.get("chatbot_id");
    const setupContinue = document.getElementById("setup-continue");


    // =====================================
    // MOBILE SIDEBAR
    // =====================================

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


    // =====================================
    // API HELPER
    // =====================================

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


    // =====================================
    // HELPERS
    // =====================================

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

        if (!value) {
            return "Date unavailable";
        }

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


    // =====================================
    // CREATE / EDIT MODAL
    // =====================================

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
        modal.setAttribute("aria-hidden", "false");

        nameInput.focus();
    }


    function closeModal() {

        modal.classList.remove("open");
        modal.setAttribute("aria-hidden", "true");

        form.reset();
        formError.textContent = "";
    }


    document.getElementById("create-chatbot-btn")
        .addEventListener("click", function () {
            openModal();
        });


    document.getElementById("empty-create-btn")
        .addEventListener("click", function () {
            openModal();
        });


    document.getElementById("close-modal")
        .addEventListener("click", closeModal);


    document.getElementById("cancel-modal")
        .addEventListener("click", closeModal);


    modal.addEventListener("click", function (event) {

        if (event.target === modal) {
            closeModal();
        }

    });


    document.addEventListener("keydown", function (event) {

        if (
            event.key === "Escape" &&
            modal.classList.contains("open")
        ) {
            closeModal();
        }

    });


    // =====================================
    // UPDATE STATISTICS
    // =====================================

    function updateStats() {

        document.getElementById("total-chatbots").textContent =
            chatbots.length;

        document.getElementById("active-chatbots").textContent =
            chatbots.filter(function (bot) {
                return bot.status === "active";
            }).length;

        document.getElementById("inactive-chatbots").textContent =
            chatbots.filter(function (bot) {
                return bot.status === "inactive";
            }).length;
    }


    // =====================================
    // DISPLAY CHATBOTS
    // =====================================

    function displayChatbots() {

        const query = searchInput.value.trim().toLowerCase();
        const selectedStatus = filterInput.value;

        const filtered = chatbots.filter(function (bot) {

            const name = (bot.name || "").toLowerCase();
            const description = (bot.description || "").toLowerCase();

            const matchesSearch =
                name.includes(query) ||
                description.includes(query);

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
                : "Try changing your search or status filter.";

        document.getElementById("empty-create-btn").hidden =
            chatbots.length > 0;


        filtered.forEach(function (bot) {

            const id = escapeHTML(bot.chatbot_id);
            const name = escapeHTML(bot.name || "Untitled Chatbot");

            const description = escapeHTML(
                bot.description || "No description provided."
            );

            const status = ["active", "inactive"].includes(bot.status)
                ? bot.status
                : "inactive";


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
                        ${status}
                    </span>

                </div>

                <div class="chatbot-card-bottom">

                    <span class="chatbot-card-date">
                        Created ${formatDate(bot.created_at)}
                    </span>

                    <div class="chatbot-actions">

                        <button type="button"
                                data-action="edit"
                                data-id="${id}">
                            Edit
                        </button>

                        <button type="button"
                                data-action="toggle"
                                data-id="${id}">
                            ${status === "active" ? "Deactivate" : "Activate"}
                        </button>

                        <button type="button"
                                class="delete-btn"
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


    // =====================================
    // LOAD CHATBOTS
    // =====================================

    async function loadChatbots() {

        hideMessage();

        try {

            const result = await apiRequest("/api/chatbots");

            chatbots = Array.isArray(result.chatbots)
                ? result.chatbots
                : [];

            displayChatbots();

            if (setupFlow && setupContinue && setupChatbotId) {
                const setupChatbot = chatbots.find(function (bot) {
                    return String(bot.chatbot_id) === setupChatbotId;
                });

                if (setupChatbot) {
                    setupContinue.href =
                        `/customization?setup=1&chatbot_id=${encodeURIComponent(setupChatbot.chatbot_id)}`;
                    setupContinue.hidden = false;
                } else {
                    showMessage(
                        "The selected chatbot is not available in this workspace."
                    );
                }
            }

        } catch (error) {

            console.error("Chatbot loading error:", error);

            showMessage(
                error.message ||
                "Unable to connect to Chatbot Management."
            );
        }
    }


    // =====================================
    // CREATE AND EDIT CHATBOT
    // =====================================

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        const name = nameInput.value.trim();
        const description = descriptionInput.value.trim();

        if (!name) {

            formError.textContent =
                "Please enter a chatbot name.";

            return;
        }

        if (name.length > 100) {

            formError.textContent =
                "Chatbot name cannot exceed 100 characters.";

            return;
        }

        const id = idInput.value;

        const url = id
            ? `/api/chatbots/${encodeURIComponent(id)}`
            : "/api/chatbots";

        const method = id ? "PUT" : "POST";

        saveButton.disabled = true;
        saveButton.textContent = "Saving...";

        try {

            const result = await apiRequest(url, {
                method: method,
                body: JSON.stringify({
                    name: name,
                    description: description
                })
            });

            if (
                !id &&
                setupFlow &&
                result.chatbot &&
                result.chatbot.chatbot_id
            ) {
                window.location.href =
                    `/knowledge?chatbot_id=${encodeURIComponent(result.chatbot.chatbot_id)}&setup=1`;
                return;
            }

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


    // =====================================
    // EDIT / ACTIVATE / DEACTIVATE / DELETE
    // =====================================

    grid.addEventListener("click", async function (event) {

        const button = event.target.closest("button[data-action]");

        if (!button) return;

        const id = button.dataset.id;
        const action = button.dataset.action;

        const bot = chatbots.find(function (item) {
            return String(item.chatbot_id) === String(id);
        });

        if (!bot) return;


        try {

            // EDIT
            if (action === "edit") {

                openModal(bot);
                return;
            }


            // ACTIVATE / DEACTIVATE
            if (action === "toggle") {

                const newStatus =
                    bot.status === "active"
                        ? "inactive"
                        : "active";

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


            // DELETE
            if (action === "delete") {

                const confirmed = window.confirm(
                    `Delete "${bot.name}"? This action cannot be undone.`
                );

                if (!confirmed) return;

                await apiRequest(
                    `/api/chatbots/${encodeURIComponent(id)}`,
                    {
                        method: "DELETE"
                    }
                );
            }


            await loadChatbots();

        } catch (error) {

            showMessage(error.message);
        }

    });


    // =====================================
    // SEARCH AND FILTER
    // =====================================

    searchInput.addEventListener("input", displayChatbots);

    filterInput.addEventListener("change", displayChatbots);


    // =====================================
    // INITIAL LOAD
    // =====================================

    loadChatbots();

    // Automatically open the creation modal
    // when redirected from Dashboard Overview.

    if (urlParams.get("create") === "1") {
        openModal();
    }

});
