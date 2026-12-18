document.addEventListener("DOMContentLoaded", function () {

    const chatMessages = document.getElementById("chat-messages");
    const userMessage = document.getElementById("user-message");
    const sendButton = document.getElementById("send-message-btn");
    // Check required chatbot elements
    if (!chatMessages || !userMessage || !sendButton) {
        console.error("Required chatbot elements are missing.");
        return;
    }
    const categoryOptions = document.getElementById("category-options");
    const featureOptions = document.getElementById("feature-options");
    // US-21: Product Filters
    const priceFilterButton = document.getElementById("filter-price-btn");
    const stockFilterButton = document.getElementById("filter-stock-btn");
    const priceFilterInput = document.getElementById("filter-price");

    // US-25: Preferred Language
    const languageSelect = document.getElementById("language-select");
    const viewedProductIds = new Set();

    let selectedLanguage = localStorage.getItem("kinzoLanguage") || "en";

    // US-25: Update welcome message based on selected language
    const welcomeMessage = document.getElementById("welcome-message");

    function updateWelcomeMessage() {
      if (!welcomeMessage) return;

      welcomeMessage.textContent = selectedLanguage === "ne"
        ? "नमस्ते! KINZO मा स्वागत छ। आज म तपाईंलाई कसरी सहयोग गर्न सक्छु?"
        : "Hello! Welcome to KINZO. How can I help you shop today?";
}

updateWelcomeMessage();

if (languageSelect) {
    languageSelect.value = selectedLanguage;

    languageSelect.addEventListener("change", function () {
        selectedLanguage = languageSelect.value;
        localStorage.setItem("kinzoLanguage", selectedLanguage);

        updateWelcomeMessage();
        });
    }
    

    
    // US-22: Conversation History
    const historyToggleButton = document.getElementById("history-toggle-btn");
    const historyPanel = document.getElementById("conversation-history-panel");
    const newConversationButton = document.getElementById("new-conversation-btn");
    const conversationHistoryList = document.getElementById("conversation-history-list");

    // US-22: Restore conversation history from browser storage
    let conversationHistory = JSON.parse(
        localStorage.getItem("kinzoConversationHistory") || "[]"
    );

    let currentConversation = JSON.parse(
        localStorage.getItem("kinzoCurrentConversation") || "[]"
    );

    // Save conversation history to browser storage
    function saveConversationHistory() {
        localStorage.setItem(
            "kinzoConversationHistory",
            JSON.stringify(conversationHistory)
        );

        localStorage.setItem(
            "kinzoCurrentConversation",
            JSON.stringify(currentConversation)
        );
    }

    // US-22: Load conversation history from backend
    async function loadServerConversationHistory() {
        if (conversationHistory.length > 0 || currentConversation.length > 0) {
            return;
        }

        try {
            const response = await fetch("/api/chatbot/history");
            const data = await response.json();

            if (data.conversation_history.length > 0) {
                const previousConversation = [];

                data.conversation_history.forEach(function (item) {
                    previousConversation.push({
                        message: item.user,
                        sender: "user"
                    });

                    previousConversation.push({
                        message: item.assistant,
                        sender: "bot"
                    });
                });

                conversationHistory.push(previousConversation);
                saveConversationHistory();
                displayConversationHistory();
            }
        } catch (error) {
            console.error("Could not load conversation history:", error);
        }
    }

    // DISPLAY A MESSAGE
    function displayMessage(message, sender, saveToHistory = true) {

        const messageDiv = document.createElement("div");
        messageDiv.className = "message " + sender + "-message";

        // US-22: Save both shopper and bot messages
        if (saveToHistory) {
          currentConversation.push({
             message: message,
             sender: sender
          });

        saveConversationHistory();
        }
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
    // Clear messages and product cards without removing shopping controls
function clearChatMessages() {
    chatMessages.querySelectorAll(
        ".message, .availability-card"
    ).forEach(function (element) {
        element.remove();
    });
}


    
    // US-22: DISPLAY PREVIOUS CONVERSATIONS
    function displayConversationHistory() {

        if (!conversationHistoryList) return;

        conversationHistoryList.innerHTML = "";

        if (conversationHistory.length === 0) {
            conversationHistoryList.innerHTML =
                "<p>No previous conversations yet.</p>";
            return;
        }

        conversationHistory.forEach(function (conversation, index) {

            const historyButton = document.createElement("button");
            historyButton.className = "history-item";
            historyButton.textContent =
                "Conversation " + (index + 1);

            historyButton.addEventListener("click", function () {

                // Do not switch if the selected conversation is already active
                if (conversationHistory[index] === undefined) {
                    return;
                }
                
                // Remove selected conversation from archived history
                const selectedConversation =
                    conversationHistory.splice(index, 1)[0];

                // Archive the current conversation
                if (currentConversation.length > 0) {
                    conversationHistory.push([...currentConversation]);
                }

                // Activate selected conversation
                currentConversation = [...selectedConversation];

                // Display selected messages
                // Display selected messages
               clearChatMessages();

               currentConversation.forEach(function (item) {
                displayMessage(item.message, item.sender, false);
               });
                saveConversationHistory();
                displayConversationHistory();
            });

            conversationHistoryList.appendChild(historyButton);
        });
    }

    // US-22: TOGGLE CONVERSATION HISTORY
    if (historyToggleButton && historyPanel) {

        historyToggleButton.addEventListener("click", function () {

            historyPanel.hidden = !historyPanel.hidden;

            if (!historyPanel.hidden) {
                displayConversationHistory();
            }

        });

    }

    // US-22: START A NEW CONVERSATION
    if (newConversationButton) {

        newConversationButton.addEventListener("click", async function () {

      if (currentConversation.length > 0) {
        conversationHistory.push([...currentConversation]);
      }

      currentConversation = [];
      saveConversationHistory();

      try {
        await fetch("/api/chatbot/new-conversation", {
            method: "POST"
        });
      } catch (error) {
        console.error("Could not start a new conversation:", error);
      }

      clearChatMessages();

      displayMessage(
        selectedLanguage === "ne"
        ? "नमस्ते! KINZO मा स्वागत छ। आज म तपाईंलाई कसरी सहयोग गर्न सक्छु?"
        : "Hello! Welcome to KINZO. How can I help you shop today?",
    "bot"
    );

            displayConversationHistory();
            saveConversationHistory();
        });
    
    }

// US-18: CHECK FOR RESTOCK NOTIFICATIONS
async function checkRestockNotifications() {

    try {
        const response = await fetch("/api/products/notifications");
        const data = await response.json();

        if (!response.ok) return;

        data.notifications.forEach(function (notification) {
            displayMessage(notification.message, "bot");
        });

    } catch (error) {
        console.error("Could not retrieve restock notifications:", error);
    }
}

   // DISPLAY PRODUCT AVAILABILITY AND OUT-OF-STOCK INDICATOR
function displayProductAvailability(product) {

    const card = document.createElement("div");
    card.className = "availability-card";

    const title = document.createElement("h3");
    title.textContent = product.name;

    const price = document.createElement("p");
    price.textContent = "Rs. " + product.price;

    const status = document.createElement("span");

    const quantity = document.createElement("p");
    quantity.className = "availability-quantity";

    card.appendChild(title);
    card.appendChild(price);
    card.appendChild(status);
    card.appendChild(quantity);

    if (product.stock > 0) {

        status.textContent = "✓ In Stock";
        status.className = "availability-status in-stock";

        quantity.textContent = product.stock + " units available";

    } else {

        status.textContent = "✕ Out of Stock";
        status.className = "availability-status out-of-stock";

        quantity.textContent =
            "Sorry! This product is currently unavailable.";

        quantity.classList.add("unavailable-message");

        // US-18: Restock Notification
        const notifyButton = document.createElement("button");
        notifyButton.textContent = "Notify Me";
        notifyButton.className = "notify-button";

        notifyButton.addEventListener("click", async function () {

            try {
                const response = await fetch(
                    `/api/products/${product.id}/notify`,
                    { method: "POST" }
                );

                const data = await response.json();

                displayMessage(
                    data.message || data.error,
                    "bot"
                );

            } catch (error) {
                console.error("Restock notification error:", error);
                displayMessage(
                    "Unable to register your notification request.",
                    "bot"
                );
            }
        });

         // US-19: Alternative Products
        const alternativeButton = document.createElement("button");
        alternativeButton.textContent = "Find Alternatives";
        alternativeButton.className = "alternative-button";

        alternativeButton.addEventListener("click", function () {
            showSimilarProducts(product.id);
        });

        card.appendChild(notifyButton);
        card.appendChild(alternativeButton);
    }

    chatMessages.appendChild(card);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

         
// SPRINT 3: DISPLAY RECOMMENDED PRODUCTS
function displayRecommendedProducts(products) {

    if (!products || products.length === 0) {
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
        price.textContent = "Rs. " + product.price;

        const stock = document.createElement("p");
        stock.textContent = product.stock > 0
            ? "✓ In Stock"
            : "✕ Out of Stock";
        if (product.stock <= 0) {
            stock.classList.add("unavailable-message");
        }

        const selectButton = document.createElement("button");
        selectButton.disabled = product.stock <= 0;
selectButton.textContent = "Select Product";

selectButton.addEventListener("click", function () {
    recordProductInteraction(product.id, "select");
    displayMessage(
        "You selected " + product.name + ".",
        "bot"
    );
});

        const likeButton = document.createElement("button");
        likeButton.textContent = "♥️ Like";
        likeButton.disabled = product.stock <= 0;

        likeButton.addEventListener("click", function () {
            recordProductInteraction(product.id, "like");
        });
         const explainButton = document.createElement("button");
        explainButton.textContent = "Why recommended?";

        explainButton.addEventListener("click", function () {
            explainRecommendedProduct(product.id);
        });

        const similarButton = document.createElement("button");
        similarButton.textContent = "Similar products";

        similarButton.addEventListener("click", function () {
            showSimilarProducts(product.id);
        });

        card.appendChild(title);
        card.appendChild(price);
        card.appendChild(selectButton);
        card.appendChild(stock);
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

        const data = await response.json();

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

        const data = await response.json();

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

        const data = await response.json();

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
        const data = await response.json();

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
// US-07: HANDLE FEATURE SELECTION
if (featureOptions) {

    featureOptions.addEventListener("click", function (event) {

        if (!event.target.classList.contains("feature-btn")) return;

        const selectedFeature = event.target.dataset.feature;

        userMessage.value = "Recommend products with " + selectedFeature;
        sendMessage();

    });

}

// US-02: HANDLE CATEGORY SELECTION
if (categoryOptions) {

    categoryOptions.addEventListener("click", function (event) {

        const button = event.target.closest(".category-btn");

        if (!button) return;

        const category = button.dataset.category;

        userMessage.value = "Show me products in " + category;

        sendMessage();

    });

}

// US-21: Price Filter
if (priceFilterButton && priceFilterInput) {

    priceFilterButton.addEventListener("click", function () {

        const maximumPrice = priceFilterInput.value.trim();

        if (
            maximumPrice === "" ||
            !Number.isFinite(Number(maximumPrice)) ||
            Number(maximumPrice) < 0
        ) {
            displayMessage("Please enter a valid maximum price.", "bot");
            return;
        }

        userMessage.value = "Show me products under " + maximumPrice;
        sendMessage();

    });

}

// US-21: Stock Filter
if (stockFilterButton) {

    stockFilterButton.addEventListener("click", function () {

        userMessage.value = "Show me available products";
        sendMessage();

    });

}

// HANDLE TEXT MESSAGE
async function sendMessage() {

    const message = userMessage.value.trim();

    if (message === "") return;

    displayMessage(message, "user");

    sendButton.disabled = true;
    sendButton.textContent = "Sending...";
       
    userMessage.value = "";
    userMessage.focus();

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

        const data = await response.json();

        if (!response.ok) {
            displayMessage(
                data.error || "Something went wrong. Please try again.",
                "bot"
            );
            return;
        }

        displayMessage(data.response, "bot");

        // US-18: Display product availability details
        if (data.product) {
           displayProductAvailability(data.product);
}

    } catch (error) {

        displayMessage(
            "Sorry! Unable to connect to KINZO. Please try again.",
            "bot"
        );

        console.error("Chatbot error:", error);
    }
    finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send";
    }
}

// US-22: Restore the current conversation on page refresh
if (currentConversation.length > 0) {

    clearChatMessages();

    currentConversation.forEach(function (item) {
        displayMessage(item.message, item.sender, false);
    });

}

displayRecommendationOptions();
loadServerConversationHistory();

// US-18: Automatically check for restock notifications
checkRestockNotifications();

setInterval(function () {
    checkRestockNotifications();
}, 10000);

    // SEND BUTTON
    sendButton.addEventListener("click", sendMessage);

    // ENTER KEY
    userMessage.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {
            sendMessage();
        }         
    });

});