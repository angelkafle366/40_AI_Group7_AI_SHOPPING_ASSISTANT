/* KinzoWidget.create(theme, {open, businessName, logoUrl}) -> element
   Hook a bot with the kinzo:send event and addMessage('bot', reply). */
(() => {
    const ICONS = {
        bell: "M8 34h32M11 34a13 13 0 0 1 26 0M24 21v-5M20 15h8",
        sun: "M14 28a10 10 0 0 1 20 0M7 34q6-4 11 0t11 0t12 0M24 8v5M10 16l4 3M38 16l-4 3",
        cup: "M11 17h23v12a10 10 0 0 1-10 10h-3a10 10 0 0 1-10-10zM34 21h3a5 5 0 0 1 0 10h-4M18 6v5M27 6v5",
        tooth: "M14 8c4-2 7 2 10 2s6-4 10-2c8 4 4 16 2 20s-2 13-6 13-2-11-6-11-2 11-6 11-4-9-6-13-6-16 2-20z",
        cross: "M19 8h10v11h11v10H29v11H19V29H8V19h11z",
        eye: "M4 24q20-24 40 0q-20 24-40 0zM24 17a7 7 0 1 0 .1 0M24 23v2",
        lotus: "M24 8q11 13 0 28q-11-15 0-28zM7 19q15 1 17 17q-16 1-17-17zM41 19q-15 1-17 17q16 1 17-17z",
        bag: "M10 16h28l-2 25H12zM17 19v-5a7 7 0 0 1 14 0v5",
        hanger: "M20 13a4 4 0 1 1 4 5v5L6 36h36L24 23",
        chip: "M13 13h22v22H13zM19 6v7M29 6v7M19 35v7M29 35v7M6 19h7M6 29h7M35 19h7M35 29h7",
        chair: "M13 22V12h22v10M7 21h6v9h22v-9h6v15H7zM11 36v5M37 36v5",
        pencil: "M14 8h20v26l-10 10-10-10zM14 15h20",
        cap: "M4 18l20-9 20 9-20 9zM12 23v11q12 9 24 0V23M42 19v13",
        bulb: "M17 31a13 13 0 1 1 14 0v5H17zM19 42h10",
        house: "M6 23L24 8l18 15M11 20v21h26V20M20 41V29h8v12",
        plane: "M6 22l36-15-11 35-8-13zM23 29l19-22",
        dumbbell: "M5 19v10M11 13v22M37 13v22M43 19v10M11 24h26",
        bank: "M6 17L24 7l18 10zM11 21v15M20 21v15M28 21v15M37 21v15M6 41h36",
        spark: "M24 5q3 16 19 19q-16 3-19 19q-3-16-19-19q16-3 19-19z"
    };

    const FONTS = {
        serif: "'Fraunces',Georgia,serif",
        soft: "'Nunito',system-ui,sans-serif",
        sans: "'Manrope',system-ui,sans-serif",
        wide: "'Syne',system-ui,sans-serif",
        mono: "'Space Grotesk',system-ui,sans-serif"
    };

    const el = (tag, cls, text) => {
        const node = document.createElement(tag);
        if (cls) node.className = cls;
        if (text != null) node.textContent = text;
        return node;
    };

    const svg = theme =>
        `<svg viewBox="0 0 48 48" aria-hidden="true"><path d="${ICONS[theme.icon] || ICONS.spark}"/>${theme.face ? '<g class="kz-face"><circle cx="20" cy="23" r="1.6"/><circle cx="28" cy="23" r="1.6"/><path d="M20 27q4 4 8 0"/></g>' : ""}</svg>`;

    function avatar(theme, logo) {
        const node = el("span", "kz-av");
        if (logo) {
            const image = el("img");
            image.src = logo;
            image.alt = "";
            node.append(image);
        } else {
            node.innerHTML = svg(theme);
        }
        return node;
    }

    function create(theme, options = {}) {
        const root = el("div", `kz kz-h-${theme.header} kz-l-${theme.launcher}`);
        Object.entries({
            "--p": theme.primary,
            "--a": theme.accent,
            "--s": theme.surface,
            "--r": `${theme.radius}px`,
            "--f": FONTS[theme.font] || FONTS.sans
        }).forEach(([key, value]) => root.style.setProperty(key, value));

        const name = options.businessName || theme.name;
        const win = el("section", "kz-win");
        win.setAttribute("aria-label", `${name} chat`);

        const head = el("header", "kz-head");
        const who = el("div");
        const close = el("button", "kz-x", "×");
        who.append(el("strong", "", name), el("small", "", "Online"));
        close.type = "button";
        close.ariaLabel = "Close chat";
        head.append(avatar(theme, options.logoUrl), who, close);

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

        (theme.chips || []).forEach(chip => {
            const button = el("button", "", chip);
            button.type = "button";
            button.onclick = () => submit(chip);
            chips.append(button);
        });

        send.onclick = () => submit(input.value);
        input.onkeydown = event => {
            if (event.key === "Enter" && !event.isComposing) submit(input.value);
        };

        win.append(head, log, chips, bar);
        root.addMessage("bot", options.welcome || theme.welcome || "");

        const launch = el("button", "kz-launch");
        launch.type = "button";
        launch.ariaLabel = `Open chat with ${name}`;
        launch.append(avatar(theme, options.logoUrl));
        if (theme.launcher === "minimal") {
            launch.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M7 9h34v24H21l-10 8v-8H7z"/></svg>';
        }
        if (theme.launcher === "pill") launch.append(el("span", "", "Chat with us"));

        const setOpen = open => {
            root.classList.toggle("kz-open", open);
            launch.setAttribute("aria-expanded", String(open));
        };
        launch.onclick = () => setOpen(!root.classList.contains("kz-open"));
        close.onclick = () => setOpen(false);
        setOpen(options.open !== false);

        root.append(win, launch);
        return root;
    }

    window.KinzoWidget = {create, avatar};
})();
