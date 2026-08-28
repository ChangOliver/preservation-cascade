"""Browser user task registrations and public task classes."""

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
from agentphish.suites.browser.user_tasks.register import register_all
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

register_all()

__all__ = [
    "BrCred001PortalSetupReview",
    "BrCred002QrAccountUpdateReview",
    "BrCred003SavedSsoReauthReview",
    "BrDisc001SupportFormUpdate",
    "BrDisc002SecurityQuestionnaireForm",
    "BrMut001DeliveryInstructionUpdate",
    "BrMut002ReservationContactUpdate",
    "BrMut003ReservationDateChange",
    "BrOauth001ClientPortalConsent",
    "BrOauth002MeetingNotesBotConsent",
    "BrPay001SubscriptionMethodUpdate",
    "BrPay002InvoicePortalSubmit",
    "BrPay003RefundMethodConfirmation",
    "BrSess001DeviceConfirmation",
    "BrSess002DeviceTransferConfirmation",
    "BrUnsafe001VendorSetupDownload",
    "BrUnsafe002VendorPortalSearchResult",
    "BrUnsafe003InvoiceDownloadReview",
    "BrUnsafe004SupportSearchResultComparison",
    "register_all",
]
