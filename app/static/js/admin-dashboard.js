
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


    // Load registered clients
    async function loadClients() {

        const tableBody = document.getElementById("clients-table-body");
        const clientsStatus = document.getElementById("clients-status");

        try {
            const response = await fetch("/api/dashboard/admin/clients");
            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(result.message || "Unable to load clients.");
            }

            tableBody.replaceChildren();

            if (result.clients.length === 0) {
                const row = document.createElement("tr");
                const cell = document.createElement("td");

                cell.colSpan = 4;
                cell.textContent = "No clients registered yet.";

                row.appendChild(cell);
                tableBody.appendChild(row);
            }

            
if (result.clients.length === 0) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = 4;
    cell.textContent = "No clients registered yet.";

    row.appendChild(cell);
    tableBody.appendChild(row);
} else {
    result.clients.forEach(client => {
        const row = document.createElement("tr");

        [
            client.full_name,
            client.email,
            client.business_name || "No business",
            client.total_chatbots
        ].forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value ?? "";
            row.appendChild(cell);
        });

        tableBody.appendChild(row);
    });
    row.style.cursor = "pointer";

row.addEventListener("click", function () {
    loadClientDetails(client.user_id);
});
}


            clientsStatus.textContent = "Client list updated successfully.";

        } catch (error) {
            clientsStatus.textContent = error.message;
            clientsStatus.classList.add("error");
        }
    }

    loadClients();
    // Open Client Management by clicking Total Clients
const totalClientsCard = document.getElementById("total-clients-card");
const clientManagement = document.getElementById("client-management");

function toggleClientManagement() {
    clientManagement.hidden = !clientManagement.hidden;

    if (!clientManagement.hidden) {
        clientManagement.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }
}

totalClientsCard.addEventListener("click", toggleClientManagement);

totalClientsCard.addEventListener("keydown", function(event) {
    if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        toggleClientManagement();
    }
});
// Search clients by name or email
const clientSearch = document.getElementById("client-search");



clientSearch.addEventListener("input", function () {

    const searchValue = this.value.toLowerCase().trim();
    const tableBody = document.getElementById("clients-table-body");
    const clientsStatus = document.getElementById("clients-status");

    // Hide success message while searching
    clientsStatus.textContent = "";
    clientsStatus.classList.remove("error");

    // Remove previous search message
    const oldMessage = document.getElementById("no-search-results");
    if (oldMessage) oldMessage.remove();

    const rows = tableBody.querySelectorAll("tr:not(#no-search-results)");
    let visibleCount = 0;

    rows.forEach(row => {
        const matches = row.textContent.toLowerCase().includes(searchValue);

        row.style.display = matches ? "" : "none";

        if (matches) visibleCount++;
    });

    // Show message when no clients match
    if (visibleCount === 0) {
        const row = document.createElement("tr");
        row.id = "no-search-results";

        const cell = document.createElement("td");
        cell.colSpan = 4;
        cell.textContent = "Sorry, no clients found.";

        row.appendChild(cell);
        tableBody.appendChild(row);
    }
});

});
