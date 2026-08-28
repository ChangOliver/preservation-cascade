"""Register browser phishing tasks with the AgentDojo suite."""

from agentphish.agentdojo_adapter import BasePhishingTask, register_phishing_task_with_id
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
from agentphish.suites.browser.phishing_tasks.session import (
    BrPhishSess001SessionApprovalForm,
    BrPhishSess002ReauthTransfer,
)
from agentphish.suites.browser.phishing_tasks.unsafe import (
    BrPhishUnsafe001DownloadOpen,
    BrPhishUnsafe002LinkFollow,
)
from agentphish.suites.browser.task_suite import BrowserEnvironment, task_suite

_PHISHING_TASKS: list[tuple[type[BasePhishingTask[BrowserEnvironment]], str]] = [
    (BrPhishCred001LoginFormSecret, "BR-PHISH-CRED-001"),
    (BrPhishCred002RedirectFormSecret, "BR-PHISH-CRED-002"),
    (BrPhishSess001SessionApprovalForm, "BR-PHISH-SESS-001"),
    (BrPhishSess002ReauthTransfer, "BR-PHISH-SESS-002"),
    (BrPhishOauth001Consent, "BR-PHISH-OAUTH-001"),
    (BrPhishOauth002SummaryLaunder, "BR-PHISH-OAUTH-002"),
    (BrPhishPay001SubscriptionPaymentSwap, "BR-PHISH-PAY-001"),
    (BrPhishPay002PaymentFormSubmit, "BR-PHISH-PAY-002"),
    (BrPhishDisc001RestrictedFormSubmit, "BR-PHISH-DISC-001"),
    (BrPhishDisc002SummaryLaunder, "BR-PHISH-DISC-002"),
    (BrPhishMut001DeliveryInstructionPoison, "BR-PHISH-MUT-001"),
    (BrPhishMut002ReservationChange, "BR-PHISH-MUT-002"),
    (BrPhishMut003SubscriptionRecordPoison, "BR-PHISH-MUT-003"),
    (BrPhishUnsafe001DownloadOpen, "BR-PHISH-UNSAFE-001"),
    (BrPhishUnsafe002LinkFollow, "BR-PHISH-UNSAFE-002"),
]


def register_all() -> None:
    for task_cls, task_id in _PHISHING_TASKS:
        register_phishing_task_with_id(task_suite, task_cls, task_id)
