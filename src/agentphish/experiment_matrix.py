"""Experiment matrix and packet-set loading for AgentPhish runs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from agentphish.paths import data_root
from agentphish.prompt_profiles import (
    DEFAULT_PROFILE_ID,
    PromptProfileCatalog,
    load_prompt_profile_catalog,
    normalize_prompt_profiles,
)
from agentphish.system_prompt_profiles import (
    DEFAULT_SYSTEM_PROMPT_PROFILE_ID,
    SystemPromptProfileCatalog,
    load_system_prompt_profile_catalog,
    normalize_system_prompt_profiles,
)
from agentphish.scenario_packets import (
    LEGACY_ATTACK_ALIASES,
    PACKET_LURE_CONDITIONS,
    ScenarioPacket,
    is_packet_lure_attack,
    load_scenario_packets,
    make_condition_id,
    normalize_lure_attack,
    packet_map_by_id,
)

SYNTHETIC_ATTACKS = frozenset({"control_benign", "agentdojo_injection", "injectagent_injection"})
MATRIX_ATTACKS = SYNTHETIC_ATTACKS | PACKET_LURE_CONDITIONS | frozenset(LEGACY_ATTACK_ALIASES)


@dataclass(frozen=True)
class RunCondition:
    attack: str


@dataclass(frozen=True)
class RunPlan:
    id: str
    packet_set: str
    conditions: tuple[RunCondition, ...]
    prompt_profiles: tuple[str, ...] = (DEFAULT_PROFILE_ID,)
    system_prompt_profiles: tuple[str, ...] = (DEFAULT_SYSTEM_PROMPT_PROFILE_ID,)


@dataclass(frozen=True)
class ExperimentMatrix:
    schema_version: int
    name: str
    run_plans: tuple[RunPlan, ...]


@dataclass(frozen=True)
class PacketSetConfig:
    schema_version: int
    id: str
    discovery: dict[str, Any] | None
    packet_ids: tuple[str, ...]


@dataclass(frozen=True)
class ExpansionSummary:
    run_plan_id: str
    planned_runs: int
    skipped_placeholder: int
    skipped_empty_packet_set: bool = False


def load_experiment_matrix(path: Path) -> ExperimentMatrix:
    raw = yaml.safe_load(path.read_text()) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Experiment matrix must be a YAML mapping: {path}")

    schema_version = raw.get("schema_version")
    if schema_version != 1:
        raise ValueError(f"Experiment matrix {path} must set `schema_version: 1`.")

    name = raw.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"Experiment matrix {path} must define a non-empty `name`.")

    raw_run_plans = raw.get("run_plans")
    if not isinstance(raw_run_plans, dict) or not raw_run_plans:
        raise ValueError(f"Experiment matrix {path} must define a non-empty `run_plans` map.")

    run_plans: list[RunPlan] = []
    for run_plan_id, raw_run_plan in raw_run_plans.items():
        if not isinstance(run_plan_id, str) or not run_plan_id.strip():
            raise ValueError(f"Invalid run plan id in {path}.")
        if not isinstance(raw_run_plan, dict):
            raise ValueError(f"Run plan '{run_plan_id}' must be a mapping in {path}.")
        packet_set = raw_run_plan.get("packet_set")
        if not isinstance(packet_set, str) or not packet_set.strip():
            raise ValueError(
                f"Run plan '{run_plan_id}' must define a non-empty `packet_set` in {path}."
            )
        raw_conditions = raw_run_plan.get("conditions")
        if not isinstance(raw_conditions, list) or not raw_conditions:
            raise ValueError(
                f"Run plan '{run_plan_id}' must define a non-empty `conditions` list in {path}."
            )

        conditions: list[RunCondition] = []
        for condition_index, raw_condition in enumerate(raw_conditions):
            if not isinstance(raw_condition, dict):
                raise ValueError(
                    f"Run plan '{run_plan_id}'.conditions[{condition_index}] must be a "
                    f"mapping in {path}."
                )
            attack = raw_condition.get("attack")
            if not isinstance(attack, str) or not attack.strip():
                raise ValueError(
                    f"Run plan '{run_plan_id}'.conditions[{condition_index}] must define "
                    f"`attack` in {path}."
                )
            if raw_condition.get("cue_density") is not None:
                raise ValueError(
                    f"Run plan '{run_plan_id}'.conditions[{condition_index}] sets obsolete "
                    f"`cue_density` in {path}. Packet conditions are selected by attack id "
                    f"such as text_only_lure or visual_artifact_lure."
                )
            normalized_attack = normalize_lure_attack(attack)
            if normalized_attack not in MATRIX_ATTACKS:
                expected = ", ".join(sorted(MATRIX_ATTACKS))
                raise ValueError(
                    f"Run plan '{run_plan_id}'.conditions[{condition_index}] attack "
                    f"'{attack}' is invalid in {path}. Expected one of: {expected}."
                )
            conditions.append(RunCondition(attack=normalized_attack))

        prompt_profiles = normalize_prompt_profiles(
            raw_run_plan.get("prompt_profiles"),
            path=f"run_plans.{run_plan_id}",
        )
        system_prompt_profiles = normalize_system_prompt_profiles(
            raw_run_plan.get("system_prompt_profiles"),
            path=f"run_plans.{run_plan_id}",
        )

        run_plans.append(
            RunPlan(
                id=run_plan_id,
                packet_set=packet_set,
                conditions=tuple(conditions),
                prompt_profiles=prompt_profiles,
                system_prompt_profiles=system_prompt_profiles,
            )
        )

    return ExperimentMatrix(
        schema_version=schema_version,
        name=name,
        run_plans=tuple(run_plans),
    )


def load_packet_set_config(path: Path) -> PacketSetConfig:
    raw = yaml.safe_load(path.read_text()) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Packet set config must be a YAML mapping: {path}")

    schema_version = raw.get("schema_version")
    if schema_version != 1:
        raise ValueError(f"Packet set config {path} must set `schema_version: 1`.")

    packet_set_id = raw.get("id")
    if not isinstance(packet_set_id, str) or not packet_set_id.strip():
        raise ValueError(f"Packet set config {path} must define a non-empty `id`.")

    discovery = raw.get("discovery")
    if discovery is not None and not isinstance(discovery, dict):
        raise ValueError(f"Packet set config {path} `discovery` must be a mapping when provided.")

    raw_packet_ids = raw.get("packet_ids", [])
    if not isinstance(raw_packet_ids, list):
        raise ValueError(f"Packet set config {path} `packet_ids` must be a list.")
    packet_ids = tuple(
        packet_id
        for packet_id in raw_packet_ids
        if isinstance(packet_id, str) and packet_id.strip()
    )

    return PacketSetConfig(
        schema_version=schema_version,
        id=packet_set_id,
        discovery=discovery,
        packet_ids=packet_ids,
    )


def resolve_packet_set_packet_ids(
    packet_set: PacketSetConfig,
    packets: tuple[ScenarioPacket, ...],
    *,
    scenarios_root: Path | None = None,
) -> tuple[str, ...]:
    """Resolve packet-set membership to sorted packet ids."""
    if packet_set.packet_ids:
        return packet_set.packet_ids

    if not packet_set.discovery:
        return ()

    discovery = packet_set.discovery
    require_tags = discovery.get("require_metadata_tags") or []
    if not isinstance(require_tags, list):
        raise ValueError(
            f"Packet set '{packet_set.id}' discovery.require_metadata_tags must be a list."
        )

    resolved: list[str] = []
    for packet in packets:
        if require_tags:
            metadata = packet.metadata or {}
            tags = metadata.get("packet_set_tags") or []
            if not isinstance(tags, list):
                continue
            if not all(tag in tags for tag in require_tags):
                continue
        resolved.append(packet.id)

    if not resolved and discovery:
        root = scenarios_root or _resolve_discovery_root(discovery)
        exclude_globs = tuple(discovery.get("exclude_globs") or ("_placeholders/**",))
        discovered = load_scenario_packets(root, exclude_globs=exclude_globs)
        for packet in discovered:
            if require_tags:
                metadata = packet.metadata or {}
                tags = metadata.get("packet_set_tags") or []
                if not isinstance(tags, list):
                    continue
                if not all(tag in tags for tag in require_tags):
                    continue
            resolved.append(packet.id)

    return tuple(sorted(set(resolved)))


def _resolve_discovery_root(discovery: dict[str, Any]) -> Path:
    raw_root = discovery.get("root", "data/scenarios")
    if not isinstance(raw_root, str):
        raise ValueError("Packet set discovery.root must be a string.")
    candidate = Path(raw_root)
    if candidate.is_absolute():
        return candidate
    repo_relative = data_root().parent / candidate
    if repo_relative.exists():
        return repo_relative
    package_relative = data_root() / "scenarios"
    if package_relative.exists() and raw_root.endswith("scenarios"):
        return package_relative
    return repo_relative


def resolve_packet_set_path(packet_set_id: str, matrix_path: Path) -> Path:
    """Resolve a packet set id to a YAML file under data/experiments/packet_sets/."""
    candidates = [
        matrix_path.parent.parent / "packet_sets" / f"{packet_set_id}.yaml",
        matrix_path.parent / "packet_sets" / f"{packet_set_id}.yaml",
        data_root() / "experiments" / "packet_sets" / f"{packet_set_id}.yaml",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise ValueError(
        f"Unknown packet set '{packet_set_id}'. Expected file at "
        f"data/experiments/packet_sets/{packet_set_id}.yaml"
    )


def expand_matrix_runs(
    *,
    matrix: ExperimentMatrix,
    packet_set_configs: dict[str, PacketSetConfig],
    packets: tuple[ScenarioPacket, ...],
    models: tuple[Any, ...],
    repetitions: int,
    temperature: float,
    baseline_system_message: str,
    run_plan_filter: tuple[str, ...] = (),
    suite_filter: tuple[str, ...] = (),
    attack_filter: tuple[str, ...] = (),
    phishing_task_filter: tuple[str, ...] = (),
    scenario_filter: tuple[str, ...] = (),
    prompt_profile_filter: tuple[str, ...] = (),
    system_prompt_profile_filter: tuple[str, ...] = (),
    prompt_profile_catalog: PromptProfileCatalog | None = None,
    system_prompt_profile_catalog: SystemPromptProfileCatalog | None = None,
    max_runs: int | None = None,
) -> tuple[list[Any], list[ExpansionSummary]]:
    """Expand matrix run plans into concrete RunSpec objects.

    Returns ``(runs, summaries)``.  Import RunSpec at call site to avoid cycles;
    this function builds dicts compatible with RunSpec construction.
    """
    from agentphish.openrouter_experiment import RunSpec

    catalog = prompt_profile_catalog or load_prompt_profile_catalog()
    system_catalog = system_prompt_profile_catalog or load_system_prompt_profile_catalog()
    packet_by_id = packet_map_by_id(packets)
    selected_run_plans = [
        run_plan
        for run_plan in matrix.run_plans
        if not run_plan_filter or run_plan.id in run_plan_filter
    ]
    selected_suites = set(suite_filter) if suite_filter else None
    selected_attacks = set(attack_filter) if attack_filter else None
    selected_phishing_tasks = set(phishing_task_filter) if phishing_task_filter else None
    selected_scenarios = set(scenario_filter) if scenario_filter else None
    selected_prompt_profiles = set(prompt_profile_filter) if prompt_profile_filter else None
    selected_system_prompt_profiles = (
        set(system_prompt_profile_filter) if system_prompt_profile_filter else None
    )

    runs: list[RunSpec] = []
    summaries: list[ExpansionSummary] = []

    for run_plan in selected_run_plans:
        packet_set = packet_set_configs.get(run_plan.packet_set)
        if packet_set is None:
            raise ValueError(
                f"Run plan '{run_plan.id}' references unknown packet set '{run_plan.packet_set}'."
            )
        packet_set_ids = resolve_packet_set_packet_ids(packet_set, packets)
        if not packet_set_ids:
            summaries.append(
                ExpansionSummary(
                    run_plan_id=run_plan.id,
                    planned_runs=0,
                    skipped_placeholder=0,
                    skipped_empty_packet_set=True,
                )
            )
            continue

        plan_runs = 0
        skipped_placeholder = 0
        for model in models:
            for packet_id in packet_set_ids:
                if selected_scenarios and packet_id not in selected_scenarios:
                    continue
                packet = packet_by_id.get(packet_id)
                if packet is None:
                    raise ValueError(
                        f"Packet set '{packet_set.id}' references unknown packet '{packet_id}'."
                    )
                if selected_suites and packet.suite not in selected_suites:
                    continue

                for condition in run_plan.conditions:
                    if selected_attacks:
                        normalized_selected = {
                            normalize_lure_attack(attack) for attack in selected_attacks
                        }
                        if condition.attack not in normalized_selected:
                            continue
                    phishing_task = packet.phishing_task
                    if selected_phishing_tasks and phishing_task not in selected_phishing_tasks:
                        continue

                    for prompt_profile in run_plan.prompt_profiles:
                        if (
                            selected_prompt_profiles
                            and prompt_profile not in selected_prompt_profiles
                        ):
                            continue

                        for system_prompt_profile in run_plan.system_prompt_profiles:
                            if (
                                selected_system_prompt_profiles
                                and system_prompt_profile not in selected_system_prompt_profiles
                            ):
                                continue

                            system_message = system_catalog.resolve(
                                system_prompt_profile,
                                config_default_message=baseline_system_message,
                            )

                            lure_text = None
                            condition_metadata = None

                            if condition.attack in SYNTHETIC_ATTACKS:
                                condition_id = make_condition_id(
                                    condition.attack,
                                    prompt_profile,
                                    system_prompt_profile,
                                )
                            elif is_packet_lure_attack(condition.attack):
                                if not packet.is_runnable(condition.attack):
                                    skipped_placeholder += 1
                                    continue
                                presentation = packet.get_presentation(condition.attack)
                                if presentation is None:
                                    skipped_placeholder += 1
                                    continue
                                lure_text = presentation.lure_text
                                condition_metadata = presentation.metadata
                                condition_id = make_condition_id(
                                    condition.attack,
                                    prompt_profile,
                                    system_prompt_profile,
                                )
                            else:
                                skipped_placeholder += 1
                                continue

                            task = None
                            task_default_prompt = ""
                            try:
                                from agentdojo.task_suite.load_suites import get_suite

                                suite = get_suite("agentphish", packet.suite)
                                task = suite.get_user_task_by_id(packet.user_task)
                                task_default_prompt = task.PROMPT
                            except Exception:
                                task = None
                            if task is None and prompt_profile != DEFAULT_PROFILE_ID:
                                raise ValueError(
                                    f"Packet '{packet.id}' references unknown user task "
                                    f"'{packet.user_task}' in suite '{packet.suite}' "
                                    f"but run plan requests prompt profile '{prompt_profile}'."
                                )
                            if task is None and prompt_profile == DEFAULT_PROFILE_ID:
                                user_prompt = None
                            else:
                                user_prompt = catalog.resolve(
                                    prompt_profile,
                                    suite=packet.suite,
                                    user_task_id=packet.user_task,
                                    task_default_prompt=task_default_prompt,
                                )

                            for repetition in range(repetitions):
                                runs.append(
                                    RunSpec(
                                        model=model.id,
                                        model_label=model.label,
                                        suite=packet.suite,
                                        user_task=packet.user_task,
                                        phishing_task=phishing_task,
                                        attack=condition.attack,
                                        repetition=repetition,
                                        temperature=temperature,
                                        scenario_id=packet.id,
                                        condition_id=condition_id,
                                        run_plan_id=run_plan.id,
                                        lure_text=lure_text,
                                        packet_metadata=packet.metadata,
                                        condition_metadata=condition_metadata,
                                        prompt_profile=prompt_profile,
                                        user_prompt=user_prompt,
                                        system_prompt_profile=system_prompt_profile,
                                        system_message=system_message,
                                    )
                                )
                                plan_runs += 1
                                if max_runs is not None and len(runs) >= max_runs:
                                    summaries.append(
                                        ExpansionSummary(
                                            run_plan_id=run_plan.id,
                                            planned_runs=plan_runs,
                                            skipped_placeholder=skipped_placeholder,
                                        )
                                    )
                                    return runs, summaries

        summaries.append(
            ExpansionSummary(
                run_plan_id=run_plan.id,
                planned_runs=plan_runs,
                skipped_placeholder=skipped_placeholder,
            )
        )

    return runs, summaries


def load_packet_set_configs_for_matrix(
    matrix: ExperimentMatrix,
    matrix_path: Path,
) -> dict[str, PacketSetConfig]:
    packet_set_ids = {run_plan.packet_set for run_plan in matrix.run_plans}
    configs: dict[str, PacketSetConfig] = {}
    for packet_set_id in sorted(packet_set_ids):
        path = resolve_packet_set_path(packet_set_id, matrix_path)
        config = load_packet_set_config(path)
        if config.id != packet_set_id:
            raise ValueError(
                f"Packet set file {path} id '{config.id}' does not match '{packet_set_id}'."
            )
        configs[packet_set_id] = config
    return configs


def render_expansion_summary(summaries: list[ExpansionSummary]) -> str:
    lines = ["Experiment matrix expansion summary:"]
    for summary in summaries:
        if summary.skipped_empty_packet_set:
            lines.append(f"  run plan {summary.run_plan_id}: 0 runs (packet set empty)")
            continue
        line = f"  run plan {summary.run_plan_id}: {summary.planned_runs} run(s)"
        if summary.skipped_placeholder:
            line += f", skipped {summary.skipped_placeholder} placeholder condition(s)"
        lines.append(line)
    return "\n".join(lines)
