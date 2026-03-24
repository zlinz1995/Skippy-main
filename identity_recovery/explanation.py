from __future__ import annotations

from .contract import serialize_explanation
from .decision import (
    AUTO_RECOVERY_ALLOWED,
    COOLDOWN_REQUIRED,
    DENY,
    MANUAL_REVIEW_RECOMMENDED,
    MANUAL_REVIEW_REQUIRED,
    STEP_UP_REQUIRED,
)


def _format_factor_list(available_factors):
    normalized = [str(factor) for factor in available_factors or [] if str(factor)]
    if not normalized:
        return "none"
    return ", ".join(normalized)


def _build_risk_summary(risk_context):
    if not risk_context:
        return (
            "No structured risk context was provided; the decision relied on the "
            "issue type and available recovery factors."
        )

    return (
        f"Risk is {risk_context['severity']} with overall score "
        f"{risk_context['overall_risk_score']}/100, takeover score "
        f"{risk_context['takeover_risk_score']}/100, and behavioral anomaly score "
        f"{risk_context['behavioral_anomaly_score']}/100."
    )


def _build_ownership_summary(risk_context, available_factors):
    factor_text = _format_factor_list(available_factors)
    if not risk_context:
        if factor_text == "none":
            return "No ownership anchor or recovery factors were supplied."
        return f"Ownership evidence is limited to recovery factors: {factor_text}."

    return (
        f"Ownership confidence is {risk_context['ownership_confidence_score']}/100 "
        f"with recovery factors: {factor_text}."
    )


def _build_decision_summary(final_decision, ranking_status, strategy):
    if ranking_status.get("attempted"):
        if strategy:
            return (
                f"Deterministic ranking selected {strategy['name']} and the final "
                f"decision is {final_decision['status']}."
            )
        return (
            "Deterministic ranking was attempted, but no eligible strategy "
            f"remained and the final decision is {final_decision['status']}."
        )

    if final_decision["status"] == MANUAL_REVIEW_REQUIRED:
        return "Deterministic ranking was skipped because manual review is required."
    if final_decision["status"] == MANUAL_REVIEW_RECOMMENDED:
        return (
            "Deterministic ranking was skipped because the case should be routed "
            "to manual review first."
        )
    if final_decision["status"] == COOLDOWN_REQUIRED:
        return "Deterministic ranking was skipped because a cooldown is required."
    if final_decision["status"] == STEP_UP_REQUIRED:
        return (
            "Deterministic ranking was skipped because stepped-up verification is "
            "required first."
        )
    if final_decision["status"] == DENY:
        return (
            "Deterministic ranking was skipped because the request did not satisfy "
            "the minimum ownership guardrails."
        )
    if final_decision["status"] == AUTO_RECOVERY_ALLOWED:
        return "Automated recovery is allowed."
    return f"The final decision is {final_decision['status']}."


def _build_next_required_action(final_decision, recovery_plan):
    recommended_actions = list(recovery_plan.get("recommended_actions", []))
    if recommended_actions:
        return recommended_actions[0]

    if final_decision["status"] == AUTO_RECOVERY_ALLOWED:
        return "Proceed with the selected automated recovery strategy."
    if final_decision["status"] == STEP_UP_REQUIRED:
        return "Collect the missing stepped-up verification requirements."
    if final_decision["status"] == COOLDOWN_REQUIRED:
        return "Wait until the cooldown window expires before retrying."
    if final_decision["status"] in {
        MANUAL_REVIEW_RECOMMENDED,
        MANUAL_REVIEW_REQUIRED,
    }:
        return "Escalate the case for manual support review."
    return "Do not proceed with automated recovery."


def build_explanation_layer(
    final_decision,
    ranking_status,
    recovery_plan,
    risk_context=None,
    available_factors=None,
    strategy=None,
):
    return serialize_explanation(
        {
            "risk_summary": _build_risk_summary(risk_context),
            "ownership_summary": _build_ownership_summary(
                risk_context,
                available_factors,
            ),
            "decision_summary": _build_decision_summary(
                final_decision,
                ranking_status,
                strategy,
            ),
            "next_required_action": _build_next_required_action(
                final_decision,
                recovery_plan,
            ),
        }
    )


__all__ = ["build_explanation_layer"]
