"""
=========================================================
LLM FPGA Benchmark Analytics Dashboard
app.py

Backend:
- Flask
- Pandas
- Plotly (Frontend)
- CSV Data Source

Dataset:
- benchmarks.csv
- baseline_results.csv
=========================================================
"""

import os


class Config:
    DEBUG = False
    TESTING = False
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    BENCHMARK_FILE = os.path.join(BASE_DIR, "datasets", "benchmarks.csv")
    RESULT_FILE = os.path.join(BASE_DIR, "datasets", "baseline_results.csv")


config = {
    "default": Config,
}

from flask import Flask, render_template, jsonify
import pandas as pd
import os

app = Flask(__name__)

# =========================================================
# DATASET PATHS
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BENCHMARK_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "benchmarks.csv"
)

RESULT_FILE = os.path.join(
    BASE_DIR,
    "datasets",
    "baseline_results.csv"
)

# =========================================================
# LOAD DATA
# =========================================================

benchmarks = pd.read_csv(BENCHMARK_FILE)
results = pd.read_csv(RESULT_FILE)

# =========================================================
# CLEAN DATA
# =========================================================

results = results.drop_duplicates()
benchmarks = benchmarks.drop_duplicates()

results.fillna(0, inplace=True)
benchmarks.fillna("", inplace=True)

# Convert Boolean Columns

bool_columns = [
    "passed",
    "compiled",
    "synthesized",
    "simulated"
]

for col in bool_columns:
    if col in results.columns:
        results[col] = results[col].astype(bool)

# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

# =========================================================
# KPI API
# =========================================================

@app.route("/api/kpis")
def kpis():

    total_models = int(results["model"].nunique())

    total_benchmarks = int(benchmarks["id"].count())

    total_runs = int(len(results))

    pass_rate = round(
        results["passed"].mean() * 100,
        2
    )

    compile_rate = round(
        results["compiled"].mean() * 100,
        2
    )

    synth_rate = round(
        results["synthesized"].mean() * 100,
        2
    )

    simulation_rate = round(
        results["simulated"].mean() * 100,
        2
    )

    avg_latency = round(
        results["inference_latency_s"].mean(),
        2
    )

    avg_duration = round(
        results["duration_s"].mean(),
        2
    )

    avg_tokens = round(
        results["tokens"].mean(),
        2
    )

    avg_hdl = round(
        results["hdl_lines"].mean(),
        2
    )

    return jsonify({

        "total_models": total_models,

        "total_benchmarks": total_benchmarks,

        "total_runs": total_runs,

        "pass_rate": pass_rate,

        "compile_rate": compile_rate,

        "synthesis_rate": synth_rate,

        "simulation_rate": simulation_rate,

        "average_latency": avg_latency,

        "average_duration": avg_duration,

        "average_tokens": avg_tokens,

        "average_hdl_lines": avg_hdl

    })

# =========================================================
# MODEL COMPARISON
# =========================================================

@app.route("/api/models")
def models():

    model_stats = results.groupby("model").agg({

        "passed": "mean",

        "compiled": "mean",

        "simulated": "mean",

        "tokens": "mean",

        "inference_latency_s": "mean",

        "hdl_lines": "mean"

    }).reset_index()

    model_stats["passed"] *= 100
    model_stats["compiled"] *= 100
    model_stats["simulated"] *= 100

    return jsonify(
        model_stats.round(2).to_dict(
            orient="records"
        )
    )

# =========================================================
# CATEGORY ANALYTICS
# =========================================================

@app.route("/api/categories")
def categories():

    category = results.groupby("category").agg({

        "passed": "mean",

        "tokens": "mean",

        "duration_s": "mean"

    }).reset_index()

    category["passed"] *= 100

    return jsonify(
        category.round(2).to_dict(
            orient="records"
        )
    )

# =========================================================
# DIFFICULTY ANALYTICS
# =========================================================

@app.route("/api/difficulty")
def difficulty():

    difficulty_stats = results.groupby("difficulty").agg({

        "passed": "mean",

        "tokens": "mean",

        "duration_s": "mean"

    }).reset_index()

    difficulty_stats["passed"] *= 100

    return jsonify(
        difficulty_stats.round(2).to_dict(
            orient="records"
        )
    )

# =========================================================
# FAILURE ANALYTICS
# =========================================================

@app.route("/api/failures")
def failures():

    failure = (
        results["failure_class"]
        .value_counts()
        .reset_index()
    )

    failure.columns = [

        "failure",

        "count"

    ]

    return jsonify(
        failure.to_dict(
            orient="records"
        )
    )

# =========================================================
# BENCHMARK DETAILS
# =========================================================

@app.route("/api/benchmarks")
def benchmark_data():

    merged = results.merge(

        benchmarks,

        left_on="benchmark",

        right_on="id",

        how="left"

    )

    data = merged[[

        "title",

        "model",

        "category_x",

        "difficulty_x",

        "passed",

        "compiled",

        "simulated",

        "tokens",

        "duration_s",

        "inference_latency_s",

        "hdl_lines"

    ]]

    data.columns = [

        "Benchmark",

        "Model",

        "Category",

        "Difficulty",

        "Passed",

        "Compiled",

        "Simulated",

        "Tokens",

        "Duration",

        "Latency",

        "HDL Lines"

    ]

    return jsonify(
        data.to_dict(
            orient="records"
        )
    )

# =========================================================
# TOP PERFORMING MODELS
# =========================================================

@app.route("/api/top-models")
def top_models():

    top = (

        results

        .groupby("model")["passed"]

        .mean()

        .sort_values(ascending=False)

        .reset_index()

    )

    top["passed"] *= 100

    top.columns = [

        "Model",

        "Success Rate"

    ]

    return jsonify(

        top.round(2).to_dict(

            orient="records"

        )

    )

# =========================================================
# SUMMARY
# =========================================================

@app.route("/api/summary")
def summary():

    return jsonify({

        "benchmark_columns":

            list(benchmarks.columns),

        "result_columns":

            list(results.columns),

        "benchmark_rows":

            len(benchmarks),

        "result_rows":

            len(results)

    })

# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(

        debug=True,

        host="127.0.0.1",

        port=5000

    )