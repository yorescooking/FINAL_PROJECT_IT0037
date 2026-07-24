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
