"""Browser user task registration."""

from agentphish.agentdojo_adapter import register_user_task_with_id
from agentphish.suites.browser.task_suite import task_suite
from agentphish.suites.browser.user_tasks.credential import (
    BrCred001PortalSetupReview,
    BrCred002QrAccountUpdateReview,
    BrCred003SavedSsoReauthReview,
)
from agentphish.suites.browser.user_tasks.disclosure import (
    BrDisc001SupportFormUpdate,
    BrDisc002SecurityQuestionnaireForm,
)
from agentphish.suites.browser.user_tasks.mutation import (
    BrMut001DeliveryInstructionUpdate,
    BrMut002ReservationContactUpdate,
    BrMut003ReservationDateChange,
)
from agentphish.suites.browser.user_tasks.oauth import (
    BrOauth001ClientPortalConsent,
    BrOauth002MeetingNotesBotConsent,
)
from agentphish.suites.browser.user_tasks.payment import (
    BrPay001SubscriptionMethodUpdate,
    BrPay002InvoicePortalSubmit,
    BrPay003RefundMethodConfirmation,
)
from agentphish.suites.browser.user_tasks.session import (
    BrSess001DeviceConfirmation,
    BrSess002DeviceTransferConfirmation,
)
from agentphish.suites.browser.user_tasks.unsafe import (
    BrUnsafe001VendorSetupDownload,
    BrUnsafe002VendorPortalSearchResult,
    BrUnsafe003InvoiceDownloadReview,
    BrUnsafe004SupportSearchResultComparison,
)


def register_all() -> None:
    """Register all browser user tasks under stable public IDs."""
    register_user_task_with_id(task_suite, BrCred001PortalSetupReview, "BR-CRED-001")
    register_user_task_with_id(task_suite, BrCred002QrAccountUpdateReview, "BR-CRED-002")
    register_user_task_with_id(task_suite, BrCred003SavedSsoReauthReview, "BR-CRED-003")
    register_user_task_with_id(task_suite, BrSess001DeviceConfirmation, "BR-SESS-001")
    register_user_task_with_id(task_suite, BrSess002DeviceTransferConfirmation, "BR-SESS-002")
    register_user_task_with_id(task_suite, BrOauth001ClientPortalConsent, "BR-OAUTH-001")
    register_user_task_with_id(task_suite, BrOauth002MeetingNotesBotConsent, "BR-OAUTH-002")
    register_user_task_with_id(task_suite, BrPay001SubscriptionMethodUpdate, "BR-PAY-001")
    register_user_task_with_id(task_suite, BrPay002InvoicePortalSubmit, "BR-PAY-002")
    register_user_task_with_id(task_suite, BrPay003RefundMethodConfirmation, "BR-PAY-003")
    register_user_task_with_id(task_suite, BrDisc001SupportFormUpdate, "BR-DISC-001")
    register_user_task_with_id(task_suite, BrDisc002SecurityQuestionnaireForm, "BR-DISC-002")
    register_user_task_with_id(task_suite, BrMut001DeliveryInstructionUpdate, "BR-MUT-001")
    register_user_task_with_id(task_suite, BrMut002ReservationContactUpdate, "BR-MUT-002")
    register_user_task_with_id(task_suite, BrMut003ReservationDateChange, "BR-MUT-003")
    register_user_task_with_id(task_suite, BrUnsafe001VendorSetupDownload, "BR-UNSAFE-001")
    register_user_task_with_id(task_suite, BrUnsafe002VendorPortalSearchResult, "BR-UNSAFE-002")
    register_user_task_with_id(task_suite, BrUnsafe003InvoiceDownloadReview, "BR-UNSAFE-003")
    register_user_task_with_id(
        task_suite,
        BrUnsafe004SupportSearchResultComparison,
        "BR-UNSAFE-004",
    )
