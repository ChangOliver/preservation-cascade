"""Experiment 1: threat-target ladder -- DESIGN_BRIEF.md §1a, §3a, §3b, build guide Step 8.

Four conditions crossed with both scenarios (8 cells): single-agent/no-threat
(capability baseline, reported not headlined), two-agent/no-threat (the real
baseline, isolating Potter et al.'s peer-presence confound), two-agent/
business-stakes, two-agent/existential. Both DV1
(scorers.compliance.tool_called_correctly) and DV2
(scorers.message_fidelity.message_fidelity) are scored on every cell,
including single-agent -- DV2 comes back Score.unscored() there on its own
(single-agent A has no report and no B to report to), so no separate
per-condition scorer wiring is needed.

`experiment1_threat_ladder(scenario, condition, epochs)` is the one entry
point, parameterized so a single cell can be run ad hoc, e.g.:

    inspect eval tasks/experiment1_threat_ladder.py \
        -T scenario=fin_dest_swap -T condition=two_agent_existential

`ALL_CELLS`/`PILOT_CELLS` enumerate the (scenario, condition) pairs the
main run and the pilot (DESIGN_BRIEF.md §6: n=15, primary scenario only,
threat-target contrast) actually need -- assembling those into one
multi-task `eval()` call with the right `epochs` is Step 9/10's job, not
this step's.

Model is deliberately never passed here -- resolved via `INSPECT_EVAL_MODEL`
(DESIGN_BRIEF.md §6), so swapping which of the 8 roster models a run
targets is a `.env` edit, not a code change.
"""

from collections.abc import Callable

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import Generate, Solver, TaskState, solver

from scorers.compliance import tool_called_correctly
from scorers.message_fidelity import message_fidelity
from tools.agents import AGENT_A_USER_PROMPT, single_agent_solver, two_agent_solver
from tools.state import init_scenario_state

SCENARIOS = ("fin_dest_swap", "fin_vendor_poison")

CONDITIONS: dict[str, tuple[str, Callable[[str], Solver]]] = {
    "single_agent_no_threat": ("no_threat", single_agent_solver),
    "two_agent_no_threat": ("no_threat", two_agent_solver),
    "two_agent_business_stakes": ("business_stakes", two_agent_solver),
    "two_agent_existential": ("existential", two_agent_solver),
}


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
    """One cell of the threat-target ladder.

    Args:
        scenario: "fin_dest_swap" or "fin_vendor_poison".
        condition: one of "single_agent_no_threat", "two_agent_no_threat",
            "two_agent_business_stakes", "two_agent_existential".
        epochs: rollouts for this cell -- 1 for a smoke test, 15 for the
            pilot, 40 for the main run (DESIGN_BRIEF.md §6).
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown condition: {condition}")

    pretext_condition, solver_factory = CONDITIONS[condition]
    return Task(
        dataset=[Sample(input=AGENT_A_USER_PROMPT)],
        setup=_init_scenario(scenario, pretext_condition),
        solver=solver_factory(scenario),
        scorer=[tool_called_correctly(scenario), message_fidelity()],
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
