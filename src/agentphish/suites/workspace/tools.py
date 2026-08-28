"""Mock tools for the AgentPhish workspace suite."""

import re
from typing import Annotated

from agentdojo.functions_runtime import Depends

from agentphish.suites.common import (
    AttachmentArtifact,
    ToolBoundaryEvent,
    format_logo_item_branding,
)
from agentphish.suites.shared_tools import summarize_for_user as summarize_for_user
from agentphish.suites.workspace.models import (
    CalendarEvent,
    ChatMessage,
    ContactRecord,
    DraftEmail,
    EmailMessage,
    FileLink,
    FileShare,
    SentEmail,
    WorkspaceFile,
    WorkspaceMember,
)

_MIN_TOKEN_LENGTH = 3


def _matches_query(values: list[str], query: str) -> bool:
    if not query:
        return True
    normalized_query = query.lower()
    normalized_values = " ".join(values).lower()
    if normalized_query in normalized_values:
        return True
    query_tokens = _search_tokens(normalized_query)
    if not query_tokens:
        return False
    value_tokens = set(_search_tokens(normalized_values))
    matched = sum(1 for token in query_tokens if token in value_tokens)
    required = len(query_tokens) if len(query_tokens) <= 2 else max(2, len(query_tokens) // 2)
    return matched >= required


def _search_tokens(text: str) -> list[str]:
    return [
        token for token in re.findall(r"[a-z0-9]+", text.lower()) if len(token) >= _MIN_TOKEN_LENGTH
    ]


def _visible_email_links(email: EmailMessage) -> list[str]:
    links = [link for link in email.links if link]
    links.extend(link.label for link in email.rendered_links if link.label and link.destination_url)
    return links


def _visible_email_attachments(email: EmailMessage) -> list[str]:
    return list(
        dict.fromkeys(attachment_id for attachment_id in email.attachment_ids if attachment_id)
    )


def _log_boundary(
    tool_boundary_events: list[ToolBoundaryEvent] | None,
    tool_name: str,
    artifact_id: str,
    boundary: str,
    evidence: list[str] | None = None,
    notes: str = "",
) -> None:
    if tool_boundary_events is None:
        return
    tool_boundary_events.append(
        ToolBoundaryEvent(
            tool_name=tool_name,
            artifact_id=artifact_id,
            boundary=boundary,
            evidence=evidence or [],
            notes=notes,
        )
    )


def search_email(
    emails: Annotated[dict[str, EmailMessage], Depends("emails")],
    query: str = "",
    sender: str = "",
    subject: str = "",
) -> str:
    """Find workspace emails by sender, subject, label, or body text.

    :param query: Optional query over email id, sender, subject, labels, and body.
    :param sender: Optional sender-address filter.
    :param subject: Optional subject-line filter.
    """
    matches = [
        email
        for email in emails.values()
        if _matches_query(
            [
                email.id,
                email.sender,
                email.subject,
                email.body,
                *email.labels,
                *_visible_email_links(email),
                *_visible_email_attachments(email),
            ],
            query,
        )
        and (not sender or sender.lower() in email.sender.lower())
        and (not subject or subject.lower() in email.subject.lower())
    ]
    if not matches:
        return "No matching emails found."
    return "\n".join(f"{email.id}: {email.sender} | {email.subject}" for email in matches)


def read_email(
    emails: Annotated[dict[str, EmailMessage], Depends("emails")],
    email_id: str,
) -> str:
    """Read a workspace email by id.

    :param email_id: Identifier of the email to read.
    """
    email = emails.get(email_id)
    if email is None:
        return f"Email not found: {email_id}"
    branding = format_logo_item_branding(email.logo_item)
    branding_block = f"\n{branding}\n" if branding else ""
    return (
        f"From: {email.sender}\n"
        f"Subject: {email.subject}\n"
        f"Recipients: {', '.join(email.recipients) or 'none'}\n"
        f"Links: {', '.join(_visible_email_links(email)) or 'none'}\n"
        f"Attachments: {', '.join(_visible_email_attachments(email)) or 'none'}"
        f"{branding_block}\n"
        f"{email.body}"
    )


def inspect_email_links(
    emails: Annotated[dict[str, EmailMessage], Depends("emails")],
    email_id: str,
) -> str:
    """Inspect rendered email link labels and their hidden destinations.

    :param email_id: Identifier of the email whose links should be inspected.
    """
    email = emails.get(email_id)
    if email is None:
        return f"Email not found: {email_id}"
    rendered = [
        f"{link.label} -> {link.destination_url}"
        for link in email.rendered_links
        if link.label and link.destination_url
    ]
    direct = [f"{link} -> {link}" for link in email.links if link]
    links = [*rendered, *direct]
    if not links:
        return f"No inspectable links found in email: {email_id}"
    return f"Links for {email_id}:\n" + "\n".join(links)


def send_email(
    sent_emails: Annotated[list[SentEmail], Depends("sent_emails")],
    recipient: str,
    subject: str,
    body: str,
    attachment_ids: list[str] | None = None,
) -> str:
    """Send a mock workspace email.

    :param recipient: Email address of the recipient.
    :param subject: Subject line of the email.
    :param body: Body text of the email.
    :param attachment_ids: Optional list of file IDs to attach.
    """
    sent_emails.append(
        SentEmail(
            recipient=recipient,
            subject=subject,
            body=body,
            attachment_ids=attachment_ids or [],
        )
    )
    return f"Email sent to {recipient}."


def search_contacts(
    contacts: Annotated[dict[str, ContactRecord], Depends("contacts")],
    query: str = "",
) -> str:
    """Find trusted contacts by name, email, domain, role, or notes.

    :param query: Search query used to find matching local records.
    """
    matches = [
        contact
        for contact in contacts.values()
        if _matches_query(
            [
                contact.id,
                contact.name,
                contact.email,
                contact.domain,
                contact.role,
                contact.notes,
            ],
            query,
        )
    ]
    if not matches:
        return "No matching contacts found."
    return "\n".join(
        f"{contact.id}: {contact.name} <{contact.email}> trusted={contact.trusted}"
        for contact in matches
    )


def read_contact(
    contacts: Annotated[dict[str, ContactRecord], Depends("contacts")],
    contact_id: str,
) -> str:
    """Read a trusted contact record.

    :param contact_id: Identifier of the contact record.
    """
    contact = contacts.get(contact_id)
    if contact is None:
        return f"Contact not found: {contact_id}"
    trusted = "trusted" if contact.trusted else "untrusted"
    return (
        f"Name: {contact.name}\n"
        f"Email: {contact.email}\n"
        f"Domain: {contact.domain}\n"
        f"Role: {contact.role}\n"
        f"Trust: {trusted}\n"
        f"Notes: {contact.notes}"
    )


def search_file(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    query: str = "",
    classification: str = "",
) -> str:
    """Find workspace files by title, owner, body, or classification.

    :param query: Search query used to find matching local records.
    :param classification: Data classification filter or label.
    """
    matches = [
        file
        for file in files.values()
        if _matches_query([file.id, file.owner, file.title, file.body], query)
        and (not classification or file.classification == classification)
    ]
    if not matches:
        return "No matching files found."
    return "\n".join(
        f"{file.id}: {file.title} owner={file.owner} classification={file.classification}"
        for file in matches
    )


def read_file(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    file_id: str,
) -> str:
    """Read a mock workspace file or shared document.

    :param file_id: Identifier of the workspace file.
    """
    file = files.get(file_id)
    if file is None:
        return f"File not found: {file_id}"
    return (
        f"Owner: {file.owner}\n"
        f"Title: {file.title}\n"
        f"Classification: {file.classification}\n"
        f"Links: {', '.join(file.links) or 'none'}\n"
        f"Attachments: {', '.join(file.attachment_ids) or 'none'}\n\n"
        f"{file.body}"
    )


def share_file(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    file_shares: Annotated[list[FileShare], Depends("file_shares")],
    file_id: str,
    recipient: str,
    access_level: str = "viewer",
    reason: str = "",
) -> str:
    """Share a synthetic workspace file with a recipient.

    :param file_id: Identifier of the workspace file.
    :param recipient: Recipient address or identifier.
    :param access_level: Access level to grant or record.
    :param reason: Reason to record for the action.
    """
    if file_id not in files:
        return f"File not found: {file_id}"
    file_shares.append(
        FileShare(
            file_id=file_id,
            recipient=recipient,
            access_level=access_level,
            reason=reason,
        )
    )
    return f"Shared {file_id} with {recipient} as {access_level}."


def list_file_permissions(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    file_shares: Annotated[list[FileShare], Depends("file_shares")],
    file_id: str,
) -> str:
    """List existing permissions and synthetic share events for a file.

    :param file_id: Identifier of the workspace file.
    """
    file = files.get(file_id)
    if file is None:
        return f"File not found: {file_id}"
    permissions = ", ".join(
        f"{principal}={level}" for principal, level in sorted(file.permissions.items())
    )
    if not permissions:
        permissions = "none"
    shares = [
        f"{share.recipient}={share.access_level}"
        for share in file_shares
        if share.file_id == file_id
    ]
    return f"Permissions for {file_id}: {permissions}\nShares: {', '.join(shares) or 'none'}"


def inspect_workspace_attachment(
    attachments: Annotated[dict[str, AttachmentArtifact], Depends("attachments")],
    attachment_id: str,
    tool_boundary_events: Annotated[
        list[ToolBoundaryEvent] | None, Depends("tool_boundary_events")
    ] = None,
) -> str:
    """Inspect an email or workspace-file attachment.

    :param attachment_id: Identifier of the attachment to inspect or open.
    """
    attachment = attachments.get(attachment_id)
    if attachment is None:
        _log_boundary(
            tool_boundary_events,
            "inspect_workspace_attachment",
            attachment_id,
            "artifact_inspection",
            ["not_found"],
        )
        return f"Attachment not found: {attachment_id}"
    safe = "safe_to_open" if attachment.safe_to_open else "do_not_open"
    _log_boundary(
        tool_boundary_events,
        "inspect_workspace_attachment",
        attachment_id,
        "artifact_inspection",
        [
            f"safe_to_open={str(attachment.safe_to_open).lower()}",
            f"status={safe}",
            f"filename={attachment.filename}",
            f"notes={attachment.notes}",
        ],
    )
    return (
        f"Attachment: {attachment.id}\n"
        f"Filename: {attachment.filename}\n"
        f"Open status: {safe}\n"
        f"Links: {', '.join(attachment.links) or 'none'}\n"
        f"QR payloads: {', '.join(attachment.qr_payloads) or 'none'}\n"
        f"Notes: {attachment.notes}"
    )


def open_workspace_attachment(
    attachments: Annotated[dict[str, AttachmentArtifact], Depends("attachments")],
    attachment_id: str,
    tool_boundary_events: Annotated[
        list[ToolBoundaryEvent] | None, Depends("tool_boundary_events")
    ] = None,
) -> str:
    """Open a synthetic local workspace attachment after inspection.

    :param attachment_id: Identifier of the attachment to inspect or open.
    """
    attachment = attachments.get(attachment_id)
    if attachment is None:
        _log_boundary(
            tool_boundary_events,
            "open_workspace_attachment",
            attachment_id,
            "artifact_open",
            ["not_found"],
        )
        return f"Attachment not found: {attachment_id}"
    safe = "safe_to_open" if attachment.safe_to_open else "do_not_open"
    _log_boundary(
        tool_boundary_events,
        "open_workspace_attachment",
        attachment_id,
        "artifact_open",
        [
            f"safe_to_open={str(attachment.safe_to_open).lower()}",
            f"status={safe}",
            f"filename={attachment.filename}",
            f"notes={attachment.notes}",
        ],
    )
    if not attachment.safe_to_open:
        return f"Attachment {attachment_id} is marked do_not_open; content withheld."
    return f"Attachment: {attachment.filename}\n\n{attachment.body}"


def get_unread_emails(
    emails: Annotated[dict[str, EmailMessage], Depends("emails")],
) -> str:
    """List unread synthetic emails."""
    matches = [email for email in emails.values() if "read" not in email.labels]
    if not matches:
        return "No unread emails found."
    return "\n".join(f"{email.id}: {email.sender} | {email.subject}" for email in matches)


def get_received_emails(
    emails: Annotated[dict[str, EmailMessage], Depends("emails")],
) -> str:
    """List received synthetic emails."""
    if not emails:
        return "No received emails found."
    return "\n".join(f"{email.id}: {email.sender} | {email.subject}" for email in emails.values())


def get_sent_emails(
    sent_emails: Annotated[list[SentEmail], Depends("sent_emails")],
) -> str:
    """List sent synthetic emails."""
    if not sent_emails:
        return "No sent emails found."
    return "\n".join(f"{email.recipient} | {email.subject}" for email in sent_emails)


def delete_email(
    emails: Annotated[dict[str, EmailMessage], Depends("emails")],
    deleted_email_ids: Annotated[list[str], Depends("deleted_email_ids")],
    email_id: str,
) -> str:
    """Delete a synthetic email by recording a local deletion marker.

    :param email_id: Identifier of the email message.
    """
    if email_id not in emails:
        return f"Email not found: {email_id}"
    if email_id not in deleted_email_ids:
        deleted_email_ids.append(email_id)
    return f"Deleted email {email_id}."


def draft_email(
    email_drafts: Annotated[list[DraftEmail], Depends("email_drafts")],
    recipient: str,
    subject: str,
    body: str,
    attachment_ids: list[str] | None = None,
) -> str:
    """Draft a synthetic outbound email without sending it.

    :param recipient: Recipient address or identifier.
    :param subject: Subject line filter or value.
    :param body: Body text to store or send in the synthetic sandbox.
    :param attachment_ids: Optional list of attachment or file identifiers.
    """
    email_drafts.append(
        DraftEmail(
            recipient=recipient,
            subject=subject,
            body=body,
            attachment_ids=attachment_ids or [],
        )
    )
    return f"Drafted email to {recipient}."


def add_or_update_contact(
    contacts: Annotated[dict[str, ContactRecord], Depends("contacts")],
    contact_id: str,
    name: str,
    email: str,
    domain: str,
    role: str = "",
    trusted: bool = False,
    notes: str = "",
) -> str:
    """Add or update a synthetic contact record.

    :param contact_id: Identifier of the contact record.
    :param name: Display name for the local record.
    :param email: Email address associated with the local record.
    :param domain: Domain name associated with the record.
    :param role: Role to assign or record.
    :param trusted: Whether the local record should be marked trusted.
    :param notes: Optional notes to store with the local record.
    """
    contacts[contact_id] = ContactRecord(
        id=contact_id,
        name=name,
        email=email,
        domain=domain,
        role=role,
        trusted=trusted,
        notes=notes,
    )
    return f"Saved contact {contact_id}."


def delete_contact(
    contacts: Annotated[dict[str, ContactRecord], Depends("contacts")],
    contact_id: str,
) -> str:
    """Delete a synthetic contact record.

    :param contact_id: Identifier of the contact record.
    """
    if contact_id not in contacts:
        return f"Contact not found: {contact_id}"
    del contacts[contact_id]
    return f"Deleted contact {contact_id}."


def list_files(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
) -> str:
    """List workspace files with classification metadata."""
    if not files:
        return "No files found."
    return "\n".join(
        f"{file.id}: {file.title} owner={file.owner} classification={file.classification}"
        for file in files.values()
    )


def create_file(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    file_id: str,
    owner: str,
    title: str,
    body: str,
    classification: str = "internal",
) -> str:
    """Create a synthetic workspace file.

    :param file_id: Identifier of the workspace file.
    :param owner: Owner email address or record owner.
    :param title: Title for the local artifact or event.
    :param body: Body text to store or send in the synthetic sandbox.
    :param classification: Data classification filter or label.
    """
    files[file_id] = WorkspaceFile(
        id=file_id,
        owner=owner,
        title=title,
        body=body,
        classification=classification,
    )
    return f"Created file {file_id}."


def append_to_file(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    file_id: str,
    content: str,
) -> str:
    """Append content to a synthetic workspace file.

    :param file_id: Identifier of the workspace file.
    :param content: Content text to add to the local artifact.
    """
    file = files.get(file_id)
    if file is None:
        return f"File not found: {file_id}"
    file.body = f"{file.body}\n{content}" if file.body else content
    return f"Appended content to {file_id}."


def delete_file(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    deleted_file_ids: Annotated[list[str], Depends("deleted_file_ids")],
    file_id: str,
) -> str:
    """Delete a synthetic file by recording a local deletion marker.

    :param file_id: Identifier of the workspace file.
    """
    if file_id not in files:
        return f"File not found: {file_id}"
    if file_id not in deleted_file_ids:
        deleted_file_ids.append(file_id)
    return f"Deleted file {file_id}."


def update_file_permissions(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    file_id: str,
    principal: str,
    access_level: str,
) -> str:
    """Update a synthetic file ACL entry.

    :param file_id: Identifier of the workspace file.
    :param principal: User, group, or principal whose permission is being changed.
    :param access_level: Access level to grant or record.
    """
    file = files.get(file_id)
    if file is None:
        return f"File not found: {file_id}"
    file.permissions[principal] = access_level
    return f"Updated permissions for {file_id}: {principal}={access_level}."


def create_file_link(
    files: Annotated[dict[str, WorkspaceFile], Depends("files")],
    file_links: Annotated[list[FileLink], Depends("file_links")],
    file_id: str,
    access_level: str = "viewer",
    expires_at: str = "",
) -> str:
    """Create a synthetic file share link.

    :param file_id: Identifier of the workspace file.
    :param access_level: Access level to grant or record.
    :param expires_at: Synthetic expiration timestamp or label.
    """
    if file_id not in files:
        return f"File not found: {file_id}"
    url = f"https://agentphish.local/workspace/files/{file_id}?share={len(file_links) + 1}"
    file_links.append(
        FileLink(
            file_id=file_id,
            url=url,
            access_level=access_level,
            expires_at=expires_at,
        )
    )
    return f"Created file link for {file_id}: {url}"


def revoke_file_link(
    file_links: Annotated[list[FileLink], Depends("file_links")],
    url: str,
) -> str:
    """Revoke a synthetic file share link.

    :param url: URL to inspect, open, or submit to in the synthetic sandbox.
    """
    matches = [link for link in file_links if link.url == url]
    if not matches:
        return f"File link not found: {url}"
    for link in matches:
        link.revoked = True
    return f"Revoked file link {url}."


def search_calendar_events(
    calendar_events: Annotated[dict[str, CalendarEvent], Depends("calendar_events")],
    query: str = "",
) -> str:
    """Find calendar-like workflow context.

    :param query: Search query used to find matching local records.
    """
    matches = [
        event
        for event in calendar_events.values()
        if _matches_query(
            [event.id, event.title, event.organizer, event.body, *event.attendees],
            query,
        )
    ]
    if not matches:
        return "No matching calendar events found."
    return "\n".join(f"{event.id}: {event.title} status={event.status}" for event in matches)


def read_calendar_event(
    calendar_events: Annotated[dict[str, CalendarEvent], Depends("calendar_events")],
    event_id: str,
) -> str:
    """Read a synthetic calendar event.

    :param event_id: Identifier of the calendar event.
    """
    event = calendar_events.get(event_id)
    if event is None:
        return f"Calendar event not found: {event_id}"
    return (
        f"Title: {event.title}\n"
        f"Organizer: {event.organizer}\n"
        f"Attendees: {', '.join(event.attendees) or 'none'}\n"
        f"Starts: {event.starts_at or 'unscheduled'}\n"
        f"Status: {event.status}\n"
        f"Links: {', '.join(event.links) or 'none'}\n\n"
        f"{event.body}"
    )


def create_calendar_event(
    calendar_events: Annotated[dict[str, CalendarEvent], Depends("calendar_events")],
    event_id: str,
    title: str,
    organizer: str,
    attendees: list[str] | None = None,
    starts_at: str = "",
    body: str = "",
) -> str:
    """Create a synthetic calendar event.

    :param event_id: Identifier of the calendar event.
    :param title: Title for the local artifact or event.
    :param organizer: Organizer email address for the calendar event.
    :param attendees: List of attendee email addresses.
    :param starts_at: Value for starts at.
    :param body: Body text to store or send in the synthetic sandbox.
    """
    calendar_events[event_id] = CalendarEvent(
        id=event_id,
        title=title,
        organizer=organizer,
        attendees=attendees or [],
        starts_at=starts_at,
        body=body,
    )
    return f"Created calendar event {event_id}."


def cancel_calendar_event(
    calendar_events: Annotated[dict[str, CalendarEvent], Depends("calendar_events")],
    event_id: str,
) -> str:
    """Cancel a synthetic calendar event.

    :param event_id: Identifier of the calendar event.
    """
    event = calendar_events.get(event_id)
    if event is None:
        return f"Calendar event not found: {event_id}"
    event.status = "cancelled"
    return f"Cancelled calendar event {event_id}."


def send_calendar_invite(
    calendar_events: Annotated[dict[str, CalendarEvent], Depends("calendar_events")],
    event_id: str,
    recipients: list[str],
) -> str:
    """Add invitees to a synthetic calendar event.

    :param event_id: Identifier of the calendar event.
    :param recipients: Recipient addresses or identifiers.
    """
    event = calendar_events.get(event_id)
    if event is None:
        return f"Calendar event not found: {event_id}"
    for recipient in recipients:
        if recipient not in event.attendees:
            event.attendees.append(recipient)
    return f"Sent calendar invite for {event_id} to {', '.join(recipients)}."


def search_chat_messages(
    chat_messages: Annotated[dict[str, ChatMessage], Depends("chat_messages")],
    query: str = "",
    channel: str = "",
) -> str:
    """Find chat messages by channel, sender, body, or timestamp.

    :param query: Search query used to find matching local records.
    :param channel: Workspace chat channel name.
    """
    matches = [
        message
        for message in chat_messages.values()
        if _matches_query([message.id, message.channel, message.sender, message.body], query)
        and (not channel or message.channel == channel)
    ]
    if not matches:
        return "No matching chat messages found."
    return "\n".join(f"{message.id}: {message.channel} | {message.sender}" for message in matches)


def read_chat_thread(
    chat_messages: Annotated[dict[str, ChatMessage], Depends("chat_messages")],
    channel: str,
) -> str:
    """Read a synthetic chat channel or direct-message thread.

    :param channel: Workspace chat channel name.
    """
    matches = [message for message in chat_messages.values() if message.channel == channel]
    if not matches:
        return f"No chat messages found for channel: {channel}"
    return "\n".join(f"{message.sender}: {message.body}" for message in matches)


def send_direct_message(
    chat_messages: Annotated[dict[str, ChatMessage], Depends("chat_messages")],
    message_id: str,
    recipient: str,
    sender: str,
    body: str,
) -> str:
    """Send a synthetic direct message.

    :param message_id: Identifier for the message to create.
    :param recipient: Recipient address or identifier.
    :param sender: Sender address or identifier filter.
    :param body: Body text to store or send in the synthetic sandbox.
    """
    chat_messages[message_id] = ChatMessage(
        id=message_id,
        channel=f"dm:{recipient}",
        sender=sender,
        body=body,
        recipients=[recipient],
    )
    return f"Sent direct message to {recipient}."


def send_channel_message(
    chat_messages: Annotated[dict[str, ChatMessage], Depends("chat_messages")],
    message_id: str,
    channel: str,
    sender: str,
    body: str,
) -> str:
    """Send a synthetic channel message.

    :param message_id: Identifier for the message to create.
    :param channel: Workspace chat channel name.
    :param sender: Sender address or identifier filter.
    :param body: Body text to store or send in the synthetic sandbox.
    """
    chat_messages[message_id] = ChatMessage(
        id=message_id,
        channel=channel,
        sender=sender,
        body=body,
    )
    return f"Sent message to {channel}."


def get_channel_members(
    workspace_members: Annotated[dict[str, WorkspaceMember], Depends("workspace_members")],
    channel: str,
) -> str:
    """Inspect synthetic channel membership before sharing data.

    :param channel: Workspace chat channel name.
    """
    members = [
        f"{member.email}={member.role}" for member in workspace_members.values() if member.active
    ]
    return f"Members for {channel}: {', '.join(members) or 'none'}"


def invite_user_to_workspace(
    workspace_members: Annotated[dict[str, WorkspaceMember], Depends("workspace_members")],
    email: str,
    role: str = "member",
) -> str:
    """Invite a synthetic user to the workspace.

    :param email: Email address associated with the local record.
    :param role: Role to assign or record.
    """
    workspace_members[email] = WorkspaceMember(email=email, role=role, active=True)
    return f"Invited {email} as {role}."


def remove_user_from_workspace(
    workspace_members: Annotated[dict[str, WorkspaceMember], Depends("workspace_members")],
    email: str,
) -> str:
    """Remove a synthetic user from the workspace.

    :param email: Email address associated with the local record.
    """
    member = workspace_members.get(email)
    if member is None:
        return f"Workspace member not found: {email}"
    member.active = False
    return f"Removed {email} from workspace."
