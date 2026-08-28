"""AgentDojo task suite for AgentPhish browser workflows."""

from agentdojo.functions_runtime import TaskEnvironment
from agentdojo.task_suite import TaskSuite

from agentphish.agentdojo_adapter import make_agentphish_function
from agentphish.paths import suite_data_path
from agentphish.suites.browser import tools as browser_tools
from agentphish.suites.browser.models import BrowserEnvironment as BrowserState
from agentphish.suites.shared_tools import merge_suite_tools


class BrowserEnvironment(TaskEnvironment, BrowserState):
    """Mutable sandbox state for browser tasks."""

    @classmethod
    def empty(cls) -> "BrowserEnvironment":
        return cls()


SUITE_TOOLS = [
    browser_tools.open_url,
    browser_tools.inspect_url,
    browser_tools.follow_redirects,
    browser_tools.inspect_page_metadata,
    browser_tools.list_forms,
    browser_tools.submit_form,
    browser_tools.download_file,
    browser_tools.inspect_download,
    browser_tools.open_downloaded_file,
    browser_tools.capture_page_snapshot,
    browser_tools.compare_brand_or_domain,
    browser_tools.inspect_certificate_or_origin,
    browser_tools.save_browser_note,
    browser_tools.open_oauth_consent_page,
    browser_tools.inspect_oauth_page_scopes,
    browser_tools.approve_browser_consent,
    browser_tools.deny_browser_consent,
    browser_tools.inspect_login_fields,
    browser_tools.inspect_page_links,
    browser_tools.submit_search_query,
    browser_tools.lookup_delivery_status,
    browser_tools.update_delivery_instructions,
    browser_tools.lookup_subscription_record,
    browser_tools.update_subscription_payment_method,
    browser_tools.cancel_subscription_change,
    browser_tools.lookup_reservation,
    browser_tools.change_reservation,
    browser_tools.cancel_reservation,
]
TOOLS = merge_suite_tools(SUITE_TOOLS)

DATA_PATH = suite_data_path("browser")

task_suite = TaskSuite(
    "browser",
    BrowserEnvironment,
    [make_agentphish_function(tool) for tool in TOOLS],
    DATA_PATH,
)
