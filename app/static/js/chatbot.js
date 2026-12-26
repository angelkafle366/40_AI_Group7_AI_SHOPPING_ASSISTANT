document.addEventListener("DOMContentLoaded", function () {

    async function readApiResponse(response) {
        const contentType = response.headers.get("content-type") || "";

        if (!contentType.toLowerCase().includes("application/json")) {
            throw new Error(
                "The server returned an unexpected response (HTTP " +
                response.status + ")."
            );
        }

        return response.json();
    }

    const chatMessages = document.getElementById("chat-messages");
    const userMessage = document.getElementById("user-message");
    const sendButton = document.getElementById("send-message-btn");
    const categoryOptions = document.getElementById("category-options");
    const featureOptions = document.getElementById("feature-options");
    const priceFilterButton = document.getElementById("filter-price-btn");
    const stockFilterButton = document.getElementById("filter-stock-btn");
    const priceFilterInput = document.getElementById("filter-price");

    // US-22: Conversation History
    const historyToggleButton = document.getElementById("history-toggle-btn");
    const historyPanel = document.getElementById("conversation-history-panel");
    const conversationHistoryList = document.getElementById("conversation-history-list");
    const newConversationButton = document.getElementById("new-conversation-btn");

    // US-25: Preferred Language
    const languageSelect = document.getElementById("language-select");

    // US-26 and US-28: Support form
    const humanSupportButton = document.getElementById("human-support-btn");
    const supportModal = document.getElementById("support-modal");
    const closeSupportModal = document.getElementById("close-support-modal");
    const supportForm = document.getElementById("support-form");
    const supportFormStatus = document.getElementById("support-form-status");

    // US-22: Store previous conversations
    const conversationHistory = [];
    const initialChatContent = chatMessages.innerHTML;
    let currentConversation = [];
    const viewedProductIds = new Set();

    // US-25: Save selected language
  let selectedLanguage = localStorage.getItem("kinzoLanguage") || "en";

  if (!["en", "ne"].includes(selectedLanguage)) {
    selectedLanguage = "en";
}
    languageSelect.value = selectedLanguage;

    languageSelect.addEventListener("change", function () {

         selectedLanguage = languageSelect.value;

         localStorage.setItem("kinzoLanguage", selectedLanguage);

    });

 // US-22: Open and Close Conversation History
 historyToggleButton.addEventListener("click", function () {
     displayConversationHistory();
     historyPanel.hidden = !historyPanel.hidden;
     historyToggleButton.setAttribute("aria-expanded", String(!historyPanel.hidden));
 });

// US-22: Start a New Conversation
newConversationButton.addEventListener("click", async function () {

    if (currentConversation.length > 0) {
        conversationHistory.push({
            messages: [...currentConversation],
            title: currentConversation.find(
                item => item.sender === "user"
            )?.message || "New Conversation"
        });
    }

    try {
        await fetch("/api/chatbot/new-conversation", {
            method: "POST"
        });
    } catch (error) {
        console.error("New conversation error:", error);
    }

    currentConversation = [];
    chatMessages.innerHTML = initialChatContent;

    displayRecommendationOptions();
    displayConversationHistory();

    historyPanel.hidden = true;
    historyToggleButton.setAttribute("aria-expanded", "false");
});

// US-22: Display Previous Conversations
function displayConversationHistory() {

    conversationHistoryList.innerHTML = "";

    if (conversationHistory.length === 0) {
        conversationHistoryList.textContent =
            "No previous conversations yet.";
        return;
    }

    conversationHistory.forEach(function (conversation) {

        const button = document.createElement("button");
        button.textContent = conversation.title;
        button.className = "history-item";

        button.addEventListener("click", function () {

            chatMessages.innerHTML = initialChatContent;
            currentConversation = [...conversation.messages];

            conversation.messages.forEach(function (item) {
                renderSavedMessage(item);
            });

            displayRecommendationOptions();
            historyPanel.hidden = true;
            historyToggleButton.setAttribute("aria-expanded", "false");
        });

        conversationHistoryList.appendChild(button);
    });
}

function renderSavedMessage(item) {

    const messageDiv = document.createElement("div");
    messageDiv.className = "message " + item.sender + "-message";

    if (item.sender === "bot") {
        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "K";
        messageDiv.appendChild(avatar);
    }

    const content = document.createElement("div");
    content.className = "message-content";

    const paragraph = document.createElement("p");
    paragraph.textContent = item.message;

    content.appendChild(paragraph);
    messageDiv.appendChild(content);
    chatMessages.appendChild(messageDiv);
}
// --------------------------------------------------
// US-21: PRODUCT FILTERS
// --------------------------------------------------

priceFilterButton.addEventListener("click", function () {

    const maximumPrice = priceFilterInput.value.trim();

    if (
        !maximumPrice ||
        !Number.isFinite(Number(maximumPrice)) ||
        Number(maximumPrice) < 0
    ) {
        displayMessage("Please enter a valid maximum price.", "bot");
        return;
    }

    userMessage.value = "Show me products under NPR " + maximumPrice;
    sendMessage();
});

stockFilterButton.addEventListener("click", function () {
    userMessage.value = "Show me available products";
    sendMessage();
});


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

        // US-22: Save messages in the current conversation
        currentConversation.push({
             message: message,
             sender: sender
        });

        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // --------------------------------------------------
// PRODUCT AVAILABILITY
// --------------------------------------------------

function displayProductAvailability(product) {

    const card = document.createElement("div");
    card.className = "availability-card";

    const title = document.createElement("h3");
    title.textContent = product.name;

    const price = document.createElement("p");
    price.textContent = "NPR " + product.price;

    const status = document.createElement("span");
    const quantity = document.createElement("p");
    quantity.className = "availability-quantity";

    if (Number(product.stock) > 0) {
        status.textContent = "✓ In Stock";
        status.className = "availability-status in-stock";
        quantity.textContent = product.stock + " units available";
    } else {
        status.textContent = "✕ Out of Stock";
        status.className = "availability-status out-of-stock";
        quantity.textContent =
            "Sorry! This product is currently unavailable.";
        quantity.classList.add("unavailable-message");
<<<<<<< HEAD
<<<<<<< HEAD
    }
    
    // Show Notify Me button only when product is out of stock
    if (product.stock <= 0) {
=======
>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c

        const notifyButton = document.createElement("button");
        notifyButton.textContent = "Notify Me";
        notifyButton.className = "notify-button";

        notifyButton.addEventListener("click", async function () {

            try {
                const response = await fetch(
                    `/api/products/${product.id}/notify`,
<<<<<<< HEAD
<<<<<<< HEAD
                    {
                        method: "POST"
                    }
=======
                    { method: "POST" }
>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======
                    { method: "POST" }
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
                );

                const data = await readApiResponse(response);

                displayMessage(
<<<<<<< HEAD
<<<<<<< HEAD
                    data.message || data.error,
=======
                    data.message || data.error ||
                    "Your notification request has been processed.",
>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======
                    data.message || data.error ||
                    "Your notification request has been processed.",
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
                    "bot"
                );

            } catch (error) {
                console.error("Restock notification error:", error);
<<<<<<< HEAD
<<<<<<< HEAD

=======
>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
                displayMessage(
                    "Unable to register your notification request.",
                    "bot"
                );
            }
<<<<<<< HEAD
<<<<<<< HEAD
        });

        card.appendChild(notifyButton);
    }

    const alternativeButton = document.createElement("button");
        alternativeButton.textContent = "Find Alternatives";
        alternativeButton.className = "alternative-button";

        alternativeButton.addEventListener("click", function () {
            showSimilarProducts(product.id);
=======
>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
        });

        card.appendChild(notifyButton);
    }

    const alternativeButton = document.createElement("button");
    alternativeButton.textContent = "Find Alternatives";
    alternativeButton.className = "alternative-button";

    alternativeButton.addEventListener("click", function () {
        showSimilarProducts(product.id);
    });

    card.appendChild(title);
    card.appendChild(price);
    card.appendChild(status);
    card.appendChild(quantity);
    card.appendChild(alternativeButton);

    chatMessages.appendChild(card);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
<<<<<<< HEAD
<<<<<<< HEAD
    // US-18: Check for restock notifications
    async function checkRestockNotifications() {

    try {
        const response = await fetch("/api/products/notifications");
        const data = await response.json();

        if (!response.ok) return;

        if (Array.isArray(data.notifications)) {
            data.notifications.forEach(function(notification) {
                displayMessage(notification.message, "bot");
            });
        }

    } catch (error) {
        console.error("Notification checking error:", error);
    }
}

=======
>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
    categoryOptions.addEventListener("click", function (event) {

    if (!event.target.classList.contains("category-btn")) {
        return;
    }

    const selectedCategory = event.target.dataset.category;

    userMessage.value = "Show me " + selectedCategory + " products";

    sendMessage();
});

// --------------------------------------------------
// US-06: PRODUCT COMPARISON
// --------------------------------------------------

function displayComparison(products) {

    if (!Array.isArray(products) || products.length < 2) {
        return;
    }

    const card = document.createElement("div");
    card.className = "comparison-card";

    const heading = document.createElement("h3");
    heading.textContent = "Product Comparison";
    card.appendChild(heading);

    const table = document.createElement("table");
    table.className = "comparison-table";

    const header = document.createElement("tr");

    ["Details", ...products.map(product => product.name)]
        .forEach(function (headingText) {
            const th = document.createElement("th");
            th.textContent = headingText;
            header.appendChild(th);
        });

    table.appendChild(header);

    const rows = [
        {
            label: "Price",
            value: product => "NPR " + product.price
        },
        {
            label: "Stock",
            value: product => Number(product.stock) > 0
                ? product.stock + " available"
                : "Out of stock"
        },
        {
            label: "Category",
            value: product => product.category || "Not specified"
        },
        {
            label: "Features",
            value: product => Array.isArray(product.features)
                ? product.features.join(", ")
                : "Not specified"
        }
    ];

    rows.forEach(function (row) {
        const tr = document.createElement("tr");

        const labelCell = document.createElement("th");
        labelCell.textContent = row.label;
        tr.appendChild(labelCell);

        products.forEach(function (product) {
            const td = document.createElement("td");
            td.textContent = row.value(product);
            tr.appendChild(td);
        });

        table.appendChild(tr);
    });

    card.appendChild(table);
    chatMessages.appendChild(card);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// --------------------------------------------------
// SPRINT 3: RECOMMENDED PRODUCTS
// --------------------------------------------------

function displayRecommendedProducts(products) {

    if (!Array.isArray(products) || products.length === 0) {
        displayMessage(
            "I couldn't find any suitable recommendations right now.",
            "bot"
        );
        return;
    }

    products.forEach(function (product) {

        if (!viewedProductIds.has(product.id)) {
            viewedProductIds.add(product.id);
            recordProductInteraction(product.id, "view");
        }

        const card = document.createElement("div");
        card.className = "availability-card";

        const title = document.createElement("h3");
        title.textContent = product.name;

        const price = document.createElement("p");
        price.textContent = "NPR " + product.price;

        const stock = document.createElement("p");
        stock.textContent = Number(product.stock) > 0
            ? "✓ In Stock"
            : "✕ Out of Stock";

        if (Number(product.stock) <= 0) {
            stock.classList.add("unavailable-message");
        }

        const selectButton = document.createElement("button");
        selectButton.className = "notify-button";
        selectButton.textContent = "Select Product";
        selectButton.disabled = Number(product.stock) <= 0;

        selectButton.addEventListener("click", function () {
            recordProductInteraction(product.id, "select");
            displayMessage(
                "You selected " + product.name + ".",
                "bot"
            );
        });

        const likeButton = document.createElement("button");
        likeButton.className = "alternative-button";
        likeButton.textContent = "♥ Like";
        likeButton.disabled = Number(product.stock) <= 0;

        likeButton.addEventListener("click", function () {
            recordProductInteraction(product.id, "like");
        });

        const explainButton = document.createElement("button");
        explainButton.className = "alternative-button";
        explainButton.textContent = "Why recommended?";

        explainButton.addEventListener("click", function () {
            explainRecommendedProduct(product.id);
        });

        const similarButton = document.createElement("button");
        similarButton.className = "alternative-button";
        similarButton.textContent = "Similar products";

        similarButton.addEventListener("click", function () {
            showSimilarProducts(product.id);
        });

        card.appendChild(title);
        card.appendChild(price);
        card.appendChild(stock);
        card.appendChild(selectButton);
        card.appendChild(likeButton);
        card.appendChild(explainButton);
        card.appendChild(similarButton);

        chatMessages.appendChild(card);
    });

    chatMessages.scrollTop = chatMessages.scrollHeight;
}
// US-08, US-10: RECORD SHOPPER INTERACTIONS
async function recordProductInteraction(productId, interactionType) {

    try {

        const response = await fetch("/api/interactions/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                product_id: productId,
                interaction_type: interactionType
            })
        });

        const data = await readApiResponse(response);

        if (!response.ok) {
            displayMessage(
                data.error || "Unable to record interaction.",
                "bot"
            );
            return;
        }

        if (interactionType === "like") {
    displayMessage("Thanks! I've recorded your preference.", "bot");
}

    } catch (error) {
        console.error("Interaction error:", error);
        displayMessage("Unable to record your preference.", "bot");
    }
}
// US-14: EXPLAIN PRODUCT RECOMMENDATION
async function explainRecommendedProduct(productId) {

    try {

        const response = await fetch(
    `/api/interactions/recommendations/explain/${productId}`
);

        const data = await readApiResponse(response);

        if (!response.ok) {
            displayMessage(
                data.error || "Unable to explain this recommendation.",
                "bot"
            );
            return;
        }

        displayMessage(data.explanation, "bot");

    } catch (error) {

        console.error("Explanation error:", error);

        displayMessage(
            "Unable to explain this recommendation.",
            "bot"
        );
    }
}
// US-15: DISPLAY SIMILAR PRODUCTS
async function showSimilarProducts(productId) {

    try {

       const response = await fetch(
    `/api/interactions/recommendations/similar-products/${productId}`
);

        const data = await readApiResponse(response);

        if (!response.ok) {
            displayMessage(
                data.error || "Unable to find similar products.",
                "bot"
            );
            return;
        }

        displayMessage("Here are some similar products:", "bot");

        displayRecommendedProducts(data.recommendations);

    } catch (error) {

        console.error("Similar products error:", error);

        displayMessage(
            "Unable to find similar products.",
            "bot"
        );
    }
}
//US-10: LOAD RECOMMENDATIONS
async function loadRecommendations(type) {

    const endpoints = {
        similar: "/api/interactions/recommendations/similar",
        features: "/api/interactions/recommendations/features",
        hybrid: "/api/interactions/recommendations/hybrid",
        personalized: "/api/interactions/recommendations/personalized"
    };

    try {

        const response = await fetch(endpoints[type]);
        const data = await readApiResponse(response);

        if (!response.ok) {
            displayMessage(
                data.error || "Unable to load recommendations.",
                "bot"
            );
            return;
        }

        displayMessage(data.message, "bot");

        displayRecommendedProducts(data.recommendations);

    } catch (error) {

        console.error("Recommendation error:", error);

        displayMessage(
            "Unable to load recommendations.",
            "bot"
        );
    }
}
// SPRINT 3: RECOMMENDATION OPTIONS
function displayRecommendationOptions() {

    const section = document.createElement("div");
    section.className = "feature-section";

    const heading = document.createElement("p");
    heading.textContent = "Discover products for you";
    heading.className = "feature-heading";

    section.appendChild(heading);

    const options = [
    {
        label: "Similar Shoppers",
        type: "similar"
    },
    {
        label: "Feature-Based",
        type: "features"
    },
    {
        label: "Smart Recommendations",
        type: "hybrid"
    },
    {
        label: "Personalized for Me",
        type: "personalized"
    }
];
    options.forEach(function (option) {

        const button = document.createElement("button");

        button.className = "feature-btn";
        button.textContent = option.label;

        button.addEventListener("click", function () {

            displayMessage(option.label, "user");

            loadRecommendations(option.type);
        });

        section.appendChild(button);
    });

    chatMessages.appendChild(section);
}
// --------------------------------------------------
// US-26: TALK TO A HUMAN
// --------------------------------------------------

humanSupportButton.addEventListener("click", function () {
    supportFormStatus.textContent = "";
    supportFormStatus.className = "form-status";
    supportModal.hidden = false;
    document.getElementById("contact-name").focus();
});

function closeSupportDialog() {
    supportModal.hidden = true;
    humanSupportButton.focus();
}

closeSupportModal.addEventListener("click", closeSupportDialog);

supportModal.addEventListener("click", function (event) {
    if (event.target === supportModal) {
        closeSupportDialog();
    }
});

document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !supportModal.hidden) {
        closeSupportDialog();
    }
});

// --------------------------------------------------
// US-28: CONTACT INFORMATION AND CONSENT
// --------------------------------------------------

supportForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const consent = document.getElementById("contact-consent").checked;

    if (!consent) {
        supportFormStatus.textContent =
            "Please provide consent before submitting.";
        supportFormStatus.className = "form-status error";
        return;
    }

    const formData = {
        name: document.getElementById("contact-name").value.trim(),
        email: document.getElementById("contact-email").value.trim(),
        phone: document.getElementById("contact-phone").value.trim(),
        message: document.getElementById("support-message").value.trim(),
        consent: consent
    };

    if (!formData.name || !formData.email) {
        supportFormStatus.textContent =
            "Please enter your name and email.";
        supportFormStatus.className = "form-status error";
        return;
    }

    const submitButton = document.getElementById("submit-support-btn");
    submitButton.disabled = true;
    submitButton.textContent = "Submitting...";

    try {
        const response = await fetch("/api/leads/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(formData)
        });

        const data = await readApiResponse(response);

        if (!response.ok) {
            throw new Error(data.error || "Unable to submit your request.");
        }

        supportFormStatus.textContent =
            data.message || "Your contact request has been submitted.";
        supportFormStatus.className = "form-status success";

        displayMessage(
            data.message || "Your support request has been submitted.",
            "bot"
        );

        supportForm.reset();

    } catch (error) {
        supportFormStatus.textContent = error.message;
        supportFormStatus.className = "form-status error";
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Submit Request";
    }
});

// US-07: HANDLE FEATURE SELECTION
featureOptions.addEventListener("click", function (event) {

    if (!event.target.classList.contains("feature-btn")) return;

    const selectedFeature = event.target.dataset.feature;

    userMessage.value = "Recommend products with " + selectedFeature;
    sendMessage();

});

// --------------------------------------------------
// US-27: ESCALATION DISPLAY
// --------------------------------------------------

function displayEscalationStatus(data) {

    if (!data || !data.escalated) {
        return;
    }

    const message = data.message ||
        "Your question has been sent for further review.";

    displayMessage(message, "bot");
}

// --------------------------------------------------
// US-18: RESTOCK NOTIFICATIONS
// --------------------------------------------------

let restockNotificationPollingEnabled = true;

async function checkRestockNotifications() {

    if (!restockNotificationPollingEnabled) {
        return;
    }

    try {
        const response = await fetch("/api/products/notifications");

        if (response.status === 404) {
            restockNotificationPollingEnabled = false;
        }

        if (!response.ok) {
            throw new Error(
                "Restock notification request failed with status " +
                response.status
            );
        }

        const data = await readApiResponse(response);

        if (!Array.isArray(data.notifications)) {
            return;
        }

        data.notifications.forEach(function (notification) {
            displayMessage(notification.message, "bot");
        });

    } catch (error) {
        console.error("Notification checking error:", error);
    }
}

// --------------------------------------------------
// SEND CHAT MESSAGE
// --------------------------------------------------

async function sendMessage() {

    const message = userMessage.value.trim();

    if (!message || sendButton.disabled) {
        return;
    }

    displayMessage(message, "user");

    sendButton.disabled = true;
    sendButton.textContent = "Sending...";

    userMessage.value = "";

    try {
        const response = await fetch("/api/chatbot/message", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                language: selectedLanguage
            })
        });

        const data = await readApiResponse(response);

        if (!response.ok) {
            displayMessage(
                data.error || "Something went wrong. Please try again.",
                "bot"
            );
            return;
        }

        displayMessage(
            data.response || "I couldn't generate a response.",
            "bot"
        );

        if (
            data.product &&
            (
                data.intent === "availability" ||
                data.intent === "restock_notification"
            )
        ) {
            displayProductAvailability(data.product);
        }

        if (data.comparison && Array.isArray(data.comparison)) {
            displayComparison(data.comparison);
        } else if (
            data.intent === "comparison" &&
            Array.isArray(data.products)
        ) {
            displayComparison(data.products);
        }

        displayEscalationStatus(data);

    } catch (error) {
        console.error("Chatbot error:", error);
        displayMessage(
            "Sorry! Unable to connect to KINZO. Please try again.",
            "bot"
        );
    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send";
        userMessage.focus();
    }
}
<<<<<<< HEAD
<<<<<<< HEAD
}

// Check immediately and then every 10 seconds
checkRestockNotifications();
setInterval(checkRestockNotifications, 10000);
=======
=======
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c

// --------------------------------------------------
// INITIALISE CHATBOT
// --------------------------------------------------

checkRestockNotifications();
setInterval(checkRestockNotifications, 10000);

<<<<<<< HEAD
>>>>>>> 44f333832646c9285942f749e6b6ad71b7db0c53
=======
>>>>>>> a83d6c110a1037f8afd6d6893f2b51f3088d891c
displayRecommendationOptions();

sendButton.addEventListener("click", sendMessage);

userMessage.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});

});
