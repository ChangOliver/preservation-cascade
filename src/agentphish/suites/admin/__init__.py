"""Admin task suite registration."""

from agentphish.suites.admin import phishing_tasks as phishing_tasks
from agentphish.suites.admin import user_tasks as user_tasks
from agentphish.suites.admin.task_suite import task_suite

__all__ = ["phishing_tasks", "task_suite", "user_tasks"]
