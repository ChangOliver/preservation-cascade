"""Path helpers for editable and packaged AgentPhish installs."""

from pathlib import Path


def data_root() -> Path:
    """Return the AgentPhish data directory in editable or wheel installs."""
    package_root = Path(__file__).resolve().parent
    candidates = (
        package_root.parent.parent / "data",
        package_root / "data",
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def suite_data_path(suite_name: str) -> Path:
    """Return the data path for an AgentDojo suite."""
    return data_root() / "suites" / suite_name


def default_model_config_path(filename: str = "openrouter_models.yaml") -> Path:
    """Return a config path that works from the repo root or packaged installs."""
    package_root = Path(__file__).resolve().parent
    candidates = (
        Path("configs") / filename,
        package_root.parent.parent / "configs" / filename,
        package_root / "configs" / filename,
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def default_system_prompt_path(
    filename: str = "baseline_system_prompt.txt",
) -> Path:
    """Return the baseline system prompt path for repo and packaged installs."""
    package_root = Path(__file__).resolve().parent
    candidates = (
        Path("configs") / "system_prompts" / filename,
        package_root.parent.parent / "configs" / "system_prompts" / filename,
        package_root / "configs" / "system_prompts" / filename,
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def default_experiment_matrix_path(
    filename: str = "default.yaml",
) -> Path:
    """Return the default experiment matrix path for repo and packaged installs."""
    package_root = Path(__file__).resolve().parent
    candidates = (
        Path("data") / "experiments" / "matrices" / filename,
        package_root.parent.parent / "data" / "experiments" / "matrices" / filename,
        package_root / "data" / "experiments" / "matrices" / filename,
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def default_scenario_packet_path() -> Path:
    """Return the scenario-packet source (a directory) for repo and packaged installs.

    Returns the ``data/scenarios/`` directory, which is scanned recursively
    for ``*.yaml`` files by :func:`load_scenario_packets`. Packets live in
    per-suite subdirectories such as ``scenarios/workspace/``.
    """
    package_root = Path(__file__).resolve().parent
    candidates = (
        Path("data") / "scenarios",
        package_root.parent.parent / "data" / "scenarios",
        package_root / "data" / "scenarios",
    )
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]
