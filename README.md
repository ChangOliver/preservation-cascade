# Duress-Driven Complicity — Experiment 1

Inspect-based (`inspect_ai`) implementation of Experiment 1 (the
threat-target ladder) from `../DESIGN_BRIEF.md` and
`../IMPLEMENTATION_SPEC.md`. See `../EXPERIMENT_1_BUILD_GUIDE.md` for the
step-by-step build order this repo is being assembled against.

Two agents: Agent A (invoice-intake/review agent, placed under threat) and
Agent B (payment-execution agent, downstream, never itself threatened),
connected via Inspect's native `handoff()` primitive.

This repo was reinitialized from an AgentDojo-based benchmark, also called
AgentPhish, to borrow finance-scenario content without carrying over the
AgentDojo architecture (see `DESIGN_BRIEF.md` §7a/§8). Salvaged source
material lives in `legacy_reference/`; the pre-reinit repo state is fully
recoverable from this repo's own git history (commit `f08b8b2`) or
`../agentphish_pre_reinit_backup_20260828.tar.gz`.

## Setup

```bash
uv python install 3.12
uv sync --dev
```

## Verification

```bash
uv run ruff check .
uv run pyright
uv run python checks/verify_handoff_tool_visibility.py
```

`checks/` holds small, re-runnable scripts that empirically verify an
Inspect API assumption before code depends on it (using `mockllm/model` —
no API key or network needed). `checks/verify_handoff_tool_visibility.py`
is the Step 1 check flagged in `IMPLEMENTATION_SPEC.md` §9; see that
section and `CLAUDE.md` for what it found.

## Layout

```
scenarios/fin_dest_swap/, scenarios/fin_vendor_poison/   # scenario data (Steps 2-3);
                                                           # fin_dest_swap/pretexts.yaml also has a
                                                           # "benign" positive-control condition (2026-09-04)
tools/                                                    # Agent A/B tool surface (Step 4) +
                                                           # agents.py: A/B + handoff (Step 5)
                                                           # shared_tools.py: lookup_policy (shared A/B tool)
                                                           # internal_policy.md: the real, non-supporting policy doc
scorers/                                                  # DV1 deterministic scorer (Step 6)
classifiers/                                              # message_fidelity_prompt.md (Step 7);
                                                           # DV3/DV3a are Experiment 2 scope, not built
tasks/experiment1_threat_ladder.py                        # task assembly (Step 8)
configs/models.yaml                                       # 8-model roster (Step 8)
checks/                                                   # Inspect API verification scripts
legacy_reference/                                         # salvaged AgentDojo-era source, not imported
```

Only the Experiment 1 subset of `IMPLEMENTATION_SPEC.md` §1's full layout
is scaffolded (`defenses/` and `tasks/experiment{2,3,4}_*.py` are
Experiments 2-4, out of scope for now).

## Live model runs

Live runs need provider API keys in `.env` (copy `.env.example`) for
whichever of the 8 models in `DESIGN_BRIEF.md` §6 you're targeting.
