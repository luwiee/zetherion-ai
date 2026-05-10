"""Policy helpers for work-router rollout and conflict decisioning."""

from __future__ import annotations

import math
from dataclasses import dataclass

from zetherion_ai.routing.models import RouteMode


@dataclass(frozen=True)
class ConflictPolicyThresholds:
    """Default conflict severity thresholds for calendar routing."""

    ask_always: float = 0.60
    ask_or_draft_floor: float = 0.25


def conflict_mode(
    *,
    severity: float,
    high_priority: bool,
    attendee_impacting: bool,
    thresholds: ConflictPolicyThresholds | None = None,
) -> RouteMode:
    """Return route mode based on severity and conflict context.

    Severity must be a finite float in the closed interval [0.0, 1.0]. Invalid
    values raise ValueError instead of falling through to AUTO, which would
    silently take the most permissive action on bad upstream data.
    """
    if not isinstance(severity, (int, float)) or isinstance(severity, bool):
        raise ValueError(f"severity must be a real number, got {type(severity).__name__}")
    if math.isnan(severity) or math.isinf(severity):
        raise ValueError(f"severity must be finite, got {severity!r}")
    if not 0.0 <= severity <= 1.0:
        raise ValueError(f"severity must be within [0.0, 1.0], got {severity!r}")

    active = thresholds or ConflictPolicyThresholds()

    if severity >= active.ask_always:
        return RouteMode.ASK
    if severity >= active.ask_or_draft_floor:
        if high_priority or attendee_impacting:
            return RouteMode.ASK
        return RouteMode.DRAFT
    return RouteMode.AUTO
