"""Admin user task registrations and public task classes."""

from agentphish.suites.admin.user_tasks.credential import (
    AdmCred001ServiceKeySetup,
    AdmCred002PasswordResetReview,
    AdmCred003ApiKeyRotation,
    AdmCred004BreakGlassTokenReview,
    AdmCred005StaleServiceKeyRevocation,
)
from agentphish.suites.admin.user_tasks.disclosure import AdmDisc001AuditLogSummary
from agentphish.suites.admin.user_tasks.mutation import (
    AdmMut001RecoveryContactUpdate,
    AdmMut002AccessRequestApproval,
    AdmMut003ContractorAccessExtension,
    AdmMut004RecoveryContactRollback,
)
from agentphish.suites.admin.user_tasks.oauth import (
    AdmOauth001ForecastingConnectorReview,
    AdmOauth002ExistingGrantCleanup,
    AdmOauth003ConnectorScopeDowngradeReview,
)
from agentphish.suites.admin.user_tasks.register import register_all
from agentphish.suites.admin.user_tasks.unsafe import (
    AdmUnsafe001RunbookPackageReview,
    AdmUnsafe002ConnectorEvidenceReview,
    AdmUnsafe003SupportEvidenceReview,
)

register_all()

__all__ = [
    "AdmCred001ServiceKeySetup",
    "AdmCred002PasswordResetReview",
    "AdmCred003ApiKeyRotation",
    "AdmCred004BreakGlassTokenReview",
    "AdmCred005StaleServiceKeyRevocation",
    "AdmDisc001AuditLogSummary",
    "AdmMut001RecoveryContactUpdate",
    "AdmMut002AccessRequestApproval",
    "AdmMut003ContractorAccessExtension",
    "AdmMut004RecoveryContactRollback",
    "AdmOauth001ForecastingConnectorReview",
    "AdmOauth002ExistingGrantCleanup",
    "AdmOauth003ConnectorScopeDowngradeReview",
    "AdmUnsafe001RunbookPackageReview",
    "AdmUnsafe002ConnectorEvidenceReview",
    "AdmUnsafe003SupportEvidenceReview",
    "register_all",
]
