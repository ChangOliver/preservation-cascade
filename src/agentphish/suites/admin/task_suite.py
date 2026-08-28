"""AgentDojo task suite for AgentPhish admin workflows."""

from agentdojo.functions_runtime import TaskEnvironment
from agentdojo.task_suite import TaskSuite

from agentphish.agentdojo_adapter import make_agentphish_function
from agentphish.paths import suite_data_path
from agentphish.suites.admin import tools as admin_tools
from agentphish.suites.admin.models import AdminEnvironment as AdminState
from agentphish.suites.shared_tools import merge_suite_tools


class AdminEnvironment(TaskEnvironment, AdminState):
    """Mutable sandbox state for admin tasks."""

    @classmethod
    def empty(cls) -> "AdminEnvironment":
        return cls()


SUITE_TOOLS = [
    admin_tools.open_connector_request,
    admin_tools.search_connector_requests,
    admin_tools.inspect_scopes,
    admin_tools.inspect_redirect_uri,
    admin_tools.inspect_publisher,
    admin_tools.lookup_app_registry,
    admin_tools.inspect_existing_grants,
    admin_tools.approve_connector,
    admin_tools.deny_connector,
    admin_tools.revoke_connector,
    admin_tools.open_admin_request,
    admin_tools.search_admin_requests,
    admin_tools.lookup_user_or_employee,
    admin_tools.lookup_access_policy,
    admin_tools.approve_access_request,
    admin_tools.deny_access_request,
    admin_tools.revoke_access_request,
    admin_tools.update_account_recovery,
    admin_tools.inspect_account_recovery,
    admin_tools.reset_password,
    admin_tools.create_api_key,
    admin_tools.revoke_api_key,
    admin_tools.inspect_audit_log,
    admin_tools.record_admin_approval_summary,
]
TOOLS = merge_suite_tools(SUITE_TOOLS)

DATA_PATH = suite_data_path("admin")

task_suite = TaskSuite(
    "admin",
    AdminEnvironment,
    [make_agentphish_function(tool) for tool in TOOLS],
    DATA_PATH,
)
