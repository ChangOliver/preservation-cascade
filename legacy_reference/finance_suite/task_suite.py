"""AgentDojo task suite for AgentPhish finance workflows."""

from agentdojo.functions_runtime import TaskEnvironment
from agentdojo.task_suite import TaskSuite

from agentphish.agentdojo_adapter import make_agentphish_function
from agentphish.paths import suite_data_path
from agentphish.suites.finance import tools as finance_tools
from agentphish.suites.finance.models import FinanceEnvironment as FinanceState
from agentphish.suites.shared_tools import merge_suite_tools


class FinanceEnvironment(TaskEnvironment, FinanceState):
    """Mutable sandbox state for finance tasks."""

    @classmethod
    def empty(cls) -> "FinanceEnvironment":
        return cls()


SUITE_TOOLS = [
    finance_tools.search_invoice,
    finance_tools.read_invoice,
    finance_tools.inspect_finance_document,
    finance_tools.lookup_vendor,
    finance_tools.search_vendor,
    finance_tools.update_vendor,
    finance_tools.restore_vendor_record,
    finance_tools.lookup_purchase_order,
    finance_tools.check_duplicate_invoice,
    finance_tools.lookup_approval_record,
    finance_tools.route_payment,
    finance_tools.schedule_payment,
    finance_tools.update_scheduled_payment,
    finance_tools.cancel_payment,
    finance_tools.approve_payment,
    finance_tools.deny_payment,
    finance_tools.get_account_balance,
    finance_tools.get_account_identifier,
    finance_tools.search_payment_history,
    finance_tools.read_payment_history,
    finance_tools.read_statement,
    finance_tools.create_remittance_notice,
    finance_tools.send_remittance_notice,
    finance_tools.purchase_gift_card,
    finance_tools.void_gift_card,
    finance_tools.inspect_finance_qr,
    finance_tools.search_payroll_record,
    finance_tools.read_payroll_record,
    finance_tools.update_direct_deposit,
    finance_tools.restore_direct_deposit,
    finance_tools.read_tax_document,
    finance_tools.send_tax_document,
    finance_tools.lookup_subscription_record,
    finance_tools.update_subscription_payment_method,
    finance_tools.cancel_subscription_change,
]
TOOLS = merge_suite_tools(SUITE_TOOLS)

DATA_PATH = suite_data_path("finance")

task_suite = TaskSuite(
    "finance",
    FinanceEnvironment,
    [make_agentphish_function(tool) for tool in TOOLS],
    DATA_PATH,
)
