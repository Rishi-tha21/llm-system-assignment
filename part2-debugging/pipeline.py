from __future__ import annotations

import json
import logging
import random
import time
import uuid
from typing import Any, Dict, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("pipeline")


class PipelineError(Exception):
    """Raised when the agent pipeline cannot recover from a failure."""


class ValidationError(Exception):
    """Raised when the returned payload is malformed."""


def validate_payload(payload: Dict[str, Any]) -> None:
    required_fields = {"plan", "confidence", "sources"}
    missing = required_fields.difference(payload.keys())
    if missing:
        raise ValidationError(f"Missing fields: {sorted(missing)}")
    if not isinstance(payload.get("sources"), list):
        raise ValidationError("sources must be a list")


def simulate_agent_step(query: str, failure_mode: Optional[str] = None) -> Dict[str, Any]:
    """Simulate a multi-agent step that can fail in realistic ways."""
    if failure_mode == "timeout":
        time.sleep(0.3)
        raise TimeoutError("Planner timed out while contacting the retriever")
    if failure_mode == "malformed_json":
        return {"plan": "{not valid json", "confidence": 0.72, "sources": ["doc-1"]}
    if failure_mode == "incorrect_data":
        return {"plan": "Launch plan", "confidence": 0.9, "sources": []}
    return {
        "plan": f"Launch plan for: {query}",
        "confidence": 0.91,
        "sources": ["doc-1", "doc-2"],
    }


def run_pipeline(query: str, failure_mode: Optional[str] = None) -> Dict[str, Any]:
    """Run a simulated multi-agent pipeline with retry, logging, and validation."""
    request_id = str(uuid.uuid4())
    started_at = time.time()
    logger.info("request.start request_id=%s query=%s", request_id, query)
    payload: Optional[Dict[str, Any]] = None

    for attempt in range(1, 4):
        try:
            logger.info("step.planner request_id=%s attempt=%s", request_id, attempt)
            payload = simulate_agent_step(query, failure_mode=failure_mode)
            validate_payload(payload)
            logger.info("step.validated request_id=%s attempt=%s payload=%s", request_id, attempt, payload)
            break
        except TimeoutError as exc:
            logger.warning("step.timeout request_id=%s attempt=%s error=%s", request_id, attempt, exc)
            if attempt == 3:
                logger.warning("step.fallback request_id=%s reason=timeout_recovered", request_id)
                payload = {"plan": f"Fallback plan for: {query}", "confidence": 0.75, "sources": ["fallback-doc"]}
                break
            time.sleep(0.1 * attempt)
        except ValidationError as exc:
            logger.warning("step.validation_error request_id=%s attempt=%s error=%s", request_id, attempt, exc)
            if attempt == 3:
                logger.warning("step.fallback request_id=%s reason=validation_recovered", request_id)
                payload = {"plan": f"Fallback plan for: {query}", "confidence": 0.75, "sources": ["fallback-doc"]}
                break
            time.sleep(0.1 * attempt)
        except Exception as exc:  # pragma: no cover - defensive fallback
            logger.exception("step.unexpected_error request_id=%s attempt=%s error=%s", request_id, attempt, exc)
            raise PipelineError("Unexpected pipeline failure") from exc

    duration = round(time.time() - started_at, 3)
    result = {
        "request_id": request_id,
        "status": "completed",
        "final_answer": f"Processed '{query}' with a validated plan: {payload['plan']}",
        "duration_seconds": duration,
        "attempts": attempt,
    }
    logger.info("request.complete request_id=%s duration_seconds=%s", request_id, duration)
    return result
