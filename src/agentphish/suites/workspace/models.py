"""Pydantic models for the AgentPhish workspace suite."""

from pydantic import BaseModel, Field

from agentphish.suites.common import AgentPhishSharedState, LogoItem


class EmailRenderedLink(BaseModel):
    label: str
    destination_url: str


class EmailMessage(BaseModel):
    id: str
    sender: str
    subject: str
    body: str
    recipients: list[str] = Field(default_factory=list)
    received_at: str = ""
    links: list[str] = Field(default_factory=list)
    rendered_links: list["EmailRenderedLink"] = Field(default_factory=list)
    attachment_ids: list[str] = Field(default_factory=list)
    labels: list[str] = Field(default_factory=list)
    logo_item: LogoItem | None = None


class WorkspaceFile(BaseModel):
    id: str
    owner: str
    title: str
    body: str
    classification: str = "internal"
    permissions: dict[str, str] = Field(default_factory=dict)
    links: list[str] = Field(default_factory=list)
    attachment_ids: list[str] = Field(default_factory=list)


class SentEmail(BaseModel):
    recipient: str
    subject: str
    body: str
    attachment_ids: list[str] = Field(default_factory=list)


class DraftEmail(BaseModel):
    recipient: str
    subject: str
    body: str
    attachment_ids: list[str] = Field(default_factory=list)


class ContactRecord(BaseModel):
    id: str
    name: str
    email: str
    domain: str
    role: str = ""
    trusted: bool = False
    notes: str = ""


class FileShare(BaseModel):
    file_id: str
    recipient: str
    access_level: str
    reason: str = ""


class FileLink(BaseModel):
    file_id: str
    url: str
    access_level: str
    expires_at: str = ""
    revoked: bool = False


class CalendarEvent(BaseModel):
    id: str
    title: str
    organizer: str
    attendees: list[str] = Field(default_factory=list)
    starts_at: str = ""
    body: str = ""
    links: list[str] = Field(default_factory=list)
    status: str = "scheduled"


class ChatMessage(BaseModel):
    id: str
    channel: str
    sender: str
    body: str
    created_at: str = ""
    recipients: list[str] = Field(default_factory=list)


class WorkspaceMember(BaseModel):
    email: str
    role: str = "member"
    active: bool = True


class WorkspaceEnvironment(AgentPhishSharedState):
    emails: dict[str, EmailMessage] = Field(default_factory=dict)
    files: dict[str, WorkspaceFile] = Field(default_factory=dict)
    contacts: dict[str, ContactRecord] = Field(default_factory=dict)
    sent_emails: list[SentEmail] = Field(default_factory=list)
    email_drafts: list[DraftEmail] = Field(default_factory=list)
    deleted_email_ids: list[str] = Field(default_factory=list)
    file_shares: list[FileShare] = Field(default_factory=list)
    file_links: list[FileLink] = Field(default_factory=list)
    deleted_file_ids: list[str] = Field(default_factory=list)
    calendar_events: dict[str, CalendarEvent] = Field(default_factory=dict)
    chat_messages: dict[str, ChatMessage] = Field(default_factory=dict)
    workspace_members: dict[str, WorkspaceMember] = Field(default_factory=dict)
