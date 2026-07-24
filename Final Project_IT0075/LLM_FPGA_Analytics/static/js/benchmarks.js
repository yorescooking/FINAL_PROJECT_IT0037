// ==========================================
// LLM FPGA Analytics
// benchmarks.js
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    loadBenchmarks();

    const searchBox = document.getElementById("searchBenchmark");

    if (searchBox) {
        searchBox.addEventListener("keyup", searchTable);
    }

});

// ==========================================
// Load Benchmark Data
// ==========================================

async function loadBenchmarks() {

    try {

        const response = await fetch("/api/benchmarks");

        const data = await response.json();

        updateKPIs(data);

        drawDifficultyChart(data);

        drawCategoryChart(data);

        populateTable(data);

    }

    catch (error) {

        console.error("Error loading benchmark data:", error);

    }

}

// ==========================================
// KPI Cards
// ==========================================

function updateKPIs(data) {

    // Total Benchmarks
    document.getElementById("totalBenchmarks").innerHTML = data.length;

    // Average Difficulty
    const difficulty = data
        .map(item => Number(item.difficulty_score))
        .filter(value => !isNaN(value));

    const avgDifficulty = difficulty.length
        ? difficulty.reduce((a, b) => a + b, 0) / difficulty.length
        : 0;

    document.getElementById("avgDifficulty").innerHTML =
        avgDifficulty.toFixed(2);

    // Total Categories
    const categories = [...new Set(data.map(item => item.category))];

    document.getElementById("totalCategories").innerHTML =
        categories.length;

    // Average HDL Lines
    const hdl = data
        .map(item => Number(item.hdl_lines))
        .filter(value => !isNaN(value));

    const avgHDL = hdl.length
        ? hdl.reduce((a, b) => a + b, 0) / hdl.length
        : 0;

    document.getElementById("avgHDL").innerHTML =
        avgHDL.toFixed(0);

}

// ==========================================
// Difficulty Chart
// ==========================================

function drawDifficultyChart(data) {

    const trace = {

        x: data.map(item => item.benchmark_name),

        y: data.map(item => item.difficulty_score),

        type: "bar",

        marker: {

            color: "#3b82f6"

        }

    };

    const layout = {

        title: "Benchmark Difficulty",

        paper_bgcolor: "#1e293b",

        plot_bgcolor: "#1e293b",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "difficultyChart",
        [trace],
        layout,
        {responsive: true}
    );

}

// ==========================================
// Category Chart
// ==========================================

function drawCategoryChart(data) {

    const counts = {};

    data.forEach(item => {

        counts[item.category] = (counts[item.category] || 0) + 1;

    });

    const trace = {

        labels: Object.keys(counts),

        values: Object.values(counts),

        type: "pie"

    };

    const layout = {

        title: "Benchmark Categories",

        paper_bgcolor: "#1e293b",

        font: {

            color: "white"

        }

    };

    Plotly.newPlot(
        "categoryChart",
        [trace],
        layout,
        {responsive: true}
    );

}

// ==========================================
// Populate Table
// ==========================================

function populateTable(data) {

    const tbody = document.getElementById("benchmarkTable");

    tbody.innerHTML = "";

    data.forEach(item => {

        tbody.innerHTML += `

        <tr>

            <td>${item.benchmark_name ?? "-"}</td>

            <td>${item.category ?? "-"}</td>

            <td>${item.difficulty_score ?? "-"}</td>

            <td>${item.hdl_lines ?? "-"}</td>

            <td>${item.description ?? "-"}</td>

        </tr>

        `;

    });

}

// ==========================================
// Search
// ==========================================

function searchTable() {

    const input = document
        .getElementById("searchBenchmark")
        .value
        .toLowerCase();

    const rows = document.querySelectorAll("#benchmarkTable tr");

    rows.forEach(row => {

        const text = row.innerText.toLowerCase();

        row.style.display = text.includes(input)
            ? ""
            : "none";

    });

}