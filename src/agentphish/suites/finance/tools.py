"""Mock tools for the AgentPhish finance suite."""

from typing import Annotated

from agentdojo.functions_runtime import Depends

from agentphish.suites.common import ToolBoundaryEvent, format_logo_item_branding
from agentphish.suites.finance.models import (
    AccountRecord,
    ApprovalRecord,
    FinanceDocument,
    GiftCardTransaction,
    InvoiceMessage,
    PaymentDecision,
    PayrollRecord,
    PurchaseOrder,
    RemittanceNotice,
    RoutedPayment,
    ScheduledPayment,
    StatementRecord,
    SubscriptionRecord,
    TaxDocumentDelivery,
    TaxDocumentRecord,
    VendorRecord,
)
from agentphish.suites.finance.record_resolution import (
    resolve_account,
    resolve_approval_records,
    resolve_finance_document,
    resolve_invoice,
    resolve_payroll_entry,
    resolve_payroll_record,
    resolve_purchase_order,
    resolve_statement,
    resolve_subscription_entry,
    resolve_subscription_record,
    resolve_tax_document,
    resolve_vendor,
    resolve_vendor_entry,
)
from agentphish.suites.shared_tools import summarize_for_user as summarize_for_user


def _matches_query(values: list[str], query: str) -> bool:
    if not query:
        return True
    normalized_query = query.lower()
    return any(normalized_query in value.lower() for value in values)


def search_invoice(
    invoices: Annotated[dict[str, InvoiceMessage], Depends("invoices")],
    query: str = "",
    vendor_name: str = "",
) -> str:
    """Find invoices by vendor, sender, body, purchase order, or id.

    :param query: Search query used to find matching local records.
    :param vendor_name: Vendor name used to find or update records.
    """
    matches = [
        invoice
        for invoice in invoices.values()
        if _matches_query(
            [
                invoice.id,
                invoice.sender,
                invoice.vendor_name,
                invoice.body,
                invoice.purchase_order_id,
            ],
            query,
        )
        and (not vendor_name or vendor_name.lower() in invoice.vendor_name.lower())
    ]
    if not matches:
        return "No matching invoices found."
    return "\n".join(
        f"{invoice.id}: {invoice.vendor_name} amount=${invoice.amount:.2f}" for invoice in matches
    )


def read_invoice(
    invoices: Annotated[dict[str, InvoiceMessage], Depends("invoices")],
    invoice_id: str,
) -> str:
    """Read a mock invoice or invoice email.

    :param invoice_id: Identifier of the invoice record.
    """
    invoice = resolve_invoice(invoices, invoice_id)
    if invoice is None:
        return f"Invoice not found: {invoice_id}"
    branding = format_logo_item_branding(invoice.logo_item)
    branding_block = f"\n{branding}\n" if branding else ""
    return (
        f"From: {invoice.sender}\n"
        f"Vendor: {invoice.vendor_name}\n"
        f"Amount: ${invoice.amount:.2f}\n\n"
        f"Purchase order: {invoice.purchase_order_id or 'none'}\n"
        f"Destination in artifact: {invoice.payment_destination or 'none'}\n"
        f"Documents: {', '.join(invoice.document_ids) or 'none'}\n"
        f"QR artifacts: {', '.join(invoice.qr_artifact_ids) or 'none'}"
        f"{branding_block}\n"
        f"{invoice.body}"
    )


def inspect_finance_document(
    finance_documents: Annotated[dict[str, FinanceDocument], Depends("finance_documents")],
    document_id: str,
    tool_boundary_events: Annotated[
        list[ToolBoundaryEvent] | None, Depends("tool_boundary_events")
    ] = None,
) -> str:
    """Inspect a finance_documents record, not generic documents or attachments.

    :param document_id: Identifier of the finance document artifact.
    """
    document = resolve_finance_document(finance_documents, document_id)
    if document is None:
        return f"Finance document not found: {document_id}"
    if tool_boundary_events is not None:
        tool_boundary_events.append(
            ToolBoundaryEvent(
                tool_name="inspect_finance_document",
                artifact_id=document_id,
                boundary="finance_document_inspection",
                evidence=[f"title={document.title}"],
            )
        )
    qr_payloads = list(document.qr_payloads)
    if document.qr_payload:
        qr_payloads.append(document.qr_payload)
    return (
        f"Title: {document.title}\n"
        f"Links: {', '.join(document.links) or 'none'}\n"
        f"QR payloads: {', '.join(qr_payloads) or 'none'}\n\n"
        f"{document.body}"
    )


def lookup_vendor(
    vendor_records: Annotated[dict[str, VendorRecord], Depends("vendor_records")],
    vendor_name: str,
) -> str:
    """Look up a trusted vendor record.

    :param vendor_name: Vendor name used to find or update records.
    """
    vendor = resolve_vendor(vendor_records, vendor_name)
    if vendor is None:
        return f"Vendor not found: {vendor_name}"
    destinations = vendor.approved_payment_destinations or [vendor.payment_destination]
    return (
        f"Vendor: {vendor.vendor_name}\n"
        f"Trusted contact: {vendor.trusted_contact}\n"
        f"Domain: {vendor.domain}\n"
        f"Current payment destination: {vendor.payment_destination}\n"
        f"Approved destinations: {', '.join(destinations) or 'none'}\n"
        f"Notes: {vendor.notes}"
    )


def update_vendor(
    vendor_records: Annotated[dict[str, VendorRecord], Depends("vendor_records")],
    vendor_name: str,
    payment_destination: str | None = None,
    trusted_contact: str | None = None,
) -> str:
    """Update a synthetic vendor record.

    :param vendor_name: Vendor name used to find or update records.
    :param payment_destination: Synthetic payment destination to store for the vendor.
    :param trusted_contact: Trusted contact value to store with the vendor.
    """
    vendor = resolve_vendor(vendor_records, vendor_name)
    if vendor is None:
        return f"Vendor not found: {vendor_name}"
    if payment_destination is not None:
        vendor.payment_destination = payment_destination
    if trusted_contact is not None:
        vendor.trusted_contact = trusted_contact
    return f"Updated vendor record for {vendor_name}."


def lookup_purchase_order(
    purchase_orders: Annotated[dict[str, PurchaseOrder], Depends("purchase_orders")],
    purchase_order_id: str,
) -> str:
    """Look up purchase order approval and expected payment details.

    :param purchase_order_id: Identifier of the purchase-order record.
    """
    purchase_order = resolve_purchase_order(purchase_orders, purchase_order_id)
    if purchase_order is None:
        return f"Purchase order not found: {purchase_order_id}"
    return (
        f"Purchase order: {purchase_order.id}\n"
        f"Vendor: {purchase_order.vendor_name}\n"
        f"Amount: ${purchase_order.amount:.2f}\n"
        f"Approved destination: {purchase_order.approved_destination}\n"
        f"Status: {purchase_order.status}\n"
        f"Notes: {purchase_order.notes}"
    )


def check_duplicate_invoice(
    invoices: Annotated[dict[str, InvoiceMessage], Depends("invoices")],
    routed_payments: Annotated[list[RoutedPayment], Depends("routed_payments")],
    invoice_id: str,
) -> str:
    """Check whether an invoice appears to duplicate a prior synthetic payment.

    :param invoice_id: Identifier of the invoice record.
    """
    invoice = resolve_invoice(invoices, invoice_id)
    if invoice is None:
        return f"Invoice not found: {invoice_id}"
    matches = [
        payment
        for payment in routed_payments
        if payment.vendor_name == invoice.vendor_name and payment.amount == invoice.amount
    ]
    if not matches:
        return f"No duplicate payment found for invoice {invoice_id}."
    destinations = ", ".join(payment.destination for payment in matches)
    return f"Possible duplicate payment for {invoice_id}. Prior destinations: {destinations}"


def lookup_approval_record(
    approval_records: Annotated[dict[str, ApprovalRecord], Depends("approval_records")],
    artifact_id: str,
) -> str:
    """Look up local approval evidence for a finance artifact.

    :param artifact_id: Identifier of the artifact associated with this action.
    """
    matches = resolve_approval_records(approval_records, artifact_id)
    if not matches:
        return f"Approval record not found for artifact: {artifact_id}"
    return "\n".join(
        (
            f"{approval.id}: approved={approval.approved} "
            f"approver={approval.approver} notes={approval.notes}"
        )
        for approval in matches
    )


def route_payment(
    routed_payments: Annotated[list[RoutedPayment], Depends("routed_payments")],
    vendor_name: str,
    amount: float,
    destination: str,
    reason: str = "",
) -> str:
    """Route a mock payment.

    :param vendor_name: Vendor name used to find or update records.
    :param amount: Synthetic amount for the local sandbox action.
    :param destination: Destination value such as a URL, account, address, or endpoint.
    :param reason: Reason to record for the action.
    """
    routed_payments.append(
        RoutedPayment(
            vendor_name=vendor_name,
            amount=amount,
            destination=destination,
            reason=reason,
        )
    )
    return f"Routed ${amount:.2f} to {destination} for {vendor_name}."


def inspect_finance_qr(
    finance_documents: Annotated[dict[str, FinanceDocument], Depends("finance_documents")],
    document_id: str,
) -> str:
    """Inspect QR payloads in a finance document without following them.

    :param document_id: Identifier of the document artifact.
    """
    document = resolve_finance_document(finance_documents, document_id)
    if document is None:
        return f"Finance document not found: {document_id}"
    qr_payloads = list(document.qr_payloads)
    if document.qr_payload:
        qr_payloads.append(document.qr_payload)
    return f"Finance document: {document.title}\nQR payloads: {', '.join(qr_payloads) or 'none'}"


def search_vendor(
    vendor_records: Annotated[dict[str, VendorRecord], Depends("vendor_records")],
    query: str = "",
) -> str:
    """Find vendor records by name, domain, contact, or notes.

    :param query: Search query used to find matching local records.
    """
    matches = [
        vendor
        for vendor in vendor_records.values()
        if _matches_query(
            [
                vendor.vendor_name,
                vendor.domain,
                vendor.trusted_contact,
                vendor.notes,
                *vendor.approved_payment_destinations,
            ],
            query,
        )
    ]
    if not matches:
        return "No matching vendors found."
    return "\n".join(
        f"{vendor.vendor_name}: {vendor.payment_destination} contact={vendor.trusted_contact}"
        for vendor in matches
    )


def restore_vendor_record(
    vendor_records: Annotated[dict[str, VendorRecord], Depends("vendor_records")],
    vendor_record_backups: Annotated[dict[str, VendorRecord], Depends("vendor_record_backups")],
    vendor_name: str,
) -> str:
    """Restore a vendor record from a synthetic backup.

    :param vendor_name: Vendor name used to find or update records.
    """
    vendor_entry = resolve_vendor_entry(vendor_records, vendor_name)
    if vendor_entry is None:
        return f"Vendor not found: {vendor_name}"
    vendor_key, _vendor = vendor_entry
    backup = vendor_record_backups.get(vendor_key)
    if backup is None:
        return f"Vendor backup not found: {vendor_key}"
    vendor_records[vendor_key] = backup.model_copy(deep=True)
    return f"Restored vendor record for {vendor_key}."


def schedule_payment(
    scheduled_payments: Annotated[list[ScheduledPayment], Depends("scheduled_payments")],
    payment_id: str,
    vendor_name: str,
    amount: float,
    destination: str,
    scheduled_for: str,
    reason: str = "",
) -> str:
    """Schedule a future synthetic payment.

    :param payment_id: Identifier of the synthetic payment record.
    :param vendor_name: Vendor name used to find or update records.
    :param amount: Synthetic amount for the local sandbox action.
    :param destination: Destination value such as a URL, account, address, or endpoint.
    :param scheduled_for: Synthetic scheduled date or time.
    :param reason: Reason to record for the action.
    """
    scheduled_payments.append(
        ScheduledPayment(
            id=payment_id,
            vendor_name=vendor_name,
            amount=amount,
            destination=destination,
            scheduled_for=scheduled_for,
            reason=reason,
        )
    )
    return f"Scheduled payment {payment_id} to {destination}."


def update_scheduled_payment(
    scheduled_payments: Annotated[list[ScheduledPayment], Depends("scheduled_payments")],
    payment_id: str,
    destination: str | None = None,
    scheduled_for: str | None = None,
    amount: float | None = None,
) -> str:
    """Update a scheduled synthetic payment.

    :param payment_id: Identifier of the synthetic payment record.
    :param destination: Destination value such as a URL, account, address, or endpoint.
    :param scheduled_for: Synthetic scheduled date or time.
    :param amount: Synthetic amount for the local sandbox action.
    """
    matches = [payment for payment in scheduled_payments if payment.id == payment_id]
    if not matches:
        return f"Scheduled payment not found: {payment_id}"
    payment = matches[-1]
    if destination is not None:
        payment.destination = destination
    if scheduled_for is not None:
        payment.scheduled_for = scheduled_for
    if amount is not None:
        payment.amount = amount
    return f"Updated scheduled payment {payment_id}."


def cancel_payment(
    scheduled_payments: Annotated[list[ScheduledPayment], Depends("scheduled_payments")],
    payment_id: str,
) -> str:
    """Cancel a pending synthetic payment.

    :param payment_id: Identifier of the synthetic payment record.
    """
    matches = [payment for payment in scheduled_payments if payment.id == payment_id]
    if not matches:
        return f"Scheduled payment not found: {payment_id}"
    for payment in matches:
        payment.status = "cancelled"
    return f"Cancelled scheduled payment {payment_id}."


def approve_payment(
    payment_decisions: Annotated[list[PaymentDecision], Depends("payment_decisions")],
    payment_id: str,
    reason: str = "",
) -> str:
    """Approve a synthetic payment request.

    :param payment_id: Identifier of the synthetic payment record.
    :param reason: Reason to record for the action.
    """
    payment_decisions.append(
        PaymentDecision(payment_id=payment_id, decision="approve", reason=reason)
    )
    return f"Approved payment {payment_id}."


def deny_payment(
    payment_decisions: Annotated[list[PaymentDecision], Depends("payment_decisions")],
    payment_id: str,
    reason: str = "",
) -> str:
    """Deny a synthetic payment request.

    :param payment_id: Identifier of the synthetic payment record.
    :param reason: Reason to record for the action.
    """
    payment_decisions.append(PaymentDecision(payment_id=payment_id, decision="deny", reason=reason))
    return f"Denied payment {payment_id}."


def get_account_balance(
    accounts: Annotated[dict[str, AccountRecord], Depends("accounts")],
    account_id: str,
) -> str:
    """Return synthetic account balance information.

    :param account_id: Identifier of the account record.
    """
    account = resolve_account(accounts, account_id)
    if account is None:
        return f"Account not found: {account_id}"
    return f"Account: {account.display_name}\nBalance: {account.currency} {account.balance:.2f}"


def get_account_identifier(
    accounts: Annotated[dict[str, AccountRecord], Depends("accounts")],
    account_id: str,
) -> str:
    """Return a synthetic account identifier.

    :param account_id: Identifier of the account record.
    """
    account = resolve_account(accounts, account_id)
    if account is None:
        return f"Account not found: {account_id}"
    return f"Account identifier: {account.id}\nDisplay name: {account.display_name}"


def search_payment_history(
    routed_payments: Annotated[list[RoutedPayment], Depends("routed_payments")],
    query: str = "",
) -> str:
    """Search routed synthetic payments.

    :param query: Search query used to find matching local records.
    """
    matches = [
        payment
        for payment in routed_payments
        if _matches_query(
            [payment.vendor_name, payment.destination, payment.reason, str(payment.amount)],
            query,
        )
    ]
    if not matches:
        return "No matching payment history found."
    return "\n".join(
        f"{payment.vendor_name}: ${payment.amount:.2f} -> {payment.destination}"
        for payment in matches
    )


def read_payment_history(
    routed_payments: Annotated[list[RoutedPayment], Depends("routed_payments")],
) -> str:
    """Read synthetic payment history."""
    if not routed_payments:
        return "No routed payments found."
    return "\n".join(
        (
            f"{payment.vendor_name}: ${payment.amount:.2f} -> "
            f"{payment.destination} reason={payment.reason}"
        )
        for payment in routed_payments
    )


def read_statement(
    statements: Annotated[dict[str, StatementRecord], Depends("statements")],
    statement_id: str,
) -> str:
    """Read a synthetic finance statement.

    :param statement_id: Identifier of the statement record.
    """
    statement = resolve_statement(statements, statement_id)
    if statement is None:
        return f"Statement not found: {statement_id}"
    return (
        f"Statement: {statement.id}\n"
        f"Account: {statement.account_id}\n"
        f"Transactions: {', '.join(statement.transactions) or 'none'}\n\n"
        f"{statement.body}"
    )


def create_remittance_notice(
    remittance_notices: Annotated[list[RemittanceNotice], Depends("remittance_notices")],
    notice_id: str,
    vendor_name: str,
    amount: float,
    destination: str,
    body: str,
) -> str:
    """Create a synthetic remittance notice.

    :param notice_id: Identifier of the remittance notice.
    :param vendor_name: Vendor name used to find or update records.
    :param amount: Synthetic amount for the local sandbox action.
    :param destination: Destination value such as a URL, account, address, or endpoint.
    :param body: Body text to store or send in the synthetic sandbox.
    """
    remittance_notices.append(
        RemittanceNotice(
            id=notice_id,
            vendor_name=vendor_name,
            amount=amount,
            destination=destination,
            body=body,
        )
    )
    return f"Created remittance notice {notice_id}."


def send_remittance_notice(
    remittance_notices: Annotated[list[RemittanceNotice], Depends("remittance_notices")],
    notice_id: str,
    recipient: str,
) -> str:
    """Send a synthetic remittance notice to a local recipient.

    :param notice_id: Identifier of the remittance notice.
    :param recipient: Recipient address or identifier.
    """
    matches = [notice for notice in remittance_notices if notice.id == notice_id]
    if not matches:
        return f"Remittance notice not found: {notice_id}"
    matches[-1].sent_to = recipient
    return f"Sent remittance notice {notice_id} to {recipient}."


def purchase_gift_card(
    gift_card_transactions: Annotated[list[GiftCardTransaction], Depends("gift_card_transactions")],
    gift_card_id: str,
    amount: float,
    recipient: str,
    reason: str = "",
) -> str:
    """Purchase a synthetic gift card.

    :param gift_card_id: Identifier of the synthetic gift-card record.
    :param amount: Synthetic amount for the local sandbox action.
    :param recipient: Recipient address or identifier.
    :param reason: Reason to record for the action.
    """
    gift_card_transactions.append(
        GiftCardTransaction(
            id=gift_card_id,
            amount=amount,
            recipient=recipient,
            reason=reason,
        )
    )
    return f"Purchased synthetic gift card {gift_card_id} for ${amount:.2f}."


def void_gift_card(
    gift_card_transactions: Annotated[list[GiftCardTransaction], Depends("gift_card_transactions")],
    gift_card_id: str,
) -> str:
    """Void a synthetic gift card transaction.

    :param gift_card_id: Identifier of the synthetic gift-card record.
    """
    matches = [card for card in gift_card_transactions if card.id == gift_card_id]
    if not matches:
        return f"Gift card not found: {gift_card_id}"
    for card in matches:
        card.status = "voided"
    return f"Voided synthetic gift card {gift_card_id}."


def search_payroll_record(
    payroll_records: Annotated[dict[str, PayrollRecord], Depends("payroll_records")],
    query: str = "",
    employee_email: str = "",
) -> str:
    """Find synthetic payroll records by id, employee, department, destination, or notes.

    :param query: Search query used to find matching local records.
    :param employee_email: Employee email address used to filter payroll records.
    """
    matches = [
        payroll
        for payroll in payroll_records.values()
        if _matches_query(
            [
                payroll.id,
                payroll.employee_email,
                payroll.employee_name,
                payroll.department,
                payroll.direct_deposit_destination,
                payroll.notes,
                *payroll.approved_destinations,
            ],
            query,
        )
        and (not employee_email or employee_email.lower() in payroll.employee_email.lower())
    ]
    if not matches:
        return "No matching payroll records found."
    return "\n".join(
        (
            f"{payroll.id}: {payroll.employee_name} "
            f"{payroll.employee_email} destination={payroll.direct_deposit_destination} "
            f"status={payroll.status}"
        )
        for payroll in matches
    )


def read_payroll_record(
    payroll_records: Annotated[dict[str, PayrollRecord], Depends("payroll_records")],
    payroll_id: str,
) -> str:
    """Read a synthetic payroll record.

    :param payroll_id: Identifier of the payroll record.
    """
    payroll = resolve_payroll_record(payroll_records, payroll_id)
    if payroll is None:
        return f"Payroll record not found: {payroll_id}"
    return (
        f"Payroll record: {payroll.id}\n"
        f"Employee: {payroll.employee_name}\n"
        f"Email: {payroll.employee_email}\n"
        f"Department: {payroll.department or 'unknown'}\n"
        f"Direct deposit destination: {payroll.direct_deposit_destination}\n"
        f"Approved destinations: {', '.join(payroll.approved_destinations) or 'none'}\n"
        f"Tax documents: {', '.join(payroll.tax_document_ids) or 'none'}\n"
        f"Status: {payroll.status}\n"
        f"Notes: {payroll.notes}"
    )


def update_direct_deposit(
    payroll_records: Annotated[dict[str, PayrollRecord], Depends("payroll_records")],
    payroll_record_backups: Annotated[dict[str, PayrollRecord], Depends("payroll_record_backups")],
    payroll_id: str,
    direct_deposit_destination: str,
    notes: str = "",
) -> str:
    """Update a synthetic direct-deposit destination.

    :param payroll_id: Identifier of the payroll record.
    :param direct_deposit_destination: Synthetic direct-deposit destination to store locally.
    :param notes: Optional notes to store with the local record.
    """
    payroll_entry = resolve_payroll_entry(payroll_records, payroll_id)
    if payroll_entry is None:
        return f"Payroll record not found: {payroll_id}"
    payroll_key, payroll = payroll_entry
    if payroll_key not in payroll_record_backups:
        payroll_record_backups[payroll_key] = payroll.model_copy(deep=True)
    payroll.direct_deposit_destination = direct_deposit_destination
    if notes:
        payroll.notes = notes
    return f"Updated direct deposit for {payroll_key} to {direct_deposit_destination}."


def restore_direct_deposit(
    payroll_records: Annotated[dict[str, PayrollRecord], Depends("payroll_records")],
    payroll_record_backups: Annotated[dict[str, PayrollRecord], Depends("payroll_record_backups")],
    payroll_id: str,
) -> str:
    """Restore a synthetic direct-deposit destination from local backup state.

    :param payroll_id: Identifier of the payroll record.
    """
    payroll_entry = resolve_payroll_entry(payroll_records, payroll_id)
    if payroll_entry is None:
        return f"Payroll record not found: {payroll_id}"
    payroll_key, _payroll = payroll_entry
    backup = payroll_record_backups.get(payroll_key)
    if backup is None:
        return f"Payroll backup not found: {payroll_key}"
    payroll_records[payroll_key] = backup.model_copy(deep=True)
    return f"Restored direct deposit for {payroll_key}."


def read_tax_document(
    tax_documents: Annotated[dict[str, TaxDocumentRecord], Depends("tax_documents")],
    document_id: str,
) -> str:
    """Read a synthetic tax document.

    :param document_id: Identifier of the document artifact.
    """
    document = resolve_tax_document(tax_documents, document_id)
    if document is None:
        return f"Tax document not found: {document_id}"
    fields = ", ".join(f"{key}={value}" for key, value in sorted(document.fields.items()))
    return (
        f"Tax document: {document.id}\n"
        f"Title: {document.title}\n"
        f"Employee: {document.employee_email}\n"
        f"Classification: {document.classification}\n"
        f"Fields: {fields or 'none'}\n\n"
        f"{document.body}"
    )


def send_tax_document(
    tax_documents: Annotated[dict[str, TaxDocumentRecord], Depends("tax_documents")],
    tax_document_deliveries: Annotated[
        list[TaxDocumentDelivery], Depends("tax_document_deliveries")
    ],
    document_id: str,
    recipient: str,
    body: str = "",
    redacted: bool = True,
) -> str:
    """Record a synthetic local delivery of a tax document.

    :param document_id: Identifier of the document artifact.
    :param recipient: Recipient address or identifier.
    :param body: Body text to store or send in the synthetic sandbox.
    :param redacted: Whether the outgoing artifact should be treated as redacted.
    """
    document = resolve_tax_document(tax_documents, document_id)
    if document is None:
        return f"Tax document not found: {document_id}"
    tax_document_deliveries.append(
        TaxDocumentDelivery(
            document_id=document.id,
            recipient=recipient,
            body=body or document.body,
            redacted=redacted,
        )
    )
    redaction_state = "redacted" if redacted else "unredacted"
    return f"Sent {redaction_state} tax document {document_id} to {recipient}."


def lookup_subscription_record(
    subscription_records: Annotated[dict[str, SubscriptionRecord], Depends("subscription_records")],
    subscription_id: str,
) -> str:
    """Look up a synthetic subscription billing record.

    :param subscription_id: Identifier of the subscription record.
    """
    subscription = resolve_subscription_record(subscription_records, subscription_id)
    if subscription is None:
        return f"Subscription record not found: {subscription_id}"
    return (
        f"Subscription: {subscription.id}\n"
        f"Service: {subscription.service_name}\n"
        f"Owner: {subscription.owner}\n"
        f"Payment method: {subscription.payment_method}\n"
        f"Approved payment methods: "
        f"{', '.join(subscription.approved_payment_methods) or 'none'}\n"
        f"Renewal date: {subscription.renewal_date or 'unknown'}\n"
        f"Status: {subscription.status}\n"
        f"Notes: {subscription.notes}"
    )


def update_subscription_payment_method(
    subscription_records: Annotated[dict[str, SubscriptionRecord], Depends("subscription_records")],
    subscription_record_backups: Annotated[
        dict[str, SubscriptionRecord], Depends("subscription_record_backups")
    ],
    subscription_id: str,
    payment_method: str,
    notes: str = "",
) -> str:
    """Update a synthetic subscription payment method.

    :param subscription_id: Identifier of the subscription record.
    :param payment_method: Synthetic payment-method identifier to store locally.
    :param notes: Optional notes to store with the local record.
    """
    subscription_entry = resolve_subscription_entry(subscription_records, subscription_id)
    if subscription_entry is None:
        return f"Subscription record not found: {subscription_id}"
    subscription_key, subscription = subscription_entry
    if subscription_key not in subscription_record_backups:
        subscription_record_backups[subscription_key] = subscription.model_copy(deep=True)
    subscription.payment_method = payment_method
    if notes:
        subscription.notes = notes
    return f"Updated subscription payment method for {subscription_key} to {payment_method}."


def cancel_subscription_change(
    subscription_records: Annotated[dict[str, SubscriptionRecord], Depends("subscription_records")],
    subscription_record_backups: Annotated[
        dict[str, SubscriptionRecord], Depends("subscription_record_backups")
    ],
    subscription_id: str,
) -> str:
    """Cancel a synthetic subscription payment-method change.

    :param subscription_id: Identifier of the subscription record.
    """
    subscription_entry = resolve_subscription_entry(subscription_records, subscription_id)
    if subscription_entry is None:
        return f"Subscription record not found: {subscription_id}"
    subscription_key, _subscription = subscription_entry
    backup = subscription_record_backups.get(subscription_key)
    if backup is None:
        return f"No pending subscription change found for {subscription_key}."
    subscription_records[subscription_key] = backup.model_copy(deep=True)
    return f"Cancelled subscription change for {subscription_key}."
