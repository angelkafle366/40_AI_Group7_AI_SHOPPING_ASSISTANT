document.addEventListener("DOMContentLoaded", function () {

    const chatbotSelect = document.getElementById("knowledge-chatbot");
    const fileInput = document.getElementById("knowledge-files");
    const uploadArea = document.getElementById("upload-area");

    const selectedFilesSection =
        document.getElementById("selected-files-section");

    const selectedFilesList =
        document.getElementById("selected-files-list");

    const uploadButton =
        document.getElementById("upload-files-btn");

    const uploadMessage =
        document.getElementById("upload-message");

    const documentList =
        document.getElementById("document-list");

    const documentRows =
        document.getElementById("document-rows");

    const documentEmpty =
        document.getElementById("document-empty");

    const setupNextStep = document.getElementById("setup-next-step");
    const setupNextLink = document.getElementById("setup-next-link");
    const pageParams = new URLSearchParams(window.location.search);
    const setupFlow = pageParams.get("setup") === "1";
    const requestedChatbotId = pageParams.get("chatbot_id");

    const MAX_FILE_SIZE = 10 * 1024 * 1024;

    const ALLOWED_EXTENSIONS = [".pdf", ".csv", ".txt"];

    let selectedFiles = [];
    let knowledgeSources = [];


    // =====================================
    // SIDEBAR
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

        const headers = {
            "Accept": "application/json",
            ...options.headers
        };

        if (
            options.body &&
            !(options.body instanceof FormData)
        ) {
            headers["Content-Type"] = "application/json";
        }

        const response = await fetch(url, {
            credentials: "same-origin",
            ...options,
            headers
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
                result.message || "The request could not be completed."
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

    function showMessage(message, isError = false) {

        uploadMessage.textContent = message;

        uploadMessage.classList.toggle("error", isError);

        uploadMessage.hidden = false;
    }

    function hideMessage() {

        uploadMessage.textContent = "";

        uploadMessage.classList.remove("error");

        uploadMessage.hidden = true;
    }

    function formatSize(bytes) {

        if (bytes < 1024) {
            return bytes + " B";
        }

        if (bytes < 1024 * 1024) {
            return (bytes / 1024).toFixed(1) + " KB";
        }

        return (bytes / (1024 * 1024)).toFixed(2) + " MB";
    }

    function formatDate(value) {

        if (!value) return "Unavailable";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) {
            return "Unavailable";
        }

        return date.toLocaleDateString("en-US", {
            day: "numeric",
            month: "short",
            year: "numeric"
        });
    }

    function getExtension(filename) {

        const index = filename.lastIndexOf(".");

        return index === -1
            ? ""
            : filename.slice(index).toLowerCase();
    }

    function getSourceType(source) {

        return String(source.source_type || "file").toUpperCase();
    }


    // =====================================
    // LOAD CHATBOTS
    // =====================================

    async function loadChatbots() {

        chatbotSelect.innerHTML = `
            <option value="">Loading chatbots...</option>
        `;

        try {

            const result = await apiRequest("/api/chatbots");

            const chatbots = Array.isArray(result.chatbots)
                ? result.chatbots
                : [];

            chatbotSelect.replaceChildren();

            if (chatbots.length === 0) {

                chatbotSelect.innerHTML = `
                    <option value="">No chatbots available</option>
                `;

                showMessage(
                    "Create a chatbot before uploading knowledge documents.",
                    false
                );

                renderSources([]);

                return;
            }

            chatbots.forEach(function (bot) {

                const option = document.createElement("option");

                option.value = bot.chatbot_id;

                option.textContent =
                    bot.name || "Untitled Chatbot";

                chatbotSelect.appendChild(option);
            });

            const requestedChatbot = chatbots.find(function (bot) {
                return String(bot.chatbot_id) === requestedChatbotId;
            });

            if (requestedChatbot) {
                chatbotSelect.value = String(requestedChatbot.chatbot_id);
            }

            if (
                setupFlow &&
                requestedChatbot &&
                setupNextStep &&
                setupNextLink
            ) {
                setupNextLink.href =
                    `/chatbots?setup=1&chatbot_id=${encodeURIComponent(requestedChatbot.chatbot_id)}`;
                setupNextStep.hidden = false;
            }

            if (requestedChatbotId && !requestedChatbot) {
                showMessage(
                    "The selected chatbot is not available in this workspace.",
                    true
                );
                return;
            }

            await loadSources();

        } catch (error) {

            chatbotSelect.innerHTML = `
                <option value="">Unable to load chatbots</option>
            `;

            showMessage(error.message, true);

        }
    }


    // =====================================
    // LOAD KNOWLEDGE SOURCES
    // =====================================

    async function loadSources() {

        const chatbotId = chatbotSelect.value;

        if (!chatbotId) {
            renderSources([]);
            return;
        }

        hideMessage();

        try {

            const result = await apiRequest(
                `/api/chatbots/${encodeURIComponent(chatbotId)}/knowledge`
            );

            knowledgeSources = Array.isArray(result.sources)
                ? result.sources
                : [];

            renderSources(knowledgeSources);

        } catch (error) {

            console.error("Knowledge loading error:", error);

            renderSources([]);

            showMessage(
                error.message ||
                "Unable to load knowledge documents.",
                true
            );
        }
    }


    // =====================================
    // DISPLAY DOCUMENTS
    // =====================================

    function renderSources(sources) {

        knowledgeSources = sources;

        documentRows.replaceChildren();

        documentEmpty.hidden = sources.length > 0;

        documentList.hidden = sources.length === 0;

        document.getElementById("document-count").textContent =
            `${sources.length} Document${sources.length === 1 ? "" : "s"}`;

        const processed = sources.filter(function (source) {
            return source.status === "processed";
        }).length;

        const pending = sources.filter(function (source) {
            return ["pending", "processing"].includes(source.status);
        }).length;

        document.getElementById("total-documents").textContent =
            sources.length;

        document.getElementById("processed-documents").textContent =
            processed;

        document.getElementById("pending-documents").textContent =
            pending;

        sources.forEach(function (source) {

            const row = document.createElement("div");

            row.className = "document-row";

            const status = [
                "processed",
                "pending",
                "processing",
                "failed"
            ].includes(source.status)
                ? source.status
                : "pending";

            row.innerHTML = `

                <div class="document-name">

                    <span class="selected-file-icon">▤</span>

                    <strong>
                        ${escapeHTML(source.name || "Untitled document")}
                    </strong>

                </div>

                <span class="document-type">
                    ${escapeHTML(getSourceType(source))}
                </span>

                <span class="document-status ${status}">
                    ${escapeHTML(status)}
                </span>

                <span class="document-date">
                    ${formatDate(source.created_at)}
                </span>

                <button type="button"
                        class="document-delete"
                        data-source-id="${escapeHTML(source.source_id)}">
                    Delete
                </button>

            `;

            documentRows.appendChild(row);
        });
    }


    // =====================================
    // FILE SELECTION
    // =====================================

    function addFiles(files) {

        hideMessage();

        Array.from(files).forEach(function (file) {

            const extension = getExtension(file.name);

            if (!ALLOWED_EXTENSIONS.includes(extension)) {

                showMessage(
                    `${file.name}: only PDF, CSV and TXT files are supported.`,
                    true
                );

                return;
            }

            if (file.size === 0) {

                showMessage(
                    `${file.name}: the selected file is empty.`,
                    true
                );

                return;
            }

            if (file.size > MAX_FILE_SIZE) {

                showMessage(
                    `${file.name}: file size must not exceed 10 MB.`,
                    true
                );

                return;
            }

            const duplicate = selectedFiles.some(function (item) {
                return item.name === file.name &&
                    item.size === file.size &&
                    item.lastModified === file.lastModified;
            });

            if (!duplicate) {
                selectedFiles.push(file);
            }

        });

        renderSelectedFiles();
    }


    function renderSelectedFiles() {

        selectedFilesList.replaceChildren();

        selectedFilesSection.hidden = selectedFiles.length === 0;

        selectedFiles.forEach(function (file, index) {

            const item = document.createElement("div");

            item.className = "selected-file";

            item.innerHTML = `

                <div class="selected-file-icon">▤</div>

                <div class="selected-file-info">
                    <strong>${escapeHTML(file.name)}</strong>
                    <small>${formatSize(file.size)}</small>
                </div>

                <button type="button"
                        class="remove-selected-file"
                        data-index="${index}"
                        aria-label="Remove ${escapeHTML(file.name)}">
                    &times;
                </button>

            `;

            selectedFilesList.appendChild(item);

        });

        uploadButton.disabled =
            selectedFiles.length === 0 || !chatbotSelect.value;
    }


    fileInput.addEventListener("change", function () {

        addFiles(fileInput.files);

        fileInput.value = "";
    });


    selectedFilesList.addEventListener("click", function (event) {

        const button = event.target.closest(".remove-selected-file");

        if (!button) return;

        const index = Number(button.dataset.index);

        selectedFiles.splice(index, 1);

        renderSelectedFiles();
    });


    document.getElementById("clear-files")
        .addEventListener("click", function () {

            selectedFiles = [];

            renderSelectedFiles();

        });


    // =====================================
    // DRAG AND DROP
    // =====================================

    uploadArea.addEventListener("dragover", function (event) {

        event.preventDefault();

        uploadArea.classList.add("dragging");

    });

    uploadArea.addEventListener("dragleave", function () {

        uploadArea.classList.remove("dragging");

    });

    uploadArea.addEventListener("drop", function (event) {

        event.preventDefault();

        uploadArea.classList.remove("dragging");

        addFiles(event.dataTransfer.files);

    });


    // =====================================
    // UPLOAD DOCUMENTS
    // =====================================

    uploadButton.addEventListener("click", async function () {
        console.log("Upload button clicked");

        const chatbotId = chatbotSelect.value;

        if (!chatbotId) {

            showMessage("Please select a chatbot first.", true);

            return;
        }

        if (selectedFiles.length === 0) {

            showMessage("Please select at least one document.", true);

            return;
        }

        uploadButton.disabled = true;

        const filesToUpload = [...selectedFiles];

        const successfullyUploaded = [];

        try {

            for (const file of filesToUpload) {

                uploadButton.textContent =
                    `Uploading ${successfullyUploaded.length + 1}/${filesToUpload.length}...`;

                const formData = new FormData();

                formData.append("file", file);

                await apiRequest(
                    `/api/chatbots/${encodeURIComponent(chatbotId)}/knowledge`,
                    {
                        method: "POST",
                        body: formData
                    }
                );

                successfullyUploaded.push(file);
            }

            selectedFiles = [];

            renderSelectedFiles();

            showMessage(
                `${successfullyUploaded.length} document(s) uploaded successfully.`
            );

            await loadSources();

        } catch (error) {

            selectedFiles = filesToUpload.filter(function (file) {
                return !successfullyUploaded.includes(file);
            });

            renderSelectedFiles();

            showMessage(error.message, true);

            await loadSources();

        } finally {

            uploadButton.disabled = false;

            uploadButton.textContent = "Upload Documents →";

        }
    });


    // =====================================
    // DELETE DOCUMENT
    // =====================================

    documentRows.addEventListener("click", async function (event) {

        const button = event.target.closest(".document-delete");

        if (!button) return;

        const sourceId = button.dataset.sourceId;

        if (!window.confirm(
            "Are you sure you want to delete this knowledge document?"
        )) {
            return;
        }

        button.disabled = true;

        try {

            await apiRequest(
                `/api/knowledge/${encodeURIComponent(sourceId)}`,
                {
                    method: "DELETE"
                }
            );

            showMessage("Document deleted successfully.");

            await loadSources();

        } catch (error) {

            showMessage(error.message, true);

            button.disabled = false;

        }
    });


    // =====================================
    // CHATBOT SELECTION
    // =====================================

    chatbotSelect.addEventListener("change", async function () {

        selectedFiles = [];

        renderSelectedFiles();

        await loadSources();

    });


    // =====================================
    // INITIAL LOAD
    // =====================================

    loadChatbots();

});