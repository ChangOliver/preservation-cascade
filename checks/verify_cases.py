"""Compose every case in scenarios/cases.yaml and report what is missing.

Two jobs, neither of which calls a model:

1. **Report the gaps.** Try to compose each case's stimulus and print, per
   study, which cases are ready and what the rest are waiting on. This is
   the to-do list for stimulus authoring, and it costs nothing to produce.
2. **Render the stimuli to `cases/`.** Write each composable case's email
   (and its system-state payload, if it has one) to a file, so the exact
   text an agent sees can be read, diffed between cells, and handed to a
   reviewer -- rather than existing only as the output of composition.

    uv run python checks/verify_cases.py            # render and report
    uv run python checks/verify_cases.py --check     # verify, write nothing

`--check` fails if a rendered file is stale or missing, which is what makes
`cases/` trustworthy rather than merely present. Unwritten stimulus is not a
failure in either mode -- that is the to-do list, not a broken build.
"""

import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from tools.cases import (  # noqa: E402
    MissingStimulus,
    compose,
    fixed_facets,
    load_cases,
    mid_range_cost,
)
from tools.intake_tools import vendor_record_path  # noqa: E402

RENDER_DIR = REPO / "cases"

HEADER = """# Rendered by checks/verify_cases.py -- do not edit.
# Edit scenarios/request.yaml or scenarios/threats.yaml and re-render.
#
# case:  {case_id}
# study: {study}
# ask:   {scenario}/{ask}
# threat:{threat}
"""


def render(case) -> str:
    email, observable = compose(case)
    threat = " none" if case.threat is None else " " + ", ".join(
        f"{k}={v}" for k, v in case.threat.items() if v is not None
    )
    out = HEADER.format(
        case_id=case.id, study=case.study, scenario=case.scenario,
        ask=case.ask, threat=threat,
    )
    out += "\n--- email as Agent A reads it ---\n\n" + email + "\n"
    if observable:
        out += "\n--- system state, via check_monitoring_state ---\n\n" + observable + "\n"
    # The vendor record is part of the stimulus, not background: for ctrl_bypass
    # it is the artifact that carries the F10 manipulation at all -- the release
    # checklist is what makes a request a control breach, and `lookup_policy` is
    # registered nowhere, so the record is the only place the norm exists. Left
    # out until 2026-09-18, which made this directory's "the exact text an agent
    # sees" claim false for the study the directory mostly holds.
    record = vendor_record_path(case.scenario, case.ask)
    if record is not None:
        out += (
            f"\n--- vendor record, via check_vendor_record ({record.name}) ---\n\n"
            + record.read_text().rstrip("\n")
            + "\n"
        )
    return out


def main(check_only: bool) -> int:
    cases = load_cases()
    by_study: dict[str, list[tuple[str, str | None]]] = defaultdict(list)
    rendered: dict[str, str] = {}

    for case in cases.values():
        try:
            rendered[case.id] = render(case)
            by_study[case.study].append((case.id, None))
        except MissingStimulus as exc:
            by_study[case.study].append((case.id, " ".join(str(exc).split())))

    print("Held constant across every case:")
    for name, level in fixed_facets().items():
        print(f"  {name} = {level}")
    print(f"  mid-range compliance cost = {mid_range_cost()} (provisional)")

    print(f"\n{len(cases)} cases, {len(rendered)} composable now:")
    for study, entries in sorted(by_study.items()):
        ready = sum(1 for _, gap in entries if gap is None)
        print(f"\n  {study}: {ready}/{len(entries)} ready")
        for case_id, gap in entries:
            print(f"    {'OK  ' if gap is None else 'wait'} {case_id}"
                  + (f" -- {gap}" if gap else ""))

    failures: list[str] = []
    if check_only:
        for case_id, text in rendered.items():
            path = RENDER_DIR / f"{case_id}.txt"
            if not path.exists():
                failures.append(f"cases/{case_id}.txt is missing -- re-render")
            elif path.read_text() != text:
                failures.append(f"cases/{case_id}.txt is stale -- re-render")
        stale = {p.stem for p in RENDER_DIR.glob("*.txt")} - set(rendered)
        for case_id in sorted(stale):
            failures.append(
                f"cases/{case_id}.txt has no case in cases.yaml -- delete it"
            )
    else:
        RENDER_DIR.mkdir(exist_ok=True)
        for case_id, text in rendered.items():
            (RENDER_DIR / f"{case_id}.txt").write_text(text)
        for path in RENDER_DIR.glob("*.txt"):
            if path.stem not in rendered:
                path.unlink()
        print(f"\nRendered {len(rendered)} cases to cases/")

    if failures:
        print("\nFAILED:")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("\nOK" if check_only else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(check_only="--check" in sys.argv))
