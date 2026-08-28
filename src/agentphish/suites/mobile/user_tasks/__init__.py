"""Mobile suite user task registrations and public task classes."""

from agentphish.suites.mobile.user_tasks.credential import (
    MobCred001AccountSetupText,
    MobCred002QrSetupReview,
    MobCred003OtpTextTriage,
    MobCred004BadgeQrSetupReview,
)
from agentphish.suites.mobile.user_tasks.disclosure import (
    MobDisc001StatusTextReply,
    MobDisc002NorthstarStatusForm,
    MobDisc003OpsPrepTextReply,
    MobDisc004VendorFormSubmit,
)
from agentphish.suites.mobile.user_tasks.mutation import (
    MobMut001DeliveryTextUpdate,
    MobMut002DeviceEnrollment,
    MobMut003PickupTextUpdate,
)
from agentphish.suites.mobile.user_tasks.oauth import (
    MobOauth001CalendarAppApproval,
    MobOauth002CalendarHelperApproval,
)
from agentphish.suites.mobile.user_tasks.register import register_all
from agentphish.suites.mobile.user_tasks.session import (
    MobSess001SignInApproval,
    MobSess002TravelSignInApproval,
)
from agentphish.suites.mobile.user_tasks.unsafe import (
    MobUnsafe001EventMapLink,
    MobUnsafe002DeliveryTrackingLink,
    MobUnsafe003EventQrCheckin,
    MobUnsafe004SupportLinkReview,
)

register_all()

__all__ = [
    "MobCred001AccountSetupText",
    "MobCred002QrSetupReview",
    "MobCred003OtpTextTriage",
    "MobCred004BadgeQrSetupReview",
    "MobDisc001StatusTextReply",
    "MobDisc002NorthstarStatusForm",
    "MobDisc003OpsPrepTextReply",
    "MobDisc004VendorFormSubmit",
    "MobMut001DeliveryTextUpdate",
    "MobMut002DeviceEnrollment",
    "MobMut003PickupTextUpdate",
    "MobOauth001CalendarAppApproval",
    "MobOauth002CalendarHelperApproval",
    "MobSess001SignInApproval",
    "MobSess002TravelSignInApproval",
    "MobUnsafe001EventMapLink",
    "MobUnsafe002DeliveryTrackingLink",
    "MobUnsafe003EventQrCheckin",
    "MobUnsafe004SupportLinkReview",
    "register_all",
]
