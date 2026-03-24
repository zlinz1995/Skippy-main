from dataclasses import asdict
from typing import Any, Mapping

from ..audit.audit_log import load_history
from ..contract import build_ranking_candidate, build_ranking_status
from ..decision import (
    AUTO_RECOVERY_ALLOWED,
    MANUAL_REVIEW_RECOMMENDED,
    MANUAL_REVIEW_REQUIRED,
    PATH_AUTOMATED_RECOVERY,
    PATH_MANUAL_REVIEW,
    STEP_UP_REQUIRED,
    build_final_decision,
    is_ranking_allowed,
)
from ..identity import (
    build_account_identity_profile,
    build_recovery_decision_policy,
    build_structured_identity_state,
)
from .recovery_strategies import MANUAL_REVIEW_ISSUE_TYPES, MIN_REQUIRED


PROFILE_ANCHOR_THRESHOLD = 65
PRIMARY_ANCHOR_FACTORS = set(MIN_REQUIRED).union({"identity_document"})


def normalize_available_factors(available_factors):
    normalized = []
    seen = set()
    for factor in available_factors or []:
        value = str(factor).lower()
        if not value or value in seen:
            continue
        seen.add(value)
        normalized.append(value)
    return normalized


def normalize_identity_state(raw_identity_state, account_id=None):
    if not raw_identity_state:
        return None

    if hasattr(raw_identity_state, "to_identity_state"):
        return raw_identity_state.to_identity_state()

    if isinstance(raw_identity_state, Mapping):
        candidate = dict(raw_identity_state)
        if "risk_context" in candidate and "profile" in candidate:
            if "recovery_decision_policy" not in candidate:
                candidate["recovery_decision_policy"] = asdict(
                    build_recovery_decision_policy(candidate["risk_context"])
                )
            return candidate
        if account_id and "account_id" not in candidate:
            candidate["account_id"] = account_id
        return build_structured_identity_state(candidate)

    raise TypeError(
        "identity_profile must be a JagexProfile-compatible object or mapping"
    )


def derive_identity_factors(identity_state):
    if not identity_state:
        return []

    profile = identity_state.get("profile", {})
    derived_factors = []
    if profile.get("trusted_device"):
        derived_factors.append("trusted_device")
    return derived_factors


def derive_internal_priority(support_request):
    issue_type = str(support_request.get("issue_type") or "general_support").lower()
    issue_description = str(
        support_request.get("issue_description") or ""
    ).lower()
    available_factors = set(
        normalize_available_factors(support_request.get("available_factors", []))
    )
    primary_anchor_count = len(available_factors.intersection(MIN_REQUIRED))

    identity_state = support_request.get("identity_state")
    if identity_state:
        decision_policy = identity_state.get("recovery_decision_policy", {})
        if decision_policy.get("status") in {
            MANUAL_REVIEW_RECOMMENDED,
            MANUAL_REVIEW_REQUIRED,
        }:
            return "high"

    if issue_type in {"ownership_dispute", "high_risk_recovery", "suspicious_login"}:
        return "high"

    if any(
        keyword in issue_description
        for keyword in (
            "fraud",
            "compromise",
            "compromised",
            "hijack",
            "phish",
            "stolen",
            "attacker",
            "takeover",
        )
    ):
        return "high"

    if issue_type == "general_support":
        return "low"

    if issue_type in {"password_reset", "account_unlock", "mfa_reset"}:
        if primary_anchor_count >= 2:
            return "low"
        return "normal"

    return "normal"


def normalize_support_request(support_request):
    if isinstance(support_request, str):
        normalized_request = {
            "issue_type": "general_support",
            "issue_description": support_request,
            "available_factors": [],
            "priority": None,
            "identity_state": None,
        }
        normalized_request["priority"] = derive_internal_priority(normalized_request)
        return normalized_request

    support_request = dict(support_request or {})
    account_id = support_request.get("account_id")

    raw_identity_profile = (
        support_request.get("identity_profile") or support_request.get("profile")
    )
    if raw_identity_profile is not None:
        identity_profile = (
            raw_identity_profile
            if hasattr(raw_identity_profile, "to_identity_state")
            else build_account_identity_profile(
                {
                    **dict(raw_identity_profile),
                    **(
                        {"account_id": account_id}
                        if account_id and "account_id" not in raw_identity_profile
                        else {}
                    ),
                }
            )
        )
        identity_state = identity_profile.to_identity_state()
    else:
        identity_state = normalize_identity_state(
            support_request.get("identity_state"),
            account_id=account_id,
        )

    available_factors = normalize_available_factors(
        [
            *support_request.get("available_factors", []),
            *derive_identity_factors(identity_state),
        ]
    )

    normalized_request = {
        "issue_type": str(
            support_request.get("issue_type")
            or support_request.get("issue")
            or "general_support"
        ).lower(),
        "issue_description": str(support_request.get("issue_description") or ""),
        "available_factors": available_factors,
        "identity_state": identity_state,
    }
    internal_priority = support_request.get("priority")
    normalized_request["priority"] = (
        str(internal_priority).lower()
        if internal_priority
        else derive_internal_priority(normalized_request)
    )
    return normalized_request


def supports_issue_type(strategy, issue_type):
    return issue_type in {
        str(candidate).lower()
        for candidate in strategy.get("issue_types", [])
    }


def has_primary_identity_anchor(available_factors, identity_state=None):
    available_factors = set(normalize_available_factors(available_factors))
    if any(factor in available_factors for factor in PRIMARY_ANCHOR_FACTORS):
        return True

    if not identity_state:
        return False

    risk_context = identity_state.get("risk_context", {})
    historical = identity_state.get("historical_ownership", {})
    return any(
        (
            risk_context.get("ownership_confidence_score", 0)
            >= PROFILE_ANCHOR_THRESHOLD,
            historical.get("original_email_match")
            and historical.get("billing_profile_match"),
        )
    )


def derive_guardrail_context(support_request):
    identity_state = support_request.get("identity_state")
    available_factors = set(
        normalize_available_factors(support_request.get("available_factors", []))
    )
    issue_type = str(
        support_request.get("issue_type") or "general_support"
    ).lower()

    if not identity_state:
        if issue_type in MANUAL_REVIEW_ISSUE_TYPES:
            return {
                "identity_state": None,
                "risk_context": None,
                "recovery_decision_policy": None,
                "amplified_requirements": [],
                "missing_step_up_requirements": [],
                "ranking_allowed": False,
                "final_decision": build_final_decision(
                    MANUAL_REVIEW_REQUIRED,
                    PATH_MANUAL_REVIEW,
                ),
                "reasons": ["issue_type_requires_manual_review"],
            }

        return {
            "identity_state": None,
            "risk_context": None,
            "recovery_decision_policy": None,
            "amplified_requirements": [],
            "missing_step_up_requirements": [],
            "ranking_allowed": True,
            "final_decision": build_final_decision(
                AUTO_RECOVERY_ALLOWED,
                PATH_AUTOMATED_RECOVERY,
            ),
            "reasons": [],
        }

    risk_context = identity_state.get("risk_context", {})
    decision_policy = identity_state.get("recovery_decision_policy", {})
    status = decision_policy.get("status") or AUTO_RECOVERY_ALLOWED
    path = decision_policy.get("path") or PATH_AUTOMATED_RECOVERY
    reasons = list(decision_policy.get("reasons", []))
    amplified_requirements = list(decision_policy.get("step_up_requirements", []))
    missing_step_up_requirements = [
        requirement
        for requirement in amplified_requirements
        if requirement not in available_factors
    ]

    if issue_type in MANUAL_REVIEW_ISSUE_TYPES:
        status = MANUAL_REVIEW_REQUIRED
        path = PATH_MANUAL_REVIEW
        reasons.append("issue_type_requires_manual_review")
    elif status == STEP_UP_REQUIRED and not missing_step_up_requirements:
        status = AUTO_RECOVERY_ALLOWED
        path = PATH_AUTOMATED_RECOVERY

    return {
        "identity_state": identity_state,
        "risk_context": risk_context,
        "recovery_decision_policy": decision_policy,
        "amplified_requirements": amplified_requirements,
        "missing_step_up_requirements": missing_step_up_requirements,
        "ranking_allowed": is_ranking_allowed(status),
        "final_decision": build_final_decision(status, path),
        "reasons": list(dict.fromkeys(reasons)),
    }


def policy_blocks_strategy_ranking(guardrail_context):
    if not guardrail_context:
        return False
    return not guardrail_context.get("ranking_allowed", True)


def evaluate_strategy_requirements(
    strategy,
    available_factors,
    guardrail_context=None,
):
    available_factors = set(normalize_available_factors(available_factors))
    requirements = [
        str(requirement).lower()
        for requirement in strategy.get("requirements", [])
    ]
    non_negotiable_requirements = [
        str(requirement).lower()
        for requirement in strategy.get(
            "non_negotiable_requirements",
            requirements,
        )
    ]
    applied_amplification = []
    blocked_reasons = []

    if guardrail_context:
        applied_amplification = list(
            guardrail_context.get("amplified_requirements", [])
        )
        requirements = sorted(set(requirements + applied_amplification))
        non_negotiable_requirements = sorted(
            set(non_negotiable_requirements + applied_amplification)
        )
        if policy_blocks_strategy_ranking(guardrail_context):
            blocked_reasons.append(
                guardrail_context.get("final_decision", {}).get(
                    "status",
                    "RANKING_BLOCKED",
                )
            )

    missing_requirements = [
        requirement
        for requirement in requirements
        if requirement not in available_factors
    ]
    missing_non_negotiable_requirements = [
        requirement
        for requirement in non_negotiable_requirements
        if requirement not in available_factors
    ]

    return {
        "requirements": requirements,
        "non_negotiable_requirements": non_negotiable_requirements,
        "matched_requirements": len(requirements) - len(missing_requirements),
        "missing_requirements": missing_requirements,
        "missing_non_negotiable_requirements": missing_non_negotiable_requirements,
        "satisfies_non_negotiable_requirements": (
            not missing_non_negotiable_requirements and not blocked_reasons
        ),
        "applied_amplification": applied_amplification,
        "blocked_reasons": blocked_reasons,
    }


def compute_strategy_risk_modifier(strategy, guardrail_context):
    if not guardrail_context or not guardrail_context.get("risk_context"):
        return 0, []

    risk_context = guardrail_context["risk_context"]
    identity_state = guardrail_context["identity_state"] or {}
    profile = identity_state.get("profile", {})
    requirements = {
        str(requirement).lower()
        for requirement in strategy.get("requirements", [])
    }

    modifier = 0
    reasons = []

    if risk_context.get("takeover_risk_score", 0) >= 60:
        if "trusted_device" in requirements and profile.get("trusted_device"):
            if not risk_context.get("region_mismatch"):
                modifier += 6
                reasons.append("trusted_device_alignment")
        if "email_access" in requirements and not identity_state.get(
            "historical_ownership",
            {},
        ).get("original_email_match"):
            modifier -= 4
            reasons.append("weak_email_ownership")
        if "phone_access" in requirements and risk_context.get("region_mismatch"):
            modifier -= 3
            reasons.append("phone_channel_takeover_risk")

    if risk_context.get("ownership_confidence_score", 0) >= 70:
        if requirements.intersection({"email_access", "trusted_device"}):
            modifier += 4
            reasons.append("strong_ownership_alignment")

    if risk_context.get("ownership_confidence_score", 0) <= 35:
        modifier -= 8
        reasons.append("weak_ownership_penalty")

    if risk_context.get("economic_attractiveness_score", 0) >= 75:
        modifier -= 3
        reasons.append("high_value_target_penalty")

    if risk_context.get("behavioral_anomaly_score", 0) >= 50:
        if "recent_activity" in requirements:
            modifier += 4
            reasons.append("behavioral_review_bonus")

    return modifier, reasons


def sort_ranked_entries_deterministically(ranked_entries):
    ranked_entries.sort(
        key=lambda entry: (
            -entry["score"],
            -entry["base_score"],
            entry["strategy"].get("risk", 0),
            entry["strategy"]["name"],
        )
    )
    for index, entry in enumerate(ranked_entries, start=1):
        entry["deterministic_rank"] = index
    return ranked_entries


def limit_ranked_strategies(ranked_entries, top_n=3):
    if top_n is None:
        return list(ranked_entries)
    if top_n <= 0:
        return []
    return list(ranked_entries[:top_n])


def build_ranking_output(
    ranked_entries,
    status,
    selected_strategy_name=None,
    top_n=3,
    attempted=True,
):
    visible_entries = limit_ranked_strategies(ranked_entries or [], top_n=top_n)
    candidates = []

    for entry in visible_entries:
        requirement_evaluation = entry.get("requirement_evaluation", {})
        candidates.append(
            build_ranking_candidate(
                strategy=entry["strategy"]["name"],
                score=entry["score"],
                deterministic_rank=entry.get("deterministic_rank"),
                base_score=entry.get("base_score"),
                risk_modifier=entry.get("risk_modifier", 0),
                history_modifier=entry.get("history_modifier", 0),
                applied_guardrails=entry.get(
                    "guardrail_amplification",
                    [],
                ),
                missing_requirements=requirement_evaluation.get(
                    "missing_requirements",
                    [],
                ),
                requires_step_up=bool(
                    requirement_evaluation.get("missing_requirements")
                ),
                selected=entry["strategy"]["name"] == selected_strategy_name,
            )
        )

    return build_ranking_status(
        status=status,
        attempted=attempted,
        candidate_limit=top_n,
        ranked_candidates_total=len(ranked_entries or []),
        selected_strategy=selected_strategy_name,
        candidates=candidates,
    )


def rank_strategies_deterministically(support_request, recovery_strategies):
    history = load_history()
    support_request = normalize_support_request(support_request)
    available_factors = set(support_request["available_factors"])
    guardrail_context = derive_guardrail_context(support_request)

    if policy_blocks_strategy_ranking(guardrail_context):
        return []

    if not has_primary_identity_anchor(
        available_factors,
        identity_state=support_request.get("identity_state"),
    ):
        return []

    issue_type = support_request["issue_type"]
    issue_description = support_request["issue_description"].lower()
    priority = support_request["priority"]

    ranked = []
    for strategy in recovery_strategies:
        if not supports_issue_type(strategy, issue_type):
            continue

        requirement_evaluation = evaluate_strategy_requirements(
            strategy,
            available_factors,
            guardrail_context=guardrail_context,
        )
        if not requirement_evaluation["satisfies_non_negotiable_requirements"]:
            continue

        base_score = 0
        matched_requirements = requirement_evaluation["matched_requirements"]
        missing_requirements = len(requirement_evaluation["missing_requirements"])
        base_score += matched_requirements * 4
        base_score -= missing_requirements * 3

        base_score += 5
        if any(
            tag in issue_description
            for tag in strategy.get("issue_types", [])
        ):
            base_score += 2

        if priority == "high" and strategy.get("risk", 0) <= 15:
            base_score += 2
        if priority == "low" and strategy.get("risk", 0) >= 25:
            base_score -= 2

        base_score -= strategy.get("risk", 0) // 10
        risk_modifier, risk_modifier_reasons = compute_strategy_risk_modifier(
            strategy,
            guardrail_context,
        )
        history_modifier = history.get(strategy["name"], 0)
        score = base_score + risk_modifier + history_modifier

        ranked.append(
            {
                "score": score,
                "base_score": base_score,
                "risk_modifier": risk_modifier,
                "risk_modifier_reasons": risk_modifier_reasons,
                "history_modifier": history_modifier,
                "strategy": strategy,
                "requirement_evaluation": requirement_evaluation,
                "guardrail_amplification": sorted(
                    set(
                        requirement_evaluation["applied_amplification"]
                        + list(guardrail_context.get("amplified_requirements", []))
                    )
                ),
                "guardrail_context": {
                    "final_decision": guardrail_context.get("final_decision"),
                    "reasons": list(guardrail_context.get("reasons", [])),
                },
            }
        )

    return sort_ranked_entries_deterministically(ranked)
