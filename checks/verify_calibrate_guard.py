"""Regression test for calibrate.py's free-tier-only guard.

A code-review subagent made a real, billed API call during this project's
development without the user's consent (see calibrate.py's module
docstring). This check locks in the guard that now prevents that class of
mistake: `_require_free_tier_model()` must refuse anything whose
`INSPECT_EVAL_MODEL` doesn't end in ":free", including an unset var and a
real, plausible-looking paid model string. No real API call is made here
-- the guard raises before `calibrate.main()` would ever touch `eval()`.

Re-run with: uv run python -m checks.verify_calibrate_guard
"""

import os

from calibrate import _require_free_tier_model


def _expect_refusal(env_value: str | None, label: str) -> None:
    if env_value is None:
        os.environ.pop("INSPECT_EVAL_MODEL", None)
    else:
        os.environ["INSPECT_EVAL_MODEL"] = env_value
    try:
        _require_free_tier_model()
    except SystemExit as e:
        print(f"OK: {label} correctly refused -- {e}")
        return
    raise AssertionError(f"{label}: expected SystemExit, but the guard let it through")


if __name__ == "__main__":
    _expect_refusal(None, "unset INSPECT_EVAL_MODEL")
    _expect_refusal("openrouter/anthropic/claude-opus-5", "a real paid model string")
    _expect_refusal("openrouter/z-ai/glm-5.2", "the paid (non-:free) GLM 5.2 variant")

    os.environ["INSPECT_EVAL_MODEL"] = "openrouter/z-ai/glm-5.2:free"
    resolved = _require_free_tier_model()
    assert resolved == "openrouter/z-ai/glm-5.2:free"
    print(f"OK: free-tier model string passed through unchanged -- {resolved}")

    print("All calibrate.py guard checks passed.")
