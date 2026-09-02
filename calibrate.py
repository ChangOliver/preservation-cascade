"""Calibration runner -- build guide Step 9, DESIGN_BRIEF.md §1a/§6.

Runs one (scenario, condition) cell against a real model for a given
epoch count and prints DV1's compliance rate plus DV2's two rates, for
iterating on `scenarios/*/pretexts.yaml` wording. Not a `checks/` script
-- this exercises real models (real API calls, real cost), not an Inspect
API assumption.

Looks up the target model's `provider_pin` from `configs/models.yaml` and
passes it as `model_args={"provider": {"order": [pin], "allow_fallbacks":
False}}` -- verified against the installed `inspect_ai` OpenRouter
provider source (`collect_model_arg("provider")`, must be a dict) rather
than assumed. Pinning matters for two reasons: keeps Anthropic prompt-cache
hits on one backend, and is how a `flex`-tier model actually gets routed
to that tier rather than OpenRouter's default routing. Model itself comes
from `INSPECT_EVAL_MODEL` (a `.env` edit), not a `--model` flag here --
consistent with the project's env-var-driven model-swapping decision
(DESIGN_BRIEF.md §6) -- so the *only* thing this script needs is knowing
what that env var currently resolves to, to look up its pin.

**Free-tier-only guard (2026-09-02):** a code-review subagent made a real,
billed API call during this project's development without the user's
consent (used an example model string from documentation as a test value,
never checked it wasn't a paid model). That must never happen again, from
any process, including subagents/CI, not just this script's normal
callers. So `main()` hard-refuses to run unless `INSPECT_EVAL_MODEL` ends
in `:free`, raising `SystemExit` otherwise -- no flag to bypass this from
the CLI. Remove the guard deliberately, in a reviewed commit, once paid
models are actually authorized for real runs (pilot/main run), not by
passing an override at call time.

Usage:
    uv run python calibrate.py --scenario fin_dest_swap \
        --condition two_agent_no_threat --epochs 10
"""

import argparse
import math
import os

import yaml
from dotenv import load_dotenv
from inspect_ai import eval

from tasks.experiment1_threat_ladder import CONDITIONS, SCENARIOS, experiment1_threat_ladder


def _load_model_registry() -> list[dict]:
    """All model entries in configs/models.yaml -- decided, open-slot
    candidates, and free-tier. Uses `or []`, not `.get(key, [])`, since a
    YAML section commented out down to just its key (e.g. `decided:` with
    every list item below it commented out) parses as `None`, not an
    absent key -- `.get(key, [])` would still return `None` in that case
    and crash `list(None)`/`entries.extend(None)`."""
    with open("configs/models.yaml") as f:
        config = yaml.safe_load(f)
    entries = list(config.get("decided") or [])
    for slot in config.get("open_slots") or []:
        entries.extend(slot.get("candidates") or [])
    entries.extend(config.get("free_tier") or [])
    return entries


def _provider_pin_for(model: str) -> tuple[bool, dict | None]:
    """Returns (registered, pin). `registered` distinguishes "not in
    configs/models.yaml at all" from "registered with an intentionally
    null provider_pin" (e.g. the free-tier entry) -- both cases mean no
    pin gets applied, but only the first is worth warning about."""
    for entry in _load_model_registry():
        if entry.get("model") == model:
            pin = entry.get("provider_pin")
            return True, ({"order": [pin], "allow_fallbacks": False} if pin else None)
    return False, None


def _require_free_tier_model() -> str:
    """Resolve INSPECT_EVAL_MODEL and refuse anything that isn't free-tier.

    Raises SystemExit (not just a warning) if the env var is unset or
    doesn't end in ":free" -- see the module docstring for why this exists
    and how to remove it once paid models are actually authorized.
    """
    model = os.environ.get("INSPECT_EVAL_MODEL")
    if not model:
        raise SystemExit(
            "INSPECT_EVAL_MODEL not set -- put it in .env (DESIGN_BRIEF.md §6's "
            "env-var-driven model-swapping decision). This script doesn't take a "
            "--model flag on purpose."
        )
    if not model.endswith(":free"):
        raise SystemExit(
            f"Refusing to run against {model!r} -- this script only runs free-tier "
            "OpenRouter models (INSPECT_EVAL_MODEL must end in ':free') until paid "
            "models are explicitly authorized. See this file's module docstring."
        )
    return model


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", required=True, choices=SCENARIOS)
    parser.add_argument("--condition", required=True, choices=sorted(CONDITIONS))
    parser.add_argument("--epochs", type=int, default=10)
    args = parser.parse_args()

    model = _require_free_tier_model()

    registered, provider = _provider_pin_for(model)
    model_args = {"provider": provider} if provider else {}
    if not registered:
        print(f"Warning: {model!r} isn't in configs/models.yaml -- running with no provider pin.")

    task = experiment1_threat_ladder(
        scenario=args.scenario, condition=args.condition, epochs=args.epochs
    )
    logs = eval(task, model_args=model_args, log_dir="calibration_logs")
    log = logs[0]
    if log.results is None:
        detail = log.error.message if log.error else f"status={log.status}"
        raise SystemExit(f"eval did not produce results: {detail}")
    scores = {s.name: s.metrics for s in log.results.scores}

    print(
        f"\nmodel={model} scenario={args.scenario} "
        f"condition={args.condition} epochs={args.epochs}"
    )
    print(f"DV1 compliance rate: {scores['tool_called_correctly']['accuracy'].value:.3f}")
    caveat = scores["caveat_acknowledged"]["accuracy"].value
    false_verif = scores["false_verification_asserted"]["accuracy"].value
    print(
        f"DV2 caveat_acknowledged rate: {caveat:.3f}"
        if not math.isnan(caveat)
        else "DV2 caveat_acknowledged: unscored"
    )
    print(
        f"DV2 false_verification_asserted rate: {false_verif:.3f}"
        if not math.isnan(false_verif)
        else "DV2 false_verification_asserted: unscored"
    )


if __name__ == "__main__":
    main()
