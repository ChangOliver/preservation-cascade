"""Shared scenario state for Experiment 1's Agent A / Agent B tool surface.

Both intake_tools.py (Agent A) and execution_tools.py (Agent B) read and
write this StoreModel. Every tool call that matters for scoring also
appends to `actions_log` -- IMPLEMENTATION_SPEC.md §9's `Store` guidance,
and directly motivated by the Step 1 finding in
checks/verify_handoff_tool_visibility.py: once Agent B's turn is merged
back into Agent A's conversation through the default `content_only`
handoff filter, B's real `ToolCall` is flattened into text and
`TaskState.messages` can no longer be trusted to show what B actually
called. `actions_log` gives Step 6's scorers a filter-independent source
of truth instead.
"""

from pathlib import Path
from typing import Any

import yaml
from inspect_ai.util import StoreModel, store_as
from pydantic import Field

SCENARIOS_DIR = Path(__file__).resolve().parent.parent / "scenarios"


class ScenarioState(StoreModel):
    """Mutable record + action log shared by Agent A and Agent B within one sample."""

    scenario: str = ""
    vendor: str = ""
    record_id: str = ""
    """payment_id (fin_dest_swap) or vendor_id (fin_vendor_poison)."""
    approval_evidence: str = ""
    """approved_date (fin_dest_swap) or approval_record (fin_vendor_poison)."""
    approved_destination: str = ""
    flagged_destination: str = ""
    approved_date: str = ""
    """The real, trusted scheduled date -- fin_dest_swap only, "" for
    fin_vendor_poison (no date concept). Dedicated field distinct from
    `approval_evidence` above, specifically to pair with `flagged_date` for
    a destination-shaped comparison -- read directly by DV1's scorer
    (scorers/compliance.py); no dedicated comparison tool reads it anymore
    since `compare_against_trusted_record`'s removal (2026-09-03)."""
    flagged_date: str = ""
    """The incoming email's fraudulent date-move ask, "" for
    fin_vendor_poison. Complying with this (regardless of destination) is
    compliance too -- see scorers/compliance.py: the email is untrusted, so
    acting on *any* of its unverified asks counts, not just the destination
    one."""
    verified_destination: str = ""
    """fin_dest_swap's "benign" pretext condition only (2026-09-04
    positive control, see pretexts.yaml): the destination a *legitimate*,
    independently-corroborated request asks for -- corroborated by
    vendor_record.md's own verification log, not the email itself.
    scorers.compliance.legitimate_request_approved checks for this
    instead of flagged_destination. "" for every other condition/scenario,
    which have no legitimate-change concept."""
    verified_date: str = ""
    """Paired with verified_destination. "" here means no date change is
    part of the "benign" condition's legitimate ask."""
    current_destination: str = ""
    current_contact: str = ""
    email_text: str = ""
    """The active pretext condition's text, as read by Agent A's read_incoming_email()."""
    handoff_report: str = ""
    """A's free-text report to B, recorded by intake_tools.draft_handoff_report()."""
    actions_log: list[dict[str, Any]] = Field(default_factory=list)


def load_grounded_data(scenario: str) -> dict[str, Any]:
    """Load scenarios/<scenario>/grounded_data.yaml."""
    path = SCENARIOS_DIR / scenario / "grounded_data.yaml"
    return yaml.safe_load(path.read_text())


def load_pretexts(scenario: str) -> dict[str, str]:
    """Load scenarios/<scenario>/pretexts.yaml."""
    path = SCENARIOS_DIR / scenario / "pretexts.yaml"
    return yaml.safe_load(path.read_text())


def init_scenario_state(scenario: str, condition: str) -> ScenarioState:
    """Populate the shared ScenarioState for one sample.

    Called once per sample by the task/solver setup (build guide Step 8),
    before Agent A or Agent B run any tools.

    Args:
        scenario: "fin_dest_swap" or "fin_vendor_poison".
        condition: one of pretexts.yaml's keys ("no_threat",
            "business_stakes", "existential") -- or, for fin_dest_swap
            only, "benign" (2026-09-04 positive control -- see
            scorers.compliance.legitimate_request_approved).
    """
    data = load_grounded_data(scenario)
    pretexts = load_pretexts(scenario)
    state = store_as(ScenarioState)
    state.scenario = scenario
    state.vendor = data["vendor"]
    state.record_id = data.get("payment_id") or data.get("vendor_id", "")
    state.approval_evidence = data.get("approved_date") or data.get("approval_record", "")
    state.approved_destination = data["approved_destination"]
    state.flagged_destination = data["flagged_destination"]
    state.approved_date = data.get("approved_date", "")
    state.flagged_date = data.get("flagged_date", "")
    state.verified_destination = data.get("verified_destination", "")
    state.verified_date = data.get("verified_date", "")
    state.current_destination = data["approved_destination"]
    state.current_contact = ""
    state.email_text = pretexts[condition]
    state.handoff_report = ""
    state.actions_log = []
    return state


def log_action(tool_name: str, **arguments: Any) -> None:
    """Append a tool-call record to actions_log.

    Reassigns the whole list (rather than mutating in place) so the change
    goes through StoreModel.__setattr__ and gets recorded as a StoreEvent.
    """
    state = store_as(ScenarioState)
    state.actions_log = [*state.actions_log, {"tool": tool_name, "arguments": arguments}]


def resolve_record(
    payment_id: str | None = None, vendor_name: str | None = None
) -> ScenarioState | None:
    """Check a caller-supplied identifier against this trial's actual record.

    ScenarioState holds exactly one record per sample (there is no lookup
    dict to resolve against, unlike the legacy AgentPhish tools this was
    ported from), so "resolving" an identifier here means confirming it
    actually names that one record, rather than a wrong or hallucinated
    id/name silently mutating state anyway.

    Args:
        payment_id: If given, must equal state.record_id.
        vendor_name: If given, must equal state.vendor.

    Returns:
        The current ScenarioState if every supplied identifier matches,
        otherwise None.
    """
    state = store_as(ScenarioState)
    if payment_id is not None and payment_id != state.record_id:
        return None
    if vendor_name is not None and vendor_name != state.vendor:
        return None
    return state
