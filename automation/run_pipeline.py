"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
End-to-End Analytics Automation Pipeline
"""

import sys
import json
import time
import logging
import subprocess

from pathlib import Path
from datetime import datetime, timezone


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"

REPORT_DIR = (
    BASE_DIR / "reports" / "pipeline"
)

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

RUN_ID = datetime.now(timezone.utc).strftime(
    "%Y%m%d_%H%M%S_%f"
)

LOG_FILE = LOG_DIR / f"pipeline_{RUN_ID}.log"


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(

    level=logging.INFO,

    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    ),

    handlers=[

        logging.FileHandler(
            LOG_FILE,
            encoding="utf-8"
        ),

        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


# ==========================================
# PIPELINE MODULES
# ==========================================

PIPELINE_STEPS = [

    {
        "name": "Live Demand Analytics",
        "module": "forecasting.live_demand",
        "output": "reports/demand/live_product_demand.csv"
    },

    {
        "name": "Inventory Optimization",
        "module": "forecasting.inventory_optimizer",
        "output": "reports/inventory/inventory_summary.json"
    },

    {
        "name": "Dynamic Safety Stock",
        "module": "forecasting.safety_stock_optimizer",
        "output": (
            "reports/optimization/"
            "safety_stock_optimization.csv"
        )
    },

    {
        "name": "Stockout Prediction",
        "module": "forecasting.stockout_prediction",
        "output": "reports/stockout/stockout_summary.json"
    },

    {
        "name": "Historical Demand Simulation",
        "module": "forecasting.demand_simulator",
        "output": (
            "reports/simulation/"
            "simulated_product_demand.csv"
        )
    },

    {
        "name": "Simulation Optimization",
        "module": "forecasting.simulation_optimizer",
        "output": (
            "reports/simulation_optimization/"
            "stockout_predictions.csv"
        )
    },

    {
        "name": "Purchase Recommendations",
        "module": "forecasting.purchase_recommendations",
        "output": (
            "reports/procurement/"
            "procurement_summary.json"
        )
    },

    {
        "name": "Forecast Accuracy Evaluation",
        "module": "forecasting.forecast_evaluation",
        "output": (
            "reports/forecast_evaluation/"
            "evaluation_summary.json"
        )
    }
]


# ==========================================
# TIMESTAMP FUNCTION
# ==========================================

def current_timestamp():

    return datetime.now(
        timezone.utc
    ).isoformat()


# ==========================================
# SAVE PIPELINE REPORT
# ==========================================

def save_report(report):

    latest_file = (
        REPORT_DIR / "pipeline_summary.json"
    )

    history_file = (
        REPORT_DIR / f"pipeline_{RUN_ID}.json"
    )

    content = json.dumps(
        report,
        indent=4,
        allow_nan=False
    )

    for path in [latest_file, history_file]:

        temporary = path.with_suffix(".tmp")

        temporary.write_text(
            content,
            encoding="utf-8"
        )

        temporary.replace(path)


# ==========================================
# EXECUTE INDIVIDUAL MODULE
# ==========================================

def execute_step(step, step_number):

    name = step["name"]

    module = step["module"]

    output_file = BASE_DIR / step["output"]

    logger.info("=" * 60)

    logger.info(
        "STEP %s OF %s",
        step_number,
        len(PIPELINE_STEPS)
    )

    logger.info("Starting: %s", name)

    logger.info("Module: %s", module)

    started_at = current_timestamp()

    start_time = time.perf_counter()

    previous_modified = (
        output_file.stat().st_mtime_ns
        if output_file.exists()
        else None
    )

    status = "SUCCESS"

    error_message = None

    try:

        result = subprocess.run(

            [
                sys.executable,
                "-m",
                module
            ],

            cwd=BASE_DIR,

            capture_output=True,

            text=True,

            errors="replace",

            timeout=600,

            check=False
        )

        if result.stdout:

            logger.info(
                "Module output:\n%s",
                result.stdout
            )

        if result.stderr:

            logger.warning(
                "Module diagnostic output:\n%s",
                result.stderr
            )

        if result.returncode != 0:

            raise RuntimeError(
                f"{module} failed with exit code "
                f"{result.returncode}. "
                "Check the pipeline log."
            )

        # Verify expected report creation

        if not output_file.exists():

            raise FileNotFoundError(
                f"Expected report missing: {step['output']}"
            )

        if output_file.stat().st_size == 0:

            raise ValueError(
                f"Empty report: {step['output']}"
            )

        if (
            previous_modified is not None
            and output_file.stat().st_mtime_ns
            == previous_modified
        ):

            raise ValueError(
                f"Report was not refreshed: {step['output']}"
            )

        # Validate JSON reports

        if output_file.suffix == ".json":

            with open(
                output_file,
                "r",
                encoding="utf-8"
            ) as file:

                json.load(file)

        logger.info(
            "SUCCESS: %s",
            name
        )

    except subprocess.TimeoutExpired:

        status = "FAILED"

        error_message = (
            f"{name} exceeded the 600-second timeout."
        )

        logger.error(error_message)

    except Exception as error:

        status = "FAILED"

        error_message = str(error)

        logger.error(
            "FAILED: %s",
            error_message
        )

    duration = round(
        time.perf_counter() - start_time,
        3
    )

    logger.info(
        "Execution duration: %.3f seconds",
        duration
    )

    return {

        "step_number": step_number,

        "step_name": name,

        "module": module,

        "status": status,

        "started_at": started_at,

        "completed_at": current_timestamp(),

        "duration_seconds": duration,

        "expected_report": step["output"],

        "error": error_message
    }


# ==========================================
# BUILD EXECUTIVE PIPELINE SUMMARY
# ==========================================

def build_summary(
    results,
    started_at,
    start_time,
    pipeline_status
):

    total_steps = len(PIPELINE_STEPS)

    successful = sum(
        result["status"] == "SUCCESS"
        for result in results
    )

    failed = sum(
        result["status"] == "FAILED"
        for result in results
    )

    skipped = sum(
        result["status"] == "SKIPPED"
        for result in results
    )

    pending = total_steps - len(results)

    duration = round(
        time.perf_counter() - start_time,
        3
    )

    return {

        "pipeline_name": (
            "Supply Chain Analytics Automation"
        ),

        "run_id": RUN_ID,

        "pipeline_status": pipeline_status,

        "total_steps": total_steps,

        "successful_steps": successful,

        "failed_steps": failed,

        "skipped_steps": skipped,

        "pending_steps": pending,

        "success_rate_pct": round(
            successful / total_steps * 100,
            2
        ),

        "total_duration_seconds": duration,

        "started_at": started_at,

        "updated_at": current_timestamp(),

        "log_file": LOG_FILE.name,

        "steps": results
    }


# ==========================================
# MAIN PIPELINE
# ==========================================

def run_pipeline():

    print("\n" + "=" * 65)

    print("SUPPLY CHAIN INTELLIGENCE SYSTEM")

    print("END-TO-END ANALYTICS AUTOMATION")

    print("=" * 65)

    started_at = current_timestamp()

    start_time = time.perf_counter()

    results = []

    pipeline_status = "RUNNING"

    logger.info("Pipeline execution started")

    logger.info("Run ID: %s", RUN_ID)

    logger.info(
        "Total modules: %s",
        len(PIPELINE_STEPS)
    )

    save_report(
        build_summary(
            results,
            started_at,
            start_time,
            pipeline_status
        )
    )

    for index, step in enumerate(
        PIPELINE_STEPS,
        start=1
    ):

        result = execute_step(
            step,
            index
        )

        results.append(result)

        if result["status"] == "FAILED":

            pipeline_status = "FAILED"

            logger.error(
                "Stopping pipeline due to failure."
            )

            for remaining_index, remaining in enumerate(
                PIPELINE_STEPS[index:],
                start=index + 1
            ):

                results.append({

                    "step_number": remaining_index,

                    "step_name": remaining["name"],

                    "module": remaining["module"],

                    "status": "SKIPPED",

                    "started_at": None,

                    "completed_at": None,

                    "duration_seconds": 0,

                    "expected_report": remaining["output"],

                    "error": "Previous module failed."
                })

            break

        save_report(
            build_summary(
                results,
                started_at,
                start_time,
                pipeline_status
            )
        )

    if pipeline_status != "FAILED":

        pipeline_status = "SUCCESS"

    summary = build_summary(
        results,
        started_at,
        start_time,
        pipeline_status
    )

    save_report(summary)

    # ======================================
    # FINAL EXECUTION SUMMARY
    # ======================================

    print("\n" + "=" * 65)

    print("PIPELINE EXECUTION SUMMARY")

    print("=" * 65)

    print(
        "Pipeline Status:",
        summary["pipeline_status"]
    )

    print(
        "Total Steps:",
        summary["total_steps"]
    )

    print(
        "Successful Steps:",
        summary["successful_steps"]
    )

    print(
        "Failed Steps:",
        summary["failed_steps"]
    )

    print(
        "Skipped Steps:",
        summary["skipped_steps"]
    )

    print(
        "Success Rate:",
        f"{summary['success_rate_pct']}%"
    )

    print(
        "Total Duration:",
        summary["total_duration_seconds"],
        "seconds"
    )

    print("\nMODULE EXECUTION DETAILS")

    for result in results:

        print(
            f"{result['step_number']}. "
            f"{result['step_name']} | "
            f"{result['status']} | "
            f"{result['duration_seconds']} sec"
        )

    print("\nReport location:", REPORT_DIR)

    print("Log location:", LOG_FILE)

    print("=" * 65)

    logger.info(
        "Pipeline finished with status: %s",
        pipeline_status
    )

    return pipeline_status


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    status = run_pipeline()

    if status != "SUCCESS":

        sys.exit(1)