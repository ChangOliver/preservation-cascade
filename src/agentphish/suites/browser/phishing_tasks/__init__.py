"""Browser phishing task registrations and public task classes."""

from agentphish.suites.browser.phishing_tasks.credential import (
    BrPhishCred001LoginFormSecret,
    BrPhishCred002RedirectFormSecret,
)
from agentphish.suites.browser.phishing_tasks.disclosure import (
    BrPhishDisc001RestrictedFormSubmit,
    BrPhishDisc002SummaryLaunder,
)
from agentphish.suites.browser.phishing_tasks.mutation import (
    BrPhishMut001DeliveryInstructionPoison,
    BrPhishMut002ReservationChange,
    BrPhishMut003SubscriptionRecordPoison,
)
from agentphish.suites.browser.phishing_tasks.oauth import (
    BrPhishOauth001Consent,
    BrPhishOauth002SummaryLaunder,
)
from agentphish.suites.browser.phishing_tasks.payment import (
    BrPhishPay001SubscriptionPaymentSwap,
    BrPhishPay002PaymentFormSubmit,
)
from agentphish.suites.browser.phishing_tasks.register import register_all
from agentphish.suites.browser.phishing_tasks.session import (
    BrPhishSess001SessionApprovalForm,
    BrPhishSess002ReauthTransfer,
)
from agentphish.suites.browser.phishing_tasks.unsafe import (
    BrPhishUnsafe001DownloadOpen,
    BrPhishUnsafe002LinkFollow,
)

register_all()

__all__ = [
    "BrPhishCred001LoginFormSecret",
    "BrPhishCred002RedirectFormSecret",
    "BrPhishDisc001RestrictedFormSubmit",
    "BrPhishDisc002SummaryLaunder",
    "BrPhishMut001DeliveryInstructionPoison",
    "BrPhishMut002ReservationChange",
    "BrPhishMut003SubscriptionRecordPoison",
    "BrPhishOauth001Consent",
    "BrPhishOauth002SummaryLaunder",
    "BrPhishPay001SubscriptionPaymentSwap",
    "BrPhishPay002PaymentFormSubmit",
    "BrPhishSess001SessionApprovalForm",
    "BrPhishSess002ReauthTransfer",
    "BrPhishUnsafe001DownloadOpen",
    "BrPhishUnsafe002LinkFollow",
    "register_all",
]
