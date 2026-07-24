// =========================
// Models Page JavaScript
// =========================

document.addEventListener("DOMContentLoaded", () => {
    loadModels();
});

// ----------------------------
// Load Model Statistics
// ----------------------------

async function loadModels() {

    try {

        const response = await fetch("/api/models");

        const data = await response.json();

        updateKPIs(data);

        createSuccessChart(data);

        createTokenChart(data);

        populateTable(data);

    } catch (error) {

        console.error("Unable to load model data:", error);

    }

}

// ----------------------------
// KPI Cards
// ----------------------------

function updateKPIs(data) {

    document.getElementById("totalModels").innerText = data.length;

    // Best Model
    let bestModel = data.reduce((a, b) =>
        a.pass_rate > b.pass_rate ? a : b
    );

    document.getElementById("bestModel").innerText =
        bestModel.model;

    // Average Success
    let avgSuccess =
        data.reduce((sum, item) => sum + item.pass_rate, 0)
        / data.length;

    document.getElementById("avgSuccess").innerText =
        avgSuccess.toFixed(2) + "%";

    // Average Latency
    let avgLatency =
        data.reduce((sum, item) => sum + item.avg_latency, 0)
        / data.length;

    document.getElementById("avgLatency").innerText =
        avgLatency.toFixed(2) + " s";

}

// ----------------------------
// Success Rate Chart
// ----------------------------

function createSuccessChart(data) {

    let trace = {

        x: data.map(item => item.model),

        y: data.map(item => item.pass_rate),

        type: "bar",

        marker: {

            color: "#36A2EB"

        }

    };

    let layout = {

        title: "Model Success Rate",

        paper_bgcolor: "#1f2937",

        plot_bgcolor: "#1f2937",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "modelSuccessChart",
        [trace],
        layout,
        {responsive: true}
    );

}

// ----------------------------
// Token Chart
// ----------------------------

function createTokenChart(data) {

    let trace = {

        x: data.map(item => item.model),

        y: data.map(item => item.avg_tokens),

        type: "bar",

        marker: {

            color: "#00C49F"

        }

    };

    let layout = {

        title: "Average Token Usage",

        paper_bgcolor: "#1f2937",

        plot_bgcolor: "#1f2937",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "tokenChart",
        [trace],
        layout,
        {responsive: true}
    );

}

// ----------------------------
// Populate Table
// ----------------------------

function populateTable(data) {

    let tbody =
        document.getElementById("modelsTable");

    tbody.innerHTML = "";

    data.forEach(model => {

        let row = `

        <tr>

            <td>${model.model}</td>

            <td>${model.benchmarks}</td>

            <td>${model.pass_rate.toFixed(2)}%</td>

            <td>${model.pass_rate.toFixed(2)}%</td>

            <td>${model.avg_tokens.toFixed(2)}</td>

            <td>${model.avg_latency.toFixed(2)} s</td>

        </tr>

        `;

        tbody.innerHTML += row;

    });

}