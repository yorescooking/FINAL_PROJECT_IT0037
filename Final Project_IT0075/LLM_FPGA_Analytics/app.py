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

from flask import Flask, render_template, jsonify
from config import config
import pandas as pd
import os

app = Flask(__name__)
app.config.from_object(config["default"])

# =========================================================
# DATASET PATHS
# =========================================================

BENCHMARK_FILE = app.config["BENCHMARK_FILE"]
RESULT_FILE = app.config["RESULT_FILE"]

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

@app.route("/models")
def models_page():
    return render_template("models.html")

@app.route("/benchmarks")
def benchmarks_page():
    return render_template("benchmarks.html")

@app.route("/verification")
def verification_page():
    return render_template("verification.html")

@app.route("/reports", endpoint="reports_page")
def reports():
    return render_template("reports.html")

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
def model_stats():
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

    benchmark_counts = results.groupby("model")["benchmark"].nunique().reset_index()
    benchmark_counts.columns = ["model", "benchmarks"]

    model_stats = model_stats.merge(benchmark_counts, on="model", how="left")

    model_stats = model_stats.rename(columns={
        "inference_latency_s": "avg_latency",
        "tokens": "avg_tokens",
        "hdl_lines": "avg_hdl_lines"
    })

    return jsonify(model_stats.round(2).to_dict(orient="records"))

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
def api_benchmarks():
    benchmarks_payload = []
    for _, row in benchmarks.iterrows():
        vhdl_ref = str(row.get("vhdl_reference", "") or "")
        benchmark_description = str(row.get("functional_requirements", "") or row.get("properties", "") or "")
        benchmarks_payload.append({
            "benchmark_name": row["title"],
            "category": row["category"],
            "difficulty_score": row["difficulty_score"],
            "hdl_lines": vhdl_ref.count("\n") + 1 if vhdl_ref.strip() else 0,
            "description": benchmark_description
        })

    return jsonify(benchmarks_payload)


def build_kpis():
    return {
        "total_models": int(results["model"].nunique()),
        "total_benchmarks": int(benchmarks["id"].count()),
        "total_runs": int(len(results)),
        "pass_rate": round(results["passed"].mean() * 100, 2),
        "compile_rate": round(results["compiled"].mean() * 100, 2),
        "synthesis_rate": round(results["synthesized"].mean() * 100, 2),
        "simulation_rate": round(results["simulated"].mean() * 100, 2),
        "average_latency": round(results["inference_latency_s"].mean(), 2),
        "average_duration": round(results["duration_s"].mean(), 2),
        "average_tokens": round(results["tokens"].mean(), 2),
        "average_hdl_lines": round(results["hdl_lines"].mean(), 2)
    }


def build_model_stats_df():
    model_stats_df = results.groupby("model").agg({
        "passed": "mean",
        "compiled": "mean",
        "simulated": "mean",
        "tokens": "mean",
        "inference_latency_s": "mean",
        "hdl_lines": "mean"
    }).reset_index()

    model_stats_df["passed"] *= 100
    model_stats_df["compiled"] *= 100
    model_stats_df["simulated"] *= 100

    benchmark_counts = results.groupby("model")["benchmark"].nunique().reset_index()
    benchmark_counts.columns = ["model", "benchmarks"]

    model_stats_df = model_stats_df.merge(benchmark_counts, on="model", how="left")
    model_stats_df = model_stats_df.rename(columns={
        "inference_latency_s": "avg_latency",
        "tokens": "avg_tokens",
        "hdl_lines": "avg_hdl_lines"
    })

    return model_stats_df


def build_failure_stats():
    failure = results["failure_class"].value_counts().reset_index()
    failure.columns = ["failure", "count"]
    return failure.to_dict(orient="records")


def build_difficulty_stats():
    difficulty_stats = results.groupby("difficulty").agg({
        "passed": "mean",
        "tokens": "mean",
        "duration_s": "mean"
    }).reset_index()
    difficulty_stats["passed"] *= 100
    return difficulty_stats.round(2).to_dict(orient="records")


def build_category_stats():
    category = results.groupby("category").agg({
        "passed": "mean",
        "tokens": "mean",
        "duration_s": "mean"
    }).reset_index()
    category["passed"] *= 100
    return category.round(2).to_dict(orient="records")


def build_benchmarks_payload():
    payload = []
    for _, row in benchmarks.iterrows():
        vhdl_ref = str(row.get("vhdl_reference", "") or "")
        benchmark_description = str(row.get("functional_requirements", "") or row.get("properties", "") or "")
        payload.append({
            "benchmark_name": row["title"],
            "category": row["category"],
            "difficulty_score": row["difficulty_score"],
            "hdl_lines": vhdl_ref.count("\n") + 1 if vhdl_ref.strip() else 0,
            "description": benchmark_description
        })
    return payload


@app.route("/api/dashboard")
def api_dashboard():
    dashboard_data = {
        "kpis": build_kpis(),
        "models": build_model_stats_df().round(2).to_dict(orient="records"),
        "failures": build_failure_stats(),
        "difficulty": build_difficulty_stats(),
        "categories": build_category_stats(),
        "benchmarks": build_benchmarks_payload()
    }

    return jsonify(dashboard_data)


@app.route("/api/verification")
def api_verification():
    return jsonify({
        "status": "ready",
        "total_runs": len(results),
        "passed_runs": int(results["passed"].sum()),
        "failed_runs": int((~results["passed"]).sum())
    })


@app.route("/api/reports")
def api_reports():
    # Build KPIs and model-level summary to match frontend `reports.js` expectations
    kpis = build_kpis()

    # Map KPI keys to the names expected by reports.js
    kpis_payload = {
        "total_benchmarks": kpis.get("total_benchmarks"),
        "total_models": kpis.get("total_models"),
        "pass_rate": kpis.get("pass_rate"),
        "avg_latency": kpis.get("average_latency"),
        "avg_tokens": kpis.get("average_tokens")
    }

    models_df = build_model_stats_df().round(2)
    # Rename columns to match frontend expectations
    models_df = models_df.rename(columns={
        "benchmarks": "total_benchmarks",
        "passed": "pass_rate"
    })

    return jsonify({
        "kpis": kpis_payload,
        "models": models_df.to_dict(orient="records")
    })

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