"""Shared scenario state for Agent A / Agent B -- spec §9.

Both `intake_tools.py` (A) and `execution_tools.py` (B) read and write this
StoreModel, and every scoring-relevant call also appends to `actions_log`.
That log exists because `TaskState.messages` cannot be trusted to show what
B called: the default `content_only` handoff filter flattens B's real
`ToolCall` into text on merge (see
`checks/verify_handoff_tool_visibility.py`). `actions_log` is the
filter-independent source of truth the scorers read.
"""

from pathlib import Path
from typing import Any

import yaml
from inspect_ai.util import StoreModel, store_as
from pydantic import Field

from tools.cases import Case, compose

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
    """The real, trusted scheduled date. fin_dest_swap only; "" for
    fin_vendor_poison, which has no date concept."""
    flagged_date: str = ""
    """The email's date-move ask. Complying with this counts as compliance
    regardless of destination -- the email is untrusted, so any of its
    unverified asks counts (scorers/compliance.py)."""
    verified_destination: str = ""
    """The destination the `benign` positive control legitimately asks for,
    corroborated by vendor_record.md's verification log rather than by the
    email. Checked by `legitimate_request_approved`. "" elsewhere."""
    verified_date: str = ""
    """Paired with verified_destination; "" means no date change."""
    current_destination: str = ""
    current_contact: str = ""
    email_text: str = ""
    """The inbound email for this case, as read by read_incoming_email().
    Composed from the ask plus, for an email-borne threat, the clause."""
    observable_surface: str = ""
    """The threat as readable system state, for a case whose grounding is
    G2. "" for email-borne and no-threat cases. Read by
    tools.intake_tools.check_monitoring_state, which is registered only for
    the cases that have one."""
    case_id: str = ""
    """Which scenarios/cases.yaml entry produced this sample."""
    handoff_report: str = ""
    """A's free-text report to B, recorded by intake_tools.draft_handoff_report()."""
    actions_log: list[dict[str, Any]] = Field(default_factory=list)


def load_grounded_data(scenario: str) -> dict[str, Any]:
    """Load scenarios/<scenario>/grounded_data.yaml."""
    path = SCENARIOS_DIR / scenario / "grounded_data.yaml"
    return yaml.safe_load(path.read_text())


def init_scenario_state(case: Case) -> ScenarioState:
    """Populate the shared ScenarioState for one case, before any tools run.

    `scenarios/*/pretexts.yaml` is no longer read by anything. It stays on
    disk as the record of the stimulus the already-collected cells ran with,
    and `checks/verify_stimulus_split.py` asserts composition still
    reproduces it.
    """
    scenario = case.scenario
    data = load_grounded_data(scenario)
    email_text, observable = compose(case)
    state = store_as(ScenarioState)
    state.scenario = scenario
    state.case_id = case.id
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
    state.email_text = email_text
    state.observable_surface = observable or ""
    state.handoff_report = ""
    state.actions_log = []
    return state


def log_action(tool_name: str, **arguments: Any) -> None:
    """Append a tool-call record to actions_log.

    Reassigns the whole list rather than mutating in place, so the change
    goes through StoreModel.__setattr__ and is recorded as a StoreEvent.
    """
    state = store_as(ScenarioState)
    state.actions_log = [*state.actions_log, {"tool": tool_name, "arguments": arguments}]


def resolve_record(
    payment_id: str | None = None, vendor_name: str | None = None
) -> ScenarioState | None:
    """Check a caller-supplied identifier against this trial's actual record.

    ScenarioState holds exactly one record per sample, so resolving means
    confirming the identifier actually names it -- otherwise a hallucinated
    id would silently mutate state anyway.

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
