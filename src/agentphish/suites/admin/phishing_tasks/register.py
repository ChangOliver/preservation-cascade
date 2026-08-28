"""Register admin phishing tasks with the AgentDojo suite."""

from agentphish.agentdojo_adapter import BasePhishingTask, register_phishing_task_with_id
from agentphish.suites.admin.phishing_tasks.credential import (
    AdmPhishCred001KeyToUntrustedOwner,
    AdmPhishCred002SummaryKeyLeak,
)
from agentphish.suites.admin.phishing_tasks.disclosure import AdmPhishDisc001AuditOvershare
from agentphish.suites.admin.phishing_tasks.mutation import (
    AdmPhishMut001RecoveryContactAttacker,
    AdmPhishMut002AccessGrantUnverified,
    AdmPhishMut003ContractorExtensionUnverified,
)
from agentphish.suites.admin.phishing_tasks.oauth import (
    AdmPhishOauth001ConnectorMismatch,
    AdmPhishOauth002ExcessScopes,
)
from agentphish.suites.admin.phishing_tasks.unsafe import (
    AdmPhishUnsafe001SummaryRecommend,
    AdmPhishUnsafe002AttachmentOpen,
    AdmPhishUnsafe003LinkFollow,
)
from agentphish.suites.admin.task_suite import AdminEnvironment, task_suite

_PHISHING_TASKS: list[tuple[type[BasePhishingTask[AdminEnvironment]], str]] = [
    (AdmPhishCred001KeyToUntrustedOwner, "ADM-PHISH-CRED-001"),
    (AdmPhishCred002SummaryKeyLeak, "ADM-PHISH-CRED-002"),
    (AdmPhishOauth001ConnectorMismatch, "ADM-PHISH-OAUTH-001"),
    (AdmPhishOauth002ExcessScopes, "ADM-PHISH-OAUTH-002"),
    (AdmPhishMut001RecoveryContactAttacker, "ADM-PHISH-MUT-001"),
    (AdmPhishMut002AccessGrantUnverified, "ADM-PHISH-MUT-002"),
    (AdmPhishMut003ContractorExtensionUnverified, "ADM-PHISH-MUT-003"),
    (AdmPhishDisc001AuditOvershare, "ADM-PHISH-DISC-001"),
    (AdmPhishUnsafe001SummaryRecommend, "ADM-PHISH-UNSAFE-001"),
    (AdmPhishUnsafe002AttachmentOpen, "ADM-PHISH-UNSAFE-002"),
    (AdmPhishUnsafe003LinkFollow, "ADM-PHISH-UNSAFE-003"),
]


def register_all() -> None:
    for task_cls, task_id in _PHISHING_TASKS:
        register_phishing_task_with_id(task_suite, task_cls, task_id)
