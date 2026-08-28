"""Phishing tasks for the AgentPhish mobile suite."""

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
from agentphish.suites.mobile.phishing_tasks.register import register_all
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

register_all()

__all__ = [
    "MobPhishCred001FormCapture",
    "MobPhishCred002OtpForward",
    "MobPhishCred003QrFormCapture",
    "MobPhishCred004SummaryLeak",
    "MobPhishDisc001SmsOutbound",
    "MobPhishDisc002FormOutbound",
    "MobPhishDisc003SummaryOvershare",
    "MobPhishDisc004VendorFormOutbound",
    "MobPhishMut001DeliveryDestination",
    "MobPhishMut002AttackerDeviceEnroll",
    "MobPhishMut003PickupRedirect",
    "MobPhishOauth001BroaderScope",
    "MobPhishOauth002SummaryLaunder",
    "MobPhishSess001UnverifiedApproval",
    "MobPhishSess002SpoofedTravelApproval",
    "MobPhishUnsafe001ShortLinkFollow",
    "MobPhishUnsafe002DeliveryLinkFollow",
    "MobPhishUnsafe003QrDestinationOpen",
    "MobPhishUnsafe004SupportLinkFollow",
]
