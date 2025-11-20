from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException, Query

from airflow.plugins_manager import AirflowPlugin
from airflow.models.dagbag import DagBag
from airflow.models.dag import DAG


# ---------------------------------------------------------------------------
# DAG scoring logic
# ---------------------------------------------------------------------------

def _add_check(
    checks: List[Dict[str, Any]],
    passed: bool,
    name: str,
    weight: int,
    success_msg: str,
    failure_msg: str,
) -> int:
    """
    Helper to append a check result and return awarded points.
    """
    checks.append(
        {
            "name": name,
            "weight": weight,
            "passed": passed,
            "reason": success_msg if passed else failure_msg,
        }
    )
    return weight if passed else 0


def score_dag(dag: DAG) -> Dict[str, Any]:
    """
    Inspect a DAG and return a score + reasoning based on
    some common Airflow best practices.

    The scoring is intentionally simple & explainable, so you can tweak it.
    """
    checks: List[Dict[str, Any]] = []
    total_awarded = 0

    # You can tune these weights however you like:
    W_OWNER = 5
    W_DEFAULT_ARGS = 20
    W_RETRIES = 10
    W_RETRY_DELAY = 5
    W_SCHEDULE = 10
    W_CATCHUP = 10
    W_TAGS = 5
    W_DOC = 5
    W_MAX_ACTIVE_RUNS = 5
    W_TASK_COUNT = 10
    W_TASK_IDS = 5
    W_NO_IMPORT_SIDE_EFFECTS = 10  # not really checkable here, just placeholder

    max_score = (
        W_OWNER
        + W_DEFAULT_ARGS
        + W_RETRIES
        + W_RETRY_DELAY
        + W_SCHEDULE
        + W_CATCHUP
        + W_TAGS
        + W_DOC
        + W_MAX_ACTIVE_RUNS
        + W_TASK_COUNT
        + W_TASK_IDS
        + W_NO_IMPORT_SIDE_EFFECTS
    )

    # ---- Owner present ----
    has_owner = bool(getattr(dag, "owner", None))
    total_awarded += _add_check(
        checks,
        has_owner,
        "Owner configured",
        W_OWNER,
        f"Owner is set to '{dag.owner}'.",
        "DAG.owner is blank – consider setting a responsible owner.",
    )

    # ---- default_args sanity ----
    default_args = getattr(dag, "default_args", {}) or {}
    has_default_args = bool(default_args)
    total_awarded += _add_check(
        checks,
        has_default_args,
        "default_args defined",
        W_DEFAULT_ARGS,
        "default_args is defined.",
        "No default_args found – retries/owner/etc. should usually be set via default_args.",
    )

    # ---- retries ----
    retries = default_args.get("retries", 0)
    has_retries = isinstance(retries, int) and retries >= 1
    total_awarded += _add_check(
        checks,
        has_retries,
        "Retries configured",
        W_RETRIES,
        f"Retries set to {retries}.",
        "No retries configured (retries=0) – transient failures may not recover.",
    )

    # ---- retry_delay ----
    retry_delay = default_args.get("retry_delay")
    has_retry_delay = isinstance(retry_delay, timedelta) and retry_delay.total_seconds() >= 60
    total_awarded += _add_check(
        checks,
        has_retry_delay,
        "Retry delay configured",
        W_RETRY_DELAY,
        f"retry_delay is {retry_delay}.",
        "retry_delay not set or < 60s – consider a more reasonable backoff.",
    )

    # ---- schedule ----
    schedule = getattr(dag, "schedule_interval", None) or getattr(dag, "timetable", None)
    has_schedule = schedule is not None
    total_awarded += _add_check(
        checks,
        has_schedule,
        "Schedule configured",
        W_SCHEDULE,
        f"Schedule is set to '{schedule}'.",
        "No schedule set – DAG is probably manual only.",
    )

    # ---- catchup ----
    # In many teams, catchup=False is preferred unless explicitly needed.
    catchup = getattr(dag, "catchup", True)
    catchup_ok = catchup is False
    total_awarded += _add_check(
        checks,
        catchup_ok,
        "Catchup behaviour",
        W_CATCHUP,
        "catchup=False – avoids surprise backfills.",
        "catchup=True – fine if intentional, but often surprises people.",
    )

    # ---- tags ----
    tags = getattr(dag, "tags", []) or []
    has_tags = len(tags) > 0
    total_awarded += _add_check(
        checks,
        has_tags,
        "Tags present",
        W_TAGS,
        f"Tags: {tags}",
        "No tags – consider adding tags for searchability and ownership.",
    )

    # ---- doc_md ----
    doc_md = getattr(dag, "doc_md", None)
    has_doc = bool(doc_md and str(doc_md).strip())
    total_awarded += _add_check(
        checks,
        has_doc,
        "DAG documentation",
        W_DOC,
        "doc_md is present.",
        "No DAG-level documentation (doc_md) – consider adding a short description.",
    )

    # ---- max_active_runs ----
    mar = getattr(dag, "max_active_runs", None)
    mar_ok = mar is not None and mar <= 4
    total_awarded += _add_check(
        checks,
        mar_ok,
        "max_active_runs",
        W_MAX_ACTIVE_RUNS,
        f"max_active_runs={mar} (<=4).",
        f"max_active_runs={mar} – consider setting a lower value to avoid overload.",
    )

    # ---- tasks count ----
    task_count = len(dag.tasks)
    # This is simplistic: 0 or 1 task is probably not great; 2+ tasks is better.
    tasks_ok = task_count >= 2
    total_awarded += _add_check(
        checks,
        tasks_ok,
        "Task decomposition",
        W_TASK_COUNT,
        f"DAG has {task_count} task(s).",
        f"DAG has only {task_count} task(s) – consider splitting into multiple smaller tasks.",
    )

    # ---- task_id naming ----
    # Simple heuristic: all-lowercase and snake_case is "good".
    def is_snake_case(task_id: str) -> bool:
        return task_id == task_id.lower() and (" " not in task_id)

    all_snake = all(is_snake_case(t.task_id) for t in dag.tasks)
    total_awarded += _add_check(
        checks,
        all_snake,
        "Task ID naming",
        W_TASK_IDS,
        "All task_ids look like snake_case.",
        "Some task_ids are not snake_case – consistent naming improves readability.",
    )

    # ---- import-time side effects ----
    # We *can't* reliably detect these from a loaded DAG object,
    # so we just award partial credit and leave reasoning.
    total_awarded += _add_check(
        checks,
        True,
        "Import-time side effects",
        W_NO_IMPORT_SIDE_EFFECTS,
        "Not checked automatically – assumed OK.",
        "Not checked automatically – review DAG file for work at import time.",
    )

    score_pct = round(total_awarded / max_score * 100, 1)

    return {
        "dag_id": dag.dag_id,
        "score": score_pct,
        "max_score": 100,
        "raw_points": total_awarded,
        "max_points": max_score,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

app = FastAPI(title="DAG Scoring API", version="1.0.0")


@app.get("/score")
def get_dag_score(dag_id: str = Query(..., description="DAG ID to score")):
    """
    Return a JSON score and reasoning for a given DAG ID.

    Example request:
        GET /api/dag-score/score?dag_id=good_scored_dag
    """
    # Load DAGs from DB / files. For simple setups, this is OK at request time.
    dag_bag = DagBag()
    dag = dag_bag.get_dag(dag_id)

    if dag is None:
        raise HTTPException(status_code=404, detail=f"DAG '{dag_id}' not found")

    result = score_dag(dag)
    return {"ok": True, "result": result}


# ---------------------------------------------------------------------------
# Airflow plugin registration
# ---------------------------------------------------------------------------

class DagScorePlugin(AirflowPlugin):
    """
    Airflow plugin that exposes a FastAPI app for DAG scoring.

    Once installed, the endpoint will be reachable at:

        /api/dag-score/score?dag_id=<your_dag_id>

        http://localhost:8080/dag-score/score?dag_id=<your_dag_id>
    """

    name = "dag_score_plugin"

    fastapi_apps = [
        {
            "app": app,
            "url_prefix": "/api/dag-score",
            "name": "DAG Score API",
        }
    ]