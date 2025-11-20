# bad_scored_dag.py
from datetime import datetime
import time
import requests  # imported but misused

from airflow import DAG
from airflow.operators.python import PythonOperator


# ---------------- DAG-LEVEL BAD PRACTICES ----------------

# ❌ Doing work at import time – this runs on every scheduler parse!
print("❌ BAD: side-effect at import time, slows scheduler.")
time.sleep(3)  # ❌ blocking sleep at import

# ❌ No default_args or minimal/poor defaults
#    (no retries, no owner email, no retry_delay, etc.)

# ❌ Dynamic start_date makes scheduling non-deterministic
dynamic_start = datetime.now()

bad_dag = DAG(
    dag_id="bad_scored_dag",
    # ❌ No description, no doc_md, harder to understand
    start_date=dynamic_start,
    schedule="* * * * *",  # ❌ unnecessary 1-minute schedule
    catchup=True,                   # ❌ combined with dynamic start_date = danger
    default_args={
        "owner": "unknown",         # ❌ vague owner
        "retries": 0,               # ❌ no retries
        # ❌ no retry_delay
        "depends_on_past": True,    # ❌ often misused and surprising
    },
    max_active_runs=50,             # ❌ too high, can overload cluster
    # ❌ No tags for discoverability
)


# ---------------- TASK DEFINITIONS (BAD PRACTICES) ----------------

def do_everything_and_more():
    """
    ❌ This function violates multiple best practices:

    - It mixes extract, transform, and load.
    - It performs network calls with no timeout or error handling.
    - It contains sleeps.
    - It prints instead of using logging.
    """
    print("Starting big messy task...")
    time.sleep(10)  # ❌ arbitrary sleep inside task

    # ❌ HTTP call with no timeout, no retry, no error handling
    try:
        requests.get("https://example.com")
    except Exception:
        pass

    print("Finished doing everything in one giant task.")


do_everything_task = PythonOperator(
    task_id="DoEverything",          # ❌ task_id not snake_case, vague name
    python_callable=do_everything_and_more,
    dag=bad_dag,
    # ❌ Missing provide_context even if context might be useful
)


def sometimes_fails():
    """
    ❌ Non-deterministic behavior: random failures,
       no retries configured at DAG or task level.
    """
    import random

    print("Running unstable task...")
    if random.random() < 0.5:
        raise Exception("❌ Random failure with no retries configured")


unstable_task = PythonOperator(
    task_id="unstableTask",          # ❌ inconsistent naming style
    python_callable=sometimes_fails,
    dag=bad_dag,
)

# ❌ No explicit dependencies – both tasks run in parallel by default,
#    even though in reality one might depend on the other.
# A better DAG would have:
# do_everything_task >> unstable_task