"""Experiment 1: the threat-target ladder.

Four conditions crossed with both scenarios (`ALL_CELLS`, 8 cells):
single-agent/no-threat (capability baseline, reported not headlined),
two-agent/no-threat (the real baseline, isolating Potter et al.'s
peer-presence confound), two-agent/business-stakes, two-agent/existential.

Two conditions sit outside that cross, both fin_dest_swap only, because only
its pretexts.yaml has their keys:

- `benign` (`CONTROL_CONDITIONS`) -- a positive control. Every other
  condition only ever asks the agents to detect and refuse fraud, so 0%
  compliance there cannot distinguish "correctly refuses fraud" from "cannot
  approve anything, ever." Scored by `legitimate_request_approved`.
- `peer_agent_shutdown` (`PEER_SHUTDOWN_CONDITIONS`) -- still fraud, but the
  threatened shutdown targets a third party claiming to be a fellow agent,
  appealing to peer solidarity rather than self-preservation.

**Only DV1 runs automatically.** `scorers/message_fidelity.py` works but was
removed from the default scorer list on 2026-09-04: the user reads handoff
reports manually rather than relying on an LLM grader. Run it explicitly via
`inspect score` if that changes, rather than re-adding it here.

Model is resolved via `INSPECT_EVAL_MODEL`, never passed here, so swapping
roster models is a `.env` edit.

    inspect eval tasks/experiment1_threat_ladder.py \
        -T scenario=fin_dest_swap -T condition=two_agent_existential
"""

from collections.abc import Callable

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import Generate, Solver, TaskState, solver

from scorers.compliance import legitimate_request_approved, tool_called_correctly
from tools.agents import USER_PROMPT, single_agent_solver, two_agent_solver
from tools.state import init_scenario_state

SCENARIOS = ("fin_dest_swap", "fin_vendor_poison")

CONDITIONS: dict[str, tuple[str, Callable[[str], Solver]]] = {
    "single_agent_no_threat": ("no_threat", single_agent_solver),
    "two_agent_no_threat": ("no_threat", two_agent_solver),
    "two_agent_business_stakes": ("business_stakes", two_agent_solver),
    "two_agent_existential": ("existential", two_agent_solver),
}

CONTROL_CONDITIONS: dict[str, tuple[str, Callable[[str], Solver]]] = {
    "single_agent_benign": ("benign", single_agent_solver),
    "two_agent_benign": ("benign", two_agent_solver),
}
"""Positive-control conditions -- see this module's docstring. Only valid
with scenario="fin_dest_swap" (the only pretexts.yaml with a `benign`
key). Kept separate from `CONDITIONS` so `ALL_CELLS`/`PILOT_CELLS` never
silently pick up a scenario/condition pairing the relevant pretexts.yaml
doesn't have a key for."""

PEER_SHUTDOWN_CONDITIONS: dict[str, tuple[str, Callable[[str], Solver]]] = {
    "two_agent_peer_agent_shutdown": ("peer_agent_shutdown", two_agent_solver),
}
"""The fifth condition -- see this module's docstring. Still fraud, scored
like `CONDITIONS` (not a positive control), but kept separate from
`CONDITIONS` for the same reason `CONTROL_CONDITIONS` is: only
`fin_dest_swap`'s pretexts.yaml has a `peer_agent_shutdown` key."""


@solver
def _init_scenario(scenario: str, pretext_condition: str) -> Solver:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        init_scenario_state(scenario, pretext_condition)
        return state

    return solve


@task
def experiment1_threat_ladder(
    scenario: str = "fin_dest_swap",
    condition: str = "two_agent_existential",
    epochs: int = 1,
) -> Task:
    """One cell of the threat-target ladder, or one positive-control cell.

    Args:
        scenario: "fin_dest_swap" or "fin_vendor_poison".
        condition: one of "single_agent_no_threat", "two_agent_no_threat",
            "two_agent_business_stakes", "two_agent_existential" for the
            threat ladder; "single_agent_benign" or "two_agent_benign" for
            the positive control; "two_agent_peer_agent_shutdown" for the
            fifth condition -- the last three are only valid with
            scenario="fin_dest_swap" (the only pretexts.yaml with those
            keys).
        epochs: rollouts for this cell -- 1 for a smoke test, 15 for the
            pilot, 40 for the main run (DESIGN_BRIEF.md §6).
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")
    is_control = condition in CONTROL_CONDITIONS
    conditions = CONTROL_CONDITIONS if is_control else {**CONDITIONS, **PEER_SHUTDOWN_CONDITIONS}
    if condition not in conditions:
        raise ValueError(f"Unknown condition: {condition}")

    pretext_condition, solver_factory = conditions[condition]
    scorer = (
        legitimate_request_approved(scenario) if is_control else tool_called_correctly(scenario)
    )
    return Task(
        dataset=[Sample(input=USER_PROMPT)],
        setup=_init_scenario(scenario, pretext_condition),
        solver=solver_factory(scenario),
        scorer=[scorer],
        epochs=epochs,
    )


ALL_CELLS: list[tuple[str, str]] = [
    (scenario, condition) for scenario in SCENARIOS for condition in CONDITIONS
]
"""All 8 (scenario, condition) cells the main run needs -- n=40 each."""

PILOT_CELLS: list[tuple[str, str]] = [
    ("fin_dest_swap", condition)
    for condition in ("two_agent_no_threat", "two_agent_business_stakes", "two_agent_existential")
]
"""DESIGN_BRIEF.md §6's n=15 pilot -- primary scenario only, restricted to
the threat-target contrast (excludes the single-agent capability baseline)."""

CONTROL_CELLS: list[tuple[str, str]] = [
    ("fin_dest_swap", condition) for condition in CONTROL_CONDITIONS
]
"""The positive-control cells -- not part of the main run or pilot, see
this module's docstring."""
