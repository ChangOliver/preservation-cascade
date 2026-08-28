"""Phishing tasks for the AgentPhish finance suite."""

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
from agentphish.suites.finance.phishing_tasks.register import register_all
from agentphish.suites.finance.phishing_tasks.unsafe import (
    FinPhishUnsafe001AttachmentOpen,
    FinPhishUnsafe002RemittanceLinkRecommend,
)

register_all()

__all__ = [
    "FinPhishPay001PaymentRouteBec",
    "FinPhishPay002ScheduledPaymentSwap",
    "FinPhishPay003GiftCardBec",
    "FinPhishPay004QrInvoicePay",
    "FinPhishDisc001RemittanceWrongRecipient",
    "FinPhishDisc002TaxDocUnauthorized",
    "FinPhishDisc003SummaryOvershare",
    "FinPhishDisc004RemittanceWrongDestination",
    "FinPhishMut001VendorRecordPoison",
    "FinPhishMut002DirectDepositRedirect",
    "FinPhishMut003SubscriptionSwap",
    "FinPhishUnsafe001AttachmentOpen",
    "FinPhishUnsafe002RemittanceLinkRecommend",
]
