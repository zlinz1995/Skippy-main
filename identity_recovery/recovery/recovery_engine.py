from ..contract import (
    build_result_contract,
    freeze_recovery_plan,
    serialize_recovery_decision_policy,
    serialize_risk_context,
)
from ..decision import AUTO_RECOVERY_ALLOWED, DENY, PATH_DENY, build_final_decision
from ..explanation import build_explanation_layer
from ..audit.audit_log import load_history, save_history
from .recovery_strategies import RECOVERY_STRATEGIES
from .strategy_ranker import (
    PRIMARY_ANCHOR_FACTORS,
    build_ranking_output,
    derive_guardrail_context,
    has_primary_identity_anchor,
    normalize_support_request,
    policy_blocks_strategy_ranking,
    rank_strategies_deterministically,
)
from .recovery_plan_builder import (
    build_denial_plan,
    build_policy_outcome_plan,
    build_recovery_plan,
)


def propose_recovery_strategy(support_request, ranked=None, top_n=3):
    """Select the top-ranked recovery strategy deterministically."""
    ranked = ranked or rank_strategies_deterministically(
        support_request,
        RECOVERY_STRATEGIES,
    )
    if not ranked:
        raise ValueError("No recovery strategy passed the hard guardrails.")
    return ranked[0]


def process_recovery_request(
    account_id,
    issue_type="general_support",
    available_factors=None,
    issue_description="",
    priority=None,
    identity_profile=None,
    identity_state=None,
    top_n=3,
):
    """Build a recovery/support plan for the provided account context."""
    support_request = normalize_support_request(
        {
            "account_id": account_id,
            "issue_type": issue_type,
            "issue_description": issue_description,
            "available_factors": available_factors or [],
            "priority": priority,
            "identity_profile": identity_profile,
            "identity_state": identity_state,
        }
    )
    support_request["account_id"] = account_id
    guardrail_context = derive_guardrail_context(support_request)
    normalized_factors = support_request["available_factors"]
    raw_risk_context = (
        support_request.get("identity_state", {}) or {}
    ).get("risk_context")
    raw_recovery_decision_policy = (
        support_request.get("identity_state", {}) or {}
    ).get("recovery_decision_policy")
    risk_context = serialize_risk_context(raw_risk_context)
    recovery_decision_policy = serialize_recovery_decision_policy(
        raw_recovery_decision_policy
    )

    if not has_primary_identity_anchor(
        normalized_factors,
        identity_state=support_request.get("identity_state"),
    ):
        final_decision = build_final_decision(
            DENY,
            PATH_DENY,
            ranking_attempted=False,
            requires_manual_action=False,
        )
        ranking = build_ranking_output(
            [],
            status=final_decision["status"],
            top_n=top_n,
            attempted=False,
        )
        raw_recovery_plan = build_denial_plan(
            support_request,
            "No primary identity anchor",
            missing_non_negotiable_requirements=sorted(PRIMARY_ANCHOR_FACTORS),
            guardrail_context=guardrail_context,
            ranking_attempted=False,
        )
        explanation = build_explanation_layer(
            final_decision=final_decision,
            ranking_status=ranking,
            recovery_plan=raw_recovery_plan,
            risk_context=risk_context,
            available_factors=normalized_factors,
            strategy=None,
        )
        recovery_plan = freeze_recovery_plan(raw_recovery_plan, explanation)
        return build_result_contract(
            account_id=account_id,
            final_decision=final_decision,
            explanation=explanation,
            strategy=None,
            risk_context=risk_context,
            recovery_decision_policy=recovery_decision_policy,
            ranking_status=ranking,
            recovery_plan=recovery_plan,
        )

    if policy_blocks_strategy_ranking(guardrail_context):
        final_decision = dict(guardrail_context.get("final_decision") or {})
        raw_recovery_plan = build_policy_outcome_plan(
            support_request,
            guardrail_context=guardrail_context,
            ranking_attempted=False,
        )
        ranking = build_ranking_output(
            [],
            status=final_decision.get("status"),
            top_n=top_n,
            attempted=False,
        )
        explanation = build_explanation_layer(
            final_decision=final_decision,
            ranking_status=ranking,
            recovery_plan=raw_recovery_plan,
            risk_context=risk_context,
            available_factors=normalized_factors,
            strategy=None,
        )
        recovery_plan = freeze_recovery_plan(raw_recovery_plan, explanation)
        return build_result_contract(
            account_id=account_id,
            final_decision=final_decision,
            explanation=explanation,
            strategy=None,
            risk_context=risk_context,
            recovery_decision_policy=recovery_decision_policy,
            ranking_status=ranking,
            recovery_plan=recovery_plan,
        )

    ranked = rank_strategies_deterministically(support_request, RECOVERY_STRATEGIES)
    if not ranked:
        final_decision = build_final_decision(
            DENY,
            PATH_DENY,
            ranking_attempted=True,
            requires_manual_action=False,
        )
        missing_amplified_requirements = [
            requirement
            for requirement in guardrail_context.get("amplified_requirements", [])
            if requirement not in normalized_factors
        ]
        denial_reason = (
            "No recovery strategy satisfied the amplified guardrails for this issue type."
            if guardrail_context.get("reasons")
            else "No recovery strategy satisfied the non-negotiable guardrails for this issue type."
        )
        raw_recovery_plan = build_denial_plan(
            support_request,
            denial_reason,
            missing_requirements=missing_amplified_requirements,
            missing_non_negotiable_requirements=missing_amplified_requirements,
            guardrail_context=guardrail_context,
            ranking_attempted=True,
        )
        ranking = build_ranking_output(
            [],
            status=final_decision["status"],
            top_n=top_n,
            attempted=True,
        )
        explanation = build_explanation_layer(
            final_decision=final_decision,
            ranking_status=ranking,
            recovery_plan=raw_recovery_plan,
            risk_context=risk_context,
            available_factors=normalized_factors,
            strategy=None,
        )
        recovery_plan = freeze_recovery_plan(raw_recovery_plan, explanation)
        return build_result_contract(
            account_id=account_id,
            final_decision=final_decision,
            explanation=explanation,
            strategy=None,
            risk_context=risk_context,
            recovery_decision_policy=recovery_decision_policy,
            ranking_status=ranking,
            recovery_plan=recovery_plan,
        )

    chosen_entry = propose_recovery_strategy(
        support_request,
        ranked=ranked,
        top_n=top_n,
    )
    chosen_strategy = chosen_entry["strategy"]
    raw_recovery_plan = build_recovery_plan(
        support_request,
        chosen_strategy,
        guardrail_context=guardrail_context,
        ranking_attempted=True,
    )
    final_decision = raw_recovery_plan["final_decision"]
    ranking = build_ranking_output(
        ranked,
        status=final_decision["status"],
        selected_strategy_name=chosen_strategy["name"],
        top_n=top_n,
        attempted=True,
    )
    explanation = build_explanation_layer(
        final_decision=final_decision,
        ranking_status=ranking,
        recovery_plan=raw_recovery_plan,
        risk_context=risk_context,
        available_factors=normalized_factors,
        strategy=chosen_strategy,
    )
    recovery_plan = freeze_recovery_plan(raw_recovery_plan, explanation)

    history = load_history()
    if final_decision["status"] == AUTO_RECOVERY_ALLOWED:
        history[chosen_strategy["name"]] = history.get(chosen_strategy["name"], 0) + 1
        save_history(history)

    return build_result_contract(
        account_id=account_id,
        final_decision=final_decision,
        explanation=explanation,
        strategy=chosen_strategy,
        risk_context=risk_context,
        recovery_decision_policy=recovery_decision_policy,
        ranking_status=ranking,
        recovery_plan=recovery_plan,
    )
