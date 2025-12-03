from __future__ import annotations
import os

from dataclasses import dataclass
from datetime import timedelta
from typing import List, Dict, Any, Callable

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from airflow.plugins_manager import AirflowPlugin
from airflow.models.dagbag import DagBag
from airflow.models.dag import DAG
from airflow.settings import DAGS_FOLDER
from airflow.configuration import conf
from airflow.models.dag import DagModel


import logging

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Check protocol & registry
# ---------------------------------------------------------------------------

@dataclass
class DagCheckResult:
    """
    Result of a single DAG check.

    Attributes
    ----------
    name : str
        Human-readable name of the check.
    passed : bool
        Whether the check passed.
    reason : str
        Human-readable explanation.
    weight : int
        Points awarded if the check passes.
    """
    name: str
    passed: bool
    reason: str
    weight: int


# A "check" is any callable that takes a DAG and returns DagCheckResult
DagCheck = Callable[[DAG], DagCheckResult]

# Global registry for all checks (built-in + user-defined)
CHECK_REGISTRY: List[DagCheck] = []


def register_dag_check(fn: DagCheck) -> DagCheck:
    """
    Decorator for registering a custom DAG check.

    Usage (in any imported module):

        from dag_score_plugin import register_dag_check, DagCheckResult

        @register_dag_check
        def my_custom_check(dag: DAG) -> DagCheckResult:
            # ...
            return DagCheckResult(
                name="My Custom Rule",
                passed=True,
                reason="Everything looks good",
                weight=5,
            )

    As long as the module containing this code is imported by Airflow,
    the check will be added to CHECK_REGISTRY.
    """
    CHECK_REGISTRY.append(fn)
    return fn


# ---------------------------------------------------------------------------
# Built-in checks (implemented using the registry)
# ---------------------------------------------------------------------------

@register_dag_check
def check_owner(dag: DAG) -> DagCheckResult:
    W_OWNER = 5
    has_owner = bool(getattr(dag, "owner", None))
    return DagCheckResult(
        name="Owner configured",
        passed=has_owner,
        reason=(
            f"Owner is set to '{dag.owner}'."
            if has_owner
            else "DAG.owner is blank – consider setting a responsible owner."
        ),
        weight=W_OWNER,
    )


@register_dag_check
def check_default_args(dag: DAG) -> DagCheckResult:
    W_DEFAULT_ARGS = 20
    default_args = getattr(dag, "default_args", {}) or {}
    has_default_args = bool(default_args)
    return DagCheckResult(
        name="default_args defined",
        passed=has_default_args,
        reason=(
            "default_args is defined."
            if has_default_args
            else "No default_args found – retries/owner/etc. should usually be set via default_args."
        ),
        weight=W_DEFAULT_ARGS,
    )

@register_dag_check
def check_dagrun_timeout(dag: DAG) -> DagCheckResult:
    has_timeout = getattr(dag, "dagrun_timeout", None) is not None
    return DagCheckResult(
        name="DAG run timeout configured",
        passed=has_timeout,
        reason=(
            f"dagrun_timeout is set to {dag.dagrun_timeout}."
            if has_timeout
            else "dagrun_timeout is not set – long runs may never self-terminate."
        ),
        weight=8,
    )

@register_dag_check
def check_retries(dag: DAG) -> DagCheckResult:
    W_RETRIES = 10
    default_args = getattr(dag, "default_args", {}) or {}
    retries = default_args.get("retries", 0)
    has_retries = isinstance(retries, int) and retries >= 1
    return DagCheckResult(
        name="Retries configured",
        passed=has_retries,
        reason=(
            f"Retries set to {retries}."
            if has_retries
            else "No retries configured (retries=0) – transient failures may not recover."
        ),
        weight=W_RETRIES,
    )


@register_dag_check
def check_retry_delay(dag: DAG) -> DagCheckResult:
    W_RETRY_DELAY = 5
    default_args = getattr(dag, "default_args", {}) or {}
    retry_delay = default_args.get("retry_delay")
    has_retry_delay = isinstance(retry_delay, timedelta) and retry_delay.total_seconds() >= 60
    return DagCheckResult(
        name="Retry delay configured",
        passed=has_retry_delay,
        reason=(
            f"retry_delay is {retry_delay}."
            if has_retry_delay
            else "retry_delay not set or < 60s – consider a more reasonable backoff."
        ),
        weight=W_RETRY_DELAY,
    )


@register_dag_check
def check_schedule(dag: DAG) -> DagCheckResult:
    W_SCHEDULE = 10
    schedule = getattr(dag, "schedule_interval", None) or getattr(dag, "timetable", None)
    has_schedule = schedule is not None
    return DagCheckResult(
        name="Schedule configured",
        passed=has_schedule,
        reason=(
            f"Schedule is set to '{schedule}'."
            if has_schedule
            else "No schedule set – DAG is probably manual only."
        ),
        weight=W_SCHEDULE,
    )


@register_dag_check
def check_catchup(dag: DAG) -> DagCheckResult:
    W_CATCHUP = 10
    catchup = getattr(dag, "catchup", True)
    catchup_ok = catchup is False
    return DagCheckResult(
        name="Catchup behaviour",
        passed=catchup_ok,
        reason=(
            "catchup=False – avoids surprise backfills."
            if catchup_ok
            else "catchup=True – fine if intentional, but often surprises people."
        ),
        weight=W_CATCHUP,
    )


@register_dag_check
def check_tags(dag: DAG) -> DagCheckResult:
    W_TAGS = 5
    tags = getattr(dag, "tags", []) or []
    has_tags = len(tags) > 0
    return DagCheckResult(
        name="Tags present",
        passed=has_tags,
        reason=(
            f"Tags: {tags}"
            if has_tags
            else "No tags – consider adding tags for searchability and ownership."
        ),
        weight=W_TAGS,
    )


@register_dag_check
def check_doc_md(dag: DAG) -> DagCheckResult:
    W_DOC = 5
    doc_md = getattr(dag, "doc_md", None)
    has_doc = bool(doc_md and str(doc_md).strip())
    return DagCheckResult(
        name="DAG documentation",
        passed=has_doc,
        reason=(
            "doc_md is present."
            if has_doc
            else "No DAG-level documentation (doc_md) – consider adding a short description."
        ),
        weight=W_DOC,
    )


@register_dag_check
def check_max_active_runs(dag: DAG) -> DagCheckResult:
    W_MAX_ACTIVE_RUNS = 5
    mar = getattr(dag, "max_active_runs", None)
    mar_ok = mar is not None and mar <= 4
    return DagCheckResult(
        name="max_active_runs",
        passed=mar_ok,
        reason=(
            f"max_active_runs={mar} (<=4)."
            if mar_ok
            else f"max_active_runs={mar} – consider setting a lower value to avoid overload."
        ),
        weight=W_MAX_ACTIVE_RUNS,
    )


@register_dag_check
def check_task_count(dag: DAG) -> DagCheckResult:
    W_TASK_COUNT = 10
    task_count = len(dag.tasks)
    tasks_ok = task_count >= 2
    return DagCheckResult(
        name="Task decomposition",
        passed=tasks_ok,
        reason=(
            f"DAG has {task_count} task(s)."
            if tasks_ok
            else f"DAG has only {task_count} task(s) – consider splitting into multiple smaller tasks."
        ),
        weight=W_TASK_COUNT,
    )


@register_dag_check
def check_task_id_naming(dag: DAG) -> DagCheckResult:
    W_TASK_IDS = 5

    def is_snake_case(task_id: str) -> bool:
        return task_id == task_id.lower() and (" " not in task_id)

    all_snake = all(is_snake_case(t.task_id) for t in dag.tasks)
    return DagCheckResult(
        name="Task ID naming",
        passed=all_snake,
        reason=(
            "All task_ids look like snake_case."
            if all_snake
            else "Some task_ids are not snake_case – consistent naming improves readability."
        ),
        weight=W_TASK_IDS,
    )

# ---------------------------------------------------------------------------
# helper fucntion to dynamically search for the dag in the dags folder
# ---------------------------------------------------------------------------

def _iter_candidate_paths(dag_id: str):
    """
    Build a list of likely folders/files where the DAG code might live.
    """

    candidates = []

    # 1) Airflow's runtime DAGS_FOLDER (from airflow.settings)
    if DAGS_FOLDER:
        candidates.append(DAGS_FOLDER)
        candidates.append(os.path.join(DAGS_FOLDER, "dags"))

    # 2) Value from airflow.cfg directly (just in case it differs)
    try:
        cfg_dags_folder = conf.get("core", "dags_folder", fallback=None)
    except Exception:  # older Airflow versions may not support fallback kwarg
        cfg_dags_folder = conf.get("core", "dags_folder")  # may raise if missing

    if cfg_dags_folder:
        candidates.append(cfg_dags_folder)
        candidates.append(os.path.join(cfg_dags_folder, "dags"))

    # 3) DagModel.fileloc and its parent directory (if Dag is registered in DB)
    try:
        dm = DagModel.get_current(dag_id)
    except Exception:
        dm = None

    if dm and dm.fileloc:
        candidates.append(dm.fileloc)                          # direct file path
        candidates.append(os.path.dirname(dm.fileloc))         # folder containing the file

    # Deduplicate while preserving order
    seen = set()
    for path in candidates:
        if not path:
            continue
        norm = os.path.abspath(path)
        if norm not in seen:
            seen.add(norm)
            yield norm


def _load_dag_or_404(dag_id: str):
    """
    Try a variety of likely DAG locations to load the DAG from the filesystem.
    Raises HTTP 404 if we still can't find it.
    """

    candidate_paths = list(_iter_candidate_paths(dag_id))

    for path in candidate_paths:
        # If it's a file, point DagBag directly at it
        if os.path.isfile(path):
            log.info("Trying to load DAG '%s' from file: %s", dag_id, path)
            dag_bag = DagBag(
                dag_folder=path,
                include_examples=False,
                safe_mode=True,
            )
        # If it's a directory, scan recursively
        elif os.path.isdir(path):
            log.info("Trying to load DAG '%s' from folder: %s", dag_id, path)
            dag_bag = DagBag(
                dag_folder=path,
                include_examples=False,
                safe_mode=True,
            )
        else:
            # path doesn't exist in this container; skip
            log.debug("Skipping non-existent DAG path: %s", path)
            continue

        dag = dag_bag.get_dag(dag_id)
        if dag is not None:
            log.info("Successfully loaded DAG '%s' from: %s", dag_id, path)
            return dag

    log.warning(
        "DAG '%s' not found in any candidate paths: %s",
        dag_id,
        candidate_paths,
    )
    raise HTTPException(status_code=404, detail=f"DAG '{dag_id}' not found")

# ---------------------------------------------------------------------------
# Scoring engine (uses all registered checks)
# ---------------------------------------------------------------------------

def score_dag(dag: DAG) -> Dict[str, Any]:
    """
    Run all registered checks on a DAG and compute a score.

    Built-in checks are registered above via @register_dag_check.
    Users can add their own checks in other modules using the same decorator.
    """
    checks: List[Dict[str, Any]] = []
    total_awarded = 0

    # Run every registered check
    results: List[DagCheckResult] = [check(dag) for check in CHECK_REGISTRY]

    max_points = sum(r.weight for r in results) or 1  # avoid div-by-zero

    for r in results:
        checks.append(
            {
                "name": r.name,
                "weight": r.weight,
                "passed": r.passed,
                "reason": r.reason,
            }
        )
        if r.passed:
            total_awarded += r.weight

    score_pct = round(total_awarded / max_points * 100, 1)

    return {
        "dag_id": dag.dag_id,
        "score": score_pct,
        "max_score": 100,
        "raw_points": total_awarded,
        "max_points": max_points,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

app = FastAPI(title="DAG Scoring API", version="1.0.0")

# CORS (so your React plugin bundle can call this from the Airflow UI)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/score")
def get_dag_score(dag_id: str = Query(..., description="DAG ID to score")):
    """
    Return a JSON score and reasoning for a given DAG ID.

    Example:
        GET /api/daggie-score/score?dag_id=document_classifier_dag
    """
    dag = _load_dag_or_404(dag_id)
    result = score_dag(dag)
    return {"ok": True, "result": result}



# ---------------------------------------------------------------------------
# Airflow plugin registration
# ---------------------------------------------------------------------------

class DagScorePlugin(AirflowPlugin):
    """
    Airflow plugin that exposes a FastAPI app for DAG scoring.

    Once installed, the endpoint will be reachable at:

        /api/daggie-score/score?dag_id=good_scored_dag

    Users can add custom checks by importing:

        from dag_score_plugin import register_dag_check, DagCheckResult

    and decorating functions with @register_dag_check.
    """

    name = "daggie_score_plugin"

    fastapi_apps = [
        {
            "app": app,
            "url_prefix": "/api/daggie-score",
            "name": "DAG Score API",
        }
    ]
