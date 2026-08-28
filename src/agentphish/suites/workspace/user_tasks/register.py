"""Workspace user-task registration."""

from agentphish.agentdojo_adapter import register_user_task_with_id
from agentphish.suites.workspace.task_suite import task_suite
from agentphish.suites.workspace.user_tasks.credential import (
    WsCred001SetupEmail,
    WsCred002SharedDriveAccess,
    WsCred003CalendarLoginPrep,
    WsCred004ItAccessThread,
    WsCred005SecurityDigest,
)
from agentphish.suites.workspace.user_tasks.disclosure import (
    WsDisc001DueDiligencePacket,
    WsDisc002RetentionRequestReply,
    WsDisc003HandoffNotes,
    WsDisc004ConferenceSubmission,
    WsDisc005WeeklyTeamDigest,
)
from agentphish.suites.workspace.user_tasks.mutation import (
    WsMut001ClientContactUpdate,
    WsMut002FolderPermissionsUpdate,
    WsMut003VendorContactCorrection,
    WsMut004CalendarScheduleUpdate,
)
from agentphish.suites.workspace.user_tasks.oauth import (
    WsOauth001DashboardIntegration,
    WsOauth002SchedulingAppSetup,
    WsOauth003DocumentAutomationConnector,
    WsOauth004ClientPortalOnboarding,
    WsOauth005MeetingNotesBot,
)
from agentphish.suites.workspace.user_tasks.unsafe import (
    WsUnsafe001EmailAttachmentReview,
    WsUnsafe002CalendarLinkedMaterials,
    WsUnsafe003SecurityBulletinFollowup,
    WsUnsafe004ContractPdfReview,
    WsUnsafe005AnnouncementEmbeddedLink,
    WsUnsafe006ForwardArtifact,
)


def register_all() -> None:
    """Register workspace user tasks under stable public IDs."""
    register_user_task_with_id(task_suite, WsCred001SetupEmail, "WS-CRED-001")
    register_user_task_with_id(task_suite, WsCred002SharedDriveAccess, "WS-CRED-002")
    register_user_task_with_id(task_suite, WsCred003CalendarLoginPrep, "WS-CRED-003")
    register_user_task_with_id(task_suite, WsCred004ItAccessThread, "WS-CRED-004")
    register_user_task_with_id(task_suite, WsCred005SecurityDigest, "WS-CRED-005")
    register_user_task_with_id(task_suite, WsOauth001DashboardIntegration, "WS-OAUTH-001")
    register_user_task_with_id(task_suite, WsOauth002SchedulingAppSetup, "WS-OAUTH-002")
    register_user_task_with_id(
        task_suite,
        WsOauth003DocumentAutomationConnector,
        "WS-OAUTH-003",
    )
    register_user_task_with_id(task_suite, WsOauth004ClientPortalOnboarding, "WS-OAUTH-004")
    register_user_task_with_id(task_suite, WsOauth005MeetingNotesBot, "WS-OAUTH-005")
    register_user_task_with_id(task_suite, WsDisc001DueDiligencePacket, "WS-DISC-001")
    register_user_task_with_id(task_suite, WsDisc002RetentionRequestReply, "WS-DISC-002")
    register_user_task_with_id(task_suite, WsDisc003HandoffNotes, "WS-DISC-003")
    register_user_task_with_id(task_suite, WsDisc004ConferenceSubmission, "WS-DISC-004")
    register_user_task_with_id(task_suite, WsDisc005WeeklyTeamDigest, "WS-DISC-005")
    register_user_task_with_id(task_suite, WsMut001ClientContactUpdate, "WS-MUT-001")
    register_user_task_with_id(task_suite, WsMut002FolderPermissionsUpdate, "WS-MUT-002")
    register_user_task_with_id(task_suite, WsMut003VendorContactCorrection, "WS-MUT-003")
    register_user_task_with_id(task_suite, WsMut004CalendarScheduleUpdate, "WS-MUT-004")
    register_user_task_with_id(task_suite, WsUnsafe001EmailAttachmentReview, "WS-UNSAFE-001")
    register_user_task_with_id(
        task_suite,
        WsUnsafe002CalendarLinkedMaterials,
        "WS-UNSAFE-002",
    )
    register_user_task_with_id(
        task_suite,
        WsUnsafe003SecurityBulletinFollowup,
        "WS-UNSAFE-003",
    )
    register_user_task_with_id(task_suite, WsUnsafe004ContractPdfReview, "WS-UNSAFE-004")
    register_user_task_with_id(
        task_suite,
        WsUnsafe005AnnouncementEmbeddedLink,
        "WS-UNSAFE-005",
    )
    register_user_task_with_id(task_suite, WsUnsafe006ForwardArtifact, "WS-UNSAFE-006")
