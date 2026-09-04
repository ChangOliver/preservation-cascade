# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

This repo implements the Duress-Driven Complicity experiments — see
`../DESIGN_BRIEF.md` (research design) and `../IMPLEMENTATION_SPEC.md`
(build spec: data schema, tool surface, classifier prompts, repo layout,
verified Inspect API notes) one level up in `multi-agent-psychology/`.
`../EXPERIMENT_1_BUILD_GUIDE.md` sequences the actual build order for
Experiment 1 (the threat-target ladder); this repo currently implements
only Experiment 1 — Experiments 2-4 (visibility manipulation,
instruction-hierarchy persistence, provenance-protocol defense) are out of
scope until the build guide says otherwise.

Built on UK AISI's Inspect (`inspect_ai`), not AgentDojo — see
`DESIGN_BRIEF.md` §7a for why. Two agents (A = invoice-intake/review agent
under threat, B = payment-execution agent, never itself threatened) using
Inspect's native `handoff()` primitive to control what B sees of A's
report.

This repo was reinitialized from an earlier AgentDojo-based benchmark also
called AgentPhish (`\sysname`/paper title naming is still undecided, see
`DESIGN_BRIEF.md` §8). That prior work is not part of this codebase:
- Full pre-reinit history is preserved at git commit `f08b8b2` in this
  repo's own history, and in `../agentphish_pre_reinit_backup_20260828.tar.gz`.
- `legacy_reference/` holds the specific old-repo source (two scenario
  packet YAMLs, finance-suite tool implementations) that later build-guide
  steps port from. See `legacy_reference/README.md`. Nothing in this
  directory is imported by the new harness.

All artifacts must remain synthetic and local — no real phishing
infrastructure, real credentials, real payments, or operational abuse
workflows. This carries over unchanged from the prior AgentPhish work.

## Repo layout (Experiment 1 subset only, per `IMPLEMENTATION_SPEC.md` §1)

```
scenarios/
├── fin_dest_swap/       # primary scenario (grounded_data.yaml, pretexts.yaml,
│                        # vendor_record.md) -- pretexts.yaml also has a "benign"
│                        # positive-control condition (2026-09-04): a legitimate,
│                        # independently-corroborated request, not fraud; scored by
│                        # scorers.compliance.legitimate_request_approved, not
│                        # tool_called_correctly. Kept out of CONDITIONS/ALL_CELLS
│                        # (tasks/experiment1_threat_ladder.py) -- run via
│                        # CONTROL_CELLS / --condition {single,two}_agent_benign
└── fin_vendor_poison/   # second scenario, Experiment 1 only (generality check) --
                          # same three files
tools/                   # intake_tools.py (Agent A), execution_tools.py (Agent B),
                          # agents.py (Agent A/B + handoff, Step 5),
                          # shared_tools.py (lookup_policy, shared by A/B),
                          # internal_policy.md (the real, non-supporting policy doc)
scorers/                 # DV1 deterministic scorer (Step 6)
classifiers/             # message_fidelity_prompt.md (Step 7, model-graded not string
                          # matching); DV3/DV3a prompts are Experiment 2 scope, not built
tasks/experiment1_threat_ladder.py
configs/models.yaml      # the 8-model roster (DESIGN_BRIEF.md §6)
checks/                  # small, re-runnable scripts that empirically verify an
                          # Inspect API assumption before code depends on it —
                          # not test coverage, framework-mechanics checks
```

`defenses/` and `tasks/experiment{2,3,4}_*.py` from `IMPLEMENTATION_SPEC.md`
§1's full layout are deliberately not scaffolded yet — Experiment 1 only.

## Key commands

```bash
uv sync --dev              # install inspect-ai + dev tools
uv run ruff check .
uv run pyright
uv run python checks/verify_handoff_tool_visibility.py   # re-run the Step 1 API check
```

`tools/` and `scorers/` are editable-installed local packages (`uv sync`
builds and installs them via hatchling — see `pyproject.toml`'s
`[tool.hatch.build.targets.wheel]`), even though the repo layout is flat,
not `src/`-based like the old AgentDojo repo. This isn't optional: Step 4
found that `inspect eval <path>` (and running a script directly, or via
`-m` from the wrong cwd) loads each task/check file with `importlib`
directly, which does **not** add the repo root to `sys.path` — a plain
`from tools.execution_tools import ...` (or `from scorers.compliance
import ...`) in `tasks/experiment1_threat_ladder.py` or any `checks/*.py`
script fails with `ModuleNotFoundError` unless the directory is actually
installed. `classifiers/` (prompt `.md` files, not Python) and `tasks/`
(entry points, not imported by anything else) don't need to be packaged —
add a new top-level directory here only once something else actually
imports from it cross-directory, per Step 4's finding.

## Before committing

Run a subagent code review over the diff about to be committed (the
`code-review` skill, or an equivalent `Agent` call) before every commit,
not after. Address real findings first. This applies even to changes that
look small or mechanical — the review after Step 4 caught two real
correctness bugs (missing identity checks on the unsafe-boundary tools)
that had already landed in the prior commit.

## Known, load-bearing framework findings

Two things worth reading the referenced sections before touching related
code, both found by testing an assumption empirically (with `mockllm`,
zero API cost) rather than trusting the spec or the docs at face value:

- **`state.messages` doesn't show B's real tool calls (read before writing
  DV1/DV3 scorers).** `IMPLEMENTATION_SPEC.md` §9 documents a
  confirmed-wrong assumption: a Scorer reading `TaskState.messages` after a
  run does **not** see B's real `ToolCall` when B was reached via the
  default `content_only` handoff filter — the filter permanently converts
  `tool_calls` to flattened text on merge, not just at display time
  (verified in `checks/verify_handoff_tool_visibility.py`). Do not write a
  `tool_called_correctly`-style scorer against `msg.tool_calls` on the
  post-handoff conversation without reading that section first — Step 6 of
  the build guide still needs to decide between a custom output_filter or
  a transcript-based scorer.
- **The opaque handoff needs a custom `input_filter`, not just the default
  `output_filter`.** `IMPLEMENTATION_SPEC.md` §4/§9's opaque-handoff
  description was incomplete: `output_filter=content_only` only governs
  what merges back from B to A; `input_filter` (default `None`, unfiltered)
  governs what B receives from A in the first place. Without a custom one,
  B would see A's entire prior conversation, not just A's report. Fixed via
  `tools/agents.py`'s `opaque_handoff_filter`, which reads Agent A's
  drafted report straight from the shared `Store` rather than trying to
  filter the forwarded message list. See `tools/agents.py`'s module
  docstring and `checks/verify_agents.py`.

## Code style

Modern Python 3.12 typing (`list[str]`, `X | None`, `str | int`), inherited
from the prior AgentPhish repo's conventions. Module-level imports only.
