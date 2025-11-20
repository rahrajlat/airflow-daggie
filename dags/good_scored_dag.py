# good_scored_dag.py
from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator


# ---------------- DAG-LEVEL BEST PRACTICES ----------------

# ✅ default_args defined at module level, reused by DAG
default_args = {
    "owner": "data_platform",
    "depends_on_past": False,                 # ✅ usually False for most DAGs
    "retries": 2,                             # ✅ reasonable retry count
    "retry_delay": timedelta(minutes=5),      # ✅ retry delay
    "email_on_failure": True,
    "email_on_retry": False,
    "email": ["data-team@example.com"],       # ✅ notification configured
}


# ✅ No work or API calls at import time – only definitions.


with DAG(
    dag_id="good_scored_dag",
    description="DAG that follows most Airflow best practices for scoring demo.",
    default_args=default_args,
    # ✅ Static, deterministic start_date (no datetime.now())
    start_date=datetime(2024, 1, 1),
    schedule="0 6 * * *",            # ✅ Clear cron schedule (daily 06:00)
    catchup=False,                            # ✅ Often disabled for new DAGs
    max_active_runs=1,                        # ✅ Prevent overlapping runs
    dagrun_timeout=timedelta(hours=2),        # ✅ Sensible safety timeout
    tags=["score_demo", "best_practices"],    # ✅ Useful tags
) as dag:

    # Optional DAG-level docs (✅ good for discoverability)
    dag.doc_md = """
    # Good Scored DAG

    This DAG is intentionally written to follow Airflow best practices
    so that scoring/linters can give it a high score.
    """

    # ---------------- TASK DEFINITIONS (GOOD PRACTICES) ----------------

    def extract(**context):
        """
        ✅ Small, single-purpose function.

        - Uses context only if needed.
        - Does not reference global state.
        - Does not perform unnecessary sleep.
        """
        records = [
            {"id": 1, "value": 10},
            {"id": 2, "value": 20},
        ]
        return records  # ✅ Return via XCom instead of writing global variable

    extract_task = PythonOperator(
        task_id="extract_records",             # ✅ descriptive, snake_case id
        python_callable=extract
    )

    def transform(ti, **_):
        """
        ✅ Reads from XCom, does pure transformation.
        """
        records = ti.xcom_pull(task_ids="extract_records")
        total = sum(r["value"] for r in records)
        count = len(records)
        return {"total": total, "count": count}

    transform_task = PythonOperator(
        task_id="transform_records",
        python_callable=transform                # ✅ explicit context usage
    )

    def load(ti, **_):
        """
        ✅ Side-effect task (load) isolated from extract/transform.
        """
        stats = ti.xcom_pull(task_ids="transform_records")
        # In a real DAG this would write to DB / S3 / API
        print(f"Loading stats: {stats}")

    load_task = PythonOperator(
        task_id="load_stats",
        python_callable=load
    )

    # ✅ Explicit linear dependencies, easy to read and visualize
    extract_task >> transform_task >> load_task