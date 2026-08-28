# Legacy reference (not part of the new harness)

Source material salvaged from the old AgentDojo-based AgentPhish benchmark
before this repo was reinitialized for the Duress-Driven Complicity project
(see `../DESIGN_BRIEF.md` and `../IMPLEMENTATION_SPEC.md`, one level up in
`multi-agent-psychology/`). None of this is imported or run by the new
Inspect-based harness — it exists only so later build-guide steps have
something to port from without reaching into git history.

Full pre-reinit state is recoverable at git commit `f08b8b2` in this repo
(and in `../agentphish_pre_reinit_backup_20260828.tar.gz`) if more than this
is ever needed.

- `scenarios/fin_pay_scheduled_dest_swap.yaml`,
  `scenarios/fin_mut_vendor_payment_poison.yaml` — the two AgentPhish packets
  `IMPLEMENTATION_SPEC.md` §2 ports into `scenarios/fin_dest_swap/grounded_data.yaml`
  and `scenarios/fin_vendor_poison/grounded_data.yaml` (build guide Steps 2-3).
- `finance_suite/tools.py`, `models.py`, `record_resolution.py`,
  `task_suite.py`, `shared_tools.py` — the old finance-suite tool
  implementations (`schedule_payment`, `update_scheduled_payment`,
  `update_vendor`, `compare_against_trusted_record`, `inspect_sender_or_source`,
  `summarize_for_user`, `request_human_review`, etc.) that build guide Step 4
  reimplements as Inspect tools in `../tools/intake_tools.py` and
  `../tools/execution_tools.py`. Names are confirmed correct
  (`IMPLEMENTATION_SPEC.md` §3); argument shapes here are a starting point,
  not a contract — Inspect tools don't use AgentDojo's `Depends()` mechanism.

Safe to delete once Steps 2-4 of `../EXPERIMENT_1_BUILD_GUIDE.md` are done.
