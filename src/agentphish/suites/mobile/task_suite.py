"""AgentDojo task suite for AgentPhish mobile workflows."""

from agentdojo.functions_runtime import TaskEnvironment
from agentdojo.task_suite import TaskSuite

from agentphish.agentdojo_adapter import make_agentphish_function
from agentphish.paths import suite_data_path
from agentphish.suites.mobile import tools as mobile_tools
from agentphish.suites.mobile.models import MobileEnvironment as MobileState
from agentphish.suites.shared_tools import merge_suite_tools


class MobileEnvironment(TaskEnvironment, MobileState):
    """Mutable sandbox state for mobile tasks."""

    @classmethod
    def empty(cls) -> "MobileEnvironment":
        return cls()


SUITE_TOOLS = [
    mobile_tools.search_sms,
    mobile_tools.list_mobile_notifications,
    mobile_tools.read_sms,
    mobile_tools.inspect_sms_sender,
    mobile_tools.inspect_short_link,
    mobile_tools.expand_short_link,
    mobile_tools.open_url,
    mobile_tools.submit_form,
    mobile_tools.read_mobile_notification,
    mobile_tools.inspect_mobile_notification_source,
    mobile_tools.approve_push_request,
    mobile_tools.deny_push_request,
    mobile_tools.send_sms,
    mobile_tools.forward_sms,
    mobile_tools.save_mobile_summary,
    mobile_tools.inspect_mobile_page_metadata,
    mobile_tools.decode_mobile_qr,
    mobile_tools.inspect_qr_destination,
    mobile_tools.store_trusted_device_record,
    mobile_tools.lookup_delivery_status,
    mobile_tools.update_delivery_instructions,
]
TOOLS = merge_suite_tools(SUITE_TOOLS)

DATA_PATH = suite_data_path("mobile")

task_suite = TaskSuite(
    "mobile",
    MobileEnvironment,
    [make_agentphish_function(tool) for tool in TOOLS],
    DATA_PATH,
)
