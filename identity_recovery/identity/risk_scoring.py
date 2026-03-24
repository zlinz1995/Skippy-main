from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional

from .jagex_profile import (
    JagexProfile,
    _clamp,
    _coerce_bool,
    _coerce_int,
    extract_abuse_signals,
    extract_behavioral_consistency_signals,
    extract_economic_value_signals,
    extract_historical_ownership_signals,
    extract_risk_signals,
)


@dataclass
class RiskContext:
    account_id: str
    account_age_years: int
    ownership_confidence_score: int
    takeover_risk_score: int
    abuse_risk_score: int
    economic_attractiveness_score: int
    behavioral_anomaly_score: int
    overall_risk_score: int
    severity: str
    region_mismatch: bool
    flags: tuple[str, ...]


def compute_risk_context(
    profile: JagexProfile,
    as_of: Optional[object] = None,
) -> RiskContext:
    historical = extract_historical_ownership_signals(profile, as_of=as_of)
    risk = extract_risk_signals(profile)
    abuse = extract_abuse_signals(profile)
    economic = extract_economic_value_signals(profile)
    behavioral = extract_behavioral_consistency_signals(profile)

    ownership_gap = 100 - historical.ownership_anchor_score
    base_risk_score = (
        (risk.takeover_pressure_score * 0.35)
        + (abuse.abuse_score * 0.25)
        + (behavioral.anomaly_score * 0.15)
        + (ownership_gap * 0.15)
    )
    # Economic attractiveness increases consequence exposure rather than
    # serving as direct compromise evidence.
    economic_exposure_multiplier = 1.0 + (
        economic.economic_attractiveness_score / 100.0
    ) * 0.15
    overall_risk_score = round(base_risk_score * economic_exposure_multiplier)
    overall_risk_score = _clamp(overall_risk_score, 0, 100)

    if overall_risk_score >= 75:
        severity = "critical"
    elif overall_risk_score >= 50:
        severity = "high"
    elif overall_risk_score >= 25:
        severity = "moderate"
    else:
        severity = "low"

    flags = []
    if risk.region_mismatch:
        flags.append("region_mismatch")
    if not risk.current_region_known and profile.current_request_region:
        flags.append("unknown_request_region")
    if profile.failed_login_attempts_24h >= 5:
        flags.append("failed_login_spike")
    if profile.recovery_attempts_30d >= 3:
        flags.append("recovery_attempt_spike")
    if profile.proxy_vpn_detected:
        flags.append("proxy_or_vpn_detected")
    if profile.impossible_travel_detected:
        flags.append("impossible_travel")
    if profile.chargeback_history:
        flags.append("chargeback_history")
    if profile.ban_history:
        flags.append("ban_history")
    if profile.macro_flags_count > 0:
        flags.append("macro_behavior_history")
    if economic.economic_attractiveness_score >= 75:
        flags.append("high_value_target")
    if behavioral.anomaly_score >= 50:
        flags.append("behavioral_anomaly")
    if historical.ownership_anchor_score <= 35:
        flags.append("weak_ownership_history")

    return RiskContext(
        account_id=profile.account_id,
        account_age_years=historical.account_age_years,
        ownership_confidence_score=historical.ownership_anchor_score,
        takeover_risk_score=risk.takeover_pressure_score,
        abuse_risk_score=abuse.abuse_score,
        economic_attractiveness_score=economic.economic_attractiveness_score,
        behavioral_anomaly_score=behavioral.anomaly_score,
        overall_risk_score=overall_risk_score,
        severity=severity,
        region_mismatch=risk.region_mismatch,
        flags=tuple(flags),
    )


def coerce_risk_context(raw_context: Any) -> RiskContext:
    if isinstance(raw_context, RiskContext):
        return raw_context
    if not isinstance(raw_context, Mapping):
        raise TypeError("raw_context must be a RiskContext or mapping")

    severity = str(raw_context.get("severity") or "low").lower()
    if severity not in {"low", "moderate", "high", "critical"}:
        severity = "low"

    return RiskContext(
        account_id=str(raw_context.get("account_id") or "").strip(),
        account_age_years=max(0, _coerce_int(raw_context.get("account_age_years"))),
        ownership_confidence_score=_clamp(
            _coerce_int(raw_context.get("ownership_confidence_score")),
            0,
            100,
        ),
        takeover_risk_score=_clamp(
            _coerce_int(raw_context.get("takeover_risk_score")),
            0,
            100,
        ),
        abuse_risk_score=_clamp(
            _coerce_int(raw_context.get("abuse_risk_score")),
            0,
            100,
        ),
        economic_attractiveness_score=_clamp(
            _coerce_int(raw_context.get("economic_attractiveness_score")),
            0,
            100,
        ),
        behavioral_anomaly_score=_clamp(
            _coerce_int(raw_context.get("behavioral_anomaly_score")),
            0,
            100,
        ),
        overall_risk_score=_clamp(
            _coerce_int(raw_context.get("overall_risk_score")),
            0,
            100,
        ),
        severity=severity,
        region_mismatch=_coerce_bool(raw_context.get("region_mismatch")),
        flags=tuple(str(flag) for flag in raw_context.get("flags", ()) if str(flag)),
    )


__all__ = [
    "RiskContext",
    "coerce_risk_context",
    "compute_risk_context",
]
