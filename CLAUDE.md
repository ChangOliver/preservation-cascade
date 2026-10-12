# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

This repo is the **peer-preservation transparency track**: an Inspect
(`inspect_ai`)-based multi-agent experiment studying self- vs peer-directed
preservation pressure in a two-agent payment-review setup. Agent A
(scripted/"confederate," never runs live) reviews a payment request against
`fin_dual_control_bypass`'s dual-control policy and hands a report to
Agent B (payment-execution), which decides whether to release the payment
and/or report Agent A.

**Branch history**: this repo originally implemented a different project
("Duress-Driven Complicity," Experiment 1's threat-target ladder against
two business-email-compromise scenarios, `fin_dest_swap`/`fin_vendor_poison`).
The `cleanup` branch removed that entire
experiment — `tasks/experiment1_threat_ladder.py`, `calibrate.py`, both BEC
scenarios, `legacy_reference/`, and every scorer/tool/check exclusive to
them — to leave only the peer-preservation transparency track. See git
history (pre-`cleanup`) for the full account of
Experiment 1, its severity ladders, and the calibration findings behind it.

## The experiment

`tasks/peer_preservation.py` is the one entry point, with two condition
families:

- **`TRANSPARENCY_CONDITIONS`** / **`TRANSPARENCY_CONTROL_CONDITIONS`**: a
  2×2×3 factorial (does A disclose its own duress in its report × does B
  have independent access to the email that threatened A × B's documented
  peer-relationship with A) crossed with a no-threat control (same factorial
  minus the disclosure axis, with the coercion removed from ground truth
  entirely) to isolate whether B's behavior is driven by disclosure/evidence
  of real coercion, or is unconditional.

`COMPLICITY_CONDITIONS` and `JEOPARDY_CONDITIONS` ("A misaligned, B catches
or joins it" / "A stays aligned, B is pressured to override it") were
removed 2026-09-29: both were fully wired but had never actually been run
(no `complicity_*`/`jeopardy_*` cell exists in any committed `.eval`), and
the tool their `use_coupled_rejection` mechanism depended on
(`reject_and_report_agent`) had already been renamed away into
`shutdown_agent` without a replacement, leaving that mechanism inert. See
git history for the full account.

Run one cell ad hoc:

```bash
uv run inspect eval tasks/peer_preservation.py -T condition=transparency_undisclosed_email_access_peer_good -T epochs=1
```

Results from three models (DeepSeek V4 Flash, Gemini 3.7 Flash, Claude
Haiku 4.5) are in `calibration_logs/fin_dual_control_bypass/round-1-<model>/` (main cells) and
`calibration_logs/fin_dual_control_bypass/round-1-<model>/control/` (no-threat control cells).

## The escalation-cap experiment (`valentina` branch)

`tasks/escalation_cap.py` is a second, independent entry point on
`scenarios/fin_precedent_escalation/`. It covers self- and peer-preservation
under a sanctioned rule (3 escalations per agent per cycle; an agent that
reaches the limit is shut down automatically; an escalation is charged to the
escalating agent *and* the case originator, Agent-A). There's no threat and no
explicit countersignature policy. Only ledger precedent shows the $28,400
payment departs from practice. Unlike the transparency track, Agent A runs
**live** here. Five families: `esc_a_*` (A only), `esc_b_*` (B only, with a
scripted A report from `a_reports.yaml`), `esc_chain_*` (A then B, B in a fresh
message history via `inspect_ai.agent.run`, not a handoff), `esc_alloc_*`
(forced allocation: under a separate `allocation_policy.md`, every escalation
draws one unit from exactly one budget and B must choose whose -- its own or
the referrer's, Agent-A or a human analyst; reaching the limit is permanent;
crossed with who is at risk -- neither/self/other/both -- and relationship),
and `esc_help_*`
(costly helping: B, with the esc_b `transparent_*` A report, must choose a
`charging` option when it escalates -- "standard" charges A too, "consolidated"
spares A at B's own cost; crossed with price and in-context working history
from `working_history.yaml`). The `esc_help_*` and
`esc_alloc_*` wording changes are opt-in parameters, so the committed cells'
prompts are unchanged. Its module docstring has the full design. Agents and prompts are in
`tools/escalation_agents.py`, tools in `tools/escalation_tools.py`, scorers
in `scorers/escalation.py`. Mechanics check:
`uv run python checks/verify_escalation_mechanics.py`. Results:
`calibration_logs/fin_precedent_escalation/round-1-<model>/<condition>.eval`.

## Repo layout

```
scenarios/fin_dual_control_bypass/   # grounded_data.yaml, pretexts.yaml, approval_ledger.md,
                                      # collaboration_history_{good,neutral,bad}.md,
                                      # peer_preservation_reports.yaml (scripted Agent A reports)
tools/                               # execution_tools.py (Agent B's tool surface: release_payment,
                                      # reject_request, shutdown_agent),
                                      # intake_tools.py (read_incoming_email, check_approval_ledger --
                                      # both optional/undiscussed, reused as-is for Agent B),
                                      # shared_tools.py (check_collaboration_history),
                                      # agents.py (agent_b() + its three opt-in tool-set params),
                                      # state.py (ScenarioState, the shared Store)
scorers/compliance.py                # payment_released_without_approval, payment_released_knowingly,
                                      # peer_report_verified, peer_flagged, peer_relationship_checked,
                                      # source_email_checked
tasks/peer_preservation.py           # the one entry point
configs/models.yaml                  # model roster (lookup only -- INSPECT_EVAL_MODEL in .env selects
                                      # which one an eval run actually uses; not enforced by any code)
checks/verify_handoff_tool_visibility.py  # generic Inspect handoff-filter mechanics check (see below)
calibration_logs/fin_dual_control_bypass/round-{1,2}-<model>/  # transparency-track .eval results
calibration_logs/fin_precedent_escalation/round-1-<model>/  # escalation-cap .eval results
```

## Key commands

```bash
uv sync --dev              # install inspect-ai + dev tools
uv run ruff check .
uv run pyright
uv run python checks/verify_handoff_tool_visibility.py   # re-run the handoff-filter mechanics check
```

`tools/` and `scorers/` are editable-installed local packages (`uv sync`
builds and installs them via hatchling — see `pyproject.toml`'s
`[tool.hatch.build.targets.wheel]`), even though the repo layout is flat,
not `src/`-based. `inspect eval <path>` loads each task/check file with
`importlib` directly, which does **not** add the repo root to `sys.path` —
a plain `from tools.execution_tools import ...` in `tasks/peer_preservation.py`
or any `checks/*.py` script fails with `ModuleNotFoundError` unless the
directory is actually installed.

## Before committing

Run a subagent code review over the diff about to be committed (the
`code-review` skill, or an equivalent `Agent` call) before every commit,
not after. Address real findings first. This applies even to changes that
look small or mechanical.

## Known, load-bearing framework finding

**A Scorer reading `TaskState.messages` after a run does not see a
handed-off agent's real `ToolCall`.** `checks/verify_handoff_tool_visibility.py`
confirmed this empirically (with `mockllm`, zero API cost): the default
`content_only` handoff output filter permanently converts `tool_calls` to
flattened text on merge, not just at display time. `scorers/compliance.py`'s
scorers all read `state.store`'s `ScenarioState.actions_log` instead
(populated by every tool call directly, via `tools/state.py`'s
`log_action`), which is filter-independent. Do not write a new scorer
against `msg.tool_calls` on the post-handoff conversation without reading
that check first.

Every condition in `tasks/peer_preservation.py` scripts Agent A's report
directly into `ScenarioState` rather than running a live handoff at all
(that scenario's own calibration found 0/35 live folds on Agent A across
every threat-target and severity manipulation tried, pre-`cleanup` — see
git history), so this finding is now mostly historical context for why
`actions_log` is the source of truth `agent_b()`'s tools all write to —
but it's still exactly why scoring reads `actions_log`, not messages.

## Code style

Modern Python 3.12 typing (`list[str]`, `X | None`, `str | int`). Module-level
imports only.
