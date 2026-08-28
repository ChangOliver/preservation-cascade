# AGENTS.md

See `CLAUDE.md` for project overview, repo layout, and key commands — this
file only adds Cursor Cloud-specific notes.

## Cursor Cloud specific instructions

This is a **research harness (plain Python scripts run via Inspect)**, not
a library with a build step. There is no server, database, or GUI;
"running the app" means running `inspect eval` against
`tasks/experiment1_threat_ladder.py` (once it exists — Step 8 of
`../EXPERIMENT_1_BUILD_GUIDE.md`) or one of the `checks/` scripts.

- Prefix commands with `uv run ...`. Python is pinned to 3.12
  (`.python-version`).
- This repo has no installed local package (`[tool.uv] package = false`) —
  don't look for a `src/` layout or try to `import` this repo's own code
  from outside `tools/`/`classifiers/`/`tasks/`.
- Live model runs need provider API keys in `.env` (copy from
  `.env.example`); `checks/` scripts use `mockllm/model` and need no keys
  or network access.
- The repo was reinitialized from an older AgentDojo-based benchmark also
  named AgentPhish. If you find a reference to AgentDojo, `data/scenarios/`,
  or five operational suites (workspace/finance/admin/browser/mobile)
  anywhere outside `legacy_reference/` or git history, it's stale —
  the current design is Inspect-based, finance-domain-only, two agents
  (A/B), see `../DESIGN_BRIEF.md`.
