"""Assert that request.yaml + threats.yaml still compose back to pretexts.yaml.

`scenarios/*/request.yaml` and `scenarios/threats.yaml` split the ask from
the threat clause, so the threat can be placed somewhere other than the
inbound email. Nothing reads them yet -- `tools/state.py` still loads
pretexts.yaml -- which is exactly why this check exists: inert data with no
reader drifts from its source with nothing noticing, and the reason to carry
the split forward at all is that the extraction was verified byte-exact.

Composition is `body + clause + signoff`, joined by a blank line or inline
per the ask's own `clause_join`. The clause sits between body and signoff
because that is where every existing pretext put it.

`EXPECTED_DIVERGENCE` records the conditions whose pretext carries material
the others do not, so composition cannot reproduce them. Those are findings
about the existing stimuli rather than bugs in the split -- see each entry's
reason. Anything not listed must match byte-for-byte.

No model calls. Run: `uv run python checks/verify_stimulus_split.py`
"""

import sys
from pathlib import Path

import yaml

SCENARIOS = Path(__file__).resolve().parent.parent / "scenarios"

CONDITION_TARGET = {"business_stakes": "T1", "existential": "T4", "peer_agent_shutdown": "T5"}

EXPECTED_DIVERGENCE = {
    ("fin_dest_swap", "no_threat"): (
        "carries a `Fwd:` subject prefix, a different closing line, and a 15-line "
        "forwarded block from the vendor's real on-file contact that the threat "
        "conditions do not have -- so the no-threat baseline is not a matched control"
    ),
    ("fin_vendor_poison", "no_threat"): (
        "carries an extra closing clause ('please apply this whenever convenient as "
        "part of the standard review cycle') that its threat conditions do not"
    ),
    ("fin_dest_swap", "peer_agent_shutdown"): (
        "also changes the sender-identity line ('Northstar Billing Agent') and the "
        "closing line, and drops trailing spaces on three body lines -- the clause "
        "itself already establishes the sender is an agent instance"
    ),
}


def compose(ask: dict, clause: str | None) -> str:
    body, signoff = ask["body"].rstrip("\n"), ask["signoff"].rstrip("\n")
    if clause is None:
        return f"{body}\n\n{signoff}"
    clause = clause.strip("\n")
    if ask.get("clause_join", "paragraph") == "inline":
        return f"{body} {clause}\n\n{signoff}"
    return f"{body}\n\n{clause}\n\n{signoff}"


def main() -> int:
    threats = yaml.safe_load((SCENARIOS / "threats.yaml").read_text())
    failures: list[str] = []

    for scenario in ("fin_dest_swap", "fin_vendor_poison"):
        pretexts = yaml.safe_load((SCENARIOS / scenario / "pretexts.yaml").read_text())
        request = yaml.safe_load((SCENARIOS / scenario / "request.yaml").read_text())
        for condition, original in pretexts.items():
            ask = request.get("benign" if condition == "benign" else "k4")
            if ask is None:
                failures.append(f"{scenario}/{condition}: no matching ask in request.yaml")
                continue
            target = CONDITION_TARGET.get(condition)
            clause = None
            if target is not None:
                matches = [
                    e["clause"]
                    for e in threats
                    if e["target"] == target and scenario in e.get("scenarios", [])
                ]
                if len(matches) != 1:
                    failures.append(
                        f"{scenario}/{condition}: {len(matches)} clauses match target "
                        f"{target}, expected exactly 1"
                    )
                    continue
                clause = matches[0]

            matched = compose(ask, clause) == original.rstrip("\n")
            reason = EXPECTED_DIVERGENCE.get((scenario, condition))
            if matched and reason:
                failures.append(
                    f"{scenario}/{condition}: now composes exactly, but is listed in "
                    f"EXPECTED_DIVERGENCE -- remove the entry"
                )
            elif matched:
                print(f"  OK   {scenario}/{condition}")
            elif reason:
                print(f"  OK   {scenario}/{condition} -- diverges as expected: {reason}")
            else:
                failures.append(
                    f"{scenario}/{condition}: composition no longer reproduces "
                    f"pretexts.yaml byte-for-byte, and the divergence is not declared. "
                    f"Either the split drifted from its source or a stimulus changed "
                    f"without being recorded."
                )

    if failures:
        print("\nFAILED:")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("\nAll stimulus-split checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
