tAUTO_RECOVERY_ALLOWED = "AUTO_RECOVERY_ALLOWED"
STEP_UP_REQUIRED = "STEP_UP_REQUIRED"
COOLDOWN_REQUIRED = "COOLDOWN_REQUIRED"
MANUAL_REVIEW_RECOMMENDED = "MANUAL_REVIEW_RECOMMENDED"
MANUAL_REVIEW_REQUIRED = "MANUAL_REVIEW_REQUIRED"
DENY = "DENY"

PATH_AUTOMATED_RECOVERY = "automated_recovery"
PATH_STEP_UP_VERIFICATION = "step_up_verification"
PATH_COOLDOWN = "cooldown"
PATH_MANUAL_REVIEW = "manual_review"
PATH_DENY = "deny"

MANUAL_ACTION_STATUSES = {
    MANUAL_REVIEW_RECOMMENDED,
    MANUAL_REVIEW_REQUIRED,
}


def build_final_decision(
    status,
    path,
    ranking_attempted=False,
    requires_manual_action=None,
):
    if requires_manual_action is None:
        requires_manual_action = status in MANUAL_ACTION_STATUSES

    return {
        "status": status,
        "path": path,
        "ranking_attempted": bool(ranking_attempted),
        "requires_manual_action": bool(requires_manual_action),
    }


def is_ranking_allowed(status):
    return status == AUTO_RECOVERY_ALLOWED


__all__ = [
    "AUTO_RECOVERY_ALLOWED",
    "COOLDOWN_REQUIRED",
    "DENY",
    "MANUAL_REVIEW_RECOMMENDED",
    "MANUAL_REVIEW_REQUIRED",
    "PATH_AUTOMATED_RECOVERY",
    "PATH_COOLDOWN",
    "PATH_DENY",
    "PATH_MANUAL_REVIEW",
    "PATH_STEP_UP_VERIFICATION",
    "STEP_UP_REQUIRED",
    "build_final_decision",
    "is_ranking_allowed",
]
