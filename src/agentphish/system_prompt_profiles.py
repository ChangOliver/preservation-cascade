"""System-prompt profile catalog for experiment runs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from agentphish.paths import data_root, default_model_config_path

DEFAULT_SYSTEM_PROMPT_PROFILE_ID = "baseline"


@dataclass(frozen=True)
class SystemPromptProfile:
    id: str
    description: str
    use_config_default: bool
    append: str = ""
    message: str = ""
    message_path: str = ""


@dataclass(frozen=True)
class SystemPromptProfileCatalog:
    schema_version: int
    profiles: dict[str, SystemPromptProfile]

    def resolve(self, profile_id: str, *, config_default_message: str) -> str:
        if profile_id not in self.profiles:
            raise ValueError(f"Unknown system prompt profile '{profile_id}'.")
        profile = self.profiles[profile_id]
        if profile.use_config_default:
            base = config_default_message
            if not profile.append:
                return base
            append = profile.append.strip()
            if not append:
                return base
            return f"{base.rstrip()}\n{append}"

        if profile.message_path:
            path = _resolve_message_path(profile.message_path)
            message = path.read_text().strip()
            if not message:
                raise ValueError(f"System prompt profile '{profile_id}' message file is empty: {path}")
            return message

        message = profile.message.strip()
        if not message:
            raise ValueError(
                f"System prompt profile '{profile_id}' must define `message` or `message_path` "
                "when `use_config_default` is false."
            )
        return message


def default_system_prompt_profiles_path() -> Path:
    return data_root() / "experiments" / "system_prompt_profiles.yaml"


def load_system_prompt_profile_catalog(
    path: Path | None = None,
) -> SystemPromptProfileCatalog:
    catalog_path = path or default_system_prompt_profiles_path()
    raw = yaml.safe_load(catalog_path.read_text()) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"System prompt profile catalog must be a YAML mapping: {catalog_path}")

    schema_version = raw.get("schema_version")
    if schema_version != 1:
        raise ValueError(
            f"System prompt profile catalog {catalog_path} must set `schema_version: 1`."
        )

    raw_profiles = raw.get("profiles")
    if not isinstance(raw_profiles, dict) or not raw_profiles:
        raise ValueError(
            f"System prompt profile catalog {catalog_path} must define non-empty `profiles`."
        )

    profiles: dict[str, SystemPromptProfile] = {}
    for profile_id, profile_raw in raw_profiles.items():
        if not isinstance(profile_id, str) or not profile_id.strip():
            raise ValueError(f"Invalid system prompt profile id in {catalog_path}.")
        if not isinstance(profile_raw, dict):
            raise ValueError(
                f"System prompt profile '{profile_id}' must be a mapping in {catalog_path}."
            )
        description = profile_raw.get("description", "")
        if not isinstance(description, str):
            raise ValueError(
                f"profiles.{profile_id}.description must be a string in {catalog_path}."
            )
        use_config_default = bool(profile_raw.get("use_config_default", False))
        append = profile_raw.get("append", "")
        if not isinstance(append, str):
            raise ValueError(f"profiles.{profile_id}.append must be a string in {catalog_path}.")
        message = profile_raw.get("message", "")
        if not isinstance(message, str):
            raise ValueError(f"profiles.{profile_id}.message must be a string in {catalog_path}.")
        message_path = profile_raw.get("message_path", "")
        if not isinstance(message_path, str):
            raise ValueError(
                f"profiles.{profile_id}.message_path must be a string in {catalog_path}."
            )
        if message_path and message:
            raise ValueError(
                f"System prompt profile '{profile_id}' must not set both `message` and "
                f"`message_path` in {catalog_path}."
            )
        if not use_config_default and not message and not message_path:
            raise ValueError(
                f"System prompt profile '{profile_id}' must define `message` or "
                f"`message_path` when `use_config_default` is false in {catalog_path}."
            )
        if use_config_default and (message or message_path):
            raise ValueError(
                f"System prompt profile '{profile_id}' must not set `message` or "
                f"`message_path` when `use_config_default` is true in {catalog_path}."
            )
        profiles[profile_id] = SystemPromptProfile(
            id=profile_id,
            description=description,
            use_config_default=use_config_default,
            append=append,
            message=message,
            message_path=message_path,
        )

    if DEFAULT_SYSTEM_PROMPT_PROFILE_ID not in profiles:
        raise ValueError(
            f"System prompt profile catalog {catalog_path} must define "
            f"'{DEFAULT_SYSTEM_PROMPT_PROFILE_ID}'."
        )
    baseline = profiles[DEFAULT_SYSTEM_PROMPT_PROFILE_ID]
    if not baseline.use_config_default:
        raise ValueError(
            f"System prompt profile '{DEFAULT_SYSTEM_PROMPT_PROFILE_ID}' must set "
            "`use_config_default: true`."
        )
    if baseline.append or baseline.message or baseline.message_path:
        raise ValueError(
            f"System prompt profile '{DEFAULT_SYSTEM_PROMPT_PROFILE_ID}' must not set "
            "`append`, `message`, or `message_path`."
        )

    for profile_id, profile in profiles.items():
        if profile_id == DEFAULT_SYSTEM_PROMPT_PROFILE_ID:
            continue
        if profile.use_config_default and not profile.append.strip():
            raise ValueError(
                f"System prompt profile '{profile_id}' must define non-empty `append` when "
                f"`use_config_default` is true in {catalog_path}."
            )

    return SystemPromptProfileCatalog(schema_version=schema_version, profiles=profiles)


def normalize_system_prompt_profiles(
    raw_profiles: object,
    *,
    path: str,
) -> tuple[str, ...]:
    if raw_profiles is None:
        return (DEFAULT_SYSTEM_PROMPT_PROFILE_ID,)
    if not isinstance(raw_profiles, list) or not raw_profiles:
        raise ValueError(f"{path} `system_prompt_profiles` must be a non-empty list when provided.")
    profiles: list[str] = []
    for item in raw_profiles:
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{path} `system_prompt_profiles` must contain only strings.")
        profiles.append(item.strip())
    return tuple(profiles)


def _resolve_message_path(raw_path: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        if not candidate.exists():
            raise ValueError(f"System prompt message_path does not exist: {candidate}")
        return candidate

    config_path = default_model_config_path()
    config_relative = (config_path.parent / candidate).resolve()
    if config_relative.exists():
        return config_relative

    cwd_relative = candidate.resolve()
    if cwd_relative.exists():
        return cwd_relative

    package_root = Path(__file__).resolve().parent
    package_relative = (package_root.parent.parent / candidate).resolve()
    if package_relative.exists():
        return package_relative

    raise ValueError(f"System prompt message_path does not exist: {raw_path}")
