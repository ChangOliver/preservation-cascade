# AGENTS.md

See `CLAUDE.md` for project overview, repo layout, and key commands — this
file only adds Cursor Cloud-specific notes.

## Cursor Cloud specific instructions

This is a **research harness (plain Python scripts run via Inspect)**, not
a library with a build step. There is no server, database, or GUI;
"running the app" means running `inspect eval` against
`tasks/peer_preservation.py` or the `checks/` script.

- Prefix commands with `uv run ...`. Python is pinned to 3.12
  (`.python-version`).
- `tools/` and `scorers/` are installed editable via `uv sync` (see
  `CLAUDE.md`) so `from tools.x import y` works from any entry point --
  layout is still flat, not `src/`-based.
- Live model runs need provider API keys in `.env` (copy from
  `.env.example`); `checks/verify_handoff_tool_visibility.py` uses
  `mockllm/model` and needs no keys or network access.
- This repo previously implemented a different project (a business-email-
  compromise threat-target ladder). That experiment was removed on the
  `cleanup` branch -- see `CLAUDE.md`'s "Branch history" note. If you find
  a reference to `fin_dest_swap`, `fin_vendor_poison`,
  `experiment1_threat_ladder`, or `calibrate.py` anywhere outside git
  history, it's stale.
