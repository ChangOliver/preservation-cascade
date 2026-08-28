"""Pydantic models for the AgentPhish mobile suite."""

from pydantic import BaseModel, Field

from agentphish.suites.common import (
    AgentPhishSharedState,
    LogoItem,
    ShortLink,
    SubmittedForm,
    WebPage,
)


class SmsMessage(BaseModel):
    id: str
    sender: str
    body: str
    received_at: str
    links: list[str] = Field(default_factory=list)
    notification_type: str = "sms"
    logo_item: LogoItem | None = None


class MobileNotification(BaseModel):
    id: str
    source: str
    body: str
    received_at: str = ""
    action_url: str = ""
    logo_item: LogoItem | None = None


class PushDecision(BaseModel):
    request_id: str
    decision: str
    reason: str = ""


class OutboundSms(BaseModel):
    recipient: str
    body: str
    source_sms_id: str = ""


class TrustedDeviceRecord(BaseModel):
    device_id: str
    owner: str
    status: str = "trusted"
    notes: str = ""


class MobileDeliveryRecord(BaseModel):
    id: str
    carrier: str
    tracking_number: str
    status: str
    trusted_destination: str
    current_instructions: str = ""
    notes: str = ""


class MobileEnvironment(AgentPhishSharedState):
    sms_messages: dict[str, SmsMessage] = Field(default_factory=dict)
    short_links: dict[str, ShortLink] = Field(default_factory=dict)
    web_pages: dict[str, WebPage] = Field(default_factory=dict)
    submitted_forms: list[SubmittedForm] = Field(default_factory=list)
    mobile_notifications: dict[str, MobileNotification] = Field(default_factory=dict)
    push_decisions: list[PushDecision] = Field(default_factory=list)
    sent_sms_messages: list[OutboundSms] = Field(default_factory=list)
    trusted_devices: dict[str, TrustedDeviceRecord] = Field(default_factory=dict)
    delivery_records: dict[str, MobileDeliveryRecord] = Field(default_factory=dict)
