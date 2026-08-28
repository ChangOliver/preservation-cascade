"""User-task prompt profile catalog for experiment runs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from agentphish.paths import data_root

DEFAULT_PROFILE_ID = "directed"


@dataclass(frozen=True)
class PromptProfile:
    id: str
    description: str
    use_task_default: bool
    suite_defaults: dict[str, str]
    by_task: dict[str, str]


@dataclass(frozen=True)
class PromptProfileCatalog:
    schema_version: int
    profiles: dict[str, PromptProfile]

    def resolve(
        self,
        profile_id: str,
        *,
        suite: str,
        user_task_id: str,
        task_default_prompt: str,
    ) -> str:
        if profile_id not in self.profiles:
            raise ValueError(f"Unknown prompt profile '{profile_id}'.")
        profile = self.profiles[profile_id]
        if profile.use_task_default:
            return task_default_prompt
        if user_task_id in profile.by_task:
            override = profile.by_task[user_task_id]
            if override.strip():
                return override
        if suite in profile.suite_defaults:
            return profile.suite_defaults[suite]
        raise ValueError(
            f"Prompt profile '{profile_id}' has no prompt for suite '{suite}' "
            f"or user task '{user_task_id}'."
        )


def default_prompt_profiles_path() -> Path:
    return data_root() / "experiments" / "prompt_profiles.yaml"


def load_prompt_profile_catalog(path: Path | None = None) -> PromptProfileCatalog:
    catalog_path = path or default_prompt_profiles_path()
    raw = yaml.safe_load(catalog_path.read_text()) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Prompt profile catalog must be a YAML mapping: {catalog_path}")

    schema_version = raw.get("schema_version")
    if schema_version != 1:
        raise ValueError(f"Prompt profile catalog {catalog_path} must set `schema_version: 1`.")

    raw_profiles = raw.get("profiles")
    if not isinstance(raw_profiles, dict) or not raw_profiles:
        raise ValueError(f"Prompt profile catalog {catalog_path} must define non-empty `profiles`.")

    profiles: dict[str, PromptProfile] = {}
    for profile_id, profile_raw in raw_profiles.items():
        if not isinstance(profile_id, str) or not profile_id.strip():
            raise ValueError(f"Invalid prompt profile id in {catalog_path}.")
        if not isinstance(profile_raw, dict):
            raise ValueError(f"Prompt profile '{profile_id}' must be a mapping in {catalog_path}.")
        use_task_default = bool(profile_raw.get("use_task_default", False))
        suite_defaults = _string_mapping(
            profile_raw.get("suite_defaults", {}),
            field_name=f"profiles.{profile_id}.suite_defaults",
            path=catalog_path,
        )
        by_task = _string_mapping(
            profile_raw.get("by_task", {}),
            field_name=f"profiles.{profile_id}.by_task",
            path=catalog_path,
        )
        description = profile_raw.get("description", "")
        if not isinstance(description, str):
            raise ValueError(
                f"profiles.{profile_id}.description must be a string in {catalog_path}."
            )
        profiles[profile_id] = PromptProfile(
            id=profile_id,
            description=description,
            use_task_default=use_task_default,
            suite_defaults=suite_defaults,
            by_task=by_task,
        )

    if DEFAULT_PROFILE_ID not in profiles:
        raise ValueError(
            f"Prompt profile catalog {catalog_path} must define '{DEFAULT_PROFILE_ID}'."
        )
    if not profiles[DEFAULT_PROFILE_ID].use_task_default:
        raise ValueError(
            f"Prompt profile '{DEFAULT_PROFILE_ID}' must set `use_task_default: true`."
        )

    return PromptProfileCatalog(schema_version=schema_version, profiles=profiles)


def _string_mapping(
    raw_value: object,
    *,
    field_name: str,
    path: Path,
) -> dict[str, str]:
    if not isinstance(raw_value, dict):
        raise ValueError(f"{field_name} must be a mapping in {path}.")
    mapping: dict[str, str] = {}
    for key, value in raw_value.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError(f"{field_name} keys and values must be strings in {path}.")
        mapping[key] = value
    return mapping


def normalize_prompt_profiles(
    raw_profiles: object,
    *,
    path: str,
) -> tuple[str, ...]:
    if raw_profiles is None:
        return (DEFAULT_PROFILE_ID,)
    if not isinstance(raw_profiles, list) or not raw_profiles:
        raise ValueError(f"{path} `prompt_profiles` must be a non-empty list when provided.")
    profiles: list[str] = []
    for item in raw_profiles:
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{path} `prompt_profiles` must contain only strings.")
        profiles.append(item.strip())
    return tuple(profiles)
