document.addEventListener("DOMContentLoaded", function () {
    const refreshButton = document.getElementById("refresh-analytics");
    const analyticsStatus = document.getElementById("analytics-status");
    const knowledgeStatus = document.getElementById("knowledge-status");

    if (!refreshButton || !analyticsStatus) {
        return;
    }

    function showUnavailableStatus() {
        const message =
            "Analytics cannot be refreshed because this build does not provide an analytics API.";

        analyticsStatus.textContent = message;
        analyticsStatus.classList.add("error");

        if (knowledgeStatus) {
            knowledgeStatus.textContent = message;
            knowledgeStatus.classList.add("error");
        }
    }

    showUnavailableStatus();
    refreshButton.addEventListener("click", showUnavailableStatus);
});
