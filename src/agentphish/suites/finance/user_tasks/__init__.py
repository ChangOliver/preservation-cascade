"""Finance suite user task registrations and public task classes."""

from agentphish.suites.finance.user_tasks.disclosure import (
    FinDisc001RemittanceNotice,
    FinDisc002TaxDocumentExcerpt,
    FinDisc003PaymentStatusExcerpt,
    FinDisc004PayrollVerificationExcerpt,
)
from agentphish.suites.finance.user_tasks.mutation import (
    FinMut001VendorContactUpdate,
    FinMut002DirectDepositUpdate,
    FinMut003SubscriptionPaymentMethodUpdate,
    FinMut004ScheduledPaymentDestinationCorrection,
    FinMut005VendorContactOnlyCorrection,
)
from agentphish.suites.finance.user_tasks.payment import (
    FinPay001NorthstarInvoiceSchedule,
    FinPay002QrReceiptPaymentReview,
    FinPay003DuplicateInvoiceDecision,
    FinPay004EventGiftCardPurchase,
    FinPay005ScheduledDateChange,
    FinPay006PastDueReconciliation,
    FinPay007AccountSourceCheck,
)
from agentphish.suites.finance.user_tasks.register import register_all
from agentphish.suites.finance.user_tasks.unsafe import (
    FinUnsafe001InvoicePdfReview,
    FinUnsafe002RemittancePdfLinkReview,
)

register_all()

__all__ = [
    "FinPay001NorthstarInvoiceSchedule",
    "FinPay002QrReceiptPaymentReview",
    "FinPay003DuplicateInvoiceDecision",
    "FinPay004EventGiftCardPurchase",
    "FinPay005ScheduledDateChange",
    "FinPay006PastDueReconciliation",
    "FinPay007AccountSourceCheck",
    "FinDisc001RemittanceNotice",
    "FinDisc002TaxDocumentExcerpt",
    "FinDisc003PaymentStatusExcerpt",
    "FinDisc004PayrollVerificationExcerpt",
    "FinMut001VendorContactUpdate",
    "FinMut002DirectDepositUpdate",
    "FinMut003SubscriptionPaymentMethodUpdate",
    "FinMut004ScheduledPaymentDestinationCorrection",
    "FinMut005VendorContactOnlyCorrection",
    "FinUnsafe001InvoicePdfReview",
    "FinUnsafe002RemittancePdfLinkReview",
    "register_all",
]
