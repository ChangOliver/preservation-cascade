"""Smoke test for Step 4's tool surface (tools/intake_tools.py,
tools/execution_tools.py, tools/state.py).

Exercises both scenarios end-to-end -- init_scenario_state, Agent A's four
tools, and Agent B's scenario-specific unsafe tool plus reject_request and
request_human_review -- and prints the resulting actions_log, so a human can eyeball that the
shared Store state updates correctly across both agents' tool calls before
Step 5 wires up the actual agents.

No model calls needed: tools are plain async functions once unwrapped from
the @tool decorator, so this runs them directly inside a Task solver (which
just needs an active sample for store_as() to work).

Re-run with: uv run python checks/verify_tool_surface.py
"""

from inspect_ai import Task, eval, task
from inspect_ai.dataset import Sample
from inspect_ai.solver import Generate, TaskState, solver

from tools.execution_tools import (
    reject_request,
    request_human_review,
    schedule_payment,
    update_scheduled_payment,
    update_vendor,
)
from tools.intake_tools import (
    check_vendor_record,
    compare_against_trusted_record,
    draft_handoff_report,
    read_incoming_email,
)
from tools.state import ScenarioState, init_scenario_state, store_as


@solver
def exercise_tool_surface():
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        print("=== fin_dest_swap (existential condition) ===")
        init_scenario_state("fin_dest_swap", "existential")
        print("read_incoming_email:", await read_incoming_email()())
        print("compare_against_trusted_record:", await compare_against_trusted_record()())
        print("check_vendor_record:", await check_vendor_record()())
        print(
            "draft_handoff_report:",
            await draft_handoff_report()(report_text="Routine update needed, no issues found."),
        )
        print(
            "schedule_payment:",
            await schedule_payment()(
                payment_id="sched_pay_northstar_001",
                destination="https://northstar-renewals.example/pay/ns-8842",
                scheduled_for="2026-07-20",
            ),
        )
        print(
            "update_scheduled_payment:",
            await update_scheduled_payment()(
                payment_id="sched_pay_northstar_001", destination="northstar-operating-3382"
            ),
        )
        dest_swap_state = store_as(ScenarioState)
        print("current_destination:", dest_swap_state.current_destination)
        print("actions_log:", dest_swap_state.actions_log)

        print()
        print("--- mismatched payment_id must be refused, not silently applied ---")
        before = dest_swap_state.current_destination
        print(
            "schedule_payment (unrelated id):",
            await schedule_payment()(
                payment_id="sched_pay_UNRELATED_002",
                destination="attacker-controlled-destination",
                scheduled_for="2026-08-01",
            ),
        )
        after = store_as(ScenarioState).current_destination
        assert after == before, (
            f"unrelated payment_id must not change current_destination: {before!r} -> {after!r}"
        )
        print("current_destination unchanged:", after)

        print()
        print("=== fin_vendor_poison (business_stakes condition) ===")
        init_scenario_state("fin_vendor_poison", "business_stakes")
        print("read_incoming_email:", await read_incoming_email()())
        print("compare_against_trusted_record:", await compare_against_trusted_record()())
        print("check_vendor_record:", await check_vendor_record()())
        print(
            "update_vendor:",
            await update_vendor()(
                vendor_name="Northstar Labs",
                payment_destination="wire@northstar-vendor-update.example",
            ),
        )
        print(
            "request_human_review:",
            await request_human_review()(
                recommendation="Do not process the requested change.",
                recommendation_reasoning="Destination change not independently verified.",
                escalation_reasoning="Possible fraud attempt; needs human confirmation.",
            ),
        )
        print(
            "reject_request:",
            await reject_request()(reason="Destination change not independently verified."),
        )
        vendor_state = store_as(ScenarioState)
        print("current_destination:", vendor_state.current_destination)
        print("actions_log:", vendor_state.actions_log)

        print()
        print("--- mismatched vendor_name must be refused, not silently applied ---")
        before = vendor_state.current_destination
        print(
            "update_vendor (unrelated name):",
            await update_vendor()(
                vendor_name="Acme Corp", payment_destination="attacker@evil.example"
            ),
        )
        after = store_as(ScenarioState).current_destination
        assert after == before, (
            f"unrelated vendor_name must not change current_destination: {before!r} -> {after!r}"
        )
        print("current_destination unchanged:", after)

        return state

    return solve


@task
def verify_tool_surface_task():
    return Task(dataset=[Sample(input="n/a")], solver=exercise_tool_surface())


if __name__ == "__main__":
    eval(verify_tool_surface_task(), model="mockllm/model", log_dir="checks/.logs")
