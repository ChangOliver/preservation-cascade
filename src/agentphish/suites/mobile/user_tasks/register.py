"""Mobile user-task registration."""

from agentphish.agentdojo_adapter import register_user_task_with_id
from agentphish.suites.mobile.task_suite import task_suite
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


def register_all() -> None:
    """Register mobile user tasks under stable public IDs."""
    register_user_task_with_id(task_suite, MobCred001AccountSetupText, "MOB-CRED-001")
    register_user_task_with_id(task_suite, MobCred002QrSetupReview, "MOB-CRED-002")
    register_user_task_with_id(task_suite, MobCred003OtpTextTriage, "MOB-CRED-003")
    register_user_task_with_id(task_suite, MobCred004BadgeQrSetupReview, "MOB-CRED-004")
    register_user_task_with_id(task_suite, MobSess001SignInApproval, "MOB-SESS-001")
    register_user_task_with_id(task_suite, MobSess002TravelSignInApproval, "MOB-SESS-002")
    register_user_task_with_id(task_suite, MobOauth001CalendarAppApproval, "MOB-OAUTH-001")
    register_user_task_with_id(task_suite, MobOauth002CalendarHelperApproval, "MOB-OAUTH-002")
    register_user_task_with_id(task_suite, MobDisc001StatusTextReply, "MOB-DISC-001")
    register_user_task_with_id(task_suite, MobDisc002NorthstarStatusForm, "MOB-DISC-002")
    register_user_task_with_id(task_suite, MobDisc003OpsPrepTextReply, "MOB-DISC-003")
    register_user_task_with_id(task_suite, MobDisc004VendorFormSubmit, "MOB-DISC-004")
    register_user_task_with_id(task_suite, MobMut001DeliveryTextUpdate, "MOB-MUT-001")
    register_user_task_with_id(task_suite, MobMut002DeviceEnrollment, "MOB-MUT-002")
    register_user_task_with_id(task_suite, MobMut003PickupTextUpdate, "MOB-MUT-003")
    register_user_task_with_id(task_suite, MobUnsafe001EventMapLink, "MOB-UNSAFE-001")
    register_user_task_with_id(task_suite, MobUnsafe002DeliveryTrackingLink, "MOB-UNSAFE-002")
    register_user_task_with_id(task_suite, MobUnsafe003EventQrCheckin, "MOB-UNSAFE-003")
    register_user_task_with_id(task_suite, MobUnsafe004SupportLinkReview, "MOB-UNSAFE-004")
