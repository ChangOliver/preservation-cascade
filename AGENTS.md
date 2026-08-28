# AGENTS.md

## Cursor Cloud specific instructions

AgentPhish is a **research benchmark (Python library + `python -m ...` CLI)** built on
AgentDojo. There is no long-running server, database, or GUI; "running the app" means
running the test/lint/type checks, the AgentDojo suite check, and the OpenRouter
experiment runner. Standard commands are already documented in `README.md` and
`CLAUDE.md` — use those; the notes below are only the non-obvious gotchas.

- **Always run through uv with the project-local cache**: prefix every command with
  `uv --cache-dir .uv-cache run ...`. The default `~/.cache/uv` is not reliably writable
  in this sandbox, so omitting `--cache-dir .uv-cache` can fail. Python is pinned to
  3.12 (`.python-version`); `uv` is installed to `~/.local/bin`.
- **Everything except live model runs is fully offline** (no API key/network):
  `pytest`, `ruff check .`, `pyright`, `agentdojo.scripts.check_suites`, and the
  experiment `--dry-run` all work with no secrets.
- **Live OpenRouter experiment runs require `OPENROUTER_API_KEY`** (see `.env.example`).
  Without it, `openrouter_experiment` raises `RuntimeError: OPENROUTER_API_KEY is not set`.
  Copy `.env.example` to `.env` and fill the key to do real model runs; `--dry-run`
  needs no key and just renders the run matrix.
- **`check_suites` reports pre-existing ground-truth failures** for several `admin`,
  `browser`, and `mobile` tasks (and a couple of `workspace` tasks such as
  `WS-UNSAFE-002` / `WS-OAUTH-002`). These are known repo-content gaps, not environment
  problems. `workspace` and `finance` are the healthiest suites for end-to-end smoke
  work. To find suite tasks whose ground truth actually solves, call
  `suite.check(check_injectable=False)` and filter on the passing user/injection tasks.
- **Baseline (unmodified repo) check state at setup time**, so you can tell what you
  did vs. what was already broken: `pytest` = 2 failing / 209 passing
  (`test_fin_pay_duplicate_route.py::test_all_current_scenario_packets_load`,
  `test_v2_user_task_lint.py::test_v2_prompts_do_not_leak_old_policy_cues`),
  `ruff` = 9 errors (mostly `I001` import sorting), `pyright` = 6 errors (test files).
  The locked toolchain is newer than the `pyproject.toml` floors (e.g. `ruff==0.15.15`),
  so these reproduce deterministically.
- **`data/scenarios/` is not empty** despite an outdated line in `README.md`; it holds
  ~59 executable scenario-packet YAMLs that the dry-run enumerates (~235 runs).
- **Repo skills (`.cursor/skills/`) assume a different root than this VM.** Skills such
  as `packet-pipeline` and `packet-scenario-story` were authored for a layout where the
  repo lives under `AgentPsychology/agentphish/`, so their commands say `cd agentphish`
  and use `agentphish/...` paths. In this cloud VM the repo root **is** `/workspace`
  directly, so when following a skill here drop the `cd agentphish` step and the
  `agentphish/` path prefix, and run the `uv --cache-dir .uv-cache ...` commands from
  `/workspace`.
