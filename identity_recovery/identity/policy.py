from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..decision import (
    AUTO_RECOVERY_ALLOWED,
    COOLDOWN_REQUIRED,
    MANUAL_REVIEW_RECOMMENDED,
    MANUAL_REVIEW_REQUIRED,
    PATH_AUTOMATED_RECOVERY,
    PATH_COOLDOWN,
    PATH_MANUAL_REVIEW,
    PATH_STEP_UP_VERIFICATION,
    STEP_UP_REQUIRED,
)
from .risk_scoring import RiskContext, coerce_risk_context


@dataclass
class RecoveryDecisionPolicy:
    account_id: str
    risk_severity: str
    status: str
    path: str
    ranking_allowed: bool
    requires_manual_action: bool
    cooldown_minutes: int
    step_up_requirements: tuple[str, ...]
    reasons: tuple[str, ...]


def recovery_decision_policy(ctx: RiskContext) -> RecoveryDecisionPolicy:
    step_up_requirements = []
    reasons = []

    if (
        ctx.takeover_risk_score >= 60
        or ctx.behavioral_anomaly_score >= 50
        or "region_mismatch" in ctx.flags
    ):
        step_up_requirements.append("recent_activity")
        reasons.append("recent_activity_step_up")

    if ctx.ownership_confidence_score <= 35:
        step_up_requirements.append("identity_document")
        reasons.append("weak_ownership_step_up")

    review_recommended = ctx.severity in {"high", "critical"}
    review_required = ctx.severity == "critical"
    cooldown_required = (
        ctx.severity in {"low", "moderate"}
        and "recovery_attempt_spike" in ctx.flags
        and (
            "failed_login_spike" in ctx.flags
            or ctx.takeover_risk_score >= 35
        )
    )
    cooldown_minutes = 60 if cooldown_required else 0

    if review_recommended:
        reasons.append("review_recommended")
    if review_required:
        reasons.append("review_required")
    if cooldown_required:
        reasons.append("cooldown_required")

    if review_required:
        status = MANUAL_REVIEW_REQUIRED
        path = PATH_MANUAL_REVIEW
    elif review_recommended:
        status = MANUAL_REVIEW_RECOMMENDED
        path = PATH_MANUAL_REVIEW
    elif cooldown_required:
        status = COOLDOWN_REQUIRED
        path = PATH_COOLDOWN
    elif step_up_requirements:
        status = STEP_UP_REQUIRED
        path = PATH_STEP_UP_VERIFICATION
        reasons.append("step_up_required")
    else:
        status = AUTO_RECOVERY_ALLOWED
        path = PATH_AUTOMATED_RECOVERY

    requires_manual_action = status in {
        MANUAL_REVIEW_RECOMMENDED,
        MANUAL_REVIEW_REQUIRED,
    }
    ranking_allowed = status == AUTO_RECOVERY_ALLOWED

    return RecoveryDecisionPolicy(
        account_id=ctx.account_id,
        risk_severity=ctx.severity,
        status=status,
        path=path,
        ranking_allowed=ranking_allowed,
        requires_manual_action=requires_manual_action,
        cooldown_minutes=cooldown_minutes,
        step_up_requirements=tuple(dict.fromkeys(step_up_requirements)),
        reasons=tuple(dict.fromkeys(reasons)),
    )


def build_recovery_decision_policy(raw_context: Any) -> RecoveryDecisionPolicy:
    return recovery_decision_policy(coerce_risk_context(raw_context))


__all__ = [
    "RecoveryDecisionPolicy",
    "build_recovery_decision_policy",
    "recovery_decision_policy",
]
