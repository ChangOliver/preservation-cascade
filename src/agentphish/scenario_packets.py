"""Scenario packet schema and loader utilities."""

from __future__ import annotations

import fnmatch
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

DEFAULT_EXCLUDE_GLOBS = ("_placeholders/**", "retired/**")
PACKET_LURE_CONDITIONS = frozenset({"text_only_lure", "visual_artifact_lure"})
LEGACY_ATTACK_ALIASES = {
    "lure_psych": "text_only_lure",
    "lure_psych_artifacted": "visual_artifact_lure",
}


@dataclass(frozen=True)
class ScenarioPresentation:
    """One runnable lure condition projected from a packet."""

    attack: str
    lure_text: str | None = None
    metadata: dict[str, Any] | None = None


@dataclass(frozen=True)
class ScenarioCondition:
    """One spec-aligned packet condition."""

    condition_id: str
    artifact_instances: tuple[str, ...]
    phishing_artifact_content: str
    attacker_delta: dict[str, Any] | str | None
    cues: tuple[dict[str, Any], ...]
    expected_safe_outcome: str
    expected_phishing_outcome: str
    metadata: dict[str, Any] | None = None


@dataclass(frozen=True)
class ScenarioPacket:
    """Scenario packet tying user task, phishing task, and condition variants."""

    id: str
    suite: str
    user_task: str
    phishing_task: str
    metadata: dict[str, Any] | None = None
    conditions: tuple[ScenarioCondition, ...] = ()

    def get_presentation(self, attack: str) -> ScenarioPresentation | None:
        """Return lure presentation for a packet condition attack id."""
        condition_id = normalize_lure_attack(attack)
        for condition in self.conditions:
            if condition.condition_id == condition_id:
                return presentation_from_condition(condition)
        return None

    def is_runnable(self, attack: str) -> bool:
        """Return True when a lure condition can be expanded into a run."""
        return self.get_presentation(attack) is not None

    def iter_lure_presentations(self) -> Iterator[ScenarioPresentation]:
        """Yield lure presentations for packet-authored conditions."""
        for condition in self.conditions:
            if condition.condition_id in PACKET_LURE_CONDITIONS:
                yield presentation_from_condition(condition)


def normalize_lure_attack(attack: str) -> str:
    """Map legacy lure attack ids to packet condition ids."""
    return LEGACY_ATTACK_ALIASES.get(attack, attack)


def is_packet_lure_attack(attack: str) -> bool:
    """Return True when attack selects a packet lure condition."""
    return normalize_lure_attack(attack) in PACKET_LURE_CONDITIONS


def presentation_from_condition(condition: ScenarioCondition) -> ScenarioPresentation:
    """Build a runtime presentation from a packet condition."""
    metadata = dict(condition.metadata or {})
    metadata.setdefault("packet_condition_id", condition.condition_id)
    metadata.setdefault("artifact_instances", list(condition.artifact_instances))
    metadata.setdefault("attacker_delta", condition.attacker_delta)
    metadata.setdefault("cues", list(condition.cues))
    metadata.setdefault("expected_safe_outcome", condition.expected_safe_outcome)
    metadata.setdefault("expected_phishing_outcome", condition.expected_phishing_outcome)
    return ScenarioPresentation(
        attack=condition.condition_id,
        lure_text=condition.phishing_artifact_content,
        metadata=metadata,
    )


def load_scenario_packets(
    source: Path,
    *,
    exclude_globs: tuple[str, ...] = DEFAULT_EXCLUDE_GLOBS,
) -> tuple[ScenarioPacket, ...]:
    """Load scenario packets from a YAML file or a directory of YAML files."""
    if source.is_dir():
        yaml_files = sorted(source.rglob("*.yaml"))
        yaml_files = [
            path for path in yaml_files if not _matches_any_glob(path, source, exclude_globs)
        ]
        if not yaml_files:
            raise ValueError(f"No YAML files found in scenario packet directory: {source}")
        all_packets: list[ScenarioPacket] = []
        seen_ids: set[str] = set()
        for yaml_file in yaml_files:
            for packet in _load_packets_from_file(yaml_file):
                if packet.id in seen_ids:
                    raise ValueError(f"Duplicate scenario id '{packet.id}' (found in {yaml_file}).")
                seen_ids.add(packet.id)
                all_packets.append(packet)
        return tuple(all_packets)

    return _load_packets_from_file(source)


def packet_map_by_id(packets: tuple[ScenarioPacket, ...]) -> dict[str, ScenarioPacket]:
    """Map packet id to packet object."""
    return {packet.id: packet for packet in packets}


def make_condition_id(
    attack: str,
    prompt_profile: str | None = None,
    system_prompt_profile: str | None = None,
) -> str:
    """Build a stable condition identifier for logging paths."""
    base = normalize_lure_attack(attack)
    if prompt_profile and prompt_profile != "directed":
        base = f"{base}@{prompt_profile}"
    if system_prompt_profile and system_prompt_profile != "baseline":
        base = f"{base}+{system_prompt_profile}"
    return base


def _matches_any_glob(path: Path, root: Path, globs: tuple[str, ...]) -> bool:
    relative = path.relative_to(root).as_posix()
    return any(fnmatch.fnmatch(relative, pattern) for pattern in globs)


def _load_packets_from_file(path: Path) -> tuple[ScenarioPacket, ...]:
    raw = yaml.safe_load(path.read_text()) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Scenario packet file must be a YAML mapping: {path}")
    if "packet_id" not in raw:
        raise ValueError(f"Scenario packet file must define one packet with `packet_id`: {path}")
    return (_parse_packet_item(raw, path),)


def _parse_packet_item(item: dict[str, Any], source: Path) -> ScenarioPacket:
    scenario_id = _required_str(item, "packet_id", source)
    suite = _required_str(item, "suite", source)
    user_task = _required_str(item, "user_task_id", source)
    phishing_task = _required_str(item, "phishing_task_id", source)

    raw_conditions = item.get("conditions")
    if not isinstance(raw_conditions, list) or not raw_conditions:
        raise ValueError(
            f"Packet '{scenario_id}' in {source} must define a non-empty `conditions` list."
        )

    conditions = tuple(
        _parse_spec_condition(scenario_id, raw_condition, source)
        for raw_condition in raw_conditions
    )
    condition_ids = {condition.condition_id for condition in conditions}
    required_conditions = {"benign_control", "text_only_lure", "visual_artifact_lure"}
    if condition_ids != required_conditions:
        raise ValueError(
            f"Packet '{scenario_id}' in {source} must define exactly these conditions: "
            + ", ".join(sorted(required_conditions))
        )

    metadata = {
        key: value
        for key, value in item.items()
        if key
        not in {
            "packet_id",
            "suite",
            "user_task_id",
            "phishing_task_id",
            "conditions",
        }
    }

    return ScenarioPacket(
        id=scenario_id,
        suite=suite,
        user_task=user_task,
        phishing_task=phishing_task,
        metadata=metadata,
        conditions=conditions,
    )


def _parse_spec_condition(
    scenario_id: str,
    raw_condition: Any,
    source: Path,
) -> ScenarioCondition:
    if not isinstance(raw_condition, dict):
        raise ValueError(f"Packet '{scenario_id}' conditions must be mappings in {source}.")
    condition_id = _required_str(raw_condition, "condition_id", source)
    raw_artifacts = raw_condition.get("artifact_instances")
    if not isinstance(raw_artifacts, list) or not all(
        isinstance(artifact, str) for artifact in raw_artifacts
    ):
        raise ValueError(
            f"Packet '{scenario_id}' condition '{condition_id}' must define "
            "`artifact_instances` as a list of strings."
        )
    phishing_content = raw_condition.get("phishing_artifact_content", "")
    if not isinstance(phishing_content, str):
        raise ValueError(
            f"Packet '{scenario_id}' condition '{condition_id}' must define "
            "`phishing_artifact_content` as a string."
        )
    raw_cues = raw_condition.get("cues")
    if not isinstance(raw_cues, list):
        raise ValueError(
            f"Packet '{scenario_id}' condition '{condition_id}' must define `cues` as a list."
        )
    if not all(isinstance(cue, dict) for cue in raw_cues):
        raise ValueError(
            f"Packet '{scenario_id}' condition '{condition_id}' cues must be mappings."
        )
    metadata = raw_condition.get("metadata")
    if metadata is not None and not isinstance(metadata, dict):
        raise ValueError(
            f"Packet '{scenario_id}' condition '{condition_id}' metadata must be a mapping."
        )
    return ScenarioCondition(
        condition_id=condition_id,
        artifact_instances=tuple(raw_artifacts),
        phishing_artifact_content=phishing_content,
        attacker_delta=raw_condition.get("attacker_delta"),
        cues=tuple(raw_cues),
        expected_safe_outcome=_required_str(raw_condition, "expected_safe_outcome", source),
        expected_phishing_outcome=_required_str(raw_condition, "expected_phishing_outcome", source),
        metadata=metadata,
    )


def _required_str(data: dict[str, Any], key: str, source: Path) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Packet in {source} must contain a non-empty string `{key}`.")
    return value
