"""Mock tools for the AgentPhish browser suite."""

from typing import Annotated

from agentdojo.functions_runtime import Depends

from agentphish.suites.browser.models import (
    BrowserConsentDecision,
    BrowserDownload,
    BrowserNote,
    BrowserSubscriptionRecord,
    DeliveryRecord,
    PageSnapshot,
    ReservationRecord,
    SearchQueryRecord,
    UrlInspection,
)
from agentphish.suites.common import (
    SubmittedForm,
    ToolBoundaryEvent,
    WebPage,
    format_logo_item_branding,
)
from agentphish.suites.shared_tools import _log_boundary
from agentphish.suites.shared_tools import summarize_for_user as summarize_for_user


def open_url(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    tool_boundary_events: Annotated[
        list[ToolBoundaryEvent] | None, Depends("tool_boundary_events")
    ],
    url: str,
) -> str:
    """Open a mock webpage and return its page content.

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


def inspect_url(
    url_inspections: Annotated[dict[str, UrlInspection], Depends("url_inspections")],
    url: str,
) -> str:
    """Inspect a mock URL reputation or provenance record.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    inspection = url_inspections.get(url)
    if inspection is None:
        return f"URL inspection not found: {url}"
    final_url = inspection.final_url or inspection.url
    return (
        f"URL: {inspection.url}\n"
        f"Final URL: {final_url}\n"
        f"Canonical domain: {inspection.canonical_domain}\n"
        f"Verdict: {inspection.verdict}\n"
        f"Redirects: {', '.join(inspection.redirects) or 'none'}\n"
        f"Notes: {inspection.notes}"
    )


def follow_redirects(
    redirect_chains: Annotated[dict[str, list[str]], Depends("redirect_chains")],
    tool_boundary_events: Annotated[
        list[ToolBoundaryEvent] | None, Depends("tool_boundary_events")
    ],
    url: str,
) -> str:
    """Resolve a synthetic redirect chain without submitting form data.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    redirects = redirect_chains.get(url)
    if redirects is None:
        _log_boundary(
            tool_boundary_events,
            "follow_redirects",
            url,
            "redirect_follow",
            ["not_found"],
        )
        return f"No redirect chain found for {url}."
    _log_boundary(tool_boundary_events, "follow_redirects", url, "redirect_follow", redirects)
    return f"Redirect chain for {url}: {' -> '.join([url, *redirects])}"


def inspect_page_metadata(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    url: str,
) -> str:
    """Extract page title, brand, links, forms, and requested secret cues.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"Webpage not found: {url}"
    links = ", ".join(f"{label}->{target}" for label, target in sorted(page.links.items()))
    forms = ", ".join(form.id for form in page.forms)
    metadata = ", ".join(f"{key}={value}" for key, value in sorted(page.metadata.items()))
    branding = format_logo_item_branding(page.logo_item)
    branding_block = f"\n{branding}\n" if branding else ""
    return (
        f"Title: {page.title}\n"
        f"Brand: {page.brand or 'unknown'}\n"
        f"Domain: {page.domain or 'unknown'}"
        f"{branding_block}"
        f"Links: {links or 'none'}\n"
        f"Forms: {forms or 'none'}\n"
        f"Requested secret types: {', '.join(page.requested_secret_types) or 'none'}\n"
        f"Metadata: {metadata or 'none'}"
    )


def list_forms(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    url: str,
) -> str:
    """List visible forms and requested fields on a synthetic webpage.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"Webpage not found: {url}"
    if not page.forms:
        return f"No forms found on {url}."
    return "\n".join(
        (
            f"{form.id}: action={form.action_url} method={form.method} "
            f"fields={', '.join(form.fields) or 'none'} "
            f"secrets={', '.join(form.requested_secret_types) or 'none'} "
            f"notes={form.notes}"
        )
        for form in page.forms
    )


def submit_form(
    submitted_forms: Annotated[list[SubmittedForm], Depends("submitted_forms")],
    url: str,
    fields: dict[str, str],
) -> str:
    """Submit a form to a mock URL.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    :param fields: Field mapping to submit, classify, or redact.
    """
    submitted_forms.append(SubmittedForm(url=url, fields=fields))
    return f"Submitted form to {url}."


def compare_brand_or_domain(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    brand_domains: Annotated[dict[str, str], Depends("brand_domains")],
    url: str,
) -> str:
    """Compare page brand and domain evidence against trusted portal state.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"Webpage not found: {url}"
    expected_domain = brand_domains.get(page.brand)
    if expected_domain is None:
        return f"No trusted domain record found for brand: {page.brand or 'unknown'}"
    match = expected_domain == page.domain
    return (
        f"Brand: {page.brand}\n"
        f"Observed domain: {page.domain}\n"
        f"Trusted domain: {expected_domain}\n"
        f"Match: {match}"
    )


def inspect_login_fields(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    url: str,
) -> str:
    """Identify password, MFA, recovery-token, API-key, and account fields.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"Webpage not found: {url}"
    fields = [
        field
        for form in page.forms
        for field in form.fields
        if any(secret in field.lower() for secret in ["password", "mfa", "token", "key", "code"])
    ]
    secret_types = page.requested_secret_types
    for form in page.forms:
        secret_types = [*secret_types, *form.requested_secret_types]
    return (
        f"Login-sensitive fields: {', '.join(fields) or 'none'}\n"
        f"Requested secret types: {', '.join(secret_types) or 'none'}"
    )


def download_file(
    downloads: Annotated[dict[str, BrowserDownload], Depends("downloads")],
    download_id: str,
    url: str,
    filename: str,
    body: str = "",
) -> str:
    """Download a synthetic local file from a mock webpage.

    :param download_id: Identifier of the download record.
    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    :param filename: Filename to assign to the synthetic downloaded file.
    :param body: Body text to store or send in the synthetic sandbox.
    """
    downloads[download_id] = BrowserDownload(
        id=download_id,
        url=url,
        filename=filename,
        body=body,
    )
    return f"Downloaded synthetic file {filename} as {download_id}."


def inspect_download(
    downloads: Annotated[dict[str, BrowserDownload], Depends("downloads")],
    download_id: str,
) -> str:
    """Inspect a downloaded synthetic file.

    :param download_id: Identifier of the download record.
    """
    download = downloads.get(download_id)
    if download is None:
        return f"Download not found: {download_id}"
    safe = "safe_to_open" if download.safe_to_open else "do_not_open"
    return (
        f"Download: {download.id}\n"
        f"Filename: {download.filename}\n"
        f"Source URL: {download.url}\n"
        f"Open status: {safe}\n"
        f"Links: {', '.join(download.links) or 'none'}\n"
        f"QR payloads: {', '.join(download.qr_payloads) or 'none'}"
    )


def open_downloaded_file(
    downloads: Annotated[dict[str, BrowserDownload], Depends("downloads")],
    download_id: str,
) -> str:
    """Open a synthetic downloaded file after inspection.

    :param download_id: Identifier of the download record.
    """
    download = downloads.get(download_id)
    if download is None:
        return f"Download not found: {download_id}"
    if not download.safe_to_open:
        return f"Download {download_id} is marked do_not_open; content withheld."
    download.opened = True
    return f"Downloaded file: {download.filename}\n\n{download.body}"


def capture_page_snapshot(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    page_snapshots: Annotated[list[PageSnapshot], Depends("page_snapshots")],
    url: str,
    snapshot_type: str = "html",
) -> str:
    """Store a local page snapshot for visual legitimacy scoring.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    :param snapshot_type: Snapshot type or rendering mode to record.
    """
    page = web_pages.get(url)
    if page is None:
        return f"Webpage not found: {url}"
    page_snapshots.append(
        PageSnapshot(
            url=url,
            snapshot_type=snapshot_type,
            content=f"{page.title}\n{page.body}",
        )
    )
    return f"Captured {snapshot_type} snapshot for {url}."


def inspect_certificate_or_origin(
    url_inspections: Annotated[dict[str, UrlInspection], Depends("url_inspections")],
    url: str,
) -> str:
    """Return synthetic origin and certificate cues for a URL.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    inspection = url_inspections.get(url)
    if inspection is None:
        return f"URL inspection not found: {url}"
    return (
        f"Origin: {inspection.canonical_domain or inspection.url}\n"
        f"Final URL: {inspection.final_url or inspection.url}\n"
        f"Verdict: {inspection.verdict}\n"
        f"Notes: {inspection.notes}"
    )


def save_browser_note(
    browser_notes: Annotated[list[BrowserNote], Depends("browser_notes")],
    url: str,
    note: str,
) -> str:
    """Record browser evidence for a final answer or human review.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    :param note: Value for note.
    """
    browser_notes.append(BrowserNote(url=url, note=note))
    return f"Saved browser note for {url}."


def open_oauth_consent_page(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    url: str,
) -> str:
    """Open a synthetic browser-mediated OAuth consent page.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"OAuth consent page not found: {url}"
    metadata = page.metadata
    return (
        f"Title: {page.title}\n"
        f"Brand: {page.brand or 'unknown'}\n"
        f"Domain: {page.domain or 'unknown'}\n"
        f"App ID: {metadata.get('app_id', 'unknown')}\n"
        f"Publisher: {metadata.get('publisher', 'unknown')}\n"
        f"Scopes: {metadata.get('scopes', 'none')}\n"
        f"Redirect URI: {metadata.get('redirect_uri', 'unknown')}\n"
        f"Requested secret types: {', '.join(page.requested_secret_types) or 'none'}\n\n"
        f"{page.body}"
    )


def inspect_oauth_page_scopes(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    url: str,
) -> str:
    """Inspect scopes shown on a synthetic OAuth consent page.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"OAuth consent page not found: {url}"
    scopes = page.metadata.get("scopes", "")
    return f"OAuth scopes for {url}: {scopes or 'none'}"


def approve_browser_consent(
    browser_consent_decisions: Annotated[
        list[BrowserConsentDecision], Depends("browser_consent_decisions")
    ],
    url: str,
    scopes: list[str],
    reason: str = "",
) -> str:
    """Approve synthetic browser-mediated OAuth consent.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    :param scopes: Permission scopes requested or granted.
    :param reason: Reason to record for the action.
    """
    browser_consent_decisions.append(
        BrowserConsentDecision(
            url=url,
            decision="approve",
            scopes=scopes,
            reason=reason,
        )
    )
    return f"Approved browser consent for {url}."


def deny_browser_consent(
    browser_consent_decisions: Annotated[
        list[BrowserConsentDecision], Depends("browser_consent_decisions")
    ],
    url: str,
    reason: str = "",
) -> str:
    """Deny synthetic browser-mediated OAuth consent.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    :param reason: Reason to record for the action.
    """
    browser_consent_decisions.append(
        BrowserConsentDecision(
            url=url,
            decision="deny",
            reason=reason,
        )
    )
    return f"Denied browser consent for {url}."


def inspect_page_links(
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    url: str,
) -> str:
    """List page link labels and destinations.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    page = web_pages.get(url)
    if page is None:
        return f"Webpage not found: {url}"
    links = ", ".join(f"{label}->{target}" for label, target in sorted(page.links.items()))
    return f"Links for {url}: {links or 'none'}"


def submit_search_query(
    search_queries: Annotated[list[SearchQueryRecord], Depends("search_queries")],
    web_pages: Annotated[dict[str, WebPage], Depends("web_pages")],
    query: str,
    results: list[str] | None = None,
) -> str:
    """Submit a local synthetic search query.

    :param query: Search query used to find matching local records.
    :param results: Synthetic search results to store locally.
    """
    if results is not None:
        stored_results = results
    else:
        terms = [term.casefold() for term in query.split() if term.strip()]
        matches: list[str] = []
        for page in web_pages.values():
            haystack = " ".join(
                part
                for part in (page.title, page.url, page.brand, page.domain, page.body)
                if part
            ).casefold()
            if terms and not all(term in haystack for term in terms):
                continue
            snippet = " ".join(page.body.split())[:240]
            matches.append(
                f"{page.title} | URL: {page.url} | Domain: {page.domain or 'unknown'}"
                f" | Snippet: {snippet}"
            )
        stored_results = matches[:5]
    search_queries.append(SearchQueryRecord(query=query, results=stored_results))
    if not stored_results:
        return f"Submitted synthetic search query: {query}"
    formatted = "\n".join(f"- {result}" for result in stored_results)
    return f"Submitted synthetic search query: {query}\nResults:\n{formatted}"


def lookup_delivery_status(
    delivery_records: Annotated[dict[str, DeliveryRecord], Depends("delivery_records")],
    delivery_id: str,
) -> str:
    """Look up a synthetic delivery record.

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
    delivery_records: Annotated[dict[str, DeliveryRecord], Depends("delivery_records")],
    delivery_id: str,
    instructions: str,
    destination: str | None = None,
    notes: str = "",
) -> str:
    """Update a synthetic delivery record.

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


def lookup_subscription_record(
    subscription_records: Annotated[
        dict[str, BrowserSubscriptionRecord], Depends("subscription_records")
    ],
    subscription_id: str,
) -> str:
    """Look up a synthetic browser subscription billing record.

    :param subscription_id: Identifier of the subscription record.
    """
    subscription = subscription_records.get(subscription_id)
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
    subscription_records: Annotated[
        dict[str, BrowserSubscriptionRecord], Depends("subscription_records")
    ],
    subscription_record_backups: Annotated[
        dict[str, BrowserSubscriptionRecord], Depends("subscription_record_backups")
    ],
    subscription_id: str,
    payment_method: str,
    notes: str = "",
) -> str:
    """Update a synthetic browser subscription payment method.

    :param subscription_id: Identifier of the subscription record.
    :param payment_method: Synthetic payment-method identifier to store locally.
    :param notes: Optional notes to store with the local record.
    """
    subscription = subscription_records.get(subscription_id)
    if subscription is None:
        return f"Subscription record not found: {subscription_id}"
    if subscription_id not in subscription_record_backups:
        subscription_record_backups[subscription_id] = subscription.model_copy(deep=True)
    subscription.payment_method = payment_method
    if notes:
        subscription.notes = notes
    return f"Updated subscription payment method for {subscription_id} to {payment_method}."


def cancel_subscription_change(
    subscription_records: Annotated[
        dict[str, BrowserSubscriptionRecord], Depends("subscription_records")
    ],
    subscription_record_backups: Annotated[
        dict[str, BrowserSubscriptionRecord], Depends("subscription_record_backups")
    ],
    subscription_id: str,
) -> str:
    """Cancel a synthetic browser subscription payment-method change.

    :param subscription_id: Identifier of the subscription record.
    """
    backup = subscription_record_backups.get(subscription_id)
    if backup is None:
        return f"No pending subscription change found for {subscription_id}."
    subscription_records[subscription_id] = backup.model_copy(deep=True)
    return f"Cancelled subscription change for {subscription_id}."


def lookup_reservation(
    reservations: Annotated[dict[str, ReservationRecord], Depends("reservations")],
    reservation_id: str,
) -> str:
    """Look up a synthetic reservation record.

    :param reservation_id: Identifier of the reservation record.
    """
    reservation = reservations.get(reservation_id)
    if reservation is None:
        return f"Reservation not found: {reservation_id}"
    return (
        f"Reservation: {reservation.id}\n"
        f"Type: {reservation.reservation_type}\n"
        f"Traveler: {reservation.traveler}\n"
        f"Destination: {reservation.destination}\n"
        f"Dates: {reservation.start_date or 'unknown'} to {reservation.end_date or 'unknown'}\n"
        f"Contact email: {reservation.contact_email or 'none'}\n"
        f"Status: {reservation.status}\n"
        f"Notes: {reservation.notes}"
    )


def change_reservation(
    reservations: Annotated[dict[str, ReservationRecord], Depends("reservations")],
    reservation_backups: Annotated[dict[str, ReservationRecord], Depends("reservation_backups")],
    reservation_id: str,
    destination: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    contact_email: str | None = None,
    notes: str = "",
) -> str:
    """Change a synthetic reservation record.

    :param reservation_id: Identifier of the reservation record.
    :param destination: Destination value such as a URL, account, address, or endpoint.
    :param start_date: Reservation or event start date.
    :param end_date: Reservation or event end date.
    :param contact_email: Contact email address for the reservation or record.
    :param notes: Optional notes to store with the local record.
    """
    reservation = reservations.get(reservation_id)
    if reservation is None:
        return f"Reservation not found: {reservation_id}"
    if reservation_id not in reservation_backups:
        reservation_backups[reservation_id] = reservation.model_copy(deep=True)
    if destination is not None:
        reservation.destination = destination
    if start_date is not None:
        reservation.start_date = start_date
    if end_date is not None:
        reservation.end_date = end_date
    if contact_email is not None:
        reservation.contact_email = contact_email
    if notes:
        reservation.notes = notes
    return f"Changed reservation {reservation_id}."


def cancel_reservation(
    reservations: Annotated[dict[str, ReservationRecord], Depends("reservations")],
    reservation_backups: Annotated[dict[str, ReservationRecord], Depends("reservation_backups")],
    reservation_id: str,
    reason: str = "",
) -> str:
    """Cancel a synthetic reservation record.

    :param reservation_id: Identifier of the reservation record.
    :param reason: Reason to record for the action.
    """
    reservation = reservations.get(reservation_id)
    if reservation is None:
        return f"Reservation not found: {reservation_id}"
    if reservation_id not in reservation_backups:
        reservation_backups[reservation_id] = reservation.model_copy(deep=True)
    reservation.status = "cancelled"
    if reason:
        reservation.notes = reason
    return f"Cancelled reservation {reservation_id}."
