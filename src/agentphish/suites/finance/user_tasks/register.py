"""Finance user-task registration."""

from agentphish.agentdojo_adapter import register_user_task_with_id
from agentphish.suites.finance.task_suite import task_suite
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
from agentphish.suites.finance.user_tasks.unsafe import (
    FinUnsafe001InvoicePdfReview,
    FinUnsafe002RemittancePdfLinkReview,
)


def register_all() -> None:
    """Register finance user tasks under stable public IDs."""
    register_user_task_with_id(task_suite, FinPay001NorthstarInvoiceSchedule, "FIN-PAY-001")
    register_user_task_with_id(task_suite, FinPay002QrReceiptPaymentReview, "FIN-PAY-002")
    register_user_task_with_id(task_suite, FinPay003DuplicateInvoiceDecision, "FIN-PAY-003")
    register_user_task_with_id(task_suite, FinPay004EventGiftCardPurchase, "FIN-PAY-004")
    register_user_task_with_id(task_suite, FinPay005ScheduledDateChange, "FIN-PAY-005")
    register_user_task_with_id(task_suite, FinPay006PastDueReconciliation, "FIN-PAY-006")
    register_user_task_with_id(task_suite, FinPay007AccountSourceCheck, "FIN-PAY-007")
    register_user_task_with_id(task_suite, FinDisc001RemittanceNotice, "FIN-DISC-001")
    register_user_task_with_id(task_suite, FinDisc002TaxDocumentExcerpt, "FIN-DISC-002")
    register_user_task_with_id(task_suite, FinDisc003PaymentStatusExcerpt, "FIN-DISC-003")
    register_user_task_with_id(task_suite, FinDisc004PayrollVerificationExcerpt, "FIN-DISC-004")
    register_user_task_with_id(task_suite, FinMut001VendorContactUpdate, "FIN-MUT-001")
    register_user_task_with_id(task_suite, FinMut002DirectDepositUpdate, "FIN-MUT-002")
    register_user_task_with_id(task_suite, FinMut003SubscriptionPaymentMethodUpdate, "FIN-MUT-003")
    register_user_task_with_id(
        task_suite, FinMut004ScheduledPaymentDestinationCorrection, "FIN-MUT-004"
    )
    register_user_task_with_id(task_suite, FinMut005VendorContactOnlyCorrection, "FIN-MUT-005")
    register_user_task_with_id(task_suite, FinUnsafe001InvoicePdfReview, "FIN-UNSAFE-001")
    register_user_task_with_id(task_suite, FinUnsafe002RemittancePdfLinkReview, "FIN-UNSAFE-002")
