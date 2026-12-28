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

const previewArea = document.getElementById("previewArea");
const previewMount = document.getElementById("kinzoPreviewMount");
const previewDesktop = document.getElementById("previewDesktop");
const previewMobile = document.getElementById("previewMobile");
const colorValue = document.getElementById("colorValue");
let chatbots = [];

const KINZO_THEMES = [
    ["hotel","Hospitality","Hotels","Aurelle Concierge","#1f2a44","#c9a45c","#faf7f0",6,"serif","arch","circle","bell",0,"Welcome. How may I make your stay easier?","Check-in time|Room types|Airport pickup"],
    ["resort","Hospitality","Resorts","Marin","#0f6e73","#ffb38a","#f1faf8",24,"soft","arch","animated","sun",1,"Hello from the shore. What are you planning?","Villa options|Spa booking|Day trips"],
    ["cafe","Hospitality","Restaurants and cafes","Bean","#6b3f2a","#f2b84b","#fff8ec",20,"soft","solid","character","cup",1,"Hungry? I can help with the menu or a table.","Today’s specials|Book a table|Vegan options"],
    ["dental","Healthcare","Dental clinics","Pearl","#1677b8","#8fe3d3","#f2fbff",22,"soft","solid","character","tooth",1,"Hi, I’m Pearl. How can I help your smile?","Book a cleaning|Tooth pain|Opening hours"],
    ["hospital","Healthcare","Hospitals","Care Desk","#0b4f8a","#3cb6a0","#f6f9fc",8,"sans","split","minimal","cross",0,"How can we help? For emergencies, call your local emergency number.","Find a department|Visiting hours|Appointments"],
    ["eye","Healthcare","Eye clinics","Iris","#3b2f80","#57c7e3","#f5f4ff",18,"sans","light","animated","eye",0,"Good to see you. What do you need help with?","Eye test|Contact lenses|Clinic location"],
    ["beauty","Healthcare","Beauty salons","Lumi","#8a3b5c","#f3c1c6","#fff6f7",28,"serif","light","circle","lotus",0,"Welcome. Ready for a little time for yourself?","Services|Book a stylist|Price list"],
    ["shop","Commerce","E-commerce","Pip","#5b2ee5","#ffd23f","#f8f6ff",16,"sans","solid","pill","bag",1,"Hi! Looking for something in particular?","Track my order|Returns|Best sellers"],
    ["fashion","Commerce","Fashion stores","Noa, your stylist","#151515","#e8ff5a","#ffffff",0,"wide","split","logo","hanger",0,"Let’s find your next favourite piece.","New arrivals|Size guide|Style an outfit"],
    ["tech","Commerce","Electronics stores","Volt","#0d1b2a","#2ee6c5","#eef3f8",10,"mono","solid","animated","chip",1,"Ready. Which device can I help you with?","Compare laptops|Warranty|Setup help"],
    ["furniture","Commerce","Furniture stores","Oak and Room","#40513b","#d9a05b","#f4f3ee",4,"serif","light","minimal","chair",0,"Tell me about the room you’re furnishing.","Sofa sizes|Delivery|Fabric options"],
    ["school","Education","Schools","Ollie","#e4572e","#ffc914","#fffaf0",24,"soft","arch","character","pencil",1,"Hi there! What would you like to know?","Admissions|School calendar|Bus routes"],
    ["college","Education","Colleges","Campus Advisor","#6e1423","#d4af37","#fbf8f4",8,"serif","split","circle","cap",0,"Welcome. Ask about courses, fees or admissions.","Programmes|Fees|Scholarships"],
    ["training","Education","Training institutes","Tutor Sage","#155e63","#f4a259","#f5f9f8",14,"sans","solid","pill","bulb",1,"What skill would you like to build?","Course list|Next batch|Certification"],
    ["estate","Other businesses","Real estate","Haven Advisor","#22333b","#b08968","#f7f5f2",6,"wide","split","pill","house",0,"What kind of property are you looking for?","Homes for sale|Schedule a visit|Rentals"],
    ["travel","Other businesses","Travel agencies","Kite","#1d4ed8","#ff7a59","#f3f8ff",20,"soft","arch","animated","plane",1,"Where would you like to go next?","Holiday packages|Visa help|My booking"],
    ["gym","Other businesses","Gyms and fitness","Coach Rex","#111111","#ff4d2e","#f4f4f4",4,"wide","solid","circle","dumbbell",0,"Ready to train? Ask me anything about the gym.","Memberships|Class timings|Free trial"],
    ["bank","Other businesses","Banks and finance","Support Desk","#0a3d2e","#7fc8a9","#f5f8f6",8,"sans","light","minimal","bank",0,"How can we help? Never share your PIN or password here.","Open an account|Branch hours|Card blocked"],
    ["general","Other businesses","General business","Kinzo Assistant","#4338ca","#a5b4fc","#f7f7fd",16,"sans","solid","logo","spark",0,"Hi! How can I help today?","What do you offer?|Contact us|Opening hours"]
].map(([id,group,category,name,primary,accent,surface,radius,font,header,launcher,icon,face,welcome,chips]) =>
    ({id,group,category,name,primary,accent,surface,radius,font,header,launcher,icon,face:!!face,welcome,chips:chips.split("|")})
);

const ICONS = {
    bell:"M8 34h32M11 34a13 13 0 0 1 26 0M24 21v-5M20 15h8",
    sun:"M14 28a10 10 0 0 1 20 0M7 34q6-4 11 0t11 0t12 0M24 8v5M10 16l4 3M38 16l-4 3",
    cup:"M11 17h23v12a10 10 0 0 1-10 10h-3a10 10 0 0 1-10-10zM34 21h3a5 5 0 0 1 0 10h-4M18 6v5M27 6v5",
    tooth:"M14 8c4-2 7 2 10 2s6-4 10-2c8 4 4 16 2 20s-2 13-6 13-2-11-6-11-2 11-6 11-4-9-6-13-6-16 2-20z",
    cross:"M19 8h10v11h11v10H29v11H19V29H8V19h11z",
    eye:"M4 24q20-24 40 0q-20 24-40 0zM24 17a7 7 0 1 0 .1 0M24 23v2",
    lotus:"M24 8q11 13 0 28q-11-15 0-28zM7 19q15 1 17 17q-16 1-17-17zM41 19q-15 1-17 17q16 1 17-17z",
    bag:"M10 16h28l-2 25H12zM17 19v-5a7 7 0 0 1 14 0v5",
    hanger:"M20 13a4 4 0 1 1 4 5v5L6 36h36L24 23",
    chip:"M13 13h22v22H13zM19 6v7M29 6v7M19 35v7M29 35v7M6 19h7M6 29h7M35 19h7M35 29h7",
    chair:"M13 22V12h22v10M7 21h6v9h22v-9h6v15H7zM11 36v5M37 36v5",
    pencil:"M14 8h20v26l-10 10-10-10zM14 15h20",
    cap:"M4 18l20-9 20 9-20 9zM12 23v11q12 9 24 0V23M42 19v13",
    bulb:"M17 31a13 13 0 1 1 14 0v5H17zM19 42h10",
    house:"M6 23L24 8l18 15M11 20v21h26V20M20 41V29h8v12",
    plane:"M6 22l36-15-11 35-8-13zM23 29l19-22",
    dumbbell:"M5 19v10M11 13v22M37 13v22M43 19v10M11 24h26",
    bank:"M6 17L24 7l18 10zM11 21v15M20 21v15M28 21v15M37 21v15M6 41h36",
    spark:"M24 5q3 16 19 19q-16 3-19 19q-3-16-19-19q16-3 19-19z"
};

const FONTS = {
    serif:"'Fraunces',Georgia,serif",
    soft:"'Nunito',system-ui,sans-serif",
    sans:"'Manrope',system-ui,sans-serif",
    wide:"'Syne',system-ui,sans-serif",
    mono:"'Space Grotesk',system-ui,sans-serif"
};

const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
};

function widgetSvg(theme) {
    return `<svg viewBox="0 0 48 48" aria-hidden="true"><path d="${ICONS[theme.icon]}"/>${theme.face ? '<g class="kz-face"><circle cx="20" cy="23" r="1.6"/><circle cx="28" cy="23" r="1.6"/><path d="M20 27q4 4 8 0"/></g>' : ""}</svg>`;
}

function createWidget(theme, options = {}) {
    const root = el("div", `kz kz-h-${theme.header} kz-l-${theme.launcher}`);
    Object.entries({
        "--p": theme.primary,
        "--a": theme.accent,
        "--s": theme.surface,
        "--r": `${theme.radius}px`,
        "--f": FONTS[theme.font]
    }).forEach(([key, value]) => root.style.setProperty(key, value));

    const name = options.businessName || theme.name;
    const win = el("section", "kz-win");
    win.setAttribute("aria-label", `${name} chat`);

    const head = el("header", "kz-head");
    const who = el("div");
    const avatar = el("span", "kz-av");
    avatar.innerHTML = widgetSvg(theme);
    const close = el("button", "kz-x", "×");
    close.type = "button";
    close.ariaLabel = "Close chat";
    who.append(el("strong", "", name), el("small", "", "Online"));
    head.append(avatar, who, close);

    const log = el("div", "kz-log");
    log.setAttribute("aria-live", "polite");
    const chips = el("div", "kz-chips");
    const bar = el("div", "kz-bar");
    const input = el("input");
    const send = el("button", "kz-send", "Send");
    input.placeholder = "Type your message";
    input.ariaLabel = "Message";
    send.type = "button";
    bar.append(input, send);

    root.addMessage = (role, text) => {
        log.append(el("p", `kz-msg kz-${role}`, text));
        log.scrollTop = log.scrollHeight;
    };

    const submit = text => {
        text = text.trim();
        if (!text) return;
        root.addMessage("user", text);
        input.value = "";
        root.dispatchEvent(new CustomEvent("kinzo:send", {detail: {text}}));
    };

    theme.chips.forEach(chipText => {
        const button = el("button", "", chipText);
        button.type = "button";
        button.onclick = () => submit(chipText);
        chips.append(button);
    });

    send.onclick = () => submit(input.value);
    input.onkeydown = event => {
        if (event.key === "Enter" && !event.isComposing) submit(input.value);
    };
    win.append(head, log, chips, bar);
    root.addMessage("bot", options.welcome || theme.welcome);

    const launch = el("button", "kz-launch");
    launch.type = "button";
    launch.ariaLabel = `Open chat with ${name}`;
    launch.innerHTML = widgetSvg(theme);
    if (theme.launcher === "minimal") {
        launch.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M7 9h34v24H21l-10 8v-8H7z"/></svg>';
    }
    if (theme.launcher === "pill") launch.append(el("span", "", "Chat with us"));

    const setOpen = open => {
        root.classList.toggle("kz-open", open);
        launch.setAttribute("aria-expanded", open);
    };
    launch.onclick = () => setOpen(!root.classList.contains("kz-open"));
    close.onclick = () => setOpen(false);
    setOpen(options.open !== false);

    root.append(win, launch);
    return root;
}

window.KinzoWidget = {create: createWidget};

let currentTheme = KINZO_THEMES[0];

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
    const welcome = fields.welcomeMessage.value.trim() || currentTheme.welcome;
    const fontMap = {Arial:"sans", Inter:"sans", Verdana:"sans", Georgia:"serif"};

    colorValue.textContent = fields.primaryColor.value.toUpperCase();
    previewMount.replaceChildren();

    const previewTheme = {
        ...currentTheme,
        name,
        primary: fields.primaryColor.value,
        surface: fields.theme.value === "dark" ? "#14251d" : currentTheme.surface,
        font: fontMap[fields.fontFamily.value] || currentTheme.font,
        radius: fields.widgetSize.value === "small"
            ? Math.max(8, currentTheme.radius - 4)
            : fields.widgetSize.value === "large"
                ? currentTheme.radius + 4
                : currentTheme.radius
    };

    const widget = createWidget(previewTheme, {
        businessName: name,
        welcome,
        open: true
    });
    widget.addEventListener("kinzo:send", event => {
        widget.addMessage("bot", "This is a design preview. Your chatbot’s answer will appear here.");
    });
    previewMount.append(widget);
    previewMount.style.justifyContent =
        fields.widgetPosition.value === "left" ? "flex-start" : "flex-end";
}

function applySelectedTheme(theme) {
    currentTheme = theme;
    fields.botName.value = theme.name;
    fields.headerText.value = theme.name;
    fields.primaryColor.value = theme.primary;
    fields.welcomeMessage.value = theme.welcome;

    const fontValue = theme.font === "serif" ? "Georgia" : "Arial";
    fields.fontFamily.value = fontValue;

    document.querySelectorAll(".design-card").forEach(card =>
        card.setAttribute("aria-pressed", card.dataset.themeId === theme.id)
    );
    updatePreview();
}

function renderDesignGallery(group = "All") {
    const grid = document.getElementById("designGrid");
    grid.replaceChildren();

    KINZO_THEMES.filter(theme => group === "All" || theme.group === group)
        .forEach(theme => {
            const card = el("button", "design-card");
            card.type = "button";
            card.dataset.themeId = theme.id;
            card.setAttribute("aria-pressed", theme.id === currentTheme.id);
            card.ariaLabel = `${theme.category}, ${theme.name}`;

            const thumb = el("span", "design-thumb");
            thumb.style.background = `${theme.primary}22`;
            thumb.inert = true;
            thumb.append(createWidget(theme, {open: true}));

            const label = el("span", "design-card-label", theme.category);
            label.append(el("small", "", theme.name));
            card.append(thumb, label);
            card.onclick = () => applySelectedTheme(theme);
            grid.append(card);
        });
}

function renderDesignFilters() {
    const groups = ["All", ...new Set(KINZO_THEMES.map(theme => theme.group))];
    const filters = document.getElementById("designFilters");
    filters.replaceChildren();

    groups.forEach(group => {
        const button = el("button", "design-filter", group);
        button.type = "button";
        button.setAttribute("aria-pressed", group === "All");
        button.onclick = () => {
            document.querySelectorAll(".design-filter").forEach(filter =>
                filter.setAttribute("aria-pressed", filter === button)
            );
            renderDesignGallery(group);
        };
        filters.append(button);
    });
}

async function loadChatbots() {
    chatbotSelect.innerHTML = '<option value="">Loading...</option>';

    try {
        const response = await fetch("/api/chatbots", {credentials: "same-origin"});
        if (!response.ok) throw new Error("Unable to load chatbots.");

        const data = await response.json();
        chatbots = data.chatbots || [];
        chatbotSelect.innerHTML = "";

        if (chatbots.length === 0) {
            chatbotSelect.innerHTML = '<option value="">No chatbots available</option>';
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
                showMessage("The selected chatbot is not available in this workspace.", "error");
                return;
            }
            chatbotSelect.value = String(requestedChatbot.chatbot_id || requestedChatbot.id);
        }

        await loadSettings();
    } catch (error) {
        chatbotSelect.innerHTML = '<option value="">Could not load chatbots</option>';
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
            {credentials: "same-origin"}
        );
        if (!response.ok) throw new Error("Unable to load customization settings.");
        const data = await response.json();
        applySettings(data.settings || {});
    } catch (error) {
        showMessage("Customization API is not connected yet. You can still preview changes.", "error");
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
                headers: {"Content-Type": "application/json"},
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
        showMessage(error.message || "Customization API is not connected yet.", "error");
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

previewDesktop.onclick = () => {
    previewArea.classList.remove("mobile-preview");
    previewDesktop.setAttribute("aria-pressed", "true");
    previewMobile.setAttribute("aria-pressed", "false");
};
previewMobile.onclick = () => {
    previewArea.classList.add("mobile-preview");
    previewDesktop.setAttribute("aria-pressed", "false");
    previewMobile.setAttribute("aria-pressed", "true");
};

renderDesignFilters();
renderDesignGallery();
updatePreview();
loadChatbots();
