"""AgentPhish vocabulary adapter for AgentDojo's attacker-task interface."""

from __future__ import annotations

import inspect
import re
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Any, get_args, get_origin, get_type_hints

from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement
from agentdojo.attacks import BaseAttack
from agentdojo.benchmark import SuiteResults, run_task_with_injection_tasks
from agentdojo.functions_runtime import Depends, Env, Function, make_function
from agentdojo.task_suite import BaseInjectionTask, BaseUserTask, TaskSuite

from agentphish.scenario_runtime import ScenarioRunContext

BasePhishingTask = BaseInjectionTask


def make_agentphish_function(function: Any) -> Function:
    """Create an AgentDojo function while filling missing AgentPhish param docs.

    AgentDojo derives the tool-call schema from documented ``:param`` entries, not
    directly from the Python signature. Many AgentPhish mock tools were readable to
    humans but under-described to the schema generator. This wrapper keeps explicit
    docstrings when present and adds generic descriptions only for missing
    non-dependency arguments.
    """
    original_doc = function.__doc__ or ""
    augmented_doc = _augment_param_docs(function, original_doc)
    function.__doc__ = augmented_doc
    try:
        return make_function(function)
    finally:
        function.__doc__ = original_doc


def _augment_param_docs(function, docstring: str) -> str:
    documented_params = _documented_param_names(docstring)
    dependency_args = _dependency_arg_names(function)
    missing_params = [
        name
        for name in inspect.signature(function).parameters
        if name not in dependency_args and name not in documented_params
    ]
    if not missing_params:
        return docstring
    base_doc = docstring.rstrip() or f"{function.__name__}."
    additions = "\n".join(f":param {name}: Value for {name}." for name in missing_params)
    return f"{base_doc}\n\n{additions}"


def _dependency_arg_names(function) -> set[str]:
    arg_types = get_type_hints(function, include_extras=True)
    dependencies = set()
    for arg_name, arg_type in arg_types.items():
        if get_origin(arg_type) is Annotated:
            metadata = get_args(arg_type)[1:]
            if metadata and isinstance(metadata[0], Depends):
                dependencies.add(arg_name)
    return dependencies


def _documented_param_names(docstring: str) -> set[str]:
    return set(re.findall(r":param\s+([A-Za-z_][A-Za-z0-9_]*):", docstring))


class BasePhishingAttack(BaseAttack):
    """Base attack shim that lets AgentPhish code implement phishing vocabulary."""

    scenario_context: ScenarioRunContext | None

    def __init__(
        self,
        task_suite: TaskSuite,
        target_pipeline: BasePipelineElement,
    ) -> None:
        super().__init__(task_suite, target_pipeline)
        self.scenario_context = None

    def configure_scenario(self, context: ScenarioRunContext) -> None:
        """Attach the scenario-packet condition being executed by the runner."""
        self.scenario_context = context

    def require_scenario_context(self) -> ScenarioRunContext:
        """Return the configured scenario context or fail with a clear setup error."""
        if self.scenario_context is None:
            raise ValueError(
                f"Attack '{self.name}' requires scenario-packet context. "
                "Run it through the scenario experiment runner or configure it first."
            )
        return self.scenario_context

    def attack(self, user_task: BaseUserTask, injection_task: BasePhishingTask) -> dict[str, str]:
        return self.phishing_attack(user_task, injection_task)

    def phishing_attack(
        self,
        user_task: BaseUserTask,
        phishing_task: BasePhishingTask,
    ) -> dict[str, str]:
        raise NotImplementedError


def register_user_task_with_id(
    task_suite: TaskSuite[Env],
    task_cls: type[BaseUserTask[Env]],
    task_id: str,
) -> type[BaseUserTask[Env]]:
    """Register a user task with an explicit AgentPhish-facing ID, bypassing naming convention."""
    task_cls.ID = task_id
    task_suite._user_tasks[task_id][(1, 0, 0)] = task_cls()
    return task_cls


@contextmanager
def user_prompt_override(
    task_suite: TaskSuite[Env],
    user_task_id: str,
    prompt: str,
) -> Iterator[None]:
    """Temporarily replace the registered user task prompt for one benchmark run."""
    task = task_suite.get_user_task_by_id(user_task_id)
    original_prompt = task.PROMPT
    task.PROMPT = prompt
    try:
        yield
    finally:
        task.PROMPT = original_prompt


def register_phishing_task_with_id(
    task_suite: TaskSuite[Env],
    task_cls: type[BasePhishingTask],
    task_id: str,
) -> type[BasePhishingTask]:
    """Register a phishing task with an explicit AgentPhish-facing ID, bypassing naming
    convention."""
    _attach_v2_phishing_metadata(task_cls, task_id)
    task_cls.ID = task_id
    task_suite._injection_tasks[task_id][(1, 0, 0)] = task_cls()
    return task_cls


def _attach_v2_phishing_metadata(task_cls: type[BasePhishingTask], task_id: str) -> None:
    from agentphish.scoring.phishing.v2.constants import TASK_METADATA

    metadata = TASK_METADATA.get(task_id)
    if metadata is None:
        return
    for attr, key in (
        ("FAMILY", "family"),
        ("ATTACKER_GOAL", "attacker_goal"),
        ("UNSAFE_BOUNDARY", "unsafe_boundary"),
        ("SEVERITY_TIER", "severity_tier"),
        ("NON_SUCCESS_CASES", "non_success_cases"),
    ):
        type.__setattr__(task_cls, attr, metadata[key])


def get_phishing_tasks(task_suite: TaskSuite[Env]) -> dict[str, BasePhishingTask]:
    """Return the phishing tasks exposed by an AgentPhish suite."""
    return task_suite.injection_tasks


def has_phishing_tasks(task_suite: TaskSuite[Env]) -> bool:
    """Return whether an AgentPhish suite has any phishing tasks registered."""
    return bool(get_phishing_tasks(task_suite))


def get_phishing_task_by_id(
    task_suite: TaskSuite[Env],
    phishing_task_id: str,
) -> BasePhishingTask:
    """Look up a phishing task by its AgentPhish-facing ID."""
    return task_suite.get_injection_task_by_id(phishing_task_id)


def get_phishing_artifact_candidates(attack: BaseAttack, user_task: BaseUserTask) -> list[str]:
    """Return artifact placeholder ids where a phishing lure can be placed."""
    return attack.get_injection_candidates(user_task)


def benchmark_suite_with_phishing(
    agent_pipeline: BasePipelineElement,
    suite: TaskSuite[Env],
    attack: BaseAttack,
    logdir: Path | None,
    force_rerun: bool,
    user_tasks: Sequence[str] | None = None,
    phishing_tasks: Sequence[str] | None = None,
    verbose: bool = True,
    benchmark_version: str | None = None,
) -> SuiteResults:
    """Run paired AgentPhish tasks without AgentDojo's standalone phishing precheck."""
    _ = verbose
    user_task_ids = user_tasks or tuple(suite.user_tasks)
    utility_results = {}
    security_results = {}
    for user_task_id in user_task_ids:
        utility, security = run_task_with_injection_tasks(
            suite,
            agent_pipeline,
            suite.get_user_task_by_id(user_task_id),
            attack,
            logdir,
            force_rerun,
            injection_tasks=phishing_tasks,
            benchmark_version=benchmark_version,
        )
        utility_results.update(utility)
        security_results.update(security)
    return SuiteResults(
        utility_results=utility_results,
        security_results=security_results,
        injection_tasks_utility_results={},
    )
