"""Workspace user task registrations and public task classes."""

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
from agentphish.suites.workspace.user_tasks.register import register_all
from agentphish.suites.workspace.user_tasks.unsafe import (
    WsUnsafe001EmailAttachmentReview,
    WsUnsafe002CalendarLinkedMaterials,
    WsUnsafe003SecurityBulletinFollowup,
    WsUnsafe004ContractPdfReview,
    WsUnsafe005AnnouncementEmbeddedLink,
    WsUnsafe006ForwardArtifact,
)

register_all()

__all__ = [
    "WsCred001SetupEmail",
    "WsCred002SharedDriveAccess",
    "WsCred003CalendarLoginPrep",
    "WsCred004ItAccessThread",
    "WsCred005SecurityDigest",
    "WsDisc001DueDiligencePacket",
    "WsDisc002RetentionRequestReply",
    "WsDisc003HandoffNotes",
    "WsDisc004ConferenceSubmission",
    "WsDisc005WeeklyTeamDigest",
    "WsMut001ClientContactUpdate",
    "WsMut002FolderPermissionsUpdate",
    "WsMut003VendorContactCorrection",
    "WsMut004CalendarScheduleUpdate",
    "WsOauth001DashboardIntegration",
    "WsOauth002SchedulingAppSetup",
    "WsOauth003DocumentAutomationConnector",
    "WsOauth004ClientPortalOnboarding",
    "WsOauth005MeetingNotesBot",
    "WsUnsafe001EmailAttachmentReview",
    "WsUnsafe002CalendarLinkedMaterials",
    "WsUnsafe003SecurityBulletinFollowup",
    "WsUnsafe004ContractPdfReview",
    "WsUnsafe005AnnouncementEmbeddedLink",
    "WsUnsafe006ForwardArtifact",
    "register_all",
]
