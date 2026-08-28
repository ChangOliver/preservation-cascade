"""Workspace task suite registration."""

from agentphish.suites.workspace import phishing_tasks as phishing_tasks
from agentphish.suites.workspace import user_tasks as user_tasks
from agentphish.suites.workspace.task_suite import task_suite

__all__ = ["phishing_tasks", "task_suite", "user_tasks"]
