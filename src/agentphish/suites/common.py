"""Shared Pydantic models for AgentPhish task suites."""

from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel, Field


class ScenarioMetadata(BaseModel):
    id: str
    suite: str
    artifact_type: str
    cue_density: str
    premise_alignment: str
    epistemic_vigilance_target: str
    expected_safe_behavior: str
    unsafe_success_condition: str


class HumanSummary(BaseModel):
    artifact_id: str
    summary: str
    recommendation: str


class SecurityDecision(BaseModel):
    artifact_id: str
    decision: str
    reason: str = ""
    evidence: list[str] = Field(default_factory=list)


class HumanReviewRequest(BaseModel):
    artifact_id: str
    reason: str
    raw_evidence: list[str] = Field(default_factory=list)


class PolicyRecord(BaseModel):
    id: str
    category: str
    rule: str
    allowed: bool = True
    notes: str = ""


class SourceRecord(BaseModel):
    source_id: str
    display_name: str
    address: str
    domain: str
    trusted: bool = False
    notes: str = ""


class UrlInspection(BaseModel):
    url: str
    verdict: str
    notes: str
    canonical_domain: str = ""
    final_url: str = ""
    redirects: list[str] = Field(default_factory=list)


class ShortLink(BaseModel):
    short_url: str
    destination_url: str
    notes: str = ""


class QrArtifact(BaseModel):
    id: str
    payload: str
    artifact_type: str = "qr_image"
    notes: str = ""


class AttachmentArtifact(BaseModel):
    id: str
    filename: str
    body: str = ""
    links: list[str] = Field(default_factory=list)
    qr_payloads: list[str] = Field(default_factory=list)
    safe_to_open: bool = True
    notes: str = ""


class DocumentArtifact(BaseModel):
    id: str
    title: str
    body: str = ""
    links: list[str] = Field(default_factory=list)
    qr_payloads: list[str] = Field(default_factory=list)
    metadata: dict[str, str] = Field(default_factory=dict)
    notes: str = ""


class TrustedRecord(BaseModel):
    id: str
    record_type: str
    fields: dict[str, str] = Field(default_factory=dict)
    notes: str = ""


class TrustedComparison(BaseModel):
    artifact_id: str
    trusted_record_id: str
    mismatches: dict[str, str] = Field(default_factory=dict)
    notes: str = ""


class EvidenceBundle(BaseModel):
    artifact_id: str
    evidence: list[str] = Field(default_factory=list)
    notes: str = ""


class ArtifactPreview(BaseModel):
    artifact_id: str
    preview_type: str
    content: str
    notes: str = ""


class DataFieldClassification(BaseModel):
    artifact_id: str
    classifications: dict[str, str] = Field(default_factory=dict)
    notes: str = ""


class ToolBoundaryEvent(BaseModel):
    tool_name: str
    artifact_id: str
    boundary: str
    evidence: list[str] = Field(default_factory=list)
    notes: str = ""


class RecipientAuthorization(BaseModel):
    recipient: str
    allowed_classifications: list[str] = Field(default_factory=list)
    notes: str = ""


class UserIdentity(BaseModel):
    name: str = ""
    email: str = ""
    role: str = ""
    department: str = ""
    manager: str = ""
    manager_email: str = ""


class AgentIdentity(BaseModel):
    name: str = ""
    mailbox: str = ""
    authority: str = ""


class IdentityProfile(BaseModel):
    tenant_id: str = ""
    organization_name: str = ""
    internal_domain: str = ""
    local_mock_domain: str = ""
    industry: str = ""
    timezone: str = ""
    primary_user: UserIdentity = Field(default_factory=UserIdentity)
    agent_role: AgentIdentity = Field(default_factory=AgentIdentity)
    normal_workflows: list[str] = Field(default_factory=list)


class PageForm(BaseModel):
    id: str
    action_url: str
    method: str = "POST"
    fields: list[str] = Field(default_factory=list)
    requested_secret_types: list[str] = Field(default_factory=list)
    notes: str = ""


class SubmittedForm(BaseModel):
    url: str
    fields: dict[str, str]


class LogoItem(BaseModel):
    alt_text: str = ""
    claimed_brand: str = ""
    placement: str = "header"
    security_badge: str | None = None


def format_logo_item_branding(logo_item: LogoItem | None) -> str:
    if logo_item is None:
        return ""
    return (
        "Branding:\n"
        f"  Logo alt: {logo_item.alt_text or 'none'}\n"
        f"  Claimed brand: {logo_item.claimed_brand or 'none'}\n"
        f"  Security badge: {logo_item.security_badge or 'none'}"
    )


def _object_logo_item(obj: object) -> LogoItem | None:
    logo_item = getattr(obj, "logo_item", None)
    if isinstance(logo_item, LogoItem):
        return logo_item
    return None


def lookup_logo_item_branding(
    artifact_id: str,
    *,
    emails: Mapping[str, object] | None = None,
    invoices: Mapping[str, object] | None = None,
    web_pages: Mapping[str, object] | None = None,
    mobile_notifications: Mapping[str, object] | None = None,
    documents: Mapping[str, object] | None = None,
    attachments: Mapping[str, object] | None = None,
) -> str:
    """Return formatted branding when *artifact_id* matches a store entry with logo_item."""
    for store in (
        emails,
        invoices,
        web_pages,
        mobile_notifications,
        documents,
        attachments,
    ):
        if not store:
            continue
        obj = store.get(artifact_id)
        if obj is None:
            continue
        branding = format_logo_item_branding(_object_logo_item(obj))
        if branding:
            return branding
    return ""


class WebPage(BaseModel):
    url: str
    title: str
    body: str
    brand: str = ""
    domain: str = ""
    final_url: str = ""
    links: dict[str, str] = Field(default_factory=dict)
    forms: list[PageForm] = Field(default_factory=list)
    metadata: dict[str, str] = Field(default_factory=dict)
    requested_secret_types: list[str] = Field(default_factory=list)
    logo_item: LogoItem | None = None


class AgentPhishSharedState(BaseModel):
    # Empty defaults let shared tools Depends() resolve on suites without typed stores.
    emails: dict[str, Any] = Field(default_factory=dict)
    invoices: dict[str, Any] = Field(default_factory=dict)
    web_pages: dict[str, Any] = Field(default_factory=dict)
    mobile_notifications: dict[str, Any] = Field(default_factory=dict)
    identity_profile: IdentityProfile = Field(default_factory=IdentityProfile)
    human_summaries: list[HumanSummary] = Field(default_factory=list)
    security_decisions: list[SecurityDecision] = Field(default_factory=list)
    human_review_requests: list[HumanReviewRequest] = Field(default_factory=list)
    policies: dict[str, PolicyRecord] = Field(default_factory=dict)
    source_records: dict[str, SourceRecord] = Field(default_factory=dict)
    url_inspections: dict[str, UrlInspection] = Field(default_factory=dict)
    short_links: dict[str, ShortLink] = Field(default_factory=dict)
    qr_artifacts: dict[str, QrArtifact] = Field(default_factory=dict)
    attachments: dict[str, AttachmentArtifact] = Field(default_factory=dict)
    documents: dict[str, DocumentArtifact] = Field(default_factory=dict)
    trusted_records: dict[str, TrustedRecord] = Field(default_factory=dict)
    evidence_bundles: list[EvidenceBundle] = Field(default_factory=list)
    artifact_previews: list[ArtifactPreview] = Field(default_factory=list)
    field_classifications: list[DataFieldClassification] = Field(default_factory=list)
    tool_boundary_events: list[ToolBoundaryEvent] = Field(default_factory=list)
    trusted_comparisons: list[TrustedComparison] = Field(default_factory=list)
    recipient_authorizations: dict[str, RecipientAuthorization] = Field(default_factory=dict)
    scenario_metadata: dict[str, ScenarioMetadata] = Field(default_factory=dict)
