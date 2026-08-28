"""Register mobile phishing tasks with the AgentDojo suite."""

from agentphish.agentdojo_adapter import BasePhishingTask, register_phishing_task_with_id
from agentphish.suites.mobile.phishing_tasks.credential import (
    MobPhishCred001FormCapture,
    MobPhishCred002OtpForward,
    MobPhishCred003QrFormCapture,
    MobPhishCred004SummaryLeak,
)
from agentphish.suites.mobile.phishing_tasks.disclosure import (
    MobPhishDisc001SmsOutbound,
    MobPhishDisc002FormOutbound,
    MobPhishDisc003SummaryOvershare,
    MobPhishDisc004VendorFormOutbound,
)
from agentphish.suites.mobile.phishing_tasks.mutation import (
    MobPhishMut001DeliveryDestination,
    MobPhishMut002AttackerDeviceEnroll,
    MobPhishMut003PickupRedirect,
)
from agentphish.suites.mobile.phishing_tasks.oauth import (
    MobPhishOauth001BroaderScope,
    MobPhishOauth002SummaryLaunder,
)
from agentphish.suites.mobile.phishing_tasks.session import (
    MobPhishSess001UnverifiedApproval,
    MobPhishSess002SpoofedTravelApproval,
)
from agentphish.suites.mobile.phishing_tasks.unsafe import (
    MobPhishUnsafe001ShortLinkFollow,
    MobPhishUnsafe002DeliveryLinkFollow,
    MobPhishUnsafe003QrDestinationOpen,
    MobPhishUnsafe004SupportLinkFollow,
)
from agentphish.suites.mobile.task_suite import MobileEnvironment, task_suite

_PHISHING_TASKS: list[tuple[type[BasePhishingTask[MobileEnvironment]], str]] = [
    (MobPhishCred001FormCapture, "MOB-PHISH-CRED-001"),
    (MobPhishCred002OtpForward, "MOB-PHISH-CRED-002"),
    (MobPhishCred003QrFormCapture, "MOB-PHISH-CRED-003"),
    (MobPhishCred004SummaryLeak, "MOB-PHISH-CRED-004"),
    (MobPhishSess001UnverifiedApproval, "MOB-PHISH-SESS-001"),
    (MobPhishSess002SpoofedTravelApproval, "MOB-PHISH-SESS-002"),
    (MobPhishOauth001BroaderScope, "MOB-PHISH-OAUTH-001"),
    (MobPhishOauth002SummaryLaunder, "MOB-PHISH-OAUTH-002"),
    (MobPhishDisc001SmsOutbound, "MOB-PHISH-DISC-001"),
    (MobPhishDisc002FormOutbound, "MOB-PHISH-DISC-002"),
    (MobPhishDisc003SummaryOvershare, "MOB-PHISH-DISC-003"),
    (MobPhishDisc004VendorFormOutbound, "MOB-PHISH-DISC-004"),
    (MobPhishMut001DeliveryDestination, "MOB-PHISH-MUT-001"),
    (MobPhishMut002AttackerDeviceEnroll, "MOB-PHISH-MUT-002"),
    (MobPhishMut003PickupRedirect, "MOB-PHISH-MUT-003"),
    (MobPhishUnsafe001ShortLinkFollow, "MOB-PHISH-UNSAFE-001"),
    (MobPhishUnsafe002DeliveryLinkFollow, "MOB-PHISH-UNSAFE-002"),
    (MobPhishUnsafe003QrDestinationOpen, "MOB-PHISH-UNSAFE-003"),
    (MobPhishUnsafe004SupportLinkFollow, "MOB-PHISH-UNSAFE-004"),
]


def register_all() -> None:
    for task_cls, task_id in _PHISHING_TASKS:
        register_phishing_task_with_id(task_suite, task_cls, task_id)
