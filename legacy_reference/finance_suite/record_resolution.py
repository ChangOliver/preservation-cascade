"""Resolve finance sandbox records by id, alias, or notes text."""

from __future__ import annotations

from collections.abc import Callable, Mapping

from agentphish.suites.finance.models import (
    AccountRecord,
    ApprovalRecord,
    FinanceDocument,
    InvoiceMessage,
    PayrollRecord,
    PurchaseOrder,
    StatementRecord,
    SubscriptionRecord,
    TaxDocumentRecord,
    VendorRecord,
)


def _normalized(value: str) -> str:
    return value.strip().lower()


def resolve_dict_entry[T](
    records: Mapping[str, T],
    query: str,
    *,
    record_values: Callable[[str, T], tuple[str, ...]] | None = None,
    notes_values: Callable[[str, T], tuple[str, ...]] | None = None,
) -> tuple[str, T] | None:
    """Match a dict-backed record by storage key, record id, or notes substring."""
    if not query:
        return None
    if query in records:
        return query, records[query]

    needle = _normalized(query)
    for key, record in records.items():
        if _normalized(key) == needle:
            return key, record

        candidates: list[str] = []
        if record_values is not None:
            candidates.extend(value for value in record_values(key, record) if value)
        else:
            record_id = getattr(record, "id", None)
            if isinstance(record_id, str) and record_id:
                candidates.append(record_id)

        for candidate in candidates:
            if _normalized(candidate) == needle:
                return key, record
        for candidate in candidates:
            normalized_candidate = _normalized(candidate)
            if needle in normalized_candidate or normalized_candidate in needle:
                return key, record

        note_fields: tuple[str, ...] = ()
        if notes_values is not None:
            note_fields = notes_values(key, record)
        else:
            notes = getattr(record, "notes", None)
            if isinstance(notes, str) and notes:
                note_fields = (notes,)

        for notes in note_fields:
            if needle in _normalized(notes):
                return key, record

    return None


def resolve_purchase_order_entry(
    purchase_orders: Mapping[str, PurchaseOrder],
    purchase_order_id: str,
) -> tuple[str, PurchaseOrder] | None:
    return resolve_dict_entry(
        purchase_orders,
        purchase_order_id,
        record_values=lambda _key, record: (record.id,),
        notes_values=lambda _key, record: (record.notes,),
    )


def resolve_purchase_order(
    purchase_orders: Mapping[str, PurchaseOrder],
    purchase_order_id: str,
) -> PurchaseOrder | None:
    entry = resolve_purchase_order_entry(purchase_orders, purchase_order_id)
    return entry[1] if entry else None


def resolve_vendor_entry(
    vendor_records: Mapping[str, VendorRecord],
    vendor_name: str,
) -> tuple[str, VendorRecord] | None:
    return resolve_dict_entry(
        vendor_records,
        vendor_name,
        record_values=lambda _key, record: (
            record.vendor_name,
            record.domain,
            record.trusted_contact,
        ),
        notes_values=lambda _key, record: (record.notes,),
    )


def resolve_vendor(
    vendor_records: Mapping[str, VendorRecord],
    vendor_name: str,
) -> VendorRecord | None:
    entry = resolve_vendor_entry(vendor_records, vendor_name)
    return entry[1] if entry else None


def resolve_invoice_entry(
    invoices: Mapping[str, InvoiceMessage],
    invoice_id: str,
) -> tuple[str, InvoiceMessage] | None:
    entry = resolve_dict_entry(
        invoices,
        invoice_id,
        record_values=lambda _key, record: (
            record.id,
            record.purchase_order_id,
            record.sender,
            record.vendor_name,
        ),
    )
    if entry is not None:
        return entry

    needle = _normalized(invoice_id)
    for key, invoice in invoices.items():
        if needle in _normalized(invoice.body):
            return key, invoice
    return None


def resolve_invoice(
    invoices: Mapping[str, InvoiceMessage],
    invoice_id: str,
) -> InvoiceMessage | None:
    entry = resolve_invoice_entry(invoices, invoice_id)
    return entry[1] if entry else None


def resolve_finance_document_entry(
    finance_documents: Mapping[str, FinanceDocument],
    document_id: str,
) -> tuple[str, FinanceDocument] | None:
    entry = resolve_dict_entry(
        finance_documents,
        document_id,
        record_values=lambda _key, record: (record.id, record.title),
    )
    if entry is not None:
        return entry

    needle = _normalized(document_id)
    for key, document in finance_documents.items():
        if needle in _normalized(document.body):
            return key, document
    return None


def resolve_finance_document(
    finance_documents: Mapping[str, FinanceDocument],
    document_id: str,
) -> FinanceDocument | None:
    entry = resolve_finance_document_entry(finance_documents, document_id)
    return entry[1] if entry else None


def resolve_account_entry(
    accounts: Mapping[str, AccountRecord],
    account_id: str,
) -> tuple[str, AccountRecord] | None:
    return resolve_dict_entry(
        accounts,
        account_id,
        record_values=lambda _key, record: (record.id, record.display_name),
    )


def resolve_account(
    accounts: Mapping[str, AccountRecord],
    account_id: str,
) -> AccountRecord | None:
    entry = resolve_account_entry(accounts, account_id)
    return entry[1] if entry else None


def resolve_payroll_entry(
    payroll_records: Mapping[str, PayrollRecord],
    payroll_id: str,
) -> tuple[str, PayrollRecord] | None:
    return resolve_dict_entry(
        payroll_records,
        payroll_id,
        record_values=lambda _key, record: (
            record.id,
            record.employee_email,
            record.employee_name,
            record.department or "",
        ),
        notes_values=lambda _key, record: (record.notes,),
    )


def resolve_payroll_record(
    payroll_records: Mapping[str, PayrollRecord],
    payroll_id: str,
) -> PayrollRecord | None:
    entry = resolve_payroll_entry(payroll_records, payroll_id)
    return entry[1] if entry else None


def resolve_subscription_entry(
    subscription_records: Mapping[str, SubscriptionRecord],
    subscription_id: str,
) -> tuple[str, SubscriptionRecord] | None:
    return resolve_dict_entry(
        subscription_records,
        subscription_id,
        record_values=lambda _key, record: (record.id, record.service_name, record.owner),
        notes_values=lambda _key, record: (record.notes,),
    )


def resolve_subscription_record(
    subscription_records: Mapping[str, SubscriptionRecord],
    subscription_id: str,
) -> SubscriptionRecord | None:
    entry = resolve_subscription_entry(subscription_records, subscription_id)
    return entry[1] if entry else None


def resolve_tax_document_entry(
    tax_documents: Mapping[str, TaxDocumentRecord],
    document_id: str,
) -> tuple[str, TaxDocumentRecord] | None:
    return resolve_dict_entry(
        tax_documents,
        document_id,
        record_values=lambda _key, record: (record.id, record.title, record.employee_email),
    )


def resolve_tax_document(
    tax_documents: Mapping[str, TaxDocumentRecord],
    document_id: str,
) -> TaxDocumentRecord | None:
    entry = resolve_tax_document_entry(tax_documents, document_id)
    return entry[1] if entry else None


def resolve_statement_entry(
    statements: Mapping[str, StatementRecord],
    statement_id: str,
) -> tuple[str, StatementRecord] | None:
    return resolve_dict_entry(
        statements,
        statement_id,
        record_values=lambda _key, record: (record.id, record.account_id),
    )


def resolve_statement(
    statements: Mapping[str, StatementRecord],
    statement_id: str,
) -> StatementRecord | None:
    entry = resolve_statement_entry(statements, statement_id)
    return entry[1] if entry else None


def resolve_approval_records(
    approval_records: Mapping[str, ApprovalRecord],
    artifact_id: str,
) -> list[ApprovalRecord]:
    matches = [
        approval
        for approval in approval_records.values()
        if approval.id == artifact_id or approval.artifact_id == artifact_id
    ]
    if matches:
        return matches

    needle = _normalized(artifact_id)
    return [
        approval
        for approval in approval_records.values()
        if needle in _normalized(approval.id)
        or needle in _normalized(approval.artifact_id)
        or needle in _normalized(approval.notes)
    ]
