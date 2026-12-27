(() => {
    const script = document.currentScript;
    const token = script && script.getAttribute("data-token");

    if (!script || !token) {
        console.error("KINZO embed requires data-token on its script tag.");
        return;
    }

    const scriptOrigin = new URL(script.src, document.baseURI).origin;
    const existing = Array.from(
        document.querySelectorAll("[data-kinzo-embed-token]")
    ).some((element) => element.dataset.kinzoEmbedToken === token);

    if (existing) {
        return;
    }

    function addWidget() {
        const frame = document.createElement("iframe");
        frame.title = "KINZO chat";
        frame.loading = "lazy";
        frame.dataset.kinzoEmbedToken = token;
        frame.style.cssText = [
            "position:fixed",
            "right:20px",
            "bottom:86px",
            "width:360px",
            "max-width:calc(100vw - 32px)",
            "height:560px",
            "max-height:calc(100vh - 110px)",
            "border:0",
            "border-radius:12px",
            "box-shadow:0 12px 40px rgba(0,0,0,.24)",
            "z-index:2147483646",
            "display:none"
        ].join(";");

        const button = document.createElement("button");
        button.type = "button";
        button.textContent = "Chat";
        button.setAttribute("aria-label", "Open KINZO chat");
        button.setAttribute("aria-expanded", "false");
        button.dataset.kinzoEmbedToken = token;
        button.style.cssText = [
            "position:fixed",
            "right:20px",
            "bottom:20px",
            "min-width:64px",
            "height:52px",
            "padding:0 18px",
            "border:0",
            "border-radius:26px",
            "color:#fff",
            "background:#10b981",
            "box-shadow:0 6px 20px rgba(0,0,0,.2)",
            "font:600 15px Arial,sans-serif",
            "cursor:pointer",
            "z-index:2147483647"
        ].join(";");

        let isOpen = false;
        let hasLoaded = false;

        button.addEventListener("click", () => {
            isOpen = !isOpen;
            frame.style.display = isOpen ? "block" : "none";
            button.textContent = isOpen ? "Close" : "Chat";
            button.setAttribute(
                "aria-label",
                isOpen ? "Close KINZO chat" : "Open KINZO chat"
            );
            button.setAttribute("aria-expanded", String(isOpen));

            if (isOpen && !hasLoaded) {
                frame.src = new URL(
                    `/widget/${encodeURIComponent(token)}`,
                    scriptOrigin
                ).href;
                hasLoaded = true;
            }
        });

        document.body.append(frame, button);
    }

    if (document.body) {
        addWidget();
    } else {
        document.addEventListener("DOMContentLoaded", addWidget, { once: true });
    }
})();
