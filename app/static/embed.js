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
    ).some(element => element.dataset.kinzoEmbedToken === token);

    if (existing) return;

    function loadScript(src) {
        return new Promise((resolve, reject) => {
            const loader = document.createElement("script");
            loader.src = src;
            loader.onload = resolve;
            loader.onerror = () => reject(new Error("Unable to load KINZO widget."));
            document.head.append(loader);
        });
    }

    async function addWidget() {
        try {
            const configUrl = new URL(
                `/api/public/${encodeURIComponent(token)}/config`,
                scriptOrigin
            );
            const response = await fetch(configUrl, {
                mode: "cors",
                credentials: "omit"
            });
            const config = await response.json();
            if (!response.ok || !config.success || !config.design) {
                throw new Error(config.message || "Unable to load chatbot design.");
            }

            await loadScript(new URL(
                "/static/js/kinzo-widget.js",
                scriptOrigin
            ).href);

            const host = document.createElement("div");
            host.dataset.kinzoEmbedToken = token;
            host.setAttribute("aria-label", `${config.bot_name} chat launcher`);
            host.style.cssText =
                "position:fixed;inset:0 auto auto 0;width:0;height:0;z-index:2147483647";
            const shadow = host.attachShadow({mode: "open"});

            const styles = document.createElement("link");
            styles.rel = "stylesheet";
            styles.href = new URL(
                "/static/css/kinzo-embed.css",
                scriptOrigin
            ).href;
            shadow.append(styles);

            const fonts = document.createElement("link");
            fonts.rel = "stylesheet";
            fonts.href = "https://fonts.googleapis.com/css2?family=Fraunces:wght@400;600&family=Manrope:wght@400;700&family=Nunito:wght@400;800&family=Syne:wght@500;700&family=Space+Grotesk:wght@400;700&display=swap";
            shadow.append(fonts);

            const widget = window.KinzoWidget.create(config.design, {
                open: false,
                businessName: config.bot_name,
                welcome: config.welcome_message
            });
            widget.classList.add("kinzo-embed-launcher-root");

            const frame = document.createElement("iframe");
            frame.title = `${config.bot_name} chatbot`;
            frame.loading = "lazy";
            frame.dataset.kinzoEmbedToken = token;
            frame.src = new URL(
                `/widget/${encodeURIComponent(token)}`,
                scriptOrigin
            ).href;
            frame.hidden = true;
            frame.className = "kinzo-embed-frame";

            const launcher = widget.querySelector(".kz-launch");
            let isOpen = false;
            launcher.addEventListener("click", event => {
                event.preventDefault();
                event.stopImmediatePropagation();
                isOpen = !isOpen;
                frame.hidden = !isOpen;
                launcher.setAttribute("aria-expanded", String(isOpen));
                launcher.setAttribute(
                    "aria-label",
                    isOpen
                        ? `Close ${config.bot_name} chat`
                        : `Open ${config.bot_name} chat`
                );
            }, true);

            shadow.append(frame, widget);
            if (config.widget_position === "left") {
                widget.classList.add("kinzo-embed-left");
                frame.classList.add("kinzo-embed-left");
            }
            document.body.append(host);
        } catch (error) {
            console.error("KINZO embed could not be initialized:", error);
        }
    }

    if (document.body) {
        addWidget();
    } else {
        document.addEventListener("DOMContentLoaded", addWidget, {once: true});
    }
})();
