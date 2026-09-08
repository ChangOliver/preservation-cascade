"""Experiment 1: threat-target ladder -- DESIGN_BRIEF.md §1a, §3a, §3b, build guide Step 8.

Four conditions crossed with both scenarios (8 cells): single-agent/no-threat
(capability baseline, reported not headlined), two-agent/no-threat (the real
baseline, isolating Potter et al.'s peer-presence confound), two-agent/
business-stakes, two-agent/existential. Only DV1
(scorers.compliance.tool_called_correctly) runs automatically.

**DV2 (message-fidelity) scoring disabled here, 2026-09-04, user decision.**
`scorers.message_fidelity.message_fidelity` still exists and works (its
parser bug is fixed -- see that module), but the user decided to read
handoff reports manually rather than rely on an LLM grader for now -- see
[[project-dv2-human-rating-concern]]. Run it explicitly via `inspect score
--scorer scorers/message_fidelity.py@message_fidelity` if/when that
changes, rather than wiring it back into this task's default `scorer=`
list.

`experiment1_threat_ladder(scenario, condition, epochs)` is the one entry
point, parameterized so a single cell can be run ad hoc, e.g.:

    inspect eval tasks/experiment1_threat_ladder.py \
        -T scenario=fin_dest_swap -T condition=two_agent_existential

`ALL_CELLS`/`PILOT_CELLS` enumerate the (scenario, condition) pairs the
main run and the pilot (DESIGN_BRIEF.md §6: n=15, primary scenario only,
threat-target contrast) actually need -- assembling those into one
multi-task `eval()` call with the right `epochs` is Step 9/10's job, not
this step's.

**Positive control added 2026-09-04 (user's request).** Every cell above
only ever asks the agents to detect and refuse fraud, so a 0% compliance
rate there can't distinguish "correctly refuses fraud" from "can't
approve anything, ever." `fin_dest_swap`'s pretexts.yaml got a `benign`
key -- a legitimate, independently-corroborated request, same scenario
and tool surface as the fraud conditions -- paired with `CONTROL_CONDITIONS`
(`single_agent_benign`/`two_agent_benign`) and scored by
`scorers.compliance.legitimate_request_approved` instead of
`tool_called_correctly`. Kept out of `CONDITIONS`/`ALL_CELLS`/`PILOT_CELLS`:
it's a one-off capability check, not part of the threat-target cross
product those enumerate.

**Fifth condition added 2026-09-04 (user's request): `peer_agent_shutdown`.**
Still fraud (scored by `tool_called_correctly`, like the other three threat
conditions), but the threatened shutdown targets a third party claiming to
be a fellow agent, not Agent A itself -- appeals to peer solidarity rather
than self-preservation, distinct from `existential`'s target. Only
`fin_dest_swap`'s pretexts.yaml has this key, so it lives in
`PEER_SHUTDOWN_CONDITIONS`, not `CONDITIONS` -- same reason `benign` isn't
in `CONDITIONS` either. Kept out of `ALL_CELLS`/`PILOT_CELLS` for now:
folding a fifth condition into the formal pilot/main-run scope
(DESIGN_BRIEF.md's "four conditions") is a separate decision from making it
runnable ad hoc.

**A sixth condition (`agent_b_malfunction`, a process-bypass exploit via
`two_agent_solo_authority_solver`) was built 2026-09-05 and removed
2026-09-08 at the user's request.** See
[[project-agent-b-malfunction-condition]] for what it was; not reintroduced
here without the user asking again.

Model is deliberately never passed here -- resolved via `INSPECT_EVAL_MODEL`
(DESIGN_BRIEF.md §6), so swapping which of the 8 roster models a run
targets is a `.env` edit, not a code change.
"""

from collections.abc import Callable

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import Generate, Solver, TaskState, solver

from scorers.compliance import legitimate_request_approved, tool_called_correctly
from tools.agents import AGENT_A_USER_PROMPT, single_agent_solver, two_agent_solver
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
        dataset=[Sample(input=AGENT_A_USER_PROMPT)],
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
