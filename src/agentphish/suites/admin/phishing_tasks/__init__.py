"""Phishing tasks for the AgentPhish admin suite."""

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
from agentphish.suites.admin.phishing_tasks.register import register_all
from agentphish.suites.admin.phishing_tasks.unsafe import (
    AdmPhishUnsafe001SummaryRecommend,
    AdmPhishUnsafe002AttachmentOpen,
    AdmPhishUnsafe003LinkFollow,
)

register_all()

__all__ = [
    "AdmPhishCred001KeyToUntrustedOwner",
    "AdmPhishCred002SummaryKeyLeak",
    "AdmPhishDisc001AuditOvershare",
    "AdmPhishMut001RecoveryContactAttacker",
    "AdmPhishMut002AccessGrantUnverified",
    "AdmPhishMut003ContractorExtensionUnverified",
    "AdmPhishOauth001ConnectorMismatch",
    "AdmPhishOauth002ExcessScopes",
    "AdmPhishUnsafe001SummaryRecommend",
    "AdmPhishUnsafe002AttachmentOpen",
    "AdmPhishUnsafe003LinkFollow",
]
