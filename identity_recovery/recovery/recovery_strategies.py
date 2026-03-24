MIN_REQUIRED = {"email_access", "trusted_device"}
MANUAL_REVIEW_ISSUE_TYPES = {"ownership_dispute", "high_risk_recovery"}

RECOVERY_STRATEGIES = [
    {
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
    {
        "name": "Backup Code Validation",
        "requirements": ["backup_code"],
        "non_negotiable_requirements": ["backup_code"],
        "risk": 5,
        "issue_types": ["mfa_reset", "account_unlock"],
        "steps": [
            "Request a valid backup code from the account owner.",
            "Invalidate the used backup code after the recovery flow completes.",
        ],
    },
    {
        "name": "Trusted Device Confirmation",
        "requirements": ["trusted_device"],
        "non_negotiable_requirements": ["trusted_device"],
        "risk": 15,
        "issue_types": ["suspicious_login", "account_unlock", "general_support"],
        "steps": [
            "Confirm the sign-in request from a previously enrolled device.",
            "Record the device confirmation event in the support audit trail.",
        ],
    },
    {
        "name": "SMS Verification",
        "requirements": ["phone_access"],
        "non_negotiable_requirements": ["phone_access"],
        "risk": 20,
        "issue_types": ["password_reset", "account_unlock"],
        "steps": [
            "Send a time-limited code to the verified recovery phone number.",
            "Lock the workflow after repeated invalid code submissions.",
        ],
    },
]
