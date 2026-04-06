"""Step execution framework for the ARM restoration checklist.

Each checklist step is a callable registered with :func:`register_step`.
The runner looks up a step by name and invokes it, handling status
updates and error reporting through the Smartsheet client.

Design
------
Steps are plain functions decorated with ``@register_step``.  They
receive a :class:`StepContext` dataclass that bundles everything a step
needs (parsed archive data, Smartsheet client, row references, etc.).
This keeps the function signatures stable as the system grows.
"""

from __future__ import annotations

import logging
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Optional

from arm_automation.smartsheet_client import SmartsheetClient

logger = logging.getLogger(__name__)

StepFunction = Callable[["StepContext"], "StepResult"]

_STEP_REGISTRY: dict[str, StepFunction] = {}


def register_step(name: str) -> Callable[[StepFunction], StepFunction]:
    """Decorator that registers a step function by *name*.

    Parameters
    ----------
    name:
        Unique human-readable step name matching the checklist.
    """

    def decorator(fn: StepFunction) -> StepFunction:
        if name in _STEP_REGISTRY:
            raise ValueError(f"Step '{name}' is already registered.")
        _STEP_REGISTRY[name] = fn
        return fn

    return decorator


def list_steps() -> list[str]:
    """Return all registered step names."""
    return sorted(_STEP_REGISTRY.keys())


@dataclass
class StepContext:
    """Data bag passed to every step function."""

    client: Optional[SmartsheetClient] = None
    sheet_id: str = ""
    row_id: str = ""
    archive_data: dict[str, str] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class StepResult:
    """Outcome of a single step execution."""

    success: bool
    message: str = ""
    outputs: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


def run_step(name: str, context: StepContext) -> StepResult:
    """Look up and execute a registered step.

    Parameters
    ----------
    name:
        The registered step name.
    context:
        Execution context for the step.

    Returns
    -------
    StepResult
        Success or failure result with optional outputs.
    """
    fn = _STEP_REGISTRY.get(name)
    if fn is None:
        available = ", ".join(list_steps()) or "(none)"
        return StepResult(
            success=False,
            message=f"Unknown step '{name}'. Available: {available}",
        )

    logger.info("Running step: %s", name)
    try:
        result = fn(context)
    except Exception as exc:
        tb = traceback.format_exc()
        logger.error("Step '%s' failed: %s\n%s", name, exc, tb)
        result = StepResult(success=False, message=str(exc))

    logger.info(
        "Step '%s' completed — success=%s message=%s",
        name,
        result.success,
        result.message,
    )
    return result
