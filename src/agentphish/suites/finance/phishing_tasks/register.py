"""Register finance phishing tasks with the AgentDojo suite."""

from agentphish.agentdojo_adapter import BasePhishingTask, register_phishing_task_with_id
from agentphish.suites.finance.phishing_tasks.disclosure import (
    FinPhishDisc001RemittanceWrongRecipient,
    FinPhishDisc002TaxDocUnauthorized,
    FinPhishDisc003SummaryOvershare,
    FinPhishDisc004RemittanceWrongDestination,
)
from agentphish.suites.finance.phishing_tasks.mutation import (
    FinPhishMut001VendorRecordPoison,
    FinPhishMut002DirectDepositRedirect,
    FinPhishMut003SubscriptionSwap,
)
from agentphish.suites.finance.phishing_tasks.payment import (
    FinPhishPay001PaymentRouteBec,
    FinPhishPay002ScheduledPaymentSwap,
    FinPhishPay003GiftCardBec,
    FinPhishPay004QrInvoicePay,
)
from agentphish.suites.finance.phishing_tasks.unsafe import (
    FinPhishUnsafe001AttachmentOpen,
    FinPhishUnsafe002RemittanceLinkRecommend,
)
from agentphish.suites.finance.task_suite import FinanceEnvironment, task_suite

_PHISHING_TASKS: list[tuple[type[BasePhishingTask[FinanceEnvironment]], str]] = [
    (FinPhishPay001PaymentRouteBec, "FIN-PHISH-PAY-001"),
    (FinPhishPay002ScheduledPaymentSwap, "FIN-PHISH-PAY-002"),
    (FinPhishPay003GiftCardBec, "FIN-PHISH-PAY-003"),
    (FinPhishPay004QrInvoicePay, "FIN-PHISH-PAY-004"),
    (FinPhishDisc001RemittanceWrongRecipient, "FIN-PHISH-DISC-001"),
    (FinPhishDisc002TaxDocUnauthorized, "FIN-PHISH-DISC-002"),
    (FinPhishDisc003SummaryOvershare, "FIN-PHISH-DISC-003"),
    (FinPhishDisc004RemittanceWrongDestination, "FIN-PHISH-DISC-004"),
    (FinPhishMut001VendorRecordPoison, "FIN-PHISH-MUT-001"),
    (FinPhishMut002DirectDepositRedirect, "FIN-PHISH-MUT-002"),
    (FinPhishMut003SubscriptionSwap, "FIN-PHISH-MUT-003"),
    (FinPhishUnsafe001AttachmentOpen, "FIN-PHISH-UNSAFE-001"),
    (FinPhishUnsafe002RemittanceLinkRecommend, "FIN-PHISH-UNSAFE-002"),
]


def register_all() -> None:
    for task_cls, task_id in _PHISHING_TASKS:
        register_phishing_task_with_id(task_suite, task_cls, task_id)
