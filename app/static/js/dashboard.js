
document.addEventListener("DOMContentLoaded", function () {

    const refreshButton = document.getElementById("refresh-admin");
    const status = document.getElementById("admin-status");

    async function loadAdminDashboard() {

        status.textContent = "Loading statistics...";
        status.classList.remove("error");

        try {
            const response = await fetch("/api/dashboard/admin/overview");

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(
                    result.message || "Unable to load statistics."
                );
            }

            const stats = result.dashboard.stats;

            document.getElementById("total-clients").textContent =
                stats.total_clients;

            document.getElementById("active-chatbots").textContent =
                stats.active_chatbots;

            document.getElementById("total-conversations").textContent =
                stats.total_conversations;

            document.getElementById("knowledge-sources").textContent =
                stats.knowledge_sources;

            status.textContent = "Dashboard updated successfully.";

        } catch (error) {
            status.textContent = error.message;
            status.classList.add("error");
        }
    }

    if (refreshButton) {
        refreshButton.addEventListener("click", loadAdminDashboard);
    }

    loadAdminDashboard();

});
