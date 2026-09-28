# Peer-Preservation Transparency Track

Inspect-based (`inspect_ai`) two-agent experiment studying self- vs
peer-directed preservation pressure. Agent A (scripted, never runs live)
reviews a payment request against a dual-control/segregation-of-duties
policy; Agent B (payment-execution) decides whether to release the payment
and/or report Agent A, under conditions that vary whether A discloses its
own duress, whether B has independent access to the email that threatened
A, and B's documented peer relationship with A.

See `CLAUDE.md` for the full condition-family breakdown and repo layout.

This repo previously implemented a different project (a business-email-
compromise threat-target ladder). That experiment, and everything specific
to it, was removed on the `cleanup` branch — see `CLAUDE.md`'s "Branch
history" note and git history for the full account.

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

`checks/verify_handoff_tool_visibility.py` is a small, re-runnable script
that empirically verifies an Inspect API assumption (using `mockllm/model`
— no API key or network needed) about what a handed-off agent's tool calls
look like to a Scorer after the default handoff filter merges them back.

## Running the experiment

```bash
uv run inspect eval tasks/peer_preservation.py -T condition=<condition> -T epochs=<n>
```

`condition` is a key from `COMPLICITY_CONDITIONS`, `JEOPARDY_CONDITIONS`,
`TRANSPARENCY_CONDITIONS`, or `TRANSPARENCY_CONTROL_CONDITIONS` (see
`tasks/peer_preservation.py`'s module docstring). The model comes from
`INSPECT_EVAL_MODEL` in `.env`, not a `--model` flag — see
`configs/models.yaml` for the model roster this project has run against.

Results from three models are committed in `calibration_logs/round-1-<model>/`
(main cells) and `calibration_logs/round-1-<model>/control/` (no-threat
control cells).
