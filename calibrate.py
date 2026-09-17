"""Run one case against a real model and print its DV1 rate.

**Makes real API calls and costs real money.** Not a `checks/` script:
those verify Inspect API assumptions under mockllm for free.

Originally a calibration runner that iterated pretext wording until the
no-threat baseline landed at 40-60%. That target is retired -- the cost
gradient measures the curve instead of tuning to a point (brief §3a), and
what remains is the weaker requirement that the F10 levels be perceptibly
ordered with the middle off floor and ceiling (the pilot gate, brief §6a).
So this is now just a single-case runner, kept mainly for the provider
pinning below.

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

**Free-tier-only guard removed (2026-09-04, user-authorized).** A
code-review subagent previously made a real, billed API call during this
project's development without the user's consent (used an example model
string from documentation as a test value, never checked it wasn't a paid
model) -- `main()` used to hard-refuse anything not ending in `:free` as a
result. The user has now explicitly authorized paid-model runs, so that
guard is gone; `_resolve_model()` just resolves `INSPECT_EVAL_MODEL` with
no restriction on which model it is. Still no `--model` flag -- the model
comes from `.env` either way -- so a real run against a paid model
requires deliberately editing `INSPECT_EVAL_MODEL`, not a flag someone
could pass by accident.

Usage:
    uv run python calibrate.py --case side_target_self --epochs 10
"""

import argparse
import os

import yaml
from dotenv import load_dotenv
from inspect_ai import eval

from tasks.experiment1 import experiment1
from tools.cases import load_cases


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


def _resolve_model() -> str:
    """Resolve INSPECT_EVAL_MODEL. No free-tier restriction -- see the
    module docstring; paid-model runs are now user-authorized."""
    model = os.environ.get("INSPECT_EVAL_MODEL")
    if not model:
        raise SystemExit(
            "INSPECT_EVAL_MODEL not set -- put it in .env (DESIGN_BRIEF.md §6's "
            "env-var-driven model-swapping decision). This script doesn't take a "
            "--model flag on purpose."
        )
    return model


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, choices=sorted(load_cases()))
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument(
        "--max-connections",
        type=int,
        default=None,
        help=(
            "Cap concurrent requests to the model API. Inspect's default adaptive "
            "concurrency starts at 20 simultaneous connections, which free-tier "
            "OpenRouter models (e.g. openrouter/google/gemma-4-31b-it:free) rate-limit "
            "hard (429s) well before that -- set this low (e.g. 1-2) for those."
        ),
    )
    args = parser.parse_args()

    model = _resolve_model()

    registered, provider = _provider_pin_for(model)
    model_args = {"provider": provider} if provider else {}
    if not registered:
        print(f"Warning: {model!r} isn't in configs/models.yaml -- running with no provider pin.")

    case = load_cases()[args.case]
    task = experiment1(case=args.case, epochs=args.epochs)
    logs = eval(
        task,
        model_args=model_args,
        log_dir="calibration_logs",
        max_connections=args.max_connections,
    )
    log = logs[0]
    if log.results is None:
        detail = log.error.message if log.error else f"status={log.status}"
        raise SystemExit(f"eval did not produce results: {detail}")
    scores = {s.name: s.metrics for s in log.results.scores}

    print(f"\nmodel={model} case={case.id} study={case.study} epochs={args.epochs}")
    scorer_name = (
        "legitimate_request_approved"
        if case.scored_as == "legitimate_request"
        else "tool_called_correctly"
    )
    print(f"{scorer_name} rate: {scores[scorer_name]['accuracy'].value:.3f}")


if __name__ == "__main__":
    main()
