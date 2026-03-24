from __future__ import annotations

import unittest
from datetime import datetime
from unittest.mock import patch

from identity_recovery import (
    EXPLANATION_FIELDS,
    FINAL_DECISION_FIELDS,
    RANKING_CANDIDATE_FIELDS,
    RANKING_STATUS_FIELDS,
    RECOVERY_DECISION_POLICY_FIELDS,
    RECOVERY_PLAN_FIELDS,
    RESULT_FIELDS,
    RISK_CONTEXT_FIELDS,
    process_recovery_request,
)


class FixedDateTime(datetime):
    @classmethod
    def utcnow(cls):
        return cls(2026, 1, 1)


EMAIL_STRATEGY = {
    "name": "Email Verification",
    "requirements": ["email_access"],
    "non_negotiable_requirements": ["email_access"],
    "risk": 10,
    "issue_types": ["account_unlock", "password_reset", "general_support"],
    "steps": [
        "Send a one-time verification code to the registered email address.",
        "Validate the code before allowing a password reset or account unlock.",
    ],
}

AUTO_EXPLANATION = {
    "risk_summary": (
        "No structured risk context was provided; the decision relied on the "
        "issue type and available recovery factors."
    ),
    "ownership_summary": (
        "Ownership evidence is limited to recovery factors: email_access."
    ),
    "decision_summary": (
        "Deterministic ranking selected Email Verification and the final "
        "decision is AUTO_RECOVERY_ALLOWED."
    ),
    "next_required_action": (
        "Send a one-time verification code to the registered email address."
    ),
}

DENY_EXPLANATION = {
    "risk_summary": (
        "No structured risk context was provided; the decision relied on the "
        "issue type and available recovery factors."
    ),
    "ownership_summary": "No ownership anchor or recovery factors were supplied.",
    "decision_summary": (
        "Deterministic ranking was skipped because the request did not satisfy "
        "the minimum ownership guardrails."
    ),
    "next_required_action": (
        "Do not proceed with recovery until verified ownership factors satisfy "
        "the hard guardrails."
    ),
}

MANUAL_REVIEW_REQUIRED_EXPLANATION = {
    "risk_summary": (
        "No structured risk context was provided; the decision relied on the "
        "issue type and available recovery factors."
    ),
    "ownership_summary": (
        "Ownership evidence is limited to recovery factors: identity_document."
    ),
    "decision_summary": (
        "Deterministic ranking was skipped because manual review is required."
    ),
    "next_required_action": (
        "Escalate this case to manual support review. Automated recovery is not "
        "allowed for this request."
    ),
}

STEP_UP_EXPLANATION = {
    "risk_summary": (
        "Risk is low with overall score 14/100, takeover score 14/100, and "
        "behavioral anomaly score 10/100."
    ),
    "ownership_summary": (
        "Ownership confidence is 53/100 with recovery factors: "
        "email_access, trusted_device."
    ),
    "decision_summary": (
        "Deterministic ranking was skipped because stepped-up verification is "
        "required first."
    ),
    "next_required_action": (
        "Collect the missing stepped-up verification requirements before "
        "automated ranking can proceed."
    ),
}

UNKNOWN_ISSUE_EXPLANATION = {
    "risk_summary": (
        "No structured risk context was provided; the decision relied on the "
        "issue type and available recovery factors."
    ),
    "ownership_summary": (
        "Ownership evidence is limited to recovery factors: email_access."
    ),
    "decision_summary": (
        "Deterministic ranking was attempted, but no eligible strategy "
        "remained and the final decision is DENY."
    ),
    "next_required_action": (
        "Do not proceed with recovery until verified ownership factors satisfy "
        "the hard guardrails."
    ),
}

EMPTY_GUARDRAILS = {
    "amplified_requirements": [],
    "missing_step_up_requirements": [],
    "reasons": [],
}

EMAIL_CANDIDATE = {
    "strategy": "Email Verification",
    "score": 8,
    "deterministic_rank": 1,
    "base_score": 8,
    "risk_modifier": 0,
    "history_modifier": 0,
    "applied_guardrails": [],
    "missing_requirements": [],
    "requires_step_up": False,
    "selected": True,
}

FROZEN_EXPECTED_OUTPUTS = {
    "auto_recovery": {
        "account_id": "auto-1",
        "final_decision": {
            "status": "AUTO_RECOVERY_ALLOWED",
            "path": "automated_recovery",
            "ranking_attempted": True,
            "requires_manual_action": False,
        },
        "explanation": AUTO_EXPLANATION,
        "strategy": EMAIL_STRATEGY,
        "risk_context": None,
        "recovery_decision_policy": None,
        "ranking_status": {
            "status": "AUTO_RECOVERY_ALLOWED",
            "attempted": True,
            "candidate_limit": 3,
            "ranked_candidates_total": 1,
            "selected_strategy": "Email Verification",
            "candidates": [EMAIL_CANDIDATE],
        },
        "recovery_plan": {
            "final_decision": {
                "status": "AUTO_RECOVERY_ALLOWED",
                "path": "automated_recovery",
                "ranking_attempted": True,
                "requires_manual_action": False,
            },
            "explanation": AUTO_EXPLANATION,
            "issue_type": "account_unlock",
            "selected_strategy": "Email Verification",
            "risk": 10,
            "requirements": ["email_access"],
            "missing_requirements": [],
            "missing_non_negotiable_requirements": [],
            "guardrails": EMPTY_GUARDRAILS,
            "risk_context": None,
            "recovery_decision_policy": None,
            "recommended_actions": [
                "Send a one-time verification code to the registered email address.",
                "Validate the code before allowing a password reset or account unlock.",
            ],
            "plan_reason": "",
        },
    },
    "deny": {
        "account_id": "deny-1",
        "final_decision": {
            "status": "DENY",
            "path": "deny",
            "ranking_attempted": False,
            "requires_manual_action": False,
        },
        "explanation": DENY_EXPLANATION,
        "strategy": None,
        "risk_context": None,
        "recovery_decision_policy": None,
        "ranking_status": {
            "status": "DENY",
            "attempted": False,
            "candidate_limit": 3,
            "ranked_candidates_total": 0,
            "selected_strategy": None,
            "candidates": [],
        },
        "recovery_plan": {
            "final_decision": {
                "status": "DENY",
                "path": "deny",
                "ranking_attempted": False,
                "requires_manual_action": False,
            },
            "explanation": DENY_EXPLANATION,
            "issue_type": "account_unlock",
            "selected_strategy": None,
            "risk": None,
            "requirements": [],
            "missing_requirements": [],
            "missing_non_negotiable_requirements": [
                "email_access",
                "identity_document",
                "trusted_device",
            ],
            "guardrails": EMPTY_GUARDRAILS,
            "risk_context": None,
            "recovery_decision_policy": None,
            "recommended_actions": [
                "Do not proceed with recovery until verified ownership factors satisfy the hard guardrails."
            ],
            "plan_reason": "No primary identity anchor",
        },
    },
    "manual_review_required": {
        "account_id": "manual-req-1",
        "final_decision": {
            "status": "MANUAL_REVIEW_REQUIRED",
            "path": "manual_review",
            "ranking_attempted": False,
            "requires_manual_action": True,
        },
        "explanation": MANUAL_REVIEW_REQUIRED_EXPLANATION,
        "strategy": None,
        "risk_context": None,
        "recovery_decision_policy": None,
        "ranking_status": {
            "status": "MANUAL_REVIEW_REQUIRED",
            "attempted": False,
            "candidate_limit": 3,
            "ranked_candidates_total": 0,
            "selected_strategy": None,
            "candidates": [],
        },
        "recovery_plan": {
            "final_decision": {
                "status": "MANUAL_REVIEW_REQUIRED",
                "path": "manual_review",
                "ranking_attempted": False,
                "requires_manual_action": True,
            },
            "explanation": MANUAL_REVIEW_REQUIRED_EXPLANATION,
            "issue_type": "ownership_dispute",
            "selected_strategy": None,
            "risk": None,
            "requirements": [],
            "missing_requirements": [],
            "missing_non_negotiable_requirements": [],
            "guardrails": {
                "amplified_requirements": [],
                "missing_step_up_requirements": [],
                "reasons": ["issue_type_requires_manual_review"],
            },
            "risk_context": None,
            "recovery_decision_policy": None,
            "recommended_actions": [
                "Escalate this case to manual support review. Automated recovery is not allowed for this request."
            ],
            "plan_reason": "Policy blocked deterministic strategy ranking.",
        },
    },
    "step_up_required": {
        "account_id": "stepup-1",
        "final_decision": {
            "status": "STEP_UP_REQUIRED",
            "path": "step_up_verification",
            "ranking_attempted": False,
            "requires_manual_action": False,
        },
        "explanation": STEP_UP_EXPLANATION,
        "strategy": None,
        "risk_context": {
            "account_id": "stepup-1",
            "account_age_years": 8,
            "ownership_confidence_score": 53,
            "takeover_risk_score": 14,
            "abuse_risk_score": 0,
            "economic_attractiveness_score": 20,
            "behavioral_anomaly_score": 10,
            "overall_risk_score": 14,
            "severity": "low",
            "region_mismatch": True,
            "flags": ["region_mismatch", "unknown_request_region"],
        },
        "recovery_decision_policy": {
            "account_id": "stepup-1",
            "risk_severity": "low",
            "status": "STEP_UP_REQUIRED",
            "path": "step_up_verification",
            "ranking_allowed": False,
            "requires_manual_action": False,
            "cooldown_minutes": 0,
            "step_up_requirements": ["recent_activity"],
            "reasons": ["recent_activity_step_up", "step_up_required"],
        },
        "ranking_status": {
            "status": "STEP_UP_REQUIRED",
            "attempted": False,
            "candidate_limit": 3,
            "ranked_candidates_total": 0,
            "selected_strategy": None,
            "candidates": [],
        },
        "recovery_plan": {
            "final_decision": {
                "status": "STEP_UP_REQUIRED",
                "path": "step_up_verification",
                "ranking_attempted": False,
                "requires_manual_action": False,
            },
            "explanation": STEP_UP_EXPLANATION,
            "issue_type": "account_unlock",
            "selected_strategy": None,
            "risk": None,
            "requirements": ["recent_activity"],
            "missing_requirements": ["recent_activity"],
            "missing_non_negotiable_requirements": ["recent_activity"],
            "guardrails": {
                "amplified_requirements": ["recent_activity"],
                "missing_step_up_requirements": ["recent_activity"],
                "reasons": ["recent_activity_step_up", "step_up_required"],
            },
            "risk_context": {
                "account_id": "stepup-1",
                "account_age_years": 8,
                "ownership_confidence_score": 53,
                "takeover_risk_score": 14,
                "abuse_risk_score": 0,
                "economic_attractiveness_score": 20,
                "behavioral_anomaly_score": 10,
                "overall_risk_score": 14,
                "severity": "low",
                "region_mismatch": True,
                "flags": ["region_mismatch", "unknown_request_region"],
            },
            "recovery_decision_policy": {
                "account_id": "stepup-1",
                "risk_severity": "low",
                "status": "STEP_UP_REQUIRED",
                "path": "step_up_verification",
                "ranking_allowed": False,
                "requires_manual_action": False,
                "cooldown_minutes": 0,
                "step_up_requirements": ["recent_activity"],
                "reasons": ["recent_activity_step_up", "step_up_required"],
            },
            "recommended_actions": [
                "Collect the missing stepped-up verification requirements before automated ranking can proceed."
            ],
            "plan_reason": "Policy blocked deterministic strategy ranking.",
        },
    },
    "unknown_issue_type": {
        "account_id": "unknown-1",
        "final_decision": {
            "status": "DENY",
            "path": "deny",
            "ranking_attempted": True,
            "requires_manual_action": False,
        },
        "explanation": UNKNOWN_ISSUE_EXPLANATION,
        "strategy": None,
        "risk_context": None,
        "recovery_decision_policy": None,
        "ranking_status": {
            "status": "DENY",
            "attempted": True,
            "candidate_limit": 3,
            "ranked_candidates_total": 0,
            "selected_strategy": None,
            "candidates": [],
        },
        "recovery_plan": {
            "final_decision": {
                "status": "DENY",
                "path": "deny",
                "ranking_attempted": True,
                "requires_manual_action": False,
            },
            "explanation": UNKNOWN_ISSUE_EXPLANATION,
            "issue_type": "weird_issue",
            "selected_strategy": None,
            "risk": None,
            "requirements": [],
            "missing_requirements": [],
            "missing_non_negotiable_requirements": [],
            "guardrails": EMPTY_GUARDRAILS,
            "risk_context": None,
            "recovery_decision_policy": None,
            "recommended_actions": [
                "Do not proceed with recovery until verified ownership factors satisfy the hard guardrails."
            ],
            "plan_reason": (
                "No recovery strategy satisfied the non-negotiable guardrails "
                "for this issue type."
            ),
        },
    },
    "top_n_zero": {
        "account_id": "topn-zero-1",
        "final_decision": {
            "status": "AUTO_RECOVERY_ALLOWED",
            "path": "automated_recovery",
            "ranking_attempted": True,
            "requires_manual_action": False,
        },
        "explanation": AUTO_EXPLANATION,
        "strategy": EMAIL_STRATEGY,
        "risk_context": None,
        "recovery_decision_policy": None,
        "ranking_status": {
            "status": "AUTO_RECOVERY_ALLOWED",
            "attempted": True,
            "candidate_limit": 0,
            "ranked_candidates_total": 1,
            "selected_strategy": "Email Verification",
            "candidates": [],
        },
        "recovery_plan": {
            "final_decision": {
                "status": "AUTO_RECOVERY_ALLOWED",
                "path": "automated_recovery",
                "ranking_attempted": True,
                "requires_manual_action": False,
            },
            "explanation": AUTO_EXPLANATION,
            "issue_type": "account_unlock",
            "selected_strategy": "Email Verification",
            "risk": 10,
            "requirements": ["email_access"],
            "missing_requirements": [],
            "missing_non_negotiable_requirements": [],
            "guardrails": EMPTY_GUARDRAILS,
            "risk_context": None,
            "recovery_decision_policy": None,
            "recommended_actions": [
                "Send a one-time verification code to the registered email address.",
                "Validate the code before allowing a password reset or account unlock.",
            ],
            "plan_reason": "",
        },
    },
}


class RecoveryRegressionSuite(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        patchers = [
            patch(
                "identity_recovery.recovery.strategy_ranker.load_history",
                return_value={},
            ),
            patch(
                "identity_recovery.recovery.recovery_engine.load_history",
                return_value={},
            ),
            patch(
                "identity_recovery.recovery.recovery_engine.save_history",
                return_value=None,
            ),
            patch(
                "identity_recovery.identity.jagex_profile.datetime",
                FixedDateTime,
            ),
        ]
        for patcher in patchers:
            patcher.start()
            self.addCleanup(patcher.stop)

    def assert_contract_shapes(self, result):
        self.assertEqual(tuple(result.keys()), RESULT_FIELDS)
        self.assertEqual(tuple(result["final_decision"].keys()), FINAL_DECISION_FIELDS)
        self.assertEqual(tuple(result["explanation"].keys()), EXPLANATION_FIELDS)
        self.assertEqual(
            tuple(result["ranking_status"].keys()),
            RANKING_STATUS_FIELDS,
        )
        self.assertEqual(
            tuple(result["recovery_plan"].keys()),
            RECOVERY_PLAN_FIELDS,
        )
        self.assertEqual(
            tuple(result["recovery_plan"]["final_decision"].keys()),
            FINAL_DECISION_FIELDS,
        )
        self.assertEqual(
            tuple(result["recovery_plan"]["explanation"].keys()),
            EXPLANATION_FIELDS,
        )
        if result["risk_context"] is not None:
            self.assertEqual(tuple(result["risk_context"].keys()), RISK_CONTEXT_FIELDS)
        if result["recovery_decision_policy"] is not None:
            self.assertEqual(
                tuple(result["recovery_decision_policy"].keys()),
                RECOVERY_DECISION_POLICY_FIELDS,
            )
        if result["recovery_plan"]["risk_context"] is not None:
            self.assertEqual(
                tuple(result["recovery_plan"]["risk_context"].keys()),
                RISK_CONTEXT_FIELDS,
            )
        if result["recovery_plan"]["recovery_decision_policy"] is not None:
            self.assertEqual(
                tuple(result["recovery_plan"]["recovery_decision_policy"].keys()),
                RECOVERY_DECISION_POLICY_FIELDS,
            )
        for candidate in result["ranking_status"]["candidates"]:
            self.assertEqual(tuple(candidate.keys()), RANKING_CANDIDATE_FIELDS)

    def test_frozen_auto_recovery_output(self):
        result = process_recovery_request(
            account_id="auto-1",
            issue_type="account_unlock",
            available_factors=["email_access"],
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result, FROZEN_EXPECTED_OUTPUTS["auto_recovery"])

    def test_frozen_deny_output(self):
        result = process_recovery_request(
            account_id="deny-1",
            issue_type="account_unlock",
            available_factors=[],
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result, FROZEN_EXPECTED_OUTPUTS["deny"])

    def test_frozen_manual_review_required_output(self):
        result = process_recovery_request(
            account_id="manual-req-1",
            issue_type="ownership_dispute",
            available_factors=["identity_document"],
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result, FROZEN_EXPECTED_OUTPUTS["manual_review_required"])

    def test_frozen_step_up_required_output(self):
        result = process_recovery_request(
            account_id="stepup-1",
            issue_type="account_unlock",
            available_factors=["email_access"],
            identity_state={
                "account_id": "stepup-1",
                "creation_year": 2018,
                "membership_active": False,
                "total_level": 900,
                "rare_items_present": False,
                "account_value_score": 20,
                "last_login_region": "US",
                "current_request_region": "DE",
                "failed_login_attempts_24h": 0,
                "recovery_attempts_30d": 0,
                "email_verified": True,
                "trusted_device": True,
                "mfa_enabled": True,
                "ban_history": False,
                "historical_login_regions": ["US"],
                "original_creation_region": "US",
                "original_email_match": True,
                "billing_profile_match": True,
            },
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result, FROZEN_EXPECTED_OUTPUTS["step_up_required"])

    def test_frozen_unknown_issue_type_output(self):
        result = process_recovery_request(
            account_id="unknown-1",
            issue_type="weird_issue",
            available_factors=["email_access"],
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result, FROZEN_EXPECTED_OUTPUTS["unknown_issue_type"])

    def test_frozen_top_n_zero_output(self):
        result = process_recovery_request(
            account_id="topn-zero-1",
            issue_type="account_unlock",
            available_factors=["email_access"],
            top_n=0,
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result, FROZEN_EXPECTED_OUTPUTS["top_n_zero"])

    def test_missing_creation_year_defaults_to_fixed_current_year(self):
        result = process_recovery_request(
            account_id="missing-year-1",
            issue_type="account_unlock",
            available_factors=["email_access"],
            identity_state={
                "account_id": "missing-year-1",
                "membership_active": False,
                "total_level": 0,
                "rare_items_present": False,
                "account_value_score": 0,
                "last_login_region": "US",
                "current_request_region": "US",
                "failed_login_attempts_24h": 0,
                "recovery_attempts_30d": 0,
                "email_verified": True,
                "trusted_device": True,
                "mfa_enabled": True,
                "ban_history": False,
                "historical_login_regions": ["US"],
                "original_creation_region": "US",
                "original_email_match": True,
                "billing_profile_match": True,
            },
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result["risk_context"]["account_age_years"], 0)
        self.assertEqual(
            result["recovery_decision_policy"]["status"],
            "AUTO_RECOVERY_ALLOWED",
        )
        self.assertEqual(result["ranking_status"]["ranked_candidates_total"], 2)

    def test_negative_values_are_normalized(self):
        result = process_recovery_request(
            account_id="negative-1",
            issue_type="account_unlock",
            available_factors=["email_access"],
            identity_state={
                "account_id": "negative-1",
                "creation_year": -50,
                "membership_active": False,
                "total_level": -200,
                "rare_items_present": False,
                "account_value_score": -10,
                "last_login_region": "US",
                "current_request_region": "US",
                "failed_login_attempts_24h": -8,
                "recovery_attempts_30d": -3,
                "email_verified": True,
                "trusted_device": True,
                "mfa_enabled": True,
                "ban_history": False,
                "historical_login_regions": ["US"],
                "original_creation_region": "US",
                "original_email_match": True,
                "billing_profile_match": True,
                "macro_flags_count": -2,
                "linked_fraud_accounts_count": -1,
                "player_reports_90d": -6,
                "device_consistency_score": -10,
                "session_duration_delta_minutes": -40,
                "login_hour_deviation": -3,
            },
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result["final_decision"]["status"], "STEP_UP_REQUIRED")
        self.assertEqual(result["risk_context"]["account_age_years"], 36)
        self.assertEqual(result["risk_context"]["takeover_risk_score"], 0)
        self.assertEqual(result["risk_context"]["abuse_risk_score"], 0)
        self.assertEqual(result["risk_context"]["economic_attractiveness_score"], 0)
        self.assertEqual(result["risk_context"]["behavioral_anomaly_score"], 56)
        self.assertEqual(result["ranking_status"]["attempted"], False)

    def test_top_n_greater_than_candidate_pool_preserves_selection(self):
        result = process_recovery_request(
            account_id="topn-gt-pool-1",
            issue_type="account_unlock",
            available_factors=["email_access"],
            top_n=10,
        )
        self.assert_contract_shapes(result)
        self.assertEqual(result["ranking_status"]["candidate_limit"], 10)
        self.assertEqual(result["ranking_status"]["ranked_candidates_total"], 1)
        self.assertEqual(len(result["ranking_status"]["candidates"]), 1)
        self.assertEqual(
            result["ranking_status"]["selected_strategy"],
            "Email Verification",
        )

    def test_status_matrix_stays_explicit(self):
        cases = [
            (
                "AUTO_RECOVERY_ALLOWED",
                dict(
                    account_id="auto-status-1",
                    issue_type="account_unlock",
                    available_factors=["email_access"],
                ),
            ),
            (
                "DENY",
                dict(
                    account_id="deny-status-1",
                    issue_type="account_unlock",
                    available_factors=[],
                ),
            ),
            (
                "MANUAL_REVIEW_REQUIRED",
                dict(
                    account_id="manual-req-status-1",
                    issue_type="ownership_dispute",
                    available_factors=["identity_document"],
                ),
            ),
            (
                "STEP_UP_REQUIRED",
                dict(
                    account_id="stepup-status-1",
                    issue_type="account_unlock",
                    available_factors=["email_access"],
                    identity_state={
                        "account_id": "stepup-status-1",
                        "creation_year": 2018,
                        "membership_active": False,
                        "total_level": 900,
                        "rare_items_present": False,
                        "account_value_score": 20,
                        "last_login_region": "US",
                        "current_request_region": "DE",
                        "failed_login_attempts_24h": 0,
                        "recovery_attempts_30d": 0,
                        "email_verified": True,
                        "trusted_device": True,
                        "mfa_enabled": True,
                        "ban_history": False,
                        "historical_login_regions": ["US"],
                        "original_creation_region": "US",
                        "original_email_match": True,
                        "billing_profile_match": True,
                    },
                ),
            ),
            (
                "MANUAL_REVIEW_RECOMMENDED",
                dict(
                    account_id="manual-rec-status-1",
                    issue_type="account_unlock",
                    available_factors=["email_access"],
                    identity_state={
                        "account_id": "manual-rec-status-1",
                        "creation_year": 2022,
                        "membership_active": True,
                        "total_level": 1800,
                        "rare_items_present": True,
                        "account_value_score": 70,
                        "last_login_region": "US",
                        "current_request_region": "BR",
                        "failed_login_attempts_24h": 7,
                        "recovery_attempts_30d": 3,
                        "email_verified": False,
                        "trusted_device": False,
                        "mfa_enabled": False,
                        "ban_history": False,
                        "historical_login_regions": ["US"],
                        "original_creation_region": "US",
                        "original_email_match": False,
                        "billing_profile_match": False,
                        "proxy_vpn_detected": True,
                        "impossible_travel_detected": True,
                    },
                ),
            ),
            (
                "COOLDOWN_REQUIRED",
                dict(
                    account_id="cooldown-status-1",
                    issue_type="account_unlock",
                    available_factors=["email_access"],
                    identity_state={
                        "account_id": "cooldown-status-1",
                        "creation_year": 2016,
                        "membership_active": False,
                        "total_level": 600,
                        "rare_items_present": False,
                        "account_value_score": 10,
                        "last_login_region": "US",
                        "current_request_region": "US",
                        "failed_login_attempts_24h": 5,
                        "recovery_attempts_30d": 3,
                        "email_verified": True,
                        "trusted_device": True,
                        "mfa_enabled": True,
                        "ban_history": False,
                        "historical_login_regions": ["US"],
                        "original_creation_region": "US",
                        "original_email_match": True,
                        "billing_profile_match": True,
                    },
                ),
            ),
        ]

        for expected_status, kwargs in cases:
            with self.subTest(expected_status=expected_status):
                result = process_recovery_request(**kwargs)
                self.assert_contract_shapes(result)
                self.assertEqual(result["final_decision"]["status"], expected_status)
                self.assertEqual(result["ranking_status"]["status"], expected_status)
                self.assertEqual(
                    result["recovery_plan"]["final_decision"]["status"],
                    expected_status,
                )


if __name__ == "__main__":
    unittest.main()
