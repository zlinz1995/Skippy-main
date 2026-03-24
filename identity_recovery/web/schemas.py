from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, conint


DecisionStatus = Literal[
    "AUTO_RECOVERY_ALLOWED",
    "STEP_UP_REQUIRED",
    "COOLDOWN_REQUIRED",
    "MANUAL_REVIEW_RECOMMENDED",
    "MANUAL_REVIEW_REQUIRED",
    "DENY",
]

DecisionPath = Literal[
    "automated_recovery",
    "step_up_verification",
    "cooldown",
    "manual_review",
    "deny",
]

RiskSeverity = Literal["low", "moderate", "high", "critical"]
PriorityLevel = Literal["low", "normal", "high"]


class StrictModel(BaseModel):
    class Config:
        extra = "forbid"


def model_dump_compat(model: BaseModel, **kwargs) -> dict[str, Any]:
    if hasattr(model, "model_dump"):
        return model.model_dump(**kwargs)
    return model.dict(**kwargs)


class IdentityProfileInput(StrictModel):
    account_id: Optional[str] = None
    creation_year: Optional[int] = None
    membership_active: bool = False
    total_level: int = 0
    rare_items_present: bool = False
    account_value_score: int = 0
    last_login_region: str = ""
    current_request_region: str = ""
    failed_login_attempts_24h: int = 0
    recovery_attempts_30d: int = 0
    email_verified: bool = False
    trusted_device: bool = False
    mfa_enabled: bool = False
    ban_history: bool = False
    historical_login_regions: list[str] = Field(default_factory=list)
    original_creation_region: str = ""
    original_email_match: bool = False
    billing_profile_match: bool = False
    prior_passwords_known_count: int = 0
    prior_display_name_matches: int = 0
    successful_recoveries_count: int = 0
    proxy_vpn_detected: bool = False
    impossible_travel_detected: bool = False
    chargeback_history: bool = False
    macro_flags_count: int = 0
    linked_fraud_accounts_count: int = 0
    player_reports_90d: int = 0
    login_hour_deviation: float = 0.0
    session_duration_delta_minutes: int = 0
    device_consistency_score: int = 100
    spending_pattern_match: bool = True


class StructuredIdentityStateInput(StrictModel):
    profile: Optional[IdentityProfileInput] = None
    historical_ownership: Optional[dict[str, Any]] = None
    risk: Optional[dict[str, Any]] = None
    abuse: Optional[dict[str, Any]] = None
    economic_value: Optional[dict[str, Any]] = None
    behavioral_consistency: Optional[dict[str, Any]] = None
    risk_context: Optional["RiskContext"] = None
    recovery_decision_policy: Optional["RecoveryDecisionPolicy"] = None


class RecoveryRequest(StrictModel):
    account_id: str = Field(..., min_length=1)
    issue_type: str = Field(default="general_support", min_length=1)
    available_factors: list[str] = Field(default_factory=list)
    issue_description: str = ""
    priority: Optional[PriorityLevel] = None
    identity_profile: Optional[IdentityProfileInput] = None
    identity_state: Optional[StructuredIdentityStateInput] = None
    top_n: conint(ge=0) = 3

    def to_engine_kwargs(self) -> dict[str, Any]:
        return model_dump_compat(self, exclude_none=True)


class FinalDecision(StrictModel):
    status: DecisionStatus
    path: DecisionPath
    ranking_attempted: bool
    requires_manual_action: bool


class Explanation(StrictModel):
    risk_summary: str
    ownership_summary: str
    decision_summary: str
    next_required_action: str


class RiskContext(StrictModel):
    account_id: str
    account_age_years: int
    ownership_confidence_score: int
    takeover_risk_score: int
    abuse_risk_score: int
    economic_attractiveness_score: int
    behavioral_anomaly_score: int
    overall_risk_score: int
    severity: RiskSeverity
    region_mismatch: bool
    flags: list[str]


class RecoveryDecisionPolicy(StrictModel):
    account_id: str
    risk_severity: RiskSeverity
    status: DecisionStatus
    path: DecisionPath
    ranking_allowed: bool
    requires_manual_action: bool
    cooldown_minutes: int
    step_up_requirements: list[str]
    reasons: list[str]


class RankingCandidate(StrictModel):
    strategy: str
    score: int
    deterministic_rank: int
    base_score: int
    risk_modifier: int
    history_modifier: int
    applied_guardrails: list[str]
    missing_requirements: list[str]
    requires_step_up: bool
    selected: bool


class RankingStatus(StrictModel):
    status: DecisionStatus
    attempted: bool
    candidate_limit: Optional[int]
    ranked_candidates_total: int
    selected_strategy: Optional[str]
    candidates: list[RankingCandidate]


class Guardrails(StrictModel):
    amplified_requirements: list[str]
    missing_step_up_requirements: list[str]
    reasons: list[str]


class RecoveryPlan(StrictModel):
    final_decision: FinalDecision
    explanation: Explanation
    issue_type: Optional[str]
    selected_strategy: Optional[str]
    risk: Optional[int]
    requirements: list[str]
    missing_requirements: list[str]
    missing_non_negotiable_requirements: list[str]
    guardrails: Guardrails
    risk_context: Optional[RiskContext]
    recovery_decision_policy: Optional[RecoveryDecisionPolicy]
    recommended_actions: list[str]
    plan_reason: str


class RecoveryResult(StrictModel):
    account_id: str
    final_decision: FinalDecision
    explanation: Explanation
    strategy: Optional[dict[str, Any]]
    risk_context: Optional[RiskContext]
    recovery_decision_policy: Optional[RecoveryDecisionPolicy]
    ranking_status: RankingStatus
    recovery_plan: RecoveryPlan


__all__ = [
    "RecoveryRequest",
    "RecoveryResult",
    "model_dump_compat",
]
