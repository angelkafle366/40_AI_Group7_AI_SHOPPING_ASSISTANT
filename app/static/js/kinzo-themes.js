(() => {
    window.KINZO_THEMES = [];
    window.KINZO_THEMES_READY = fetch("/static/data/kinzo-themes.json")
        .then(response => {
            if (!response.ok) throw new Error("Unable to load chatbot designs.");
            return response.json();
        })
        .then(themes => {
            if (!Array.isArray(themes) || themes.length !== 19) {
                throw new Error("The chatbot design catalog is invalid.");
            }
            window.KINZO_THEMES.push(...themes);
        });
})();
