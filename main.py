
import subprocess
import sys
import time
import logging
from pathlib import Path


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            REPORTS_DIR / "pipeline.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# ==========================================
# 3. ANALYTICS PIPELINE STAGES
# ==========================================

PIPELINE = [
    (
        "Exploratory Data Analysis",
        "src/eda.py"
    ),
    (
        "KPI Analysis",
        "src/kpi_analysis.py"
    ),
    (
        "Demand Forecasting",
        "src/demand_forecasting.py"
    ),
    (
        "Inventory Optimization",
        "src/inventory_optimization.py"
    )
]


# ==========================================
# 4. VERIFY REQUIRED FILES
# ==========================================

def validate_pipeline_files():

    logger.info("Checking required pipeline files")

    required_files = [
        script for _, script in PIPELINE
    ]

    required_files.extend([
        "tests/test_data_quality.py",
        "tests/test_data_validation.py",
        "tests/test_kpis.py"
    ])

    missing_files = [
        file for file in required_files
        if not (BASE_DIR / file).is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Missing required files: "
            + ", ".join(missing_files)
        )

    logger.info("All required files are available")


# ==========================================
# 5. EXECUTE INDIVIDUAL PIPELINE STAGE
# ==========================================

def run_step(name, script):

    script_path = BASE_DIR / script

    logger.info("-" * 60)
    logger.info(f"Starting: {name}")

    start = time.perf_counter()

    subprocess.run(
        [
            sys.executable,
            str(script_path)
        ],
        cwd=BASE_DIR,
        check=True
    )

    elapsed = time.perf_counter() - start

    logger.info(
        f"Completed: {name} | "
        f"Execution time: {elapsed:.2f} seconds"
    )


# ==========================================
# 6. RUN ALL AUTOMATED TESTS
# ==========================================

def run_tests():

    logger.info("-" * 60)
    logger.info("Starting automated tests")

    start = time.perf_counter()

    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/",
            "-v"
        ],
        cwd=BASE_DIR,
        check=True
    )

    elapsed = time.perf_counter() - start

    logger.info("All automated tests passed")

    logger.info(
        f"Testing execution time: "
        f"{elapsed:.2f} seconds"
    )


# ==========================================
# 7. VERIFY GENERATED REPORTS
# ==========================================

def validate_reports():

    logger.info("-" * 60)
    logger.info("Validating generated reports")

    expected_reports = [
        "executive_kpis.csv",
        "monthly_performance.csv",
        "shipping_performance.csv",
        "category_performance.csv",
        "demand_forecast.csv",
        "forecast_model_metrics.csv",
        "inventory_optimization.csv",
        "abc_analysis.csv"
    ]

    for filename in expected_reports:

        file_path = REPORTS_DIR / filename

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Missing report: {filename}"
            )

        if file_path.stat().st_size == 0:
            raise ValueError(
                f"Empty report: {filename}"
            )

        logger.info(f"Report verified: {filename}")

    logger.info("All expected report files are available")


# ==========================================
# 8. MAIN PIPELINE
# ==========================================

def main():

    start = time.perf_counter()

    logger.info("=" * 60)
    logger.info("SUPPLY CHAIN ANALYTICS AND OPTIMIZATION")
    logger.info("AUTOMATED ANALYTICS PIPELINE")
    logger.info("=" * 60)

    try:

        # Verify required scripts
        validate_pipeline_files()

        # Execute analytics scripts
        for name, script in PIPELINE:
            run_step(name, script)

        # Verify report files
        validate_reports()

        # Execute all automated tests
        run_tests()

        # Calculate total execution time
        elapsed = time.perf_counter() - start

        logger.info("=" * 60)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info(
            f"Total execution time: "
            f"{elapsed:.2f} seconds"
        )
        logger.info(f"Reports directory: {REPORTS_DIR}")
        logger.info("All reports are ready for dashboards")
        logger.info("=" * 60)

    except Exception:

        logger.exception("PIPELINE EXECUTION FAILED")
        logger.error("Check reports/pipeline.log for details")

        sys.exit(1)


# ==========================================
# 9. ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
