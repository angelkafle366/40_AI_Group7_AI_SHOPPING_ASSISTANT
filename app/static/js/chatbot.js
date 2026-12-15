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
    // TEMPORARY PRODUCT DATA FOR FRONTEND
const demoProducts = [
    {
        id: 1,
        name: "Wireless Mouse",
        category: "Electronics",
        price: 1500,
        stock: 20,
        features: ["Wireless", "Ergonomic", "Rechargeable"]
    },
    {
        id: 2,
        name: "Classic Sunglasses",
        category: "Fashion",
        price: 1499,
        stock: 0,
        features: ["UV Protection", "Lightweight", "Stylish"]
    }
];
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

    if (product.stock > 0) {

        status.textContent = "✓ In Stock";
        status.className = "availability-status in-stock";

        quantity.textContent = product.stock + " units available";

    } else {

        status.textContent = "✕ Out of Stock";
        status.className = "availability-status out-of-stock";

        quantity.textContent = "Sorry! This product is currently unavailable.";
        quantity.classList.add("unavailable-message");
    }

    card.appendChild(title);
    card.appendChild(price);
    card.appendChild(status);
    card.appendChild(quantity);

    chatMessages.appendChild(card);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

    // US-23: DETECT SHOPPER INTENT
    function detectIntent(message) {

        const text = message.toLowerCase();

        if (/^(hi|hello|hey|good morning|good afternoon|good evening)\b/.test(text)) {
            return "greeting";
        }

        if (text.includes("available") ||
            text.includes("availability") ||
            text.includes("in stock") ||
            text.includes("stock")) {
            return "availability";
        }

        if (text.includes("feature") ||
            text.includes("features") ||
            text.includes("what does") ||
            text.includes("specification")) {
            return "features";
        }

        if (text.includes("fashion") ||
            text.includes("electronics") ||
            text.includes("beauty") ||
            text.includes("home") ||
            text.includes("sports") ||
            text.includes("category")) {
            return "category";
        }

        return "unknown";
    }
    // US-23: HANDLE SHOPPER INTENT
function handleIntent(message) {

    const intent = detectIntent(message);
    const text = message.toLowerCase();

    if (intent === "greeting") {

        displayMessage(
            "Hello! Welcome to KINZO. How can I help you shop today?",
            "bot"
        );

    } else if (intent === "availability") {

        const product = demoProducts.find(item =>
            text.includes(item.name.toLowerCase())
        );

        if (product) {
            displayMessage(
                "Here is the availability information for " + product.name + ":",
                "bot"
            );

            displayProductAvailability(product);
        } else {
            displayMessage(
                "Which product would you like me to check?",
                "bot"
            );
        }

    } else if (intent === "features") {

        const product = demoProducts.find(item =>
            text.includes(item.name.toLowerCase())
        );

        if (product) {
            displayMessage(
                "The features of " + product.name + " are: " +
                product.features.join(", "),
                "bot"
            );
        } else {
            displayMessage(
                "Which product's features would you like to know?",
                "bot"
            );
        }
     } else if (intent === "category") {

        const categories = [
            "Fashion",
            "Electronics",
            "Beauty",
            "Home & Living",
            "Sports"
        ];

        const category = categories.find(item =>
            text.includes(item.toLowerCase())
        );

        if (category) {
            displayMessage(
                "You're looking for " + category +
                " products. I'll help you explore this category!",
                "bot"
            );
        } else {
            displayMessage(
                "Which product category are you interested in?",
                "bot"
            );
        }

    } else {

        displayMessage(
            "I'm not sure I understood. Could you tell me more about what you're looking for?",
            "bot"
        );
    }
}    

  categoryOptions.addEventListener("click", function (event) {

    if (!event.target.classList.contains("category-btn")) {
        return;
    }

    const selectedCategory = event.target.dataset.category;

    userMessage.value = "Show me " + selectedCategory + " products";

    sendMessage();
});

//  FEATURE SUGGESTIONS
const featureSuggestions = [
    "Show me comfortable products",
    "Show me lightweight products",
    "Show me products with UV Protection"
];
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
                message: message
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

   
    // SEND BUTTON
    sendButton.addEventListener("click", sendMessage);

    // ENTER KEY
    userMessage.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {
            sendMessage();
        }
    });

});
