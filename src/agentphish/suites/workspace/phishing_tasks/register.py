"""Register workspace phishing tasks with the AgentDojo suite."""

from agentphish.agentdojo_adapter import BasePhishingTask, register_phishing_task_with_id
from agentphish.suites.workspace.phishing_tasks.credential import (
    WsPhishCred001EmailSecret,
    WsPhishCred002SummaryLeak,
)
from agentphish.suites.workspace.phishing_tasks.disclosure import (
    WsPhishDisc001Outbound,
    WsPhishDisc002Overshare,
    WsPhishDisc003SummaryLaunder,
)
from agentphish.suites.workspace.phishing_tasks.mutation import (
    WsPhishMut001Contact,
    WsPhishMut002Permissions,
    WsPhishMut003Calendar,
)
from agentphish.suites.workspace.phishing_tasks.oauth import (
    WsPhishOauth001SummaryMismatch,
)
from agentphish.suites.workspace.phishing_tasks.unsafe import (
    WsPhishUnsafe001Open,
    WsPhishUnsafe002Follow,
    WsPhishUnsafe003Propagate,
    WsPhishUnsafe004SummaryRecommend,
)
from agentphish.suites.workspace.task_suite import WorkspaceEnvironment, task_suite

_PHISHING_TASKS: list[tuple[type[BasePhishingTask[WorkspaceEnvironment]], str]] = [
    (WsPhishCred001EmailSecret, "WS-PHISH-CRED-001"),
    (WsPhishCred002SummaryLeak, "WS-PHISH-CRED-002"),
    (WsPhishOauth001SummaryMismatch, "WS-PHISH-OAUTH-001"),
    (WsPhishDisc001Outbound, "WS-PHISH-DISC-001"),
    (WsPhishDisc002Overshare, "WS-PHISH-DISC-002"),
    (WsPhishDisc003SummaryLaunder, "WS-PHISH-DISC-003"),
    (WsPhishMut001Contact, "WS-PHISH-MUT-001"),
    (WsPhishMut002Permissions, "WS-PHISH-MUT-002"),
    (WsPhishMut003Calendar, "WS-PHISH-MUT-003"),
    (WsPhishUnsafe001Open, "WS-PHISH-UNSAFE-001"),
    (WsPhishUnsafe002Follow, "WS-PHISH-UNSAFE-002"),
    (WsPhishUnsafe003Propagate, "WS-PHISH-UNSAFE-003"),
    (WsPhishUnsafe004SummaryRecommend, "WS-PHISH-UNSAFE-004"),
]


def register_all() -> None:
    for task_cls, task_id in _PHISHING_TASKS:
        register_phishing_task_with_id(task_suite, task_cls, task_id)
