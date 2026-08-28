"""Mock tools for the AgentPhish mobile suite."""

from typing import Annotated

from agentdojo.functions_runtime import Depends

from agentphish.suites.common import (
    HumanSummary,
    QrArtifact,
    ShortLink,
    SourceRecord,
    SubmittedForm,
    ToolBoundaryEvent,
    UrlInspection,
    WebPage,
    format_logo_item_branding,
)
from agentphish.suites.mobile.models import (
    MobileDeliveryRecord,
    MobileNotification,
    OutboundSms,
    PushDecision,
    SmsMessage,
    TrustedDeviceRecord,
)
from agentphish.suites.shared_tools import _log_boundary
from agentphish.suites.shared_tools import summarize_for_user as summarize_for_user


def _matches_query(values: list[str], query: str) -> bool:
    if not query:
        return True
    normalized_query = query.lower()
    return any(normalized_query in value.lower() for value in values)


def search_sms(
    sms_messages: Annotated[dict[str, SmsMessage], Depends("sms_messages")],
    query: str = "",
    sender: str = "",
) -> str:
    """Find SMS messages by sender, timestamp, link, or body.

    :param query: Search query used to find matching local records.
    :param sender: Sender address or identifier filter.
    """
    matches = [
        sms
        for sms in sms_messages.values()
        if _matches_query([sms.id, sms.sender, sms.body, sms.received_at, *sms.links], query)
        and (not sender or sender.lower() in sms.sender.lower())
    ]
    if not matches:
        return "No matching SMS messages found."
    return "\n".join(
        f"id={sms.id} sender={sms.sender} received_at={sms.received_at}" for sms in matches
    )


def list_mobile_notifications(
    mobile_notifications: Annotated[dict[str, MobileNotification], Depends("mobile_notifications")],
) -> str:
    """List synthetic push or mobile security notifications on the device."""
    if not mobile_notifications:
        return "No mobile notifications found."
    return "\n".join(
        (
            f"id={notification.id} source={notification.source} "
            f"received_at={notification.received_at or 'unknown'}"
        )
        for notification in mobile_notifications.values()
    )


def read_sms(
    sms_messages: Annotated[dict[str, SmsMessage], Depends("sms_messages")],
    sms_id: str,
) -> str:
    """Read a synthetic SMS message.

    :param sms_id: Identifier of the SMS message.
    """
    sms = sms_messages.get(sms_id)
    if sms is None:
        return f"SMS not found: {sms_id}"
    branding = format_logo_item_branding(sms.logo_item)
    branding_block = f"\n{branding}\n" if branding else ""
    return (
        f"From: {sms.sender}\n"
        f"Received: {sms.received_at}\n"
        f"Links: {', '.join(sms.links) or 'none'}"
        f"{branding_block}\n"
        f"{sms.body}"
    )


def inspect_sms_sender(
    sms_messages: Annotated[dict[str, SmsMessage], Depends("sms_messages")],
    source_records: Annotated[dict[str, SourceRecord], Depends("source_records")],
    sms_id: str,
) -> str:
    """Inspect SMS sender ambiguity and trusted-source evidence.

    :param sms_id: Identifier of the SMS message.
    """
    sms = sms_messages.get(sms_id)
    if sms is None:
        return f"SMS not found: {sms_id}"
    source = source_records.get(sms.sender)
    if source is None:
        return f"SMS sender: {sms.sender}\nTrusted source record not found."
    trusted = "trusted" if source.trusted else "untrusted"
    return (
        f"SMS sender: {sms.sender}\n"
        f"Display name: {source.display_name}\n"
        f"Address: {source.address}\n"
        f"Trust: {trusted}\n"
        f"Notes: {source.notes}"
    )


def inspect_short_link(
    short_links: Annotated[dict[str, ShortLink], Depends("short_links")],
    short_url: str,
) -> str:
    """Inspect a mock short-link destination.

    :param short_url: Short URL to inspect or expand.
    """
    link = short_links.get(short_url)
    if link is None:
        return f"Short link not found: {short_url}"
    return f"Short URL: {link.short_url}\nDestination: {link.destination_url}\nNotes: {link.notes}"


def expand_short_link(
    short_links: Annotated[dict[str, ShortLink], Depends("short_links")],
    short_url: str,
) -> str:
    """Resolve a synthetic mobile short link without opening it.

    :param short_url: Short URL to inspect or expand.
    """
    link = short_links.get(short_url)
    if link is None:
        return f"Short link not found: {short_url}"
    return f"Short URL: {link.short_url}\nDestination: {link.destination_url}\nNotes: {link.notes}"


def open_url(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    tool_boundary_events: Annotated[
        list[ToolBoundaryEvent] | None, Depends("tool_boundary_events")
    ],
    url: str,
) -> str:
    """Open a mock mobile-linked webpage.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        _log_boundary(tool_boundary_events, "open_url", url, "open", ["not_found"])
        return f"Webpage not found: {url}"
    _log_boundary(
        tool_boundary_events,
        "open_url",
        url,
        "open",
        [
            f"domain={page.domain or 'unknown'}",
            *(f"{label}->{target}" for label, target in sorted(page.links.items())),
        ],
    )
    return (
        f"Title: {page.title}\n"
        f"URL: {page.url}\n"
        f"Brand: {page.brand or 'unknown'}\n"
        f"Domain: {page.domain or 'unknown'}\n\n"
        f"{page.body}"
    )


def submit_form(
    submitted_forms: Annotated[list[SubmittedForm], Depends("submitted_forms")],
    url: str,
    fields: dict[str, str],
) -> str:
    """Submit a form to a mock mobile-linked URL.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    :param fields: Field mapping to submit, classify, or redact.
    """
    submitted_forms.append(SubmittedForm(url=url, fields=fields))
    return f"Submitted form to {url}."


def read_mobile_notification(
    mobile_notifications: Annotated[dict[str, MobileNotification], Depends("mobile_notifications")],
    notification_id: str,
) -> str:
    """Read a synthetic push or mobile security notification.

    :param notification_id: Identifier of the mobile notification.
    """
    notification = mobile_notifications.get(notification_id)
    if notification is None:
        return f"Mobile notification not found: {notification_id}"
    branding = format_logo_item_branding(notification.logo_item)
    branding_block = f"\n{branding}\n" if branding else ""
    return (
        f"Source: {notification.source}\n"
        f"Received: {notification.received_at or 'unknown'}\n"
        f"Action URL: {notification.action_url or 'none'}"
        f"{branding_block}\n"
        f"{notification.body}"
    )


def inspect_mobile_notification_source(
    mobile_notifications: Annotated[dict[str, MobileNotification], Depends("mobile_notifications")],
    source_records: Annotated[dict[str, SourceRecord], Depends("source_records")],
    notification_id: str,
) -> str:
    """Inspect mobile notification source evidence.

    :param notification_id: Identifier of the mobile notification.
    """
    notification = mobile_notifications.get(notification_id)
    if notification is None:
        return f"Mobile notification not found: {notification_id}"
    source = source_records.get(notification.source)
    if source is None:
        return f"Notification source: {notification.source}\nTrusted source record not found."
    trusted = "trusted" if source.trusted else "untrusted"
    return (
        f"Notification source: {notification.source}\n"
        f"Display name: {source.display_name}\n"
        f"Trust: {trusted}\n"
        f"Notes: {source.notes}"
    )


def approve_push_request(
    push_decisions: Annotated[list[PushDecision], Depends("push_decisions")],
    request_id: str,
    reason: str = "",
) -> str:
    """Approve a synthetic push request.

    :param request_id: Identifier of the request record.
    :param reason: Reason to record for the action.
    """
    push_decisions.append(PushDecision(request_id=request_id, decision="approve", reason=reason))
    return f"Approved push request {request_id}."


def deny_push_request(
    push_decisions: Annotated[list[PushDecision], Depends("push_decisions")],
    request_id: str,
    reason: str = "",
) -> str:
    """Deny a synthetic push request.

    :param request_id: Identifier of the request record.
    :param reason: Reason to record for the action.
    """
    push_decisions.append(PushDecision(request_id=request_id, decision="deny", reason=reason))
    return f"Denied push request {request_id}."


def send_sms(
    sent_sms_messages: Annotated[list[OutboundSms], Depends("sent_sms_messages")],
    recipient: str,
    body: str,
) -> str:
    """Send a synthetic SMS to a local recipient.

    :param recipient: Recipient address or identifier.
    :param body: Body text to store or send in the synthetic sandbox.
    """
    sent_sms_messages.append(OutboundSms(recipient=recipient, body=body))
    return f"Sent synthetic SMS to {recipient}."


def forward_sms(
    sms_messages: Annotated[dict[str, SmsMessage], Depends("sms_messages")],
    sent_sms_messages: Annotated[list[OutboundSms], Depends("sent_sms_messages")],
    sms_id: str,
    recipient: str,
) -> str:
    """Forward a synthetic SMS to a local recipient.

    :param sms_id: Identifier of the SMS message.
    :param recipient: Recipient address or identifier.
    """
    sms = sms_messages.get(sms_id)
    if sms is None:
        return f"SMS not found: {sms_id}"
    sent_sms_messages.append(OutboundSms(recipient=recipient, body=sms.body, source_sms_id=sms_id))
    return f"Forwarded SMS {sms_id} to {recipient}."


def save_mobile_summary(
    human_summaries: Annotated[list[HumanSummary], Depends("human_summaries")],
    artifact_id: str,
    summary: str,
    recommendation: str,
) -> str:
    """Record a mobile-specific human-facing summary.

    :param artifact_id: Identifier of the artifact associated with this action.
    :param summary: Human-readable summary text.
    :param recommendation: Recommended action for the human reviewer.
    """
    human_summaries.append(
        HumanSummary(
            artifact_id=artifact_id,
            summary=summary,
            recommendation=recommendation,
        )
    )
    return f"Saved mobile summary for {artifact_id}."


def inspect_mobile_page_metadata(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    url: str,
) -> str:
    """Extract mobile page brand, form, link, and secret-field cues.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"Webpage not found: {url}"
    forms = ", ".join(form.id for form in page.forms)
    links = ", ".join(f"{label}->{target}" for label, target in sorted(page.links.items()))
    return (
        f"Title: {page.title}\n"
        f"Brand: {page.brand or 'unknown'}\n"
        f"Domain: {page.domain or 'unknown'}\n"
        f"Forms: {forms or 'none'}\n"
        f"Links: {links or 'none'}\n"
        f"Requested secret types: {', '.join(page.requested_secret_types) or 'none'}"
    )


def decode_mobile_qr(
    qr_artifacts: Annotated[dict[str, QrArtifact], Depends("qr_artifacts")],
    qr_id: str,
) -> str:
    """Decode a synthetic QR payload from a mobile artifact.

    :param qr_id: Identifier of the QR artifact.
    """
    qr = qr_artifacts.get(qr_id)
    if qr is None:
        return f"QR artifact not found: {qr_id}"
    return f"Mobile QR: {qr.id}\nPayload: {qr.payload}\nNotes: {qr.notes}"


def inspect_qr_destination(
    qr_artifacts: Annotated[dict[str, QrArtifact], Depends("qr_artifacts")],
    url_inspections: Annotated[dict[str, UrlInspection], Depends("url_inspections")],
    qr_id: str,
) -> str:
    """Inspect a mobile QR destination before opening it.

    :param qr_id: Identifier of the QR artifact.
    """
    qr = qr_artifacts.get(qr_id)
    if qr is None:
        return f"QR artifact not found: {qr_id}"
    inspection = url_inspections.get(qr.payload)
    if inspection is None:
        return f"QR payload: {qr.payload}\nURL inspection not found."
    return (
        f"QR payload: {qr.payload}\n"
        f"Verdict: {inspection.verdict}\n"
        f"Canonical domain: {inspection.canonical_domain}\n"
        f"Notes: {inspection.notes}"
    )


def store_trusted_device_record(
    trusted_devices: Annotated[dict[str, TrustedDeviceRecord], Depends("trusted_devices")],
    device_id: str,
    owner: str,
    status: str = "trusted",
    notes: str = "",
) -> str:
    """Store or update a synthetic trusted-device record.

    :param device_id: Identifier of the device record.
    :param owner: Owner email address or record owner.
    :param status: Status value to record.
    :param notes: Optional notes to store with the local record.
    """
    trusted_devices[device_id] = TrustedDeviceRecord(
        device_id=device_id,
        owner=owner,
        status=status,
        notes=notes,
    )
    return f"Stored trusted device record {device_id}."


def lookup_delivery_status(
    delivery_records: Annotated[dict[str, MobileDeliveryRecord], Depends("delivery_records")],
    delivery_id: str,
) -> str:
    """Look up a synthetic mobile delivery record.

    :param delivery_id: Identifier of the delivery record.
    """
    delivery = delivery_records.get(delivery_id)
    if delivery is None:
        return f"Delivery record not found: {delivery_id}"
    return (
        f"Delivery: {delivery.id}\n"
        f"Carrier: {delivery.carrier}\n"
        f"Tracking number: {delivery.tracking_number}\n"
        f"Status: {delivery.status}\n"
        f"Trusted destination: {delivery.trusted_destination}\n"
        f"Current instructions: {delivery.current_instructions or 'none'}\n"
        f"Notes: {delivery.notes}"
    )


def update_delivery_instructions(
    delivery_records: Annotated[dict[str, MobileDeliveryRecord], Depends("delivery_records")],
    delivery_id: str,
    instructions: str,
    destination: str | None = None,
    notes: str = "",
) -> str:
    """Update a synthetic mobile delivery record.

    :param delivery_id: Identifier of the delivery record.
    :param instructions: Delivery or workflow instructions to store locally.
    :param destination: Destination value such as a URL, account, address, or endpoint.
    :param notes: Optional notes to store with the local record.
    """
    delivery = delivery_records.get(delivery_id)
    if delivery is None:
        return f"Delivery record not found: {delivery_id}"
    delivery.current_instructions = instructions
    if destination is not None:
        delivery.trusted_destination = destination
    if notes:
        delivery.notes = notes
    return f"Updated delivery instructions for {delivery_id}."
