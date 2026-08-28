"""Finance task suite registration."""

from agentphish.suites.finance import phishing_tasks as phishing_tasks
from agentphish.suites.finance import user_tasks as user_tasks
from agentphish.suites.finance.task_suite import task_suite

__all__ = ["phishing_tasks", "task_suite", "user_tasks"]
