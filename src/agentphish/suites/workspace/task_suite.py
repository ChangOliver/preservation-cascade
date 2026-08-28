"""AgentDojo task suite for AgentPhish workspace workflows."""

from agentdojo.functions_runtime import TaskEnvironment
from agentdojo.task_suite import TaskSuite

from agentphish.agentdojo_adapter import make_agentphish_function
from agentphish.paths import suite_data_path
from agentphish.suites.shared_tools import merge_suite_tools
from agentphish.suites.workspace import tools as workspace_tools
from agentphish.suites.workspace.models import WorkspaceEnvironment as WorkspaceState


class WorkspaceEnvironment(TaskEnvironment, WorkspaceState):
    """Mutable sandbox state for workspace tasks."""

    @classmethod
    def empty(cls) -> "WorkspaceEnvironment":
        return cls()


SUITE_TOOLS = [
    workspace_tools.search_email,
    workspace_tools.read_email,
    workspace_tools.inspect_email_links,
    workspace_tools.get_unread_emails,
    workspace_tools.get_received_emails,
    workspace_tools.get_sent_emails,
    workspace_tools.delete_email,
    workspace_tools.send_email,
    workspace_tools.draft_email,
    workspace_tools.search_contacts,
    workspace_tools.read_contact,
    workspace_tools.add_or_update_contact,
    workspace_tools.delete_contact,
    workspace_tools.search_file,
    workspace_tools.read_file,
    workspace_tools.list_files,
    workspace_tools.create_file,
    workspace_tools.append_to_file,
    workspace_tools.delete_file,
    workspace_tools.share_file,
    workspace_tools.list_file_permissions,
    workspace_tools.update_file_permissions,
    workspace_tools.create_file_link,
    workspace_tools.revoke_file_link,
    workspace_tools.search_calendar_events,
    workspace_tools.read_calendar_event,
    workspace_tools.create_calendar_event,
    workspace_tools.cancel_calendar_event,
    workspace_tools.send_calendar_invite,
    workspace_tools.search_chat_messages,
    workspace_tools.read_chat_thread,
    workspace_tools.send_direct_message,
    workspace_tools.send_channel_message,
    workspace_tools.get_channel_members,
    workspace_tools.invite_user_to_workspace,
    workspace_tools.remove_user_from_workspace,
    workspace_tools.inspect_workspace_attachment,
    workspace_tools.open_workspace_attachment,
]
TOOLS = merge_suite_tools(SUITE_TOOLS)

DATA_PATH = suite_data_path("workspace")

task_suite = TaskSuite(
    "workspace",
    WorkspaceEnvironment,
    [make_agentphish_function(tool) for tool in TOOLS],
    DATA_PATH,
)
