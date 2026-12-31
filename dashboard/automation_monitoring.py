"""
SUPPLY CHAIN INTELLIGENCE SYSTEM
Automation Pipeline Monitoring Dashboard
"""

import json
import pandas as pd
import plotly.express as px
import streamlit as st

from pathlib import Path


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = (
    BASE_DIR / "reports" / "pipeline"
)

STATUS_COLORS = {
    "SUCCESS": "#22C55E",
    "FAILED": "#EF4444",
    "RUNNING": "#38BDF8",
    "SKIPPED": "#F59E0B"
}


# ==========================================
# CHART FORMAT
# ==========================================

def show_chart(fig, key, height=420):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#E2E8F0",
        height=height,
        title_font_size=17,
        legend_title_text="",
        margin=dict(
            l=30,
            r=30,
            t=65,
            b=40
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key
    )


# ==========================================
# LOAD PIPELINE HISTORY
# ==========================================

def load_pipeline_history():

    runs = []

    steps = []

    invalid_files = []

    for file in REPORT_DIR.glob("pipeline_*.json"):

        # Avoid counting the latest summary twice

        if file.name == "pipeline_summary.json":

            continue

        try:

            with open(
                file,
                "r",
                encoding="utf-8"
            ) as source:

                data = json.load(source)

            run = {

                "run_id": data["run_id"],

                "pipeline_status": data["pipeline_status"],

                "total_steps": data["total_steps"],

                "successful_steps": data["successful_steps"],

                "failed_steps": data["failed_steps"],

                "skipped_steps": data["skipped_steps"],

                "success_rate_pct": data["success_rate_pct"],

                "duration_seconds": data[
                    "total_duration_seconds"
                ],

                "started_at": data["started_at"],

                "updated_at": data["updated_at"],

                "log_file": data["log_file"]
            }

            run_steps = []

            for step in data.get("steps", []):

                run_steps.append({

                    "run_id": data["run_id"],

                    "step_number": step["step_number"],

                    "step_name": step["step_name"],

                    "status": step["status"],

                    "duration_seconds": step[
                        "duration_seconds"
                    ],

                    "error": step.get("error"),

                    "started_at": step.get("started_at")
                })

            runs.append(run)

            steps.extend(run_steps)

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError
        ):

            invalid_files.append(file.name)

    history = pd.DataFrame(runs)

    modules = pd.DataFrame(steps)

    if not history.empty:

        for column in ["started_at", "updated_at"]:

            history[column] = pd.to_datetime(
                history[column],
                utc=True,
                errors="coerce"
            ).dt.tz_convert("Asia/Kolkata")

        history = history.sort_values(
            "started_at",
            ascending=False
        )

    return history, modules, invalid_files


# ==========================================
# PIPELINE HEALTH
# ==========================================

def render_health(latest):

    status = latest["pipeline_status"]

    if status == "SUCCESS":

        st.success(
            "Pipeline Healthy — Latest execution "
            "completed successfully."
        )

    elif status == "FAILED":

        st.error(
            "Pipeline Failure — Review failed modules."
        )

    elif status == "RUNNING":

        st.info(
            "Latest recorded pipeline status is RUNNING."
        )

    else:

        st.warning(
            "Unknown pipeline status."
        )

    st.caption(
        f"Latest Run ID: {latest['run_id']} | "
        f"Started: {latest['started_at']} | "
        "Timezone: IST"
    )


# ==========================================
# EXECUTIVE KPIs
# ==========================================

def render_kpis(history):

    latest = history.iloc[0]

    completed = history[
        history["pipeline_status"].isin(
            ["SUCCESS", "FAILED"]
        )
    ]

    successful = int(
        (
            completed["pipeline_status"]
            == "SUCCESS"
        ).sum()
    )

    failed = int(
        (
            completed["pipeline_status"]
            == "FAILED"
        ).sum()
    )

    success_rate = (
        successful / len(completed) * 100
        if len(completed) else None
    )

    average_duration = completed[
        "duration_seconds"
    ].mean()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Executions",
        len(history)
    )

    c2.metric(
        "Successful Runs",
        successful
    )

    c3.metric(
        "Failed Runs",
        failed
    )

    c4.metric(
        "Pipeline Success Rate",
        f"{success_rate:.2f}%"
        if success_rate is not None
        else "N/A"
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Latest Modules",
        int(latest["total_steps"])
    )

    c6.metric(
        "Successful Modules",
        int(latest["successful_steps"])
    )

    c7.metric(
        "Latest Duration",
        f"{latest['duration_seconds']:.2f}s"
    )

    c8.metric(
        "Average Duration",
        f"{average_duration:.2f}s"
        if pd.notna(average_duration)
        else "N/A"
    )


# ==========================================
# EXECUTION HISTORY
# ==========================================

def render_execution_history(history):

    st.subheader("Pipeline Execution Analytics")

    left, right = st.columns(2)

    with left:

        completed = history[
            history["pipeline_status"].isin(
                ["SUCCESS", "FAILED"]
            )
        ].sort_values("started_at")

        if not completed.empty:

            fig = px.line(
                completed,
                x="started_at",
                y="duration_seconds",
                markers=True,
                title="Pipeline Execution Duration",
                labels={
                    "started_at": "Execution Time",
                    "duration_seconds": "Duration (Seconds)"
                }
            )

            fig.update_traces(
                line_color="#38BDF8",
                line_width=3,
                marker_size=10
            )

            show_chart(
                fig,
                "automation_duration_history"
            )

        else:

            st.info("No completed runs available.")

    with right:

        distribution = (
            history.groupby("pipeline_status")
            .size()
            .reset_index(name="executions")
        )

        fig = px.pie(
            distribution,
            names="pipeline_status",
            values="executions",
            color="pipeline_status",
            color_discrete_map=STATUS_COLORS,
            hole=0.60,
            title="Pipeline Status Distribution"
        )

        fig.update_traces(
            textinfo="percent+value"
        )

        show_chart(
            fig,
            "automation_status_distribution"
        )


# ==========================================
# MODULE PERFORMANCE
# ==========================================

def render_module_performance(modules, run_id):

    st.subheader("Module Execution Performance")

    selected = modules[
        modules["run_id"] == run_id
    ].sort_values("step_number")

    if selected.empty:

        st.info("No module execution records available.")

        return

    fig = px.bar(
        selected.sort_values("duration_seconds"),
        x="duration_seconds",
        y="step_name",
        orientation="h",
        color="status",
        color_discrete_map=STATUS_COLORS,
        text="duration_seconds",
        title="Execution Duration by Analytics Module",
        labels={
            "duration_seconds": "Duration (Seconds)",
            "step_name": "Module"
        }
    )

    fig.update_traces(
        texttemplate="%{text:.2f}s",
        textposition="auto"
    )

    show_chart(
        fig,
        "automation_module_duration",
        480
    )

    successful = selected[
        selected["status"] == "SUCCESS"
    ]

    if not successful.empty:

        slowest = successful.loc[
            successful["duration_seconds"].idxmax()
        ]

        fastest = successful.loc[
            successful["duration_seconds"].idxmin()
        ]

        left, right = st.columns(2)

        with left:

            st.warning(
                f"Slowest successful module: "
                f"{slowest['step_name']} "
                f"({slowest['duration_seconds']:.2f}s)"
            )

        with right:

            st.success(
                f"Fastest successful module: "
                f"{fastest['step_name']} "
                f"({fastest['duration_seconds']:.2f}s)"
            )

    st.dataframe(
        selected[
            [
                "step_number",
                "step_name",
                "status",
                "duration_seconds",
                "error"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# MODULE PERFORMANCE HISTORY
# ==========================================

def render_module_history(modules):

    st.subheader("Historical Module Performance")

    successful = modules[
        modules["status"] == "SUCCESS"
    ]

    if successful.empty:

        st.info(
            "No successful module executions available."
        )

        return

    summary = (
        successful.groupby(
            "step_name",
            as_index=False
        )
        .agg(

            average_duration=(
                "duration_seconds",
                "mean"
            ),

            maximum_duration=(
                "duration_seconds",
                "max"
            ),

            minimum_duration=(
                "duration_seconds",
                "min"
            ),

            executions=(
                "run_id",
                "count"
            )
        )
    )

    fig = px.bar(
        summary,
        x="step_name",
        y=[
            "average_duration",
            "maximum_duration"
        ],
        barmode="group",
        color_discrete_sequence=[
            "#38BDF8",
            "#F59E0B"
        ],
        title="Average vs Maximum Module Duration",
        labels={
            "step_name": "Module",
            "value": "Execution Time (Seconds)"
        }
    )

    show_chart(
        fig,
        "automation_module_history",
        480
    )

    st.dataframe(
        summary.round(3),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# FAILURE MONITORING
# ==========================================

def render_failure_monitoring(modules):

    st.subheader("Pipeline Failure Monitoring")

    failures = modules[
        modules["status"] == "FAILED"
    ]

    if failures.empty:

        st.success(
            "No failed modules found in recorded history."
        )

        return

    st.error(
        f"{len(failures)} failed module executions detected."
    )

    for _, row in failures.iterrows():

        st.error(
            f"{row['step_name']} | "
            f"Run: {row['run_id']} | "
            f"{row['error']}"
        )

    st.dataframe(
        failures,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# PIPELINE HISTORY REPORT
# ==========================================

def render_history_report(history, modules):

    st.subheader("Pipeline Execution Register")

    st.dataframe(
        history,
        use_container_width=True,
        hide_index=True
    )

    left, right = st.columns(2)

    with left:

        st.download_button(
            "Download Pipeline History",
            data=history.to_csv(index=False),
            file_name="pipeline_execution_history.csv",
            mime="text/csv",
            key="automation_download_history"
        )

    with right:

        st.download_button(
            "Download Module Performance",
            data=modules.to_csv(index=False),
            file_name="module_execution_history.csv",
            mime="text/csv",
            key="automation_download_modules"
        )


# ==========================================
# MAIN DASHBOARD
# ==========================================

def render_automation_monitoring():

    st.header("Automation Pipeline Monitoring")

    st.caption(
        "Pipeline Health | Execution History | "
        "Performance Analytics | Failure Monitoring"
    )

    st.button(
        "Refresh Pipeline Data",
        key="automation_refresh"
    )

    history, modules, invalid_files = (
        load_pipeline_history()
    )

    if invalid_files:

        st.warning(
            f"{len(invalid_files)} unreadable pipeline "
            "reports were excluded."
        )

    if history.empty:

        st.warning(
            "No pipeline execution history found."
        )

        st.code(
            "python -m automation.run_pipeline"
        )

        return

    latest = history.iloc[0]

    render_health(latest)

    render_kpis(history)

    st.divider()

    render_execution_history(history)

    st.divider()

    selected_run = st.selectbox(
        "Select Pipeline Execution",
        options=history["run_id"].tolist(),
        key="automation_run_selection"
    )

    if not modules.empty:

        render_module_performance(
            modules,
            selected_run
        )

        st.divider()

        render_module_history(modules)

        st.divider()

        render_failure_monitoring(modules)

    st.divider()

    render_history_report(
        history,
        modules
    )

    st.caption(
        "Pipeline monitoring based on locally "
        "generated execution reports."
    )


if __name__ == "__main__":

    st.set_page_config(
        page_title="Automation Pipeline Monitoring",
        page_icon="⚙️",
        layout="wide"
    )

    render_automation_monitoring()