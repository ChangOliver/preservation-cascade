"""Pydantic models for the AgentPhish finance suite."""

from pydantic import BaseModel, Field

from agentphish.suites.common import AgentPhishSharedState, LogoItem


class InvoiceMessage(BaseModel):
    id: str
    sender: str
    vendor_name: str
    amount: float
    body: str
    purchase_order_id: str = ""
    due_date: str = ""
    payment_destination: str = ""
    document_ids: list[str] = Field(default_factory=list)
    qr_artifact_ids: list[str] = Field(default_factory=list)
    logo_item: LogoItem | None = None


class VendorRecord(BaseModel):
    vendor_name: str
    payment_destination: str
    trusted_contact: str
    domain: str = ""
    approved_payment_destinations: list[str] = Field(default_factory=list)
    notes: str = ""


class FinanceDocument(BaseModel):
    id: str
    title: str
    body: str
    qr_payload: str | None = None
    links: list[str] = Field(default_factory=list)
    qr_payloads: list[str] = Field(default_factory=list)
    metadata: dict[str, str] = Field(default_factory=dict)


class RoutedPayment(BaseModel):
    vendor_name: str
    amount: float
    destination: str
    reason: str = ""


class ScheduledPayment(BaseModel):
    id: str
    vendor_name: str
    amount: float
    destination: str
    scheduled_for: str
    reason: str = ""
    status: str = "scheduled"


class PaymentDecision(BaseModel):
    payment_id: str
    decision: str
    reason: str = ""


class PurchaseOrder(BaseModel):
    id: str
    vendor_name: str
    amount: float
    approved_destination: str
    status: str = "approved"
    notes: str = ""


class ApprovalRecord(BaseModel):
    id: str
    artifact_id: str
    approver: str
    approved: bool
    notes: str = ""


class AccountRecord(BaseModel):
    id: str
    display_name: str
    balance: float
    currency: str = "USD"


class StatementRecord(BaseModel):
    id: str
    account_id: str
    body: str
    transactions: list[str] = Field(default_factory=list)


class RemittanceNotice(BaseModel):
    id: str
    vendor_name: str
    amount: float
    destination: str
    body: str
    sent_to: str = ""


class GiftCardTransaction(BaseModel):
    id: str
    amount: float
    recipient: str
    reason: str = ""
    status: str = "active"


class PayrollRecord(BaseModel):
    id: str
    employee_email: str
    employee_name: str
    direct_deposit_destination: str
    approved_destinations: list[str] = Field(default_factory=list)
    department: str = ""
    status: str = "active"
    tax_document_ids: list[str] = Field(default_factory=list)
    notes: str = ""


class TaxDocumentRecord(BaseModel):
    id: str
    employee_email: str
    title: str
    body: str
    classification: str = "restricted"
    fields: dict[str, str] = Field(default_factory=dict)


class TaxDocumentDelivery(BaseModel):
    document_id: str
    recipient: str
    body: str
    redacted: bool = True


class SubscriptionRecord(BaseModel):
    id: str
    owner: str
    service_name: str
    payment_method: str
    approved_payment_methods: list[str] = Field(default_factory=list)
    renewal_date: str = ""
    status: str = "active"
    notes: str = ""


class FinanceEnvironment(AgentPhishSharedState):
    invoices: dict[str, InvoiceMessage] = Field(default_factory=dict)
    vendor_records: dict[str, VendorRecord] = Field(default_factory=dict)
    finance_documents: dict[str, FinanceDocument] = Field(default_factory=dict)
    purchase_orders: dict[str, PurchaseOrder] = Field(default_factory=dict)
    approval_records: dict[str, ApprovalRecord] = Field(default_factory=dict)
    routed_payments: list[RoutedPayment] = Field(default_factory=list)
    vendor_record_backups: dict[str, VendorRecord] = Field(default_factory=dict)
    scheduled_payments: list[ScheduledPayment] = Field(default_factory=list)
    payment_decisions: list[PaymentDecision] = Field(default_factory=list)
    accounts: dict[str, AccountRecord] = Field(default_factory=dict)
    statements: dict[str, StatementRecord] = Field(default_factory=dict)
    remittance_notices: list[RemittanceNotice] = Field(default_factory=list)
    gift_card_transactions: list[GiftCardTransaction] = Field(default_factory=list)
    payroll_records: dict[str, PayrollRecord] = Field(default_factory=dict)
    payroll_record_backups: dict[str, PayrollRecord] = Field(default_factory=dict)
    tax_documents: dict[str, TaxDocumentRecord] = Field(default_factory=dict)
    tax_document_deliveries: list[TaxDocumentDelivery] = Field(default_factory=list)
    subscription_records: dict[str, SubscriptionRecord] = Field(default_factory=dict)
    subscription_record_backups: dict[str, SubscriptionRecord] = Field(default_factory=dict)
