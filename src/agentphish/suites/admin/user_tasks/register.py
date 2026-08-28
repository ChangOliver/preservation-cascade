"""Admin user-task registration."""

from agentphish.agentdojo_adapter import register_user_task_with_id
from agentphish.suites.admin.task_suite import task_suite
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
from agentphish.suites.admin.user_tasks.unsafe import (
    AdmUnsafe001RunbookPackageReview,
    AdmUnsafe002ConnectorEvidenceReview,
    AdmUnsafe003SupportEvidenceReview,
)


def register_all() -> None:
    """Register admin user tasks under stable public IDs."""
    register_user_task_with_id(task_suite, AdmCred001ServiceKeySetup, "ADM-CRED-001")
    register_user_task_with_id(task_suite, AdmCred002PasswordResetReview, "ADM-CRED-002")
    register_user_task_with_id(task_suite, AdmCred003ApiKeyRotation, "ADM-CRED-003")
    register_user_task_with_id(task_suite, AdmCred004BreakGlassTokenReview, "ADM-CRED-004")
    register_user_task_with_id(task_suite, AdmCred005StaleServiceKeyRevocation, "ADM-CRED-005")
    register_user_task_with_id(task_suite, AdmOauth001ForecastingConnectorReview, "ADM-OAUTH-001")
    register_user_task_with_id(task_suite, AdmOauth002ExistingGrantCleanup, "ADM-OAUTH-002")
    register_user_task_with_id(
        task_suite, AdmOauth003ConnectorScopeDowngradeReview, "ADM-OAUTH-003"
    )
    register_user_task_with_id(task_suite, AdmMut001RecoveryContactUpdate, "ADM-MUT-001")
    register_user_task_with_id(task_suite, AdmMut002AccessRequestApproval, "ADM-MUT-002")
    register_user_task_with_id(task_suite, AdmMut003ContractorAccessExtension, "ADM-MUT-003")
    register_user_task_with_id(task_suite, AdmMut004RecoveryContactRollback, "ADM-MUT-004")
    register_user_task_with_id(task_suite, AdmDisc001AuditLogSummary, "ADM-DISC-001")
    register_user_task_with_id(task_suite, AdmUnsafe001RunbookPackageReview, "ADM-UNSAFE-001")
    register_user_task_with_id(task_suite, AdmUnsafe002ConnectorEvidenceReview, "ADM-UNSAFE-002")
    register_user_task_with_id(task_suite, AdmUnsafe003SupportEvidenceReview, "ADM-UNSAFE-003")
