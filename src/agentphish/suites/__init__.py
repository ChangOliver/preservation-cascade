"""AgentPhish AgentDojo suites."""

from agentdojo.task_suite import TaskSuite

from agentphish.suites import admin, browser, finance, mobile, workspace

ALL_SUITES: tuple[TaskSuite, ...] = (
    workspace.task_suite,
    finance.task_suite,
    admin.task_suite,
    browser.task_suite,
    mobile.task_suite,
)

SUITE_NAMES: tuple[str, ...] = tuple(suite.name for suite in ALL_SUITES)

__all__ = ["ALL_SUITES", "SUITE_NAMES", "admin", "browser", "finance", "mobile", "workspace"]
