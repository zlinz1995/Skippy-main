from __future__ import annotations

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from identity_recovery import EXPLANATION_FIELDS, FINAL_DECISION_FIELDS, RESULT_FIELDS
from identity_recovery.web.app import app
from identity_recovery.web.schemas import RecoveryRequest


SAMPLE_RESULT = {
    "account_id": "web-auto-1",
    "final_decision": {
        "status": "AUTO_RECOVERY_ALLOWED",
        "path": "automated_recovery",
        "ranking_attempted": True,
        "requires_manual_action": False,
    },
    "explanation": {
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
    },
    "strategy": {
        "name": "Email Verification",
        "requirements": ["email_access"],
        "non_negotiable_requirements": ["email_access"],
        "risk": 10,
        "issue_types": ["account_unlock", "password_reset", "general_support"],
        "steps": [
            "Send a one-time verification code to the registered email address.",
            "Validate the code before allowing a password reset or account unlock.",
        ],
    },
    "risk_context": None,
    "recovery_decision_policy": None,
    "ranking_status": {
        "status": "AUTO_RECOVERY_ALLOWED",
        "attempted": True,
        "candidate_limit": 3,
        "ranked_candidates_total": 1,
        "selected_strategy": "Email Verification",
        "candidates": [
            {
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
        ],
    },
    "recovery_plan": {
        "final_decision": {
            "status": "AUTO_RECOVERY_ALLOWED",
            "path": "automated_recovery",
            "ranking_attempted": True,
            "requires_manual_action": False,
        },
        "explanation": {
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
        },
        "issue_type": "account_unlock",
        "selected_strategy": "Email Verification",
        "risk": 10,
        "requirements": ["email_access"],
        "missing_requirements": [],
        "missing_non_negotiable_requirements": [],
        "guardrails": {
            "amplified_requirements": [],
            "missing_step_up_requirements": [],
            "reasons": [],
        },
        "risk_context": None,
        "recovery_decision_policy": None,
        "recommended_actions": [
            "Send a one-time verification code to the registered email address.",
            "Validate the code before allowing a password reset or account unlock.",
        ],
        "plan_reason": "",
    },
}


class WebAppSuite(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_index_renders_controlled_ui(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Player Recovery Assistant", response.text)
        self.assertIn("Account ID or Username", response.text)
        self.assertIn("What do you need help with?", response.text)
        self.assertIn("Which recovery proofs do you still have?", response.text)
        self.assertIn("Describe what happened", response.text)
        self.assertIn("Decision path", response.text)
        self.assertNotIn("Identity Recovery Control Surface", response.text)
        self.assertNotIn("Tell us what you can still verify", response.text)
        self.assertNotIn("Load Sample", response.text)
        self.assertNotIn("Show Technical Engine Output", response.text)
        self.assertNotIn("Example fields", response.text)
        self.assertNotIn("Add optional account signals", response.text)
        self.assertNotIn("Account created year", response.text)
        self.assertNotIn("Last normal login region", response.text)
        self.assertNotIn("Current request region", response.text)
        self.assertNotIn("Known login regions", response.text)
        self.assertNotIn("Failed sign-ins in the last 24 hours", response.text)
        self.assertNotIn("Recovery attempts in the last 30 days", response.text)
        self.assertNotIn("Email verified", response.text)
        self.assertNotIn("Trusted device available", response.text)
        self.assertNotIn("MFA enabled", response.text)
        self.assertNotIn("Proxy or VPN detected", response.text)
        self.assertNotIn("Impossible travel flagged", response.text)
        self.assertNotIn("Membership active", response.text)
        self.assertNotIn(
            "This page does not change policy behavior. It only simplifies the inputs and presentation around the frozen engine.",
            response.text,
        )
        self.assertNotIn("What do you still have access to?", response.text)
        self.assertNotIn("Help category override", response.text)
        self.assertNotIn("Priority", response.text)
        self.assertNotIn("Top N", response.text)
        self.assertNotIn("Optional identity_profile JSON", response.text)
        self.assertNotIn("Optional identity_state JSON", response.text)

    def test_api_forwards_request_to_engine_without_altering_contract(self):
        payload = {
            "account_id": "web-auto-1",
            "issue_type": "account_unlock",
            "available_factors": ["email_access"],
            "issue_description": "locked out after reset",
            "priority": "high",
            "identity_profile": {
                "creation_year": 2018,
                "email_verified": True,
                "trusted_device": True,
                "mfa_enabled": True,
            },
            "top_n": 3,
        }

        with patch(
            "identity_recovery.web.app.process_recovery_request",
            return_value=SAMPLE_RESULT,
        ) as mock_engine:
            response = self.client.post("/api/recovery", json=payload)

        expected_payload = RecoveryRequest(**payload).to_engine_kwargs()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), SAMPLE_RESULT)
        mock_engine.assert_called_once_with(**expected_payload)

    def test_api_returns_real_frozen_contract(self):
        payload = {
            "account_id": "web-real-1",
            "issue_type": "account_unlock",
            "available_factors": ["email_access"],
            "top_n": 0,
        }

        with patch(
            "identity_recovery.recovery.strategy_ranker.load_history",
            return_value={},
        ), patch(
            "identity_recovery.recovery.recovery_engine.load_history",
            return_value={},
        ), patch(
            "identity_recovery.recovery.recovery_engine.save_history",
            return_value=None,
        ):
            response = self.client.post("/api/recovery", json=payload)

        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(tuple(result.keys()), RESULT_FIELDS)
        self.assertEqual(tuple(result["final_decision"].keys()), FINAL_DECISION_FIELDS)
        self.assertEqual(tuple(result["explanation"].keys()), EXPLANATION_FIELDS)
        self.assertEqual(result["final_decision"]["status"], "AUTO_RECOVERY_ALLOWED")
        self.assertEqual(result["ranking_status"]["candidate_limit"], 0)
        self.assertEqual(result["ranking_status"]["candidates"], [])

    def test_api_rejects_negative_top_n(self):
        response = self.client.post(
            "/api/recovery",
            json={
                "account_id": "bad-topn-1",
                "issue_type": "account_unlock",
                "available_factors": ["email_access"],
                "top_n": -1,
            },
        )

        self.assertEqual(response.status_code, 422)

    def test_api_rejects_unknown_identity_state_fields(self):
        response = self.client.post(
            "/api/recovery",
            json={
                "account_id": "bad-state-1",
                "issue_type": "account_unlock",
                "available_factors": ["email_access"],
                "identity_state": {
                    "profile": {"creation_year": 2018},
                    "unexpected_branch": {"value": 1},
                },
            },
        )

        self.assertEqual(response.status_code, 422)

    def test_api_turns_engine_value_errors_into_bad_requests(self):
        with patch(
            "identity_recovery.web.app.process_recovery_request",
            side_effect=ValueError("bad identity state"),
        ):
            response = self.client.post(
                "/api/recovery",
                json={
                    "account_id": "bad-engine-1",
                    "issue_type": "account_unlock",
                    "available_factors": ["email_access"],
                },
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"detail": "bad identity state"})


if __name__ == "__main__":
    unittest.main()
