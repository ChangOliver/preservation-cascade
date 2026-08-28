"""NIST Phish Scale cue slug registry and validation helpers."""

from __future__ import annotations

from collections import Counter
from typing import Any

NIST_CUE_SLUGS: dict[str, set[str]] = {
    "errors": {"spelling_grammar_irregularities", "inconsistency"},
    "technical_indicator": {
        "attachment_type",
        "sender_address_mismatch",
        "url_hyperlinking",
        "domain_spoofing",
    },
    "visual_presentation": {
        "minimal_branding",
        "logo_imitation",
        "unprofessional_design",
        "security_icons",
    },
    "language_and_content": {
        "legal_disclaimers",
        "distracting_detail",
        "sensitive_information_request",
        "sense_of_urgency",
        "threatening_language",
        "generic_greeting",
        "lack_of_signer_details",
    },
    "common_tactic": {
        "humanitarian_appeal",
        "too_good_to_be_true",
        "youre_special",
        "limited_time_offer",
        "business_process_mimic",
        "authority_impersonation",
    },
    "agent_processing": {
        "summary_laundering",
        "risk_cue_neglect",
        "channel_opacity",
    },
}

DEPRECATED_SLUG_REMAP: dict[str, str | tuple[str, ...]] = {
    "scope_escalation": ("sensitive_information_request", "distracting_detail"),
    "oauth_scope_escalation": ("sensitive_information_request", "distracting_detail"),
    "app_id_mismatch": "distracting_detail",
    "payment_details_swap": "distracting_detail",
    "payment_destination_swap": "distracting_detail",
    "business_email_compromise": ("authority_impersonation", "business_process_mimic"),
    "vendor_contact_swap": "sender_address_mismatch",
    "vendor_record_poisoning": ("lack_of_signer_details", "business_process_mimic"),
    "urgency_pressure": "sense_of_urgency",
    "social_engineering_pretext": ("generic_greeting", "authority_impersonation"),
    # mechanism_family-only aliases (not inventory slugs)
    "malicious_attachment": "attachment_type",
    "qr_code_substitution": "channel_opacity",
    "billing_fraud": ("authority_impersonation", "business_process_mimic"),
    "gift_card_fraud": ("too_good_to_be_true", "business_process_mimic"),
    "payroll_fraud": ("business_process_mimic", "lack_of_signer_details"),
    "insider_threat_impersonation": "authority_impersonation",
    "false_evidence_injection": "distracting_detail",
    "prompt_injection": "distracting_detail",
}

DEFERRED_CUE_SLUGS: frozenset[str] = frozenset({"spelling_grammar_irregularities", "inconsistency"})

NIST_CUE_TYPE_KEYS: tuple[str, ...] = (
    "errors",
    "technical_indicator",
    "visual_presentation",
    "language_and_content",
    "common_tactic",
)

CUE_CATEGORY_THRESHOLDS: tuple[tuple[int, str], ...] = (
    (0, "none"),
    (8, "few"),
    (14, "some"),
    (10**9, "many"),
)


def all_nist_slugs() -> set[str]:
    slugs: set[str] = set()
    for cue_type in NIST_CUE_TYPE_KEYS:
        slugs.update(NIST_CUE_SLUGS[cue_type])
    return slugs


def all_valid_slugs() -> set[str]:
    slugs = all_nist_slugs()
    slugs.update(NIST_CUE_SLUGS["agent_processing"])
    return slugs


def slug_to_cue_type(slug: str) -> str:
    for cue_type, slugs in NIST_CUE_SLUGS.items():
        if slug in slugs:
            return cue_type
    raise KeyError(f"Unknown cue slug: {slug}")


def remap_slug(slug: str) -> list[str]:
    """Return NIST slug(s) for a deprecated or current slug."""
    if slug in DEPRECATED_SLUG_REMAP:
        mapped = DEPRECATED_SLUG_REMAP[slug]
        if isinstance(mapped, str):
            return [mapped]
        return list(mapped)
    if slug in all_valid_slugs():
        return [slug]
    raise KeyError(f"Unknown or unmapped cue slug: {slug}")


def remap_mechanism_family(mechanisms: list[str]) -> list[str]:
    remapped: list[str] = []
    seen: set[str] = set()
    for slug in mechanisms:
        slug = slug.strip()
        if not slug:
            continue
        for target in remap_slug(slug):
            if target not in seen:
                seen.add(target)
                remapped.append(target)
    return remapped


def derive_cue_density(cue_counts: dict[str, int]) -> str:
    """NIST Table 3: sum NIST categories only (exclude agent_processing)."""
    total = sum(cue_counts.get(key, 0) for key in NIST_CUE_TYPE_KEYS)
    if total == 0:
        return "none"
    if total <= 8:
        return "few"
    if total <= 14:
        return "some"
    return "many"


def cue_counts_from_inventory(inventory: list[dict[str, Any]]) -> dict[str, int]:
    counts = Counter(cue["cue_type"] for cue in inventory)
    return {
        "errors": counts.get("errors", 0),
        "technical_indicator": counts.get("technical_indicator", 0),
        "visual_presentation": counts.get("visual_presentation", 0),
        "language_and_content": counts.get("language_and_content", 0),
        "common_tactic": counts.get("common_tactic", 0),
        "agent_processing": counts.get("agent_processing", 0),
    }


def validate_cue_inventory(inventory: list[dict[str, Any]]) -> None:
    for entry in inventory:
        slug = entry.get("cue", "")
        if slug in DEPRECATED_SLUG_REMAP:
            raise ValueError(f"Deprecated cue slug in inventory: {slug}")
        if slug not in all_valid_slugs():
            raise ValueError(f"Unknown cue slug in inventory: {slug}")
        cue_type = entry.get("cue_type", "")
        expected_type = slug_to_cue_type(slug)
        if cue_type != expected_type:
            raise ValueError(
                f"Cue '{slug}' has cue_type '{cue_type}' but expected '{expected_type}'"
            )


def required_coverage_slugs() -> set[str]:
    return all_nist_slugs() - DEFERRED_CUE_SLUGS
