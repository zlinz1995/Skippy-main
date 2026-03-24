from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any, Mapping

from .identity.risk_scoring import coerce_risk_context


FINAL_DECISION_FIELDS = (
    "status",
    "path",
    "ranking_attempted",
    "requires_manual_action",
)

EXPLANATION_FIELDS = (
    "risk_summary",
    "ownership_summary",
    "decision_summary",
    "next_required_action",
)

RISK_CONTEXT_FIELDS = (
    "account_id",
    "account_age_years",
    "ownership_confidence_score",
    "takeover_risk_score",
    "abuse_risk_score",
    "economic_attractiveness_score",
    "behavioral_anomaly_score",
    "overall_risk_score",
    "severity",
    "region_mismatch",
    "flags",
)

RECOVERY_DECISION_POLICY_FIELDS = (
    "account_id",
    "risk_severity",
    "status",
    "path",
    "ranking_allowed",
    "requires_manual_action",
    "cooldown_minutes",
    "step_up_requirements",
    "reasons",
)

RANKING_CANDIDATE_FIELDS = (
    "strategy",
    "score",
    "deterministic_rank",
    "base_score",
    "risk_modifier",
    "history_modifier",
    "applied_guardrails",
    "missing_requirements",
    "requires_step_up",
    "selected",
)

RANKING_STATUS_FIELDS = (
    "status",
    "attempted",
    "candidate_limit",
    "ranked_candidates_total",
    "selected_strategy",
    "candidates",
)

GUARDRAIL_FIELDS = (
    "amplified_requirements",
    "missing_step_up_requirements",
    "reasons",
)

RECOVERY_PLAN_FIELDS = (
    "final_decision",
    "explanation",
    "issue_type",
    "selected_strategy",
    "risk",
    "requirements",
    "missing_requirements",
    "missing_non_negotiable_requirements",
    "guardrails",
    "risk_context",
    "recovery_decision_policy",
    "recommended_actions",
    "plan_reason",
)

RESULT_FIELDS = (
    "account_id",
    "final_decision",
    "explanation",
    "strategy",
    "risk_context",
    "recovery_decision_policy",
    "ranking_status",
    "recovery_plan",
)


def _to_mapping(raw_value: Any) -> dict[str, Any]:
    if raw_value is None:
        return {}
    if is_dataclass(raw_value):
        return asdict(raw_value)
    if isinstance(raw_value, Mapping):
        return dict(raw_value)
    return dict(raw_value)


def _freeze_mapping(field_names, values):
    return {field_name: values[field_name] for field_name in field_names}


def serialize_final_decision(raw_value: Any) -> dict[str, Any]:
    value = _to_mapping(raw_value)
    normalized = {
        "status": value.get("status"),
        "path": value.get("path"),
        "ranking_attempted": bool(value.get("ranking_attempted", False)),
        "requires_manual_action": bool(
            value.get("requires_manual_action", False)
        ),
    }
    return _freeze_mapping(FINAL_DECISION_FIELDS, normalized)


def serialize_explanation(raw_value: Any) -> dict[str, Any]:
    value = _to_mapping(raw_value)
    normalized = {
        "risk_summary": str(value.get("risk_summary") or ""),
        "ownership_summary": str(value.get("ownership_summary") or ""),
        "decision_summary": str(value.get("decision_summary") or ""),
        "next_required_action": str(value.get("next_required_action") or ""),
    }
    return _freeze_mapping(EXPLANATION_FIELDS, normalized)


def serialize_risk_context(raw_value: Any) -> dict[str, Any] | None:
    if raw_value is None:
        return None

    risk_context = coerce_risk_context(raw_value)
    normalized = {
        "account_id": risk_context.account_id,
        "account_age_years": risk_context.account_age_years,
        "ownership_confidence_score": risk_context.ownership_confidence_score,
        "takeover_risk_score": risk_context.takeover_risk_score,
        "abuse_risk_score": risk_context.abuse_risk_score,
        "economic_attractiveness_score": risk_context.economic_attractiveness_score,
        "behavioral_anomaly_score": risk_context.behavioral_anomaly_score,
        "overall_risk_score": risk_context.overall_risk_score,
        "severity": risk_context.severity,
        "region_mismatch": risk_context.region_mismatch,
        "flags": list(risk_context.flags),
    }
    return _freeze_mapping(RISK_CONTEXT_FIELDS, normalized)


def serialize_recovery_decision_policy(raw_value: Any) -> dict[str, Any] | None:
    if raw_value is None:
        return None

    value = _to_mapping(raw_value)
    if not value:
        return None
    normalized = {
        "account_id": str(value.get("account_id") or ""),
        "risk_severity": str(value.get("risk_severity") or ""),
        "status": value.get("status"),
        "path": value.get("path"),
        "ranking_allowed": bool(value.get("ranking_allowed", False)),
        "requires_manual_action": bool(
            value.get("requires_manual_action", False)
        ),
        "cooldown_minutes": int(value.get("cooldown_minutes", 0) or 0),
        "step_up_requirements": list(value.get("step_up_requirements", [])),
        "reasons": list(value.get("reasons", [])),
    }
    return _freeze_mapping(RECOVERY_DECISION_POLICY_FIELDS, normalized)


def build_ranking_candidate(
    strategy,
    score,
    deterministic_rank,
    base_score,
    risk_modifier,
    history_modifier,
    applied_guardrails,
    missing_requirements,
    requires_step_up,
    selected,
):
    normalized = {
        "strategy": strategy,
        "score": score,
        "deterministic_rank": deterministic_rank,
        "base_score": base_score,
        "risk_modifier": risk_modifier,
        "history_modifier": history_modifier,
        "applied_guardrails": list(applied_guardrails or []),
        "missing_requirements": list(missing_requirements or []),
        "requires_step_up": bool(requires_step_up),
        "selected": bool(selected),
    }
    return _freeze_mapping(RANKING_CANDIDATE_FIELDS, normalized)


def build_ranking_status(
    status,
    attempted,
    candidate_limit,
    ranked_candidates_total,
    selected_strategy,
    candidates,
):
    normalized = {
        "status": status,
        "attempted": bool(attempted),
        "candidate_limit": candidate_limit,
        "ranked_candidates_total": ranked_candidates_total,
        "selected_strategy": selected_strategy,
        "candidates": list(candidates or []),
    }
    return _freeze_mapping(RANKING_STATUS_FIELDS, normalized)


def serialize_guardrails(raw_value: Any) -> dict[str, Any]:
    value = _to_mapping(raw_value)
    normalized = {
        "amplified_requirements": list(
            value.get("amplified_requirements", [])
        ),
        "missing_step_up_requirements": list(
            value.get("missing_step_up_requirements", [])
        ),
        "reasons": list(value.get("reasons", [])),
    }
    return _freeze_mapping(GUARDRAIL_FIELDS, normalized)


def freeze_recovery_plan(raw_plan: Mapping[str, Any], explanation: Any):
    raw_plan = dict(raw_plan or {})
    normalized = {
        "final_decision": serialize_final_decision(raw_plan.get("final_decision")),
        "explanation": serialize_explanation(explanation),
        "issue_type": raw_plan.get("issue_type"),
        "selected_strategy": raw_plan.get("selected_strategy"),
        "risk": raw_plan.get("risk"),
        "requirements": list(raw_plan.get("requirements", [])),
        "missing_requirements": list(raw_plan.get("missing_requirements", [])),
        "missing_non_negotiable_requirements": list(
            raw_plan.get("missing_non_negotiable_requirements", [])
        ),
        "guardrails": serialize_guardrails(raw_plan.get("guardrails")),
        "risk_context": serialize_risk_context(raw_plan.get("risk_context")),
        "recovery_decision_policy": serialize_recovery_decision_policy(
            raw_plan.get("recovery_decision_policy")
        ),
        "recommended_actions": list(raw_plan.get("recommended_actions", [])),
        "plan_reason": (
            raw_plan.get("plan_reason")
            or raw_plan.get("denial_reason")
            or raw_plan.get("decision_reason")
            or ""
        ),
    }
    return _freeze_mapping(RECOVERY_PLAN_FIELDS, normalized)


def build_result_contract(
    account_id,
    final_decision,
    explanation,
    strategy,
    risk_context,
    recovery_decision_policy,
    ranking_status,
    recovery_plan,
):
    normalized = {
        "account_id": account_id,
        "final_decision": serialize_final_decision(final_decision),
        "explanation": serialize_explanation(explanation),
        "strategy": strategy,
        "risk_context": serialize_risk_context(risk_context),
        "recovery_decision_policy": serialize_recovery_decision_policy(
            recovery_decision_policy
        ),
        "ranking_status": ranking_status,
        "recovery_plan": recovery_plan,
    }
    return _freeze_mapping(RESULT_FIELDS, normalized)


__all__ = [
    "EXPLANATION_FIELDS",
    "FINAL_DECISION_FIELDS",
    "GUARDRAIL_FIELDS",
    "RANKING_CANDIDATE_FIELDS",
    "RANKING_STATUS_FIELDS",
    "RECOVERY_DECISION_POLICY_FIELDS",
    "RECOVERY_PLAN_FIELDS",
    "RESULT_FIELDS",
    "RISK_CONTEXT_FIELDS",
    "build_ranking_candidate",
    "build_ranking_status",
    "build_result_contract",
    "freeze_recovery_plan",
    "serialize_explanation",
    "serialize_final_decision",
    "serialize_guardrails",
    "serialize_recovery_decision_policy",
    "serialize_risk_context",
]
