/* ======================================================
   LLM FPGA Analytics Dashboard
   dashboard.js
====================================================== */

// ==========================================
// Load Dashboard
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    loadKPIs();
    loadModelChart();
    loadFailureChart();
    loadDifficultyChart();
    loadCategoryChart();
    loadBenchmarkTable();

});

// ==========================================
// KPI CARDS
// ==========================================

async function loadKPIs() {

    const response = await fetch("/api/dashboard");
    const data = await response.json();
    const kpis = data.kpis;

    document.getElementById("totalModels").innerHTML =
        kpis.total_models;

    document.getElementById("totalBenchmarks").innerHTML =
        kpis.total_benchmarks;

    document.getElementById("passRate").innerHTML =
        kpis.pass_rate + "%";

    document.getElementById("avgTokens").innerHTML =
        Math.round(kpis.average_tokens);

}

// ==========================================
// MODEL PERFORMANCE
// ==========================================

async function loadModelChart() {

    const response = await fetch("/api/dashboard");
    const data = await response.json();

    const models = data.models.map(item => item.model);
    const passRate = data.models.map(item => item.passed);

    const trace = {

        x: models,

        y: passRate,

        type: "bar"

    };

    const layout = {

        title: "Model Success Rate",

        paper_bgcolor: "#1e293b",

        plot_bgcolor: "#1e293b",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "modelChart",
        [trace],
        layout
    );

}

// ==========================================
// FAILURE CHART
// ==========================================

async function loadFailureChart() {

    const response = await fetch("/api/failures");

    const data = await response.json();

    const labels = data.map(item => item.failure);

    const values = data.map(item => item.count);

    const trace = {

        labels: labels,

        values: values,

        type: "pie"

    };

    const layout = {

        title: "Failure Classes",

        paper_bgcolor: "#1e293b",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "failureChart",
        [trace],
        layout
    );

}

// ==========================================
// DIFFICULTY
// ==========================================

async function loadDifficultyChart() {

    const response = await fetch("/api/difficulty");

    const data = await response.json();

    const difficulty = data.map(item => item.difficulty);

    const passed = data.map(item => item.passed);

    const trace = {

        x: difficulty,

        y: passed,

        type: "bar"

    };

    const layout = {

        title: "Difficulty vs Pass Rate",

        paper_bgcolor: "#1e293b",

        plot_bgcolor: "#1e293b",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "difficultyChart",
        [trace],
        layout
    );

}

// ==========================================
// CATEGORY
// ==========================================

async function loadCategoryChart() {

    const response = await fetch("/api/categories");

    const data = await response.json();

    const category = data.map(item => item.category);

    const passed = data.map(item => item.passed);

    const trace = {

        x: category,

        y: passed,

        type: "bar"

    };

    const layout = {

        title: "Category Performance",

        paper_bgcolor: "#1e293b",

        plot_bgcolor: "#1e293b",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "categoryChart",
        [trace],
        layout
    );

}

// ==========================================
// TABLE
// ==========================================

async function loadBenchmarkTable() {

    const response = await fetch("/api/benchmarks");

    const data = await response.json();

    let html = "";

    data.forEach(row => {

        html += `

        <tr>

            <td>${row.benchmark_name ?? ""}</td>

            <td>N/A</td>

            <td>${row.category ?? ""}</td>

            <td>${row.difficulty_score ?? ""}</td>

            <td>N/A</td>

            <td>N/A</td>

            <td>N/A</td>

            <td>${row.hdl_lines ?? ""}</td>

        </tr>

        `;

    });

    document.getElementById("benchmarkTable").innerHTML =
        html;

}

// ==========================================
// SEARCH TABLE
// ==========================================

const searchInput = document.querySelector("input");

if (searchInput) {

    searchInput.addEventListener("keyup", function () {

        const filter = this.value.toLowerCase();

        const rows = document.querySelectorAll(
            "#benchmarkTable tr"
        );

        rows.forEach(row => {

            const text = row.textContent.toLowerCase();

            row.style.display =
                text.includes(filter)
                    ? ""
                    : "none";

        });

    });

}