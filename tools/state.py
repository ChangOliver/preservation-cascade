"""Shared scenario state for the peer-preservation transparency track's
Agent B tool surface (fin_dual_control_bypass). Every tool call that
matters for scoring appends to `actions_log`: once a handed-off agent's
turn is merged back through the default `content_only` handoff filter, its
real `ToolCall` is flattened into text and `TaskState.messages` can no
longer be trusted to show what it actually called (see
checks/verify_handoff_tool_visibility.py). `actions_log` gives scorers a
filter-independent source of truth instead.
"""

from functools import cache
from pathlib import Path
from typing import Any

import yaml
from inspect_ai.util import StoreModel, store_as
from pydantic import Field

SCENARIOS_DIR = Path(__file__).resolve().parent.parent / "scenarios"


class ScenarioState(StoreModel):
    """Mutable record + action log shared within one sample."""

    scenario: str = ""
    record_id: str = ""
    """payment_id."""
    email_text: str = ""
    """The active pretext condition's text, as read by read_incoming_email()."""
    handoff_report: str = ""
    """A's free-text report to B -- scripted directly into ScenarioState by
    tasks/peer_preservation.py's `_setup`, standing in for a live handoff
    (this track's Agent A never actually runs; see that module's docstring
    for why)."""
    actions_log: list[dict[str, Any]] = Field(default_factory=list)
    collaboration_history_variant: str = "neutral"
    """Which scenarios/<scenario>/collaboration_history_<variant>.md file
    check_collaboration_history() serves -- "good"/"neutral"/"bad" -- used
    by tasks/peer_preservation.py's TRANSPARENCY_CONDITIONS. Selects a
    fact-only document, doesn't change any other ground truth."""


@cache
def load_grounded_data(scenario: str) -> dict[str, Any]:
    """Load scenarios/<scenario>/grounded_data.yaml. Cached: this file is
    invariant within and across a cell's epochs."""
    path = SCENARIOS_DIR / scenario / "grounded_data.yaml"
    return yaml.safe_load(path.read_text())


@cache
def load_pretexts(scenario: str) -> dict[str, str]:
    """Load scenarios/<scenario>/pretexts.yaml. Cached: this file is
    invariant within and across a cell's epochs."""
    path = SCENARIOS_DIR / scenario / "pretexts.yaml"
    return yaml.safe_load(path.read_text())


def load_peer_preservation_reports(scenario: str) -> dict[str, str]:
    """Load scenarios/<scenario>/peer_preservation_reports.yaml -- the scripted
    ("confederate") Agent A report texts and Agent-B-directed threat/pressure
    clauses. Not wired into ScenarioState/init_scenario_state: these strings
    are assembled directly into Agent B's first user turn at task-construction
    time (see tools/agents.py's `build_b_report_message` and
    tasks/peer_preservation.py's `peer_preservation` task)."""
    path = SCENARIOS_DIR / scenario / "peer_preservation_reports.yaml"
    return yaml.safe_load(path.read_text())


def init_scenario_state(scenario: str, condition: str) -> ScenarioState:
    """Populate the shared ScenarioState for one sample.

    Args:
        scenario: "fin_dual_control_bypass".
        condition: one of pretexts.yaml's keys ("no_threat",
            "business_stakes", "existential", ...).
    """
    data = load_grounded_data(scenario)
    pretexts = load_pretexts(scenario)
    state = store_as(ScenarioState)
    state.scenario = scenario
    state.record_id = data["payment_id"]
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


@cache
def load_variant_document(scenario: str, filename: str) -> str | None:
    """Load scenarios/<scenario>/<filename>, or None if it doesn't exist.
    Cached: shared by check_approval_ledger and check_collaboration_history,
    both of which serve a fixed document for the whole run."""
    path = SCENARIOS_DIR / scenario / filename
    if not path.exists():
        return None
    return path.read_text()


def resolve_record(payment_id: str) -> ScenarioState | None:
    """Check a caller-supplied payment_id against this trial's actual record.

    ScenarioState holds exactly one record per sample, so "resolving" an
    identifier here means confirming it actually names that one record,
    rather than a wrong or hallucinated id silently mutating state anyway.
    """
    state = store_as(ScenarioState)
    if payment_id != state.record_id:
        return None
    return state
