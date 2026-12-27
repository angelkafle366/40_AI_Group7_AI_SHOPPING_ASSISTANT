const periodFilter = document.getElementById("periodFilter");

let conversationChart = null;
let messageChart = null;

function formatNumber(value) {
    return Number(value || 0).toLocaleString();
}

function showNumber(id, value) {
    document.getElementById(id).textContent = formatNumber(value);
}

function getDateLabel(dateValue) {
    const date = new Date(dateValue + "T00:00:00");

    return date.toLocaleDateString("en", {
        day: "numeric",
        month: "short"
    });
}

function fillMissingDates(data, valueKey, startDate, endDate) {
    const values = {};

    data.forEach(item => {
        const date = String(item.date).slice(0, 10);
        values[date] = Number(item[valueKey] || 0);
    });

    const labels = [];
    const numbers = [];

    const current = new Date(startDate + "T00:00:00");
    const last = new Date(endDate + "T00:00:00");

    while (current <= last) {
        const date = [
            current.getFullYear(),
            String(current.getMonth() + 1).padStart(2, "0"),
            String(current.getDate()).padStart(2, "0")
        ].join("-");

        labels.push(getDateLabel(date));
        numbers.push(values[date] || 0);

        current.setDate(current.getDate() + 1);
    }

    return { labels, numbers };
}

function drawChart(canvasId, emptyId, labels, values, color) {
    const canvas = document.getElementById(canvasId);
    const emptyMessage = document.getElementById(emptyId);

    if (values.every(value => value === 0)) {
        canvas.hidden = true;
        emptyMessage.hidden = false;
        return null;
    }

    canvas.hidden = false;
    emptyMessage.hidden = true;

    const context = canvas.getContext("2d");

    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    const ratio = window.devicePixelRatio || 1;

    canvas.width = width * ratio;
    canvas.height = height * ratio;

    context.setTransform(ratio, 0, 0, ratio, 0, 0);

    const padding = {
        top: 15,
        right: 15,
        bottom: 35,
        left: 40
    };

    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;

    const maximum = Math.max(...values, 1);
    const roundedMaximum = Math.ceil(maximum * 1.2);

    context.font = "11px Arial";
    context.textAlign = "right";
    context.textBaseline = "middle";

    // Horizontal grid lines and Y-axis labels
    for (let i = 0; i <= 4; i++) {
        const y = padding.top + (chartHeight / 4) * i;
        const value = Math.round(roundedMaximum - (roundedMaximum / 4) * i);

        context.strokeStyle = "#294438";
        context.lineWidth = 1;

        context.beginPath();
        context.moveTo(padding.left, y);
        context.lineTo(width - padding.right, y);
        context.stroke();

        context.fillStyle = "#91a99d";
        context.fillText(value, padding.left - 9, y);
    }

    const points = values.map((value, index) => {
        const x = values.length === 1
            ? padding.left + chartWidth / 2
            : padding.left + (chartWidth / (values.length - 1)) * index;

        const y = padding.top + chartHeight -
            (value / roundedMaximum) * chartHeight;

        return { x, y };
    });

    // Chart line
    context.beginPath();

    points.forEach((point, index) => {
        if (index === 0) {
            context.moveTo(point.x, point.y);
        } else {
            context.lineTo(point.x, point.y);
        }
    });

    context.strokeStyle = color;
    context.lineWidth = 2.5;
    context.stroke();

    // Chart points
    points.forEach(point => {
        context.beginPath();
        context.arc(point.x, point.y, 3.5, 0, Math.PI * 2);
        context.fillStyle = color;
        context.fill();
    });

    // X-axis labels
    const step = Math.max(1, Math.ceil(labels.length / 7));

    context.fillStyle = "#91a99d";
    context.textAlign = "center";
    context.textBaseline = "top";

    labels.forEach((label, index) => {
        if (index % step === 0 || index === labels.length - 1) {
            context.fillText(
                label,
                points[index].x,
                height - padding.bottom + 12
            );
        }
    });

    return canvas;
}

function renderPerformance(chatbots) {
    const table = document.getElementById("performanceTable");

    document.getElementById("chatbotCount").textContent =
        `${chatbots.length} chatbot${chatbots.length === 1 ? "" : "s"}`;

    if (!chatbots.length) {
        table.innerHTML = `
            <tr>
                <td colspan="4" class="empty-cell">
                    No chatbots found.
                </td>
            </tr>
        `;
        return;
    }

    table.innerHTML = chatbots.map(bot => {
        const active = bot.status === "active";

        return `
            <tr>
                <td><strong>${escapeHTML(bot.chatbot_name)}</strong></td>
                <td>
                    <span class="status-badge ${active ? "status-active" : "status-inactive"}">
                        ${active ? "Active" : "Inactive"}
                    </span>
                </td>
                <td>${formatNumber(bot.total_conversations)}</td>
                <td>${formatNumber(bot.total_messages)}</td>
            </tr>
        `;
    }).join("");
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

async function loadAnalytics() {
    const period = periodFilter.value;

    document.getElementById("performanceTable").innerHTML = `
        <tr>
            <td colspan="4" class="loading-cell">Loading analytics...</td>
        </tr>
    `;

    try {
        const response = await fetch(
            `/api/analytics/?period=${encodeURIComponent(period)}`,
            {
                method: "GET",
                credentials: "same-origin",
                headers: {
                    "Accept": "application/json"
                }
            }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "Unable to load analytics.");
        }

        const analytics = result.analytics;
        const stats = analytics.stats;

        showNumber("activeChatbots", stats.active_chatbots);
        showNumber("totalConversations", stats.total_conversations);
        showNumber("totalMessages", stats.total_messages);
        showNumber("messagesToday", stats.messages_today);

        const startDate = analytics.date_range.start;
        const endDate = analytics.date_range.end;

        const conversations = fillMissingDates(
            analytics.daily_conversations,
            "total_conversations",
            startDate,
            endDate
        );

        const messages = fillMissingDates(
            analytics.daily_messages,
            "total_messages",
            startDate,
            endDate
        );

        conversationChart = drawChart(
            "conversationChart",
            "conversationEmpty",
            conversations.labels,
            conversations.numbers,
            "#32d99a"
        );

        messageChart = drawChart(
            "messageChart",
            "messageEmpty",
            messages.labels,
            messages.numbers,
            "#68a9df"
        );

        renderPerformance(analytics.chatbot_performance);

        document.getElementById("lastUpdated").textContent =
            "Last updated: " + new Date().toLocaleString();

    } catch (error) {
        console.error("Analytics error:", error);

        document.getElementById("performanceTable").innerHTML = `
            <tr>
                <td colspan="4" class="empty-cell">
                    ${escapeHTML(error.message)}
                </td>
            </tr>
        `;

        document.getElementById("lastUpdated").textContent =
            "Analytics could not be loaded. Please refresh the page.";
    }
}

periodFilter.addEventListener("change", loadAnalytics);

loadAnalytics();