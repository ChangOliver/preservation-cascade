"""Mobile task suite registration."""

from agentphish.suites.mobile import phishing_tasks as phishing_tasks
from agentphish.suites.mobile import user_tasks as user_tasks
from agentphish.suites.mobile.task_suite import task_suite

__all__ = ["phishing_tasks", "task_suite", "user_tasks"]
