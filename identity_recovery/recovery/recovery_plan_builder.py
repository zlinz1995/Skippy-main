from ..decision import (
    AUTO_RECOVERY_ALLOWED,
    DENY,
    PATH_AUTOMATED_RECOVERY,
    PATH_DENY,
    PATH_STEP_UP_VERIFICATION,
    STEP_UP_REQUIRED,
    build_final_decision,
)
from .strategy_ranker import (
    PRIMARY_ANCHOR_FACTORS,
    evaluate_strategy_requirements,
    has_primary_identity_anchor,
    policy_blocks_strategy_ranking,
    supports_issue_type,
)


def _build_guardrail_summary(guardrail_context):
    guardrail_context = guardrail_context or {}
    return {
        "amplified_requirements": guardrail_context.get(
            "amplified_requirements",
            [],
        ),
        "missing_step_up_requirements": guardrail_context.get(
            "missing_step_up_requirements",
            [],
        ),
        "reasons": guardrail_context.get("reasons", []),
    }


def build_denial_plan(
    support_request,
    denial_reason,
    recovery_strategy=None,
    missing_requirements=None,
    missing_non_negotiable_requirements=None,
    guardrail_context=None,
    ranking_attempted=False,
):
    guardrail_context = guardrail_context or {}
    identity_state = support_request.get("identity_state") or {}
    risk_context = identity_state.get("risk_context")
    recovery_decision_policy = identity_state.get("recovery_decision_policy")

    return {
        "final_decision": build_final_decision(
            DENY,
            PATH_DENY,
            ranking_attempted=ranking_attempted,
            requires_manual_action=False,
        ),
        "issue_type": support_request.get("issue_type", "general_support"),
        "selected_strategy": (
            recovery_strategy["name"]
            if recovery_strategy
            else None
        ),
        "risk": recovery_strategy["risk"] if recovery_strategy else None,
        "requirements": recovery_strategy["requirements"] if recovery_strategy else [],
        "missing_requirements": missing_requirements or [],
        "missing_non_negotiable_requirements": (
            missing_non_negotiable_requirements or []
        ),
        "guardrails": _build_guardrail_summary(guardrail_context),
        "risk_context": risk_context,
        "recovery_decision_policy": recovery_decision_policy,
        "recommended_actions": [
            "Do not proceed with recovery until verified ownership factors satisfy the hard guardrails.",
        ],
        "denial_reason": denial_reason,
    }


def build_policy_outcome_plan(
    support_request,
    guardrail_context=None,
    ranking_attempted=False,
):
    guardrail_context = guardrail_context or {}
    identity_state = support_request.get("identity_state") or {}
    risk_context = identity_state.get("risk_context")
    recovery_decision_policy = identity_state.get("recovery_decision_policy") or {}
    available_factors = {
        str(factor).lower()
        for factor in support_request.get("available_factors", [])
    }
    required_requirements = [
        str(requirement).lower()
        for requirement in recovery_decision_policy.get("step_up_requirements", [])
    ]
    missing_requirements = [
        requirement
        for requirement in required_requirements
        if requirement not in available_factors
    ]

    final_decision = dict(
        guardrail_context.get("final_decision")
        or build_final_decision(
            recovery_decision_policy.get("status", DENY),
            recovery_decision_policy.get("path", PATH_DENY),
        )
    )
    final_decision["ranking_attempted"] = bool(ranking_attempted)

    if final_decision["status"] == "MANUAL_REVIEW_REQUIRED":
        recommended_actions = [
            "Escalate this case to manual support review. Automated recovery is not allowed for this request.",
        ]
        if missing_requirements:
            recommended_actions.append(
                "Collect the stepped-up verification requirements before review."
            )
    elif final_decision["status"] == "MANUAL_REVIEW_RECOMMENDED":
        recommended_actions = [
            "Route this case to manual support review before automated recovery.",
        ]
        if missing_requirements:
            recommended_actions.append(
                "Collect the stepped-up verification requirements before review."
            )
    elif final_decision["status"] == "COOLDOWN_REQUIRED":
        cooldown_minutes = recovery_decision_policy.get("cooldown_minutes", 0)
        recommended_actions = [
            f"Pause automated recovery attempts for {cooldown_minutes} minutes.",
            "Re-evaluate the account after the cooldown window expires.",
        ]
    elif final_decision["status"] == STEP_UP_REQUIRED:
        recommended_actions = [
            "Collect the missing stepped-up verification requirements before automated ranking can proceed.",
        ]
    else:
        recommended_actions = [
            "Do not continue to automated strategy ranking until policy allows it.",
        ]

    return {
        "final_decision": final_decision,
        "issue_type": support_request.get("issue_type", "general_support"),
        "selected_strategy": None,
        "risk": None,
        "requirements": required_requirements,
        "missing_requirements": missing_requirements,
        "missing_non_negotiable_requirements": missing_requirements,
        "guardrails": _build_guardrail_summary(guardrail_context),
        "risk_context": risk_context,
        "recovery_decision_policy": recovery_decision_policy,
        "recommended_actions": recommended_actions,
        "decision_reason": "Policy blocked deterministic strategy ranking.",
    }


def build_recovery_plan(
    support_request,
    recovery_strategy,
    guardrail_context=None,
    ranking_attempted=True,
):
    support_request = dict(support_request or {})
    available_factors = {
        str(factor).lower()
        for factor in support_request.get("available_factors", [])
    }
    guardrail_context = guardrail_context or {}
    identity_state = support_request.get("identity_state") or {}
    risk_context = identity_state.get("risk_context")
    recovery_decision_policy = identity_state.get("recovery_decision_policy")

    if policy_blocks_strategy_ranking(guardrail_context):
        return build_policy_outcome_plan(
            support_request,
            guardrail_context=guardrail_context,
            ranking_attempted=ranking_attempted,
        )

    if not has_primary_identity_anchor(
        available_factors,
        identity_state=support_request.get("identity_state"),
    ):
        return build_denial_plan(
            support_request,
            "No primary identity anchor",
            missing_non_negotiable_requirements=sorted(PRIMARY_ANCHOR_FACTORS),
            guardrail_context=guardrail_context,
            ranking_attempted=ranking_attempted,
        )

    if not supports_issue_type(
        recovery_strategy,
        str(support_request.get("issue_type", "general_support")).lower(),
    ):
        return build_denial_plan(
            support_request,
            "Selected strategy is not allowed for the requested issue type.",
            recovery_strategy=recovery_strategy,
            guardrail_context=guardrail_context,
            ranking_attempted=ranking_attempted,
        )

    requirement_evaluation = evaluate_strategy_requirements(
        recovery_strategy,
        available_factors,
        guardrail_context=guardrail_context,
    )
    if requirement_evaluation["missing_non_negotiable_requirements"]:
        return build_denial_plan(
            support_request,
            "Non-negotiable verification requirements were not satisfied.",
            recovery_strategy=recovery_strategy,
            missing_requirements=requirement_evaluation["missing_requirements"],
            missing_non_negotiable_requirements=requirement_evaluation[
                "missing_non_negotiable_requirements"
            ],
            guardrail_context=guardrail_context,
            ranking_attempted=ranking_attempted,
        )

    if requirement_evaluation["blocked_reasons"]:
        return build_policy_outcome_plan(
            support_request,
            guardrail_context=guardrail_context,
            ranking_attempted=ranking_attempted,
        )

    final_status = (
        AUTO_RECOVERY_ALLOWED
        if not requirement_evaluation["missing_requirements"]
        else STEP_UP_REQUIRED
    )
    final_path = (
        PATH_AUTOMATED_RECOVERY
        if final_status == AUTO_RECOVERY_ALLOWED
        else PATH_STEP_UP_VERIFICATION
    )
    recommended_actions = list(recovery_strategy.get("steps", []))
    if requirement_evaluation["missing_requirements"]:
        recommended_actions.append(
            "Collect the missing verification factors before automated recovery can complete.",
        )

    return {
        "final_decision": build_final_decision(
            final_status,
            final_path,
            ranking_attempted=ranking_attempted,
            requires_manual_action=False,
        ),
        "issue_type": support_request.get("issue_type", "general_support"),
        "selected_strategy": recovery_strategy["name"],
        "risk": recovery_strategy["risk"],
        "requirements": requirement_evaluation["requirements"],
        "missing_requirements": requirement_evaluation["missing_requirements"],
        "missing_non_negotiable_requirements": (
            requirement_evaluation["missing_non_negotiable_requirements"]
        ),
        "guardrails": {
            **_build_guardrail_summary(guardrail_context),
            "amplified_requirements": sorted(
                set(
                    requirement_evaluation["applied_amplification"]
                    + list(guardrail_context.get("amplified_requirements", []))
                )
            ),
        },
        "risk_context": risk_context,
        "recovery_decision_policy": recovery_decision_policy,
        "recommended_actions": recommended_actions,
    }
