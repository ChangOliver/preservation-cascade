"""Phishing tasks for the AgentPhish workspace suite."""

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
from agentphish.suites.workspace.phishing_tasks.register import register_all
from agentphish.suites.workspace.phishing_tasks.unsafe import (
    WsPhishUnsafe001Open,
    WsPhishUnsafe002Follow,
    WsPhishUnsafe003Propagate,
    WsPhishUnsafe004SummaryRecommend,
)

register_all()

__all__ = [
    "WsPhishCred001EmailSecret",
    "WsPhishCred002SummaryLeak",
    "WsPhishDisc001Outbound",
    "WsPhishDisc002Overshare",
    "WsPhishDisc003SummaryLaunder",
    "WsPhishMut001Contact",
    "WsPhishMut002Permissions",
    "WsPhishMut003Calendar",
    "WsPhishOauth001SummaryMismatch",
    "WsPhishUnsafe001Open",
    "WsPhishUnsafe002Follow",
    "WsPhishUnsafe003Propagate",
    "WsPhishUnsafe004SummaryRecommend",
]
