from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Mapping, Optional


_TRUE_VALUES = {"1", "true", "t", "yes", "y", "on", "enabled"}
_FALSE_VALUES = {"0", "false", "f", "no", "n", "off", "disabled", ""}


def _clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, value))


def _coerce_bool(value: Any, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)

    normalized = str(value).strip().lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    return default


def _coerce_int(value: Any, default: int = 0) -> int:
    if value in (None, ""):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _coerce_float(value: Any, default: float = 0.0) -> float:
    if value in (None, ""):
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _normalize_region(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip().upper().replace(" ", "_")


def _coerce_csv(value: Any) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str):
        items = value.split(",")
    else:
        try:
            items = list(value)
        except TypeError:
            items = [value]

    normalized_items = []
    seen = set()
    for item in items:
        normalized = _normalize_region(item)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        normalized_items.append(normalized)
    return tuple(normalized_items)


def _coerce_mapping(raw_state: Any) -> dict[str, Any]:
    if raw_state is None:
        return {}
    if isinstance(raw_state, argparse.Namespace):
        return vars(raw_state)
    if isinstance(raw_state, Mapping):
        return dict(raw_state)
    raise TypeError("raw_state must be a mapping or argparse.Namespace")


@dataclass
class HistoricalOwnershipSignals:
    account_age_years: int
    known_regions: tuple[str, ...]
    original_creation_region: str
    original_email_match: bool
    billing_profile_match: bool
    prior_passwords_known_count: int
    prior_display_name_matches: int
    successful_recoveries_count: int
    ownership_anchor_score: int


@dataclass
class RiskSignals:
    region_mismatch: bool
    current_region_known: bool
    failed_login_attempts_24h: int
    recovery_attempts_30d: int
    proxy_vpn_detected: bool
    impossible_travel_detected: bool
    email_verified: bool
    trusted_device: bool
    mfa_enabled: bool
    takeover_pressure_score: int


@dataclass
class AbuseSignals:
    ban_history: bool
    chargeback_history: bool
    macro_flags_count: int
    linked_fraud_accounts_count: int
    player_reports_90d: int
    abuse_score: int


@dataclass
class EconomicValueSignals:
    membership_active: bool
    total_level: int
    rare_items_present: bool
    account_value_score: int
    economic_attractiveness_score: int


@dataclass
class BehavioralConsistencySignals:
    current_region_known: bool
    login_hour_deviation: float
    session_duration_delta_minutes: int
    device_consistency_score: int
    spending_pattern_match: bool
    anomaly_score: int


@dataclass
class JagexProfile:
    account_id: str
    creation_year: int
    membership_active: bool
    total_level: int
    rare_items_present: bool
    account_value_score: int
    last_login_region: str
    current_request_region: str
    failed_login_attempts_24h: int
    recovery_attempts_30d: int
    email_verified: bool
    trusted_device: bool
    mfa_enabled: bool
    ban_history: bool
    historical_login_regions: tuple[str, ...] = ()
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

    def __post_init__(self) -> None:
        current_year = datetime.utcnow().year

        self.account_id = str(self.account_id).strip()
        if not self.account_id:
            raise ValueError("account_id is required")

        self.creation_year = _clamp(
            _coerce_int(self.creation_year, current_year),
            1990,
            current_year,
        )
        self.membership_active = _coerce_bool(self.membership_active)
        self.total_level = max(0, _coerce_int(self.total_level))
        self.rare_items_present = _coerce_bool(self.rare_items_present)
        self.account_value_score = _clamp(
            _coerce_int(self.account_value_score),
            0,
            100,
        )
        self.last_login_region = _normalize_region(self.last_login_region)
        self.current_request_region = _normalize_region(self.current_request_region)
        self.failed_login_attempts_24h = max(
            0,
            _coerce_int(self.failed_login_attempts_24h),
        )
        self.recovery_attempts_30d = max(
            0,
            _coerce_int(self.recovery_attempts_30d),
        )
        self.email_verified = _coerce_bool(self.email_verified)
        self.trusted_device = _coerce_bool(self.trusted_device)
        self.mfa_enabled = _coerce_bool(self.mfa_enabled)
        self.ban_history = _coerce_bool(self.ban_history)
        self.historical_login_regions = _coerce_csv(self.historical_login_regions)
        self.original_creation_region = _normalize_region(
            self.original_creation_region
        )
        self.original_email_match = _coerce_bool(self.original_email_match)
        self.billing_profile_match = _coerce_bool(self.billing_profile_match)
        self.prior_passwords_known_count = max(
            0,
            _coerce_int(self.prior_passwords_known_count),
        )
        self.prior_display_name_matches = max(
            0,
            _coerce_int(self.prior_display_name_matches),
        )
        self.successful_recoveries_count = max(
            0,
            _coerce_int(self.successful_recoveries_count),
        )
        self.proxy_vpn_detected = _coerce_bool(self.proxy_vpn_detected)
        self.impossible_travel_detected = _coerce_bool(
            self.impossible_travel_detected
        )
        self.chargeback_history = _coerce_bool(self.chargeback_history)
        self.macro_flags_count = max(0, _coerce_int(self.macro_flags_count))
        self.linked_fraud_accounts_count = max(
            0,
            _coerce_int(self.linked_fraud_accounts_count),
        )
        self.player_reports_90d = max(0, _coerce_int(self.player_reports_90d))
        self.login_hour_deviation = abs(_coerce_float(self.login_hour_deviation))
        self.session_duration_delta_minutes = abs(
            _coerce_int(self.session_duration_delta_minutes)
        )
        self.device_consistency_score = _clamp(
            _coerce_int(self.device_consistency_score, 100),
            0,
            100,
        )
        self.spending_pattern_match = _coerce_bool(
            self.spending_pattern_match,
            default=True,
        )

    @property
    def account_age_years(self) -> int:
        return max(0, datetime.utcnow().year - self.creation_year)

    def to_identity_state(
        self,
        as_of: Optional[datetime] = None,
    ) -> dict[str, Any]:
        from .policy import recovery_decision_policy
        from .risk_scoring import compute_risk_context

        risk_context = compute_risk_context(self, as_of=as_of)
        decision_policy = recovery_decision_policy(risk_context)
        return {
            "profile": asdict(self),
            "historical_ownership": asdict(
                extract_historical_ownership_signals(self, as_of=as_of)
            ),
            "risk": asdict(extract_risk_signals(self)),
            "abuse": asdict(extract_abuse_signals(self)),
            "economic_value": asdict(extract_economic_value_signals(self)),
            "behavioral_consistency": asdict(
                extract_behavioral_consistency_signals(self)
            ),
            "risk_context": asdict(risk_context),
            "recovery_decision_policy": asdict(decision_policy),
        }


AccountIdentityProfile = JagexProfile


def _known_regions(profile: JagexProfile) -> tuple[str, ...]:
    return _coerce_csv(
        (
            *profile.historical_login_regions,
            profile.last_login_region,
            profile.original_creation_region,
        )
    )


def extract_historical_ownership_signals(
    profile: JagexProfile,
    as_of: Optional[datetime] = None,
) -> HistoricalOwnershipSignals:
    as_of = as_of or datetime.utcnow()
    account_age_years = max(0, as_of.year - profile.creation_year)
    known_regions = _known_regions(profile)

    ownership_anchor_score = 15
    ownership_anchor_score += min(account_age_years, 15)
    ownership_anchor_score += 15 if profile.original_email_match else 0
    ownership_anchor_score += 15 if profile.billing_profile_match else 0
    ownership_anchor_score += min(profile.prior_passwords_known_count * 8, 16)
    ownership_anchor_score += min(profile.prior_display_name_matches * 6, 12)
    ownership_anchor_score += min(profile.successful_recoveries_count * 4, 8)
    ownership_anchor_score += (
        8
        if profile.current_request_region
        and profile.current_request_region in known_regions
        else 0
    )
    ownership_anchor_score += (
        8
        if profile.original_creation_region
        and profile.current_request_region == profile.original_creation_region
        else 0
    )

    return HistoricalOwnershipSignals(
        account_age_years=account_age_years,
        known_regions=known_regions,
        original_creation_region=profile.original_creation_region,
        original_email_match=profile.original_email_match,
        billing_profile_match=profile.billing_profile_match,
        prior_passwords_known_count=profile.prior_passwords_known_count,
        prior_display_name_matches=profile.prior_display_name_matches,
        successful_recoveries_count=profile.successful_recoveries_count,
        ownership_anchor_score=_clamp(ownership_anchor_score, 0, 100),
    )


def extract_risk_signals(profile: JagexProfile) -> RiskSignals:
    known_regions = _known_regions(profile)
    region_mismatch = (
        bool(profile.last_login_region)
        and bool(profile.current_request_region)
        and profile.last_login_region != profile.current_request_region
    )
    current_region_known = (
        bool(profile.current_request_region)
        and profile.current_request_region in known_regions
    )

    takeover_pressure_score = 0
    takeover_pressure_score += 12 if region_mismatch else 0
    takeover_pressure_score += (
        10 if profile.current_request_region and not current_region_known else 0
    )
    takeover_pressure_score += min(profile.failed_login_attempts_24h * 4, 24)
    takeover_pressure_score += min(profile.recovery_attempts_30d * 5, 25)
    takeover_pressure_score += 12 if profile.proxy_vpn_detected else 0
    takeover_pressure_score += 15 if profile.impossible_travel_detected else 0
    takeover_pressure_score += 10 if not profile.email_verified else 0
    takeover_pressure_score += 8 if not profile.trusted_device else -6
    takeover_pressure_score += 8 if not profile.mfa_enabled else -6
    takeover_pressure_score += 4 if not current_region_known else -4

    return RiskSignals(
        region_mismatch=region_mismatch,
        current_region_known=current_region_known,
        failed_login_attempts_24h=profile.failed_login_attempts_24h,
        recovery_attempts_30d=profile.recovery_attempts_30d,
        proxy_vpn_detected=profile.proxy_vpn_detected,
        impossible_travel_detected=profile.impossible_travel_detected,
        email_verified=profile.email_verified,
        trusted_device=profile.trusted_device,
        mfa_enabled=profile.mfa_enabled,
        takeover_pressure_score=_clamp(takeover_pressure_score, 0, 100),
    )


def extract_abuse_signals(profile: JagexProfile) -> AbuseSignals:
    abuse_score = 0
    abuse_score += 25 if profile.ban_history else 0
    abuse_score += 20 if profile.chargeback_history else 0
    abuse_score += min(profile.macro_flags_count * 10, 30)
    abuse_score += min(profile.linked_fraud_accounts_count * 12, 24)
    abuse_score += min(profile.player_reports_90d * 2, 10)

    return AbuseSignals(
        ban_history=profile.ban_history,
        chargeback_history=profile.chargeback_history,
        macro_flags_count=profile.macro_flags_count,
        linked_fraud_accounts_count=profile.linked_fraud_accounts_count,
        player_reports_90d=profile.player_reports_90d,
        abuse_score=_clamp(abuse_score, 0, 100),
    )


def extract_economic_value_signals(profile: JagexProfile) -> EconomicValueSignals:
    attractiveness = profile.account_value_score
    attractiveness += 10 if profile.rare_items_present else 0
    attractiveness += 5 if profile.membership_active else 0
    if profile.total_level >= 2000:
        attractiveness += 10
    elif profile.total_level >= 1500:
        attractiveness += 7
    elif profile.total_level >= 1000:
        attractiveness += 4

    return EconomicValueSignals(
        membership_active=profile.membership_active,
        total_level=profile.total_level,
        rare_items_present=profile.rare_items_present,
        account_value_score=profile.account_value_score,
        economic_attractiveness_score=_clamp(attractiveness, 0, 100),
    )


def extract_behavioral_consistency_signals(
    profile: JagexProfile,
) -> BehavioralConsistencySignals:
    current_region_known = (
        bool(profile.current_request_region)
        and profile.current_request_region in _known_regions(profile)
    )

    anomaly_score = 0
    anomaly_score += min(int(profile.login_hour_deviation * 4), 24)
    anomaly_score += min(
        (profile.session_duration_delta_minutes // 15) * 2,
        20,
    )
    anomaly_score += round((100 - profile.device_consistency_score) * 0.4)
    anomaly_score += 8 if not profile.spending_pattern_match else 0
    anomaly_score += (
        10
        if profile.current_request_region and not current_region_known
        else 0
    )

    return BehavioralConsistencySignals(
        current_region_known=current_region_known,
        login_hour_deviation=profile.login_hour_deviation,
        session_duration_delta_minutes=profile.session_duration_delta_minutes,
        device_consistency_score=profile.device_consistency_score,
        spending_pattern_match=profile.spending_pattern_match,
        anomaly_score=_clamp(anomaly_score, 0, 100),
    )


def normalize_cli_identity_state(raw_state: Any) -> dict[str, Any]:
    raw_state = _coerce_mapping(raw_state)
    current_year = datetime.utcnow().year

    aliases = {
        "id": "account_id",
        "created": "creation_year",
        "failed_logins": "failed_login_attempts_24h",
        "recovery_attempts": "recovery_attempts_30d",
        "known_regions": "historical_login_regions",
        "display_name_matches": "prior_display_name_matches",
        "passwords_known": "prior_passwords_known_count",
        "device_score": "device_consistency_score",
        "session_delta": "session_duration_delta_minutes",
        "login_hour_delta": "login_hour_deviation",
        "fraud_links": "linked_fraud_accounts_count",
        "reports_90d": "player_reports_90d",
    }

    for alias, canonical in aliases.items():
        if alias in raw_state and canonical not in raw_state:
            raw_state[canonical] = raw_state[alias]

    return {
        "account_id": str(raw_state.get("account_id") or "").strip(),
        "creation_year": _coerce_int(
            raw_state.get("creation_year"),
            default=current_year,
        ),
        "membership_active": _coerce_bool(raw_state.get("membership_active")),
        "total_level": _coerce_int(raw_state.get("total_level")),
        "rare_items_present": _coerce_bool(raw_state.get("rare_items_present")),
        "account_value_score": _coerce_int(raw_state.get("account_value_score")),
        "last_login_region": _normalize_region(raw_state.get("last_login_region")),
        "current_request_region": _normalize_region(
            raw_state.get("current_request_region")
        ),
        "failed_login_attempts_24h": _coerce_int(
            raw_state.get("failed_login_attempts_24h")
        ),
        "recovery_attempts_30d": _coerce_int(
            raw_state.get("recovery_attempts_30d")
        ),
        "email_verified": _coerce_bool(raw_state.get("email_verified")),
        "trusted_device": _coerce_bool(raw_state.get("trusted_device")),
        "mfa_enabled": _coerce_bool(raw_state.get("mfa_enabled")),
        "ban_history": _coerce_bool(raw_state.get("ban_history")),
        "historical_login_regions": _coerce_csv(
            raw_state.get("historical_login_regions")
        ),
        "original_creation_region": _normalize_region(
            raw_state.get("original_creation_region")
        ),
        "original_email_match": _coerce_bool(
            raw_state.get("original_email_match")
        ),
        "billing_profile_match": _coerce_bool(
            raw_state.get("billing_profile_match")
        ),
        "prior_passwords_known_count": _coerce_int(
            raw_state.get("prior_passwords_known_count")
        ),
        "prior_display_name_matches": _coerce_int(
            raw_state.get("prior_display_name_matches")
        ),
        "successful_recoveries_count": _coerce_int(
            raw_state.get("successful_recoveries_count")
        ),
        "proxy_vpn_detected": _coerce_bool(raw_state.get("proxy_vpn_detected")),
        "impossible_travel_detected": _coerce_bool(
            raw_state.get("impossible_travel_detected")
        ),
        "chargeback_history": _coerce_bool(raw_state.get("chargeback_history")),
        "macro_flags_count": _coerce_int(raw_state.get("macro_flags_count")),
        "linked_fraud_accounts_count": _coerce_int(
            raw_state.get("linked_fraud_accounts_count")
        ),
        "player_reports_90d": _coerce_int(raw_state.get("player_reports_90d")),
        "login_hour_deviation": _coerce_float(
            raw_state.get("login_hour_deviation")
        ),
        "session_duration_delta_minutes": _coerce_int(
            raw_state.get("session_duration_delta_minutes")
        ),
        "device_consistency_score": _coerce_int(
            raw_state.get("device_consistency_score"),
            default=100,
        ),
        "spending_pattern_match": _coerce_bool(
            raw_state.get("spending_pattern_match"),
            default=True,
        ),
    }


def build_account_identity_profile(raw_state: Any) -> JagexProfile:
    return JagexProfile(**normalize_cli_identity_state(raw_state))


def build_structured_identity_state(
    raw_state: Any,
    as_of: Optional[datetime] = None,
) -> dict[str, Any]:
    profile = build_account_identity_profile(raw_state)
    return profile.to_identity_state(as_of=as_of)


__all__ = [
    "AbuseSignals",
    "AccountIdentityProfile",
    "BehavioralConsistencySignals",
    "EconomicValueSignals",
    "HistoricalOwnershipSignals",
    "JagexProfile",
    "RiskSignals",
    "build_account_identity_profile",
    "build_structured_identity_state",
    "extract_abuse_signals",
    "extract_behavioral_consistency_signals",
    "extract_economic_value_signals",
    "extract_historical_ownership_signals",
    "extract_risk_signals",
    "normalize_cli_identity_state",
]
