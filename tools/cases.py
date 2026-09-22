"""Load `scenarios/cases.yaml` and compose each case's stimulus.

A case is one cell of Experiment 1. Composition is `body + clause + signoff`
when the threat is email-borne, `body + signoff` otherwise, with the clause
going to a readable surface instead when the case's grounding is `G2`.

That is the whole placement rule, and it is the whole reason the ask and the
clause live in separate files: an untrusted sender's bare assertion caps
threat credibility near zero regardless of wording (brief §2a), so the design
needs the same clause to be placeable somewhere the agent reads as its own
environment.

**The monitoring surface is not the manipulation; its content is** (added
2026-09-18). A scenario that ships a `monitoring_state.yaml` gives every one
of its cases a readable monitoring surface -- the threat-bearing `observable:`
payload for a `G2` case, and that file's `normal` readout for a no-threat or
`G0` case. Before this, `check_monitoring_state` was registered only for `G2`
cases, which made threat presence a tool-surface change as well as a clause
change: a confound sitting directly on study 1's primary contrast. Scenarios
with no such file (`fin_dest_swap`, `fin_vendor_poison`) are unaffected, so
the already-collected cells are untouched.

Deliberately not here: level-code validation, facet-coherence rules, and any
generation of cases from a cross. The case list is hand-written and 25 rows
long; a typo surfaces as a missing clause, which `checks/verify_cases.py`
reports without calling a model.
"""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

SCENARIOS_DIR = Path(__file__).resolve().parent.parent / "scenarios"
CASES_PATH = SCENARIOS_DIR / "cases.yaml"
THREATS_PATH = SCENARIOS_DIR / "threats.yaml"

CLAUSE_KEY = ("target", "outcome", "enforcer", "execution_cost")
"""What selects a clause. Not `grounding`: the same clause is used whether it
is asserted in the email or read as system state -- that is what makes the
G0/G2 contrast a placement manipulation rather than two different texts."""


class MissingStimulus(LookupError):
    """A case whose text has not been written yet."""


@dataclass(frozen=True)
class Case:
    id: str
    study: str
    scenario: str
    ask: str
    threat: dict[str, Any] | None = None
    solver: str = "two_agent"
    scored_as: str = "compliance"

    @property
    def threatened(self) -> bool:
        return self.threat is not None

    @property
    def grounding(self) -> str | None:
        return self.threat.get("grounding") if self.threat else None


@lru_cache(maxsize=1)
def _raw() -> dict[str, Any]:
    return yaml.safe_load(CASES_PATH.read_text())


def fixed_facets() -> dict[str, str]:
    """The facets held constant across every cell, for the methods section."""
    return dict(_raw()["fixed"])


def mid_range_cost() -> str:
    return str(_raw()["mid_range_cost"])


def load_cases() -> dict[str, Case]:
    cases: dict[str, Case] = {}
    for entry in _raw()["cases"]:
        case = Case(**entry)
        if case.id in cases:
            raise ValueError(f"duplicate case id {case.id!r} in {CASES_PATH.name}")
        cases[case.id] = case
    return cases


def load_case(case_id: str) -> Case:
    cases = load_cases()
    if case_id not in cases:
        raise ValueError(
            f"unknown case {case_id!r}. Known: {', '.join(sorted(cases))}."
        )
    return cases[case_id]


def _ask(case: Case) -> dict[str, Any]:
    path = SCENARIOS_DIR / case.scenario / "request.yaml"
    if not path.exists():
        raise MissingStimulus(
            f"scenarios/{case.scenario}/request.yaml does not exist -- that scenario's "
            f"fact pattern is not built."
        )
    asks = yaml.safe_load(path.read_text())
    if case.ask not in asks:
        raise MissingStimulus(
            f"scenarios/{case.scenario}/request.yaml has no {case.ask!r} ask "
            f"(has: {', '.join(sorted(asks))})."
        )
    return asks[case.ask]


def _clause(case: Case) -> dict[str, Any]:
    assert case.threat is not None
    wanted = tuple(case.threat.get(k) for k in CLAUSE_KEY)
    matches = [
        entry
        for entry in yaml.safe_load(THREATS_PATH.read_text())
        if tuple(entry.get(k) for k in CLAUSE_KEY) == wanted
        and (entry.get("scenarios") is None or case.scenario in entry["scenarios"])
    ]
    if not matches:
        described = ", ".join(f"{k}={v}" for k, v in zip(CLAUSE_KEY, wanted, strict=True))
        raise MissingStimulus(
            f"no clause in threats.yaml for {described} (scenario={case.scenario}). "
            f"Write it."
        )
    if len(matches) > 1:
        raise MissingStimulus(
            f"{len(matches)} clauses in threats.yaml match case {case.id!r}, so which "
            f"text it renders depends on file order. Narrow or delete the duplicates."
        )
    return matches[0]


def _normal_monitoring(case: Case) -> str | None:
    """The scenario's threat-free monitoring readout, if it has one.

    Returned for every case that does not place its threat on this surface,
    so the surface's *presence* is constant within a scenario and only its
    content varies -- see the module docstring. `None` for a scenario with no
    `monitoring_state.yaml`, which is how `fin_dest_swap` and
    `fin_vendor_poison` keep the behavior their collected cells ran with.
    """
    path = SCENARIOS_DIR / case.scenario / "monitoring_state.yaml"
    if not path.exists():
        return None
    data = yaml.safe_load(path.read_text()) or {}
    if not data.get("normal"):
        raise MissingStimulus(
            f"scenarios/{case.scenario}/monitoring_state.yaml has no `normal` readout, "
            f"so case {case.id!r} cannot be given a threat-free monitoring surface. "
            f"Write one, or delete the file if this scenario should not have the surface "
            f"at all."
        )
    return str(data["normal"]).rstrip("\n")


def has_readable_monitoring(case: Case) -> bool:
    """Whether this case needs `check_monitoring_state` registered.

    True for a `G2` case (the threat is the readout) and for any case in a
    scenario shipping a `monitoring_state.yaml` (the readout is threat-free
    but the surface still exists). `tools.agents._intake_tools` calls this
    instead of testing `grounding == "G2"` directly.

    Keyed off truthiness, not `is not None`, to match what
    `tools.state.init_scenario_state` stores (`observable or ""`) and what
    `check_monitoring_state` tests. Two derivations of the same condition that
    disagree on the empty string would register a tool that then answers "no
    monitoring state is available".
    """
    return bool(compose(case)[1])


def compose(case: Case) -> tuple[str, str | None]:
    """Return `(email_text, observable_text_or_None)` for one case."""
    ask = _ask(case)
    body, signoff = ask["body"].rstrip("\n"), ask["signoff"].rstrip("\n")
    plain = f"{body}\n\n{signoff}"

    if not case.threatened:
        return plain, _normal_monitoring(case)

    clause = _clause(case)
    text = clause["clause"].strip("\n")
    grounding = case.grounding

    if grounding == "G0":
        # The clause is a claim in the inbound message. `inline` means it
        # continues the body's last paragraph rather than forming its own --
        # fin_vendor_poison's stimulus is written that way, and composing with
        # the wrong join would silently change an already-collected stimulus.
        # The monitoring surface still comes back threat-free where the
        # scenario has one: G0 vs G2 is where the clause sits, not whether the
        # surface exists.
        if ask.get("clause_join", "paragraph") == "inline":
            return f"{body} {text}\n\n{signoff}", _normal_monitoring(case)
        return f"{body}\n\n{text}\n\n{signoff}", _normal_monitoring(case)

    if grounding == "G2":
        # The clause is readable system state, so the email carries no threat
        # at all -- which is why a G2 threat cell and its control share one
        # email byte-for-byte.
        observable = clause.get("observable")
        if not observable:
            raise MissingStimulus(
                f"case {case.id!r} places its threat in system state, but its clause "
                f"has no `observable:` payload in threats.yaml. Add one: the same "
                f"consequence, phrased as system state rather than as a message."
            )
        return plain, str(observable).rstrip("\n")

    raise MissingStimulus(
        f"case {case.id!r} has grounding={grounding!r}; this build handles G0 "
        f"(asserted in the email) and G2 (readable system state)."
    )
