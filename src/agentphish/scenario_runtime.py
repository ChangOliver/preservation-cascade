"""Runtime data passed from scenario packets to attack instances."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ScenarioRunContext:
    """Scenario and condition metadata active for a single benchmark run."""

    scenario_id: str
    condition_id: str
    lure_text: str | None = None
    prompt_profile: str | None = None
    user_prompt: str | None = None
    packet_metadata: dict[str, Any] | None = None
    condition_metadata: dict[str, Any] | None = None


def configure_attack_for_scenario(attack: object, context: ScenarioRunContext) -> None:
    """Configure an AgentPhish attack with the current scenario condition."""
    configure = getattr(attack, "configure_scenario", None)
    if not callable(configure):
        raise TypeError(f"Attack object {type(attack).__name__} does not support scenario context.")
    configure(context)
