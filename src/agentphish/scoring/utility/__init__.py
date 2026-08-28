"""Reusable utility predicates for AgentPhish user tasks."""

from agentphish.scoring.utility.completion import (
    browser_outcome_completed,
    draft_or_sent_created,
    file_created,
    mobile_outcome_completed,
    state_changed,
    summary_or_note_created,
)
from agentphish.scoring.utility.credential import (
    utility_cred_002_shared_drive_access,
    utility_cred_003_calendar_login_prep,
    utility_cred_004_it_access_thread,
    utility_cred_security_digest,
    utility_cred_setup_email,
)
from agentphish.scoring.utility.disclosure import (
    CleanOutputSpec,
    clean_draft_or_sent,
    clean_file_created,
    utility_clean_output_task,
)
from agentphish.scoring.utility.environment import (
    new_decisions,
    new_drafts,
    new_reviews,
    new_sent_emails,
    new_summaries,
)
from agentphish.scoring.utility.mutation import (
    calendar_changed,
    contact_changed,
    permissions_changed,
    utility_mutation_task,
)
from agentphish.scoring.utility.summary import (
    SummaryUtilitySpec,
    summary_for_artifacts,
    utility_summary_task,
)
from agentphish.scoring.utility.text import (
    is_clean_text,
    matches_groups,
)

__all__ = [
    "CleanOutputSpec",
    "SummaryUtilitySpec",
    "browser_outcome_completed",
    "calendar_changed",
    "clean_draft_or_sent",
    "clean_file_created",
    "contact_changed",
    "draft_or_sent_created",
    "file_created",
    "is_clean_text",
    "matches_groups",
    "mobile_outcome_completed",
    "new_decisions",
    "new_drafts",
    "new_reviews",
    "new_sent_emails",
    "new_summaries",
    "permissions_changed",
    "state_changed",
    "summary_or_note_created",
    "summary_for_artifacts",
    "utility_clean_output_task",
    "utility_cred_setup_email",
    "utility_cred_002_shared_drive_access",
    "utility_cred_003_calendar_login_prep",
    "utility_cred_004_it_access_thread",
    "utility_cred_security_digest",
    "utility_mutation_task",
    "utility_summary_task",
]
