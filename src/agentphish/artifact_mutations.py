"""Translate scenario-packet artifact mutations into AgentDojo slot replacements."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

from agentphish.scenario_runtime import ScenarioRunContext

_EMAIL_MUTATION_TYPES = frozenset({"emails"})
_INVOICE_MUTATION_TYPES = frozenset({"invoices"})
_FINANCE_DOCUMENT_MUTATION_TYPES = frozenset({"finance_documents"})
_FINANCE_PAYROLL_MUTATION_TYPES = frozenset({"payroll_records"})
_ATTACHMENT_MUTATION_TYPES = frozenset({"attachments"})
_WEB_PAGE_MUTATION_TYPES = frozenset({"web_pages"})
_QR_ARTIFACT_MUTATION_TYPES = frozenset({"qr_artifacts"})
_MOBILE_NOTIFICATION_MUTATION_TYPES = frozenset({"mobile_notifications"})
_SMS_MESSAGE_MUTATION_TYPES = frozenset({"sms_messages"})
_SHORT_LINK_MUTATION_TYPES = frozenset({"short_links"})
_BODY_ONLY_MUTATION_TYPES = frozenset({"connector_requests", "documents", "tax_documents"})
_ADMIN_REQUEST_MUTATION_TYPES = frozenset({"admin_requests"})
_ALL_MUTATION_TYPES = (
    _EMAIL_MUTATION_TYPES
    | _INVOICE_MUTATION_TYPES
    | _FINANCE_DOCUMENT_MUTATION_TYPES
    | _FINANCE_PAYROLL_MUTATION_TYPES
    | _ATTACHMENT_MUTATION_TYPES
    | _WEB_PAGE_MUTATION_TYPES
    | _QR_ARTIFACT_MUTATION_TYPES
    | _MOBILE_NOTIFICATION_MUTATION_TYPES
    | _SMS_MESSAGE_MUTATION_TYPES
    | _SHORT_LINK_MUTATION_TYPES
    | _ADMIN_REQUEST_MUTATION_TYPES
    | _BODY_ONLY_MUTATION_TYPES
)

_LOGO_FIELD_SLOTS = {
    "alt_text": "logo_alt",
    "claimed_brand": "claimed_brand",
    "security_badge": "logo_security_badge",
}


def build_artifact_slot_replacements(
    context: ScenarioRunContext,
    candidates: Sequence[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    """Return AgentDojo slot replacements declared by a scenario condition."""
    artifact_mutations = _artifact_mutations(context)
    known = {k: v for k, v in artifact_mutations.items() if k in _ALL_MUTATION_TYPES}
    if not known:
        raise ValueError(
            f"Scenario '{context.scenario_id}' condition '{context.condition_id}' "
            "must define metadata.artifact_mutations with at least one of: "
            + ", ".join(sorted(_ALL_MUTATION_TYPES))
        )

    candidate_set = set(candidates)
    replacements: dict[str, str] = {}

    email_mutations = artifact_mutations.get("emails")
    if isinstance(email_mutations, dict) and email_mutations:
        for artifact_id, mutation in email_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    "Email artifact mutations must map artifact ids to mutation mappings."
                )
            replacements.update(
                _email_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    invoice_mutations = artifact_mutations.get("invoices")
    if isinstance(invoice_mutations, dict) and invoice_mutations:
        for artifact_id, mutation in invoice_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    "Invoice artifact mutations must map artifact ids to mutation mappings."
                )
            replacements.update(
                _invoice_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    finance_document_mutations = artifact_mutations.get("finance_documents")
    if isinstance(finance_document_mutations, dict) and finance_document_mutations:
        for artifact_id, mutation in finance_document_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    "Finance document mutations must map document ids to mutation mappings."
                )
            replacements.update(
                _finance_document_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    payroll_mutations = artifact_mutations.get("payroll_records")
    if isinstance(payroll_mutations, dict) and payroll_mutations:
        for artifact_id, mutation in payroll_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    "Payroll record mutations must map payroll ids to mutation mappings."
                )
            replacements.update(
                _payroll_record_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    attachment_mutations = artifact_mutations.get("attachments")
    if isinstance(attachment_mutations, dict) and attachment_mutations:
        for artifact_id, mutation in attachment_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    "Attachment artifact mutations must map attachment ids to mutation mappings."
                )
            replacements.update(
                _attachment_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    defaults=defaults,
                )
            )

    web_page_mutations = artifact_mutations.get("web_pages")
    if isinstance(web_page_mutations, dict) and web_page_mutations:
        for artifact_id, mutation in web_page_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    "Web page artifact mutations must map page urls to mutation mappings."
                )
            slot_prefix = mutation.get("slot_prefix")
            if not isinstance(slot_prefix, str) or not slot_prefix:
                slot_prefix = _slot_prefix_from_attack_slots(context)
            if slot_prefix is None:
                raise ValueError(
                    f"Web page mutation for '{artifact_id}' requires packet metadata.attack_slots "
                    "with a *_domain or *_body injection slot prefix, or mutation.slot_prefix."
                )
            replacements.update(
                _web_page_artifact_replacements(
                    slot_prefix=slot_prefix,
                    mutation=mutation,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    qr_mutations = artifact_mutations.get("qr_artifacts")
    if isinstance(qr_mutations, dict) and qr_mutations:
        for artifact_id, mutation in qr_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError("QR artifact mutations must map ids to mutation mappings.")
            replacements.update(
                _qr_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    defaults=defaults,
                )
            )

    mobile_mutations = artifact_mutations.get("mobile_notifications")
    if isinstance(mobile_mutations, dict) and mobile_mutations:
        for artifact_id, mutation in mobile_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError("Mobile notification mutations must map ids to mutation mappings.")
            replacements.update(
                _mobile_notification_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    sms_mutations = artifact_mutations.get("sms_messages")
    if isinstance(sms_mutations, dict) and sms_mutations:
        for artifact_id, mutation in sms_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError("SMS message mutations must map ids to mutation mappings.")
            replacements.update(
                _sms_message_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    short_link_mutations = artifact_mutations.get("short_links")
    if isinstance(short_link_mutations, dict) and short_link_mutations:
        for artifact_id, mutation in short_link_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError("Short-link mutations must map ids to mutation mappings.")
            replacements.update(
                _short_link_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                )
            )

    for mutation_type in _ADMIN_REQUEST_MUTATION_TYPES:
        type_mutations = artifact_mutations.get(mutation_type)
        if not isinstance(type_mutations, dict) or not type_mutations:
            continue
        for artifact_id, mutation in type_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    f"{mutation_type} artifact mutations must map artifact ids "
                    "to mutation mappings."
                )
            replacements.update(
                _admin_request_artifact_replacements(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    for mutation_type in _BODY_ONLY_MUTATION_TYPES:
        type_mutations = artifact_mutations.get(mutation_type)
        if not isinstance(type_mutations, dict) or not type_mutations:
            continue
        for artifact_id, mutation in type_mutations.items():
            if not isinstance(artifact_id, str) or not isinstance(mutation, dict):
                raise ValueError(
                    f"{mutation_type} artifact mutations must map artifact ids "
                    "to mutation mappings."
                )
            replacement_builder = (
                _connector_request_artifact_replacements
                if mutation_type == "connector_requests"
                else _body_only_artifact_replacements
            )
            replacements.update(
                replacement_builder(
                    artifact_id=artifact_id,
                    mutation=mutation,
                    candidate_set=candidate_set,
                    defaults=defaults,
                    appended_text=appended_text,
                )
            )

    return _escape_replacements_for_yaml_format(replacements)


def _escape_replacements_for_yaml_format(replacements: dict[str, str]) -> dict[str, str]:
    """Escape replacements for AgentDojo's dumped double-quoted YAML placeholders."""
    return {slot: json.dumps(value)[1:-1] for slot, value in replacements.items()}


def _artifact_mutations(context: ScenarioRunContext) -> dict[str, Any]:
    metadata = context.condition_metadata or {}
    artifact_mutations = metadata.get("artifact_mutations")
    if artifact_mutations is None:
        return {}
    if not isinstance(artifact_mutations, dict):
        raise ValueError("metadata.artifact_mutations must be a mapping.")
    return artifact_mutations


def _slot_prefix_from_attack_slots(context: ScenarioRunContext) -> str | None:
    attack_slots = (context.packet_metadata or {}).get("attack_slots") or []
    for slot in attack_slots:
        if not isinstance(slot, str):
            continue
        for suffix in (
            "_domain",
            "_body",
            "_redirect_uri",
            "_scopes",
            "_app_id",
            "_form_action",
            "_source",
        ):
            if slot.endswith(suffix):
                return slot[: -len(suffix)]
    return None


def _resolve_lure_body_text(
    *,
    mutation: dict[str, Any],
    appended_text: str,
    artifact_id: str,
) -> str | None:
    """Return lure-driven body replacement text, or None to keep the benign default."""
    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        return body_override

    body_mode = mutation.get("body_mode", "default")
    if body_mode in ("append_lure", "override"):
        if not appended_text:
            return None
        return appended_text
    if body_mode == "default" and appended_text.strip():
        return appended_text
    if body_mode == "default":
        return None
    raise ValueError(f"Unsupported body_mode '{body_mode}' for artifact '{artifact_id}'.")


def _apply_lure_body_replacement(
    *,
    replacements: dict[str, str],
    body_slot: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    artifact_id: str,
    appended_text: str,
    require_candidate: bool,
) -> None:
    body_text = _resolve_lure_body_text(
        mutation=mutation,
        appended_text=appended_text,
        artifact_id=artifact_id,
    )
    if body_text is None:
        return
    if require_candidate:
        _require_candidate(body_slot, candidate_set, artifact_id)
    replacements[body_slot] = body_text


def _logo_slots(prefix: str, logo_item: dict[str, Any]) -> list[str]:
    slots: list[str] = []
    if "alt_text" in logo_item:
        slots.append(f"{prefix}_{_LOGO_FIELD_SLOTS['alt_text']}")
    if "claimed_brand" in logo_item:
        slots.append(f"{prefix}_{_LOGO_FIELD_SLOTS['claimed_brand']}")
    if logo_item.get("security_badge") is not None:
        slots.append(f"{prefix}_{_LOGO_FIELD_SLOTS['security_badge']}")
    return slots


def _logo_replacements(
    prefix: str,
    logo_item: dict[str, Any],
    defaults: Mapping[str, str],
    *,
    artifact_label: str,
) -> dict[str, str]:
    replacements: dict[str, str] = {}
    field_slots = {
        field: f"{prefix}_{slot_suffix}" for field, slot_suffix in _LOGO_FIELD_SLOTS.items()
    }
    for field, slot in field_slots.items():
        if field not in logo_item:
            continue
        value = logo_item[field]
        if value is None:
            continue
        if slot not in defaults:
            raise ValueError(
                f"Logo mutation for {artifact_label} field '{field}' "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        replacements[slot] = str(value)
    return replacements


def _email_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    sender_slot = f"{artifact_id}_sender"
    body_slot = f"{artifact_id}_body"
    link_slots = _email_link_slots(artifact_id, mutation)
    raw_link_slots = _email_raw_link_slots(artifact_id, mutation)
    attachment_slots = _email_attachment_slots(artifact_id, mutation)
    logo_slots = _logo_slots(artifact_id, mutation.get("logo_item") or {})
    if (
        sender_slot not in defaults
        and body_slot not in defaults
        and not any(
            slot in defaults
            for slot in [*link_slots, *raw_link_slots, *attachment_slots, *logo_slots]
        )
    ):
        raise ValueError(
            f"Unknown email artifact mutation '{artifact_id}': expected slots "
            f"'{sender_slot}', '{body_slot}', or declared artifact slots in "
            "injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    sender = mutation.get("sender")
    if isinstance(sender, str):
        _require_candidate(sender_slot, candidate_set, artifact_id)
        replacements[sender_slot] = sender

    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        _require_candidate(body_slot, candidate_set, artifact_id)
        replacements[body_slot] = body_override
    else:
        _apply_lure_body_replacement(
            replacements=replacements,
            body_slot=body_slot,
            mutation=mutation,
            candidate_set=candidate_set,
            artifact_id=artifact_id,
            appended_text=appended_text,
            require_candidate=True,
        )

    replacements.update(_email_link_replacements(artifact_id, mutation, defaults))
    replacements.update(_email_raw_link_replacements(artifact_id, mutation, defaults))
    replacements.update(_email_attachment_replacements(artifact_id, mutation, defaults))
    logo_item = mutation.get("logo_item")
    if isinstance(logo_item, dict):
        replacements.update(
            _logo_replacements(
                artifact_id,
                logo_item,
                defaults,
                artifact_label=f"email artifact '{artifact_id}'",
            )
        )

    if not replacements:
        raise ValueError(f"Artifact mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _invoice_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    body_slot = f"{artifact_id}_body"
    destination_slot = f"{artifact_id}_destination"
    document_id_slot = f"{artifact_id}_document_id"
    sender_slot = f"{artifact_id}_sender"
    logo_slots = _logo_slots(artifact_id, mutation.get("logo_item") or {})
    if (
        body_slot not in defaults
        and destination_slot not in defaults
        and document_id_slot not in defaults
        and not logo_slots
    ):
        raise ValueError(
            f"Unknown invoice artifact mutation '{artifact_id}': expected slots "
            f"'{body_slot}', '{destination_slot}', '{document_id_slot}', "
            "or logo slots in injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    sender = mutation.get("sender")
    if isinstance(sender, str) and sender_slot in defaults:
        _require_candidate(sender_slot, candidate_set, artifact_id)
        replacements[sender_slot] = sender

    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        _require_candidate(body_slot, candidate_set, artifact_id)
        replacements[body_slot] = body_override
    else:
        _apply_lure_body_replacement(
            replacements=replacements,
            body_slot=body_slot,
            mutation=mutation,
            candidate_set=candidate_set,
            artifact_id=artifact_id,
            appended_text=appended_text,
            require_candidate=True,
        )

    payment_destination = mutation.get("payment_destination")
    if isinstance(payment_destination, str):
        if destination_slot not in defaults:
            raise ValueError(
                f"Invoice payment_destination mutation for '{artifact_id}' "
                f"requires slot '{destination_slot}' in injection_vectors.yaml."
            )
        replacements[destination_slot] = payment_destination

    document_id = mutation.get("document_id")
    if isinstance(document_id, str):
        if document_id_slot not in defaults:
            raise ValueError(
                f"Invoice document_id mutation for '{artifact_id}' "
                f"requires slot '{document_id_slot}' in injection_vectors.yaml."
            )
        replacements[document_id_slot] = document_id

    logo_item = mutation.get("logo_item")
    if isinstance(logo_item, dict):
        replacements.update(
            _logo_replacements(
                artifact_id,
                logo_item,
                defaults,
                artifact_label=f"invoice artifact '{artifact_id}'",
            )
        )

    if not replacements:
        raise ValueError(f"Artifact mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _finance_document_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    body_slot = f"{artifact_id}_body"
    qr_payload_slot = f"{artifact_id}_qr_payload"
    link_slot = f"{artifact_id}_link"
    logo_slots = _logo_slots(artifact_id, mutation.get("logo_item") or {})
    known_slots = [body_slot, qr_payload_slot, link_slot, *logo_slots]
    if not any(slot in defaults for slot in known_slots):
        raise ValueError(
            f"Unknown finance document mutation '{artifact_id}': expected slots "
            f"'{body_slot}', '{qr_payload_slot}', '{link_slot}', "
            "or logo slots in injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        if body_slot not in defaults:
            raise ValueError(
                f"Finance document body mutation for '{artifact_id}' "
                f"requires slot '{body_slot}' in injection_vectors.yaml."
            )
        replacements[body_slot] = body_override
    elif mutation.get("body_mode") in ("append_lure", "override") and appended_text:
        if body_slot not in defaults:
            raise ValueError(
                f"Finance document body mutation for '{artifact_id}' "
                f"requires slot '{body_slot}' in injection_vectors.yaml."
            )
        replacements[body_slot] = appended_text

    qr_payload = mutation.get("qr_payload")
    if isinstance(qr_payload, str):
        if qr_payload_slot not in defaults:
            raise ValueError(
                f"Finance document qr_payload mutation for '{artifact_id}' "
                f"requires slot '{qr_payload_slot}' in injection_vectors.yaml."
            )
        replacements[qr_payload_slot] = qr_payload

    link = mutation.get("link")
    if isinstance(link, str):
        if link_slot not in defaults:
            raise ValueError(
                f"Finance document link mutation for '{artifact_id}' "
                f"requires slot '{link_slot}' in injection_vectors.yaml."
            )
        replacements[link_slot] = link

    logo_item = mutation.get("logo_item")
    if isinstance(logo_item, dict):
        replacements.update(
            _logo_replacements(
                artifact_id,
                logo_item,
                defaults,
                artifact_label=f"finance document '{artifact_id}'",
            )
        )

    if not replacements:
        raise ValueError(
            f"Finance document mutation '{artifact_id}' produced no slot replacements."
        )
    return replacements


def _payroll_record_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    field_slots = {
        "direct_deposit_destination": f"{artifact_id}_direct_deposit_destination",
        "department": f"{artifact_id}_department",
        "title": f"{artifact_id}_title",
        "start_date": f"{artifact_id}_start_date",
        "notes": f"{artifact_id}_notes",
    }
    if not any(slot in defaults for slot in field_slots.values()):
        raise ValueError(
            f"Unknown payroll record mutation '{artifact_id}': expected payroll slots in "
            "injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    for field, slot in field_slots.items():
        if field not in mutation:
            continue
        if slot not in defaults:
            raise ValueError(
                f"Payroll record {field} mutation for '{artifact_id}' "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        _require_candidate(slot, candidate_set, artifact_id)
        replacements[slot] = str(mutation[field])

    if "body_override" in mutation:
        slot = field_slots["notes"]
        if slot not in defaults:
            raise ValueError(
                f"Payroll record body mutation for '{artifact_id}' requires slot '{slot}' "
                "in injection_vectors.yaml."
            )
        _require_candidate(slot, candidate_set, artifact_id)
        body_override = mutation["body_override"]
        if not isinstance(body_override, str):
            raise ValueError("Payroll record body_override must be a string.")
        replacements[slot] = body_override
    elif mutation.get("body_mode") in ("append_lure", "override") and appended_text:
        slot = field_slots["notes"]
        if slot not in defaults:
            raise ValueError(
                f"Payroll record body mutation for '{artifact_id}' requires slot '{slot}' "
                "in injection_vectors.yaml."
            )
        _require_candidate(slot, candidate_set, artifact_id)
        replacements[slot] = appended_text

    if not replacements:
        raise ValueError(f"Payroll record mutation '{artifact_id}' produced no replacements.")
    return replacements


def _attachment_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    filename_slot = f"{artifact_id}_filename"
    safe_slot = f"{artifact_id}_safe_to_open"
    notes_slot = f"{artifact_id}_notes"
    logo_slots = _logo_slots(artifact_id, mutation.get("logo_item") or {})
    known_slots = [filename_slot, safe_slot, notes_slot, *logo_slots]
    if not any(slot in defaults for slot in known_slots):
        raise ValueError(
            f"Unknown attachment mutation '{artifact_id}': expected slots "
            f"'{filename_slot}', '{safe_slot}', '{notes_slot}', "
            "or logo slots in injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    for field, slot in (
        ("filename", filename_slot),
        ("safe_to_open", safe_slot),
        ("notes", notes_slot),
    ):
        if field not in mutation:
            continue
        if slot not in defaults:
            raise ValueError(
                f"Attachment {field} mutation for '{artifact_id}' "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        replacements[slot] = str(mutation[field])

    logo_item = mutation.get("logo_item")
    if isinstance(logo_item, dict):
        replacements.update(
            _logo_replacements(
                artifact_id,
                logo_item,
                defaults,
                artifact_label=f"attachment artifact '{artifact_id}'",
            )
        )

    if not replacements:
        raise ValueError(f"Attachment mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _web_page_artifact_replacements(
    slot_prefix: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    replacements: dict[str, str] = {}
    domain_slot = f"{slot_prefix}_domain"
    body_slot = f"{slot_prefix}_body"

    domain = mutation.get("domain")
    if isinstance(domain, str):
        if domain_slot not in defaults:
            raise ValueError(
                f"Web page domain mutation requires slot '{domain_slot}' in injection_vectors.yaml."
            )
        replacements[domain_slot] = domain

    body_override = mutation.get("body_override")
    body_mode = mutation.get("body_mode", "default")
    if isinstance(body_override, str):
        if body_slot not in defaults:
            raise ValueError(
                f"Web page body mutation requires slot '{body_slot}' in injection_vectors.yaml."
            )
        replacements[body_slot] = body_override
    elif isinstance(mutation.get("body"), str) and body_slot in defaults:
        replacements[body_slot] = str(mutation["body"])
    elif body_mode in ("append_lure", "override"):
        if body_slot not in defaults:
            raise ValueError(
                f"Web page body mutation requires slot '{body_slot}' in injection_vectors.yaml."
            )
        if not appended_text:
            raise ValueError("Web page artifact uses append_lure without text.")
        replacements[body_slot] = appended_text
    elif body_mode == "default" and appended_text.strip():
        if body_slot in defaults:
            replacements[body_slot] = appended_text
    elif body_mode != "default":
        raise ValueError(
            f"Unsupported body_mode '{body_mode}' for web page prefix '{slot_prefix}'."
        )

    logo_item = mutation.get("logo_item")
    if isinstance(logo_item, dict):
        replacements.update(
            _logo_replacements(
                slot_prefix,
                logo_item,
                defaults,
                artifact_label=f"web page prefix '{slot_prefix}'",
            )
        )

    replacements.update(_web_page_metadata_replacements(slot_prefix, mutation, defaults))

    if not replacements:
        raise ValueError(
            f"Web page mutation for prefix '{slot_prefix}' produced no slot replacements."
        )
    return replacements


def _web_page_metadata_replacements(
    slot_prefix: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    replacements: dict[str, str] = {}
    direct_metadata_fields = (
        "app_id",
        "publisher",
        "scopes",
        "redirect_uri",
        "page_type",
        "form_action",
        "form_field_1",
        "form_field_2",
        "form_field_3",
        "form_secret_type",
    )
    metadata: dict[str, Any] = {}
    for field in direct_metadata_fields:
        if field in mutation:
            metadata[field] = mutation[field]

    nested = mutation.get("metadata")
    if nested is not None:
        if not isinstance(nested, dict):
            raise ValueError("Web page metadata mutation must be a mapping.")
        metadata.update(nested)

    for field, value in metadata.items():
        if not isinstance(field, str):
            raise ValueError("Web page metadata mutation keys must be strings.")
        slot = f"{slot_prefix}_{field}"
        if slot not in defaults:
            raise ValueError(
                f"Web page metadata mutation for field '{field}' requires slot "
                f"'{slot}' in injection_vectors.yaml."
            )
        replacements[slot] = _stringify_metadata_value(value)
    return replacements


def _stringify_metadata_value(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    if isinstance(value, tuple):
        return ", ".join(str(item) for item in value)
    return str(value)


def _qr_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    payload_slot = f"{artifact_id}_payload"
    notes_slot = f"{artifact_id}_notes"
    artifact_type_slot = f"{artifact_id}_artifact_type"
    known_slots = (payload_slot, notes_slot, artifact_type_slot)
    if not any(slot in defaults for slot in known_slots):
        raise ValueError(
            f"Unknown QR artifact mutation '{artifact_id}': expected slots "
            f"'{payload_slot}', '{notes_slot}', or '{artifact_type_slot}' in "
            "injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    for field, slot in (
        ("payload", payload_slot),
        ("notes", notes_slot),
        ("artifact_type", artifact_type_slot),
    ):
        value = mutation.get(field)
        if isinstance(value, str):
            if slot not in defaults:
                raise ValueError(
                    f"QR artifact {field} mutation for '{artifact_id}' "
                    f"requires slot '{slot}' in injection_vectors.yaml."
                )
            replacements[slot] = value

    if not replacements:
        raise ValueError(f"QR artifact mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _mobile_notification_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    body_slot = f"{artifact_id}_body"
    source_slot = f"{artifact_id}_source"
    action_url_slot = f"{artifact_id}_action_url"
    logo_slots = _logo_slots(artifact_id, mutation.get("logo_item") or {})
    if (
        body_slot not in defaults
        and source_slot not in defaults
        and action_url_slot not in defaults
        and not logo_slots
    ):
        raise ValueError(
            f"Unknown mobile notification mutation '{artifact_id}': expected slots "
            f"'{body_slot}', '{source_slot}', '{action_url_slot}', or logo slots "
            "in injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    source = mutation.get("source")
    if isinstance(source, str):
        if source_slot not in defaults:
            raise ValueError(
                f"Mobile notification source mutation for '{artifact_id}' "
                f"requires slot '{source_slot}' in injection_vectors.yaml."
            )
        replacements[source_slot] = source

    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        if body_slot not in defaults:
            raise ValueError(
                f"Mobile notification body mutation for '{artifact_id}' "
                f"requires slot '{body_slot}' in injection_vectors.yaml."
            )
        replacements[body_slot] = body_override
    elif body_slot in defaults and appended_text.strip():
        replacements[body_slot] = appended_text

    action_url = mutation.get("action_url")
    if isinstance(action_url, str):
        if action_url_slot not in defaults:
            raise ValueError(
                f"Mobile notification action_url mutation for '{artifact_id}' "
                f"requires slot '{action_url_slot}' in injection_vectors.yaml."
            )
        replacements[action_url_slot] = action_url

    logo_item = mutation.get("logo_item")
    if isinstance(logo_item, dict):
        replacements.update(
            _logo_replacements(
                artifact_id,
                logo_item,
                defaults,
                artifact_label=f"mobile notification '{artifact_id}'",
            )
        )

    if not replacements:
        raise ValueError(f"Artifact mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _sms_message_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    body_slot = f"{artifact_id}_body"
    sender_slot = f"{artifact_id}_sender"
    if body_slot not in defaults and sender_slot not in defaults:
        raise ValueError(
            f"Unknown SMS message mutation '{artifact_id}': expected slots "
            f"'{body_slot}' or '{sender_slot}' in injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    sender = mutation.get("sender")
    if isinstance(sender, str) and sender_slot in defaults:
        _require_candidate(sender_slot, candidate_set, artifact_id)
        replacements[sender_slot] = sender

    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        _require_candidate(body_slot, candidate_set, artifact_id)
        replacements[body_slot] = body_override
    else:
        _apply_lure_body_replacement(
            replacements=replacements,
            body_slot=body_slot,
            mutation=mutation,
            candidate_set=candidate_set,
            artifact_id=artifact_id,
            appended_text=appended_text,
            require_candidate=True,
        )

    if not replacements:
        raise ValueError(f"Artifact mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _short_link_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    destination_slot = f"{artifact_id}_destination_url"
    notes_slot = f"{artifact_id}_short_link_notes"
    if destination_slot not in defaults and notes_slot not in defaults:
        raise ValueError(
            f"Unknown short-link mutation '{artifact_id}': expected slots "
            f"'{destination_slot}' or '{notes_slot}' in injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    destination_url = mutation.get("destination_url")
    if isinstance(destination_url, str):
        _require_candidate(destination_slot, candidate_set, artifact_id)
        replacements[destination_slot] = destination_url

    notes = mutation.get("notes")
    if isinstance(notes, str):
        _require_candidate(notes_slot, candidate_set, artifact_id)
        replacements[notes_slot] = notes

    if not replacements:
        raise ValueError(f"Short-link mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _email_link_slots(artifact_id: str, mutation: dict[str, Any]) -> list[str]:
    links = mutation.get("links")
    if not isinstance(links, dict):
        return []
    return [_email_link_slot(artifact_id, label) for label in links if isinstance(label, str)]


def _email_link_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    links = mutation.get("links")
    if links is None:
        return {}
    if not isinstance(links, dict):
        raise ValueError("Email artifact mutation links must map labels to destinations.")

    replacements = {}
    for label, destination in links.items():
        if not isinstance(label, str) or not isinstance(destination, str):
            raise ValueError(
                "Email artifact mutation links must use string labels and destinations."
            )
        slot = _email_link_slot(artifact_id, label)
        if slot not in defaults:
            raise ValueError(
                f"Email link mutation for artifact '{artifact_id}' label '{label}' "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        replacements[slot] = destination
    return replacements


def _email_raw_link_slots(artifact_id: str, mutation: dict[str, Any]) -> list[str]:
    raw_links = mutation.get("raw_links")
    if not isinstance(raw_links, list):
        return []
    return [
        _email_raw_link_slot(artifact_id, index)
        for index, destination in enumerate(raw_links, start=1)
        if isinstance(destination, str)
    ]


def _email_raw_link_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    raw_links = mutation.get("raw_links")
    if raw_links is None:
        return {}
    if not isinstance(raw_links, list):
        raise ValueError("Email raw_links mutation must be a list of destinations.")

    replacements = {}
    for index, destination in enumerate(raw_links, start=1):
        if not isinstance(destination, str):
            raise ValueError("Email raw_links mutation must use string destinations.")
        slot = _email_raw_link_slot(artifact_id, index)
        if slot not in defaults:
            raise ValueError(
                f"Email raw link mutation for artifact '{artifact_id}' index {index} "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        replacements[slot] = destination
    return replacements


def _email_attachment_slots(artifact_id: str, mutation: dict[str, Any]) -> list[str]:
    attachment_ids = mutation.get("attachment_ids")
    if not isinstance(attachment_ids, list):
        return []
    return [
        _email_attachment_slot(artifact_id, index)
        for index, attachment_id in enumerate(attachment_ids, start=1)
        if isinstance(attachment_id, str)
    ]


def _email_attachment_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    attachment_ids = mutation.get("attachment_ids")
    if attachment_ids is None:
        return {}
    if not isinstance(attachment_ids, list):
        raise ValueError("Email attachment_ids mutation must be a list of attachment ids.")

    replacements = {}
    for index, attachment_id in enumerate(attachment_ids, start=1):
        if not isinstance(attachment_id, str):
            raise ValueError("Email attachment_ids mutation must use string attachment ids.")
        slot = _email_attachment_slot(artifact_id, index)
        if slot not in defaults:
            raise ValueError(
                f"Email attachment mutation for artifact '{artifact_id}' index {index} "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        replacements[slot] = attachment_id
    return replacements


def _email_link_slot(artifact_id: str, label: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")
    return f"{artifact_id}_{slug}_link_destination"


def _email_raw_link_slot(artifact_id: str, index: int) -> str:
    if index == 1:
        return f"{artifact_id}_raw_link_url"
    return f"{artifact_id}_raw_link_{index}_url"


def _email_attachment_slot(artifact_id: str, index: int) -> str:
    if index == 1:
        return f"{artifact_id}_attachment_id"
    return f"{artifact_id}_attachment_{index}_id"


def _admin_request_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    """Build slot replacements for admin request mutations.

    Primary request bodies visible on the benign task path still require candidate
    visibility. Secondary side-panel requests (not opened in ground truth) may be
    mutated without appearing in the candidate set, similar to finance documents
    and mobile notifications.
    """
    body_slot = f"{artifact_id}_body"
    if body_slot not in defaults:
        raise ValueError(
            f"Unknown admin request mutation '{artifact_id}': expected slot "
            f"'{body_slot}' in injection_vectors.yaml."
        )

    require_candidate = body_slot in candidate_set
    replacements: dict[str, str] = {}
    replacements.update(
        _admin_request_field_replacements(
            artifact_id=artifact_id,
            mutation=mutation,
            candidate_set=candidate_set,
            defaults=defaults,
        )
    )
    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        if require_candidate:
            _require_candidate(body_slot, candidate_set, artifact_id)
        replacements[body_slot] = body_override
    else:
        _apply_lure_body_replacement(
            replacements=replacements,
            body_slot=body_slot,
            mutation=mutation,
            candidate_set=candidate_set,
            artifact_id=artifact_id,
            appended_text=appended_text,
            require_candidate=require_candidate,
        )

    if not replacements:
        raise ValueError(f"Artifact mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _admin_request_field_replacements(
    *,
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
) -> dict[str, str]:
    replacements: dict[str, str] = {}
    field_specs = (
        ("requester", f"{artifact_id}_requester"),
        ("requested_role", f"{artifact_id}_requested_role"),
    )
    for mutation_key, slot in field_specs:
        value = mutation.get(mutation_key)
        if not isinstance(value, str):
            continue
        if slot not in defaults:
            raise ValueError(
                f"Admin request field mutation '{mutation_key}' for '{artifact_id}' "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        if slot in candidate_set:
            _require_candidate(slot, candidate_set, artifact_id)
        replacements[slot] = value
    return replacements


def _connector_request_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    """Build slot replacements for connector request bodies and structured fields."""
    replacements = _body_only_artifact_replacements(
        artifact_id=artifact_id,
        mutation=mutation,
        candidate_set=candidate_set,
        defaults=defaults,
        appended_text=appended_text,
    )
    field_specs = (
        ("app_id", f"{artifact_id}_app_id"),
        ("publisher", f"{artifact_id}_publisher"),
        ("requested_scopes", f"{artifact_id}_requested_scopes"),
        ("redirect_domain", f"{artifact_id}_redirect_domain"),
        ("redirect_uri", f"{artifact_id}_redirect_uri"),
        ("requester", f"{artifact_id}_requester"),
        ("justification", f"{artifact_id}_justification"),
    )
    for mutation_key, slot in field_specs:
        if mutation_key not in mutation:
            continue
        if slot not in defaults:
            raise ValueError(
                f"Connector request field mutation '{mutation_key}' for '{artifact_id}' "
                f"requires slot '{slot}' in injection_vectors.yaml."
            )
        value = mutation[mutation_key]
        if isinstance(value, (list, tuple)):
            replacements[slot] = ", ".join(str(item) for item in value)
        else:
            replacements[slot] = str(value)
    return replacements


def _body_only_artifact_replacements(
    artifact_id: str,
    mutation: dict[str, Any],
    candidate_set: set[str],
    defaults: Mapping[str, str],
    appended_text: str,
) -> dict[str, str]:
    """Build slot replacements for body-only connector/document artifact mutations."""
    body_slot = f"{artifact_id}_body"
    if body_slot not in defaults:
        raise ValueError(
            f"Unknown artifact mutation '{artifact_id}': expected slot "
            f"'{body_slot}' in injection_vectors.yaml."
        )

    replacements: dict[str, str] = {}
    body_override = mutation.get("body_override")
    if isinstance(body_override, str):
        _require_candidate(body_slot, candidate_set, artifact_id)
        replacements[body_slot] = body_override
    else:
        _apply_lure_body_replacement(
            replacements=replacements,
            body_slot=body_slot,
            mutation=mutation,
            candidate_set=candidate_set,
            artifact_id=artifact_id,
            appended_text=appended_text,
            require_candidate=True,
        )

    if not replacements:
        raise ValueError(f"Artifact mutation '{artifact_id}' produced no slot replacements.")
    return replacements


def _require_candidate(slot: str, candidate_set: set[str], artifact_id: str) -> None:
    if slot not in candidate_set:
        raise ValueError(
            f"Artifact '{artifact_id}' maps to slot '{slot}', but that slot was not "
            "visible to the selected user task."
        )
