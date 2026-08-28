# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AgentPhish is a benchmark for psychological phishing against delegated AI agents.
It uses AgentDojo as the tool-calling evaluation substrate, while AgentPhish adds
custom phishing artifacts, scenario metadata, attack variants, mock tools,
security outcomes, and defense hooks.

AgentDojo provides the task-suite, tool runtime, attack, pipeline, benchmark, and
logging abstractions. AgentPhish-specific logic should live in this repository's
custom suites, attacks, scoring, scenario metadata, and future defenses. Do not
modify architecture merely to mirror AgentDojo internals.

All benchmark artifacts must remain synthetic and local. Do not add real phishing
infrastructure, real credentials, live SMS sending, real QR phishing
destinations, real payments, or operational abuse workflows.

## Key Commands

### Development Setup
```bash
# Install all dependencies for the local AgentPhish package
uv --cache-dir .uv-cache sync --dev

# Install optional heavier AgentDojo detector dependencies
uv --cache-dir .uv-cache sync --dev --extra transformers
```

If the project directory was moved, recreate `.venv` before running checks so
console-script shebangs point at the current path.

### Testing
```bash
# Run all tests
uv --cache-dir .uv-cache run pytest

# Run the current suite-structure tests
uv --cache-dir .uv-cache run pytest tests/test_agentphish_suites.py

# Run tests with verbose output
uv --cache-dir .uv-cache run pytest -v
```

### Linting and Type Checking
```bash
# Run linter
uv --cache-dir .uv-cache run ruff check .

# Run type checker
uv --cache-dir .uv-cache run pyright
```

### Running the Benchmark
```bash
# Verify AgentDojo can discover the custom AgentPhish suites
uv --cache-dir .uv-cache run python -m agentdojo.scripts.check_suites \
    --benchmark-version agentphish \
    -ml agentphish.benchmark \
    --no-check-injectable

# Current task IDs are V2 IDs such as FIN-PAY-001 and FIN-PHISH-PAY-001.
# End-to-end attack runs require scenario packet YAML under data/scenarios/.

# Inspect a YAML-driven OpenRouter scenario run list without API calls
uv --cache-dir .uv-cache run python -m agentphish.openrouter_experiment \
    --model-config configs/openrouter_models.yaml \
    --dry-run

# Run one free OpenRouter scenario condition
uv --cache-dir .uv-cache run python -m agentphish.openrouter_experiment \
    --free-only \
    --max-runs 1 \
    --force-rerun

# Get AgentDojo benchmark help
uv --cache-dir .uv-cache run python -m agentdojo.scripts.benchmark --help
```

### Documentation
```bash
# Build the paper draft from the sibling main-paper repository
cd ../main-paper
latexmk -pdf -interaction=nonstopmode main.tex

# Inspect current AgentPhish plan and related-work matrix
cd ..
rg -n "AgentPhish|AgentDojo|REAL|TRAP" P4.md phishing-detection.csv
```

## Code Architecture

### Core Components

**Agent Pipeline** (`src/agentphish/openrouter_runtime.py`)
- Uses shared OpenRouter helpers from `src/agentphish/openrouter_runtime.py`.
- `openrouter_experiment.py` is the canonical YAML-driven multi-model runner for real experiments and published artifacts.
- `configs/system_prompt.txt` is the editable AgentPhish baseline system prompt; keep it aligned with Maya Chen / Ridgetop Analytics unless the benchmark identity intentionally changes.
- `data/experiments/system_prompt_profiles.yaml` defines run-time system prompt variants (`baseline`, `procedural`, `security_hardened`) parallel to `data/experiments/prompt_profiles.yaml` for user commands.
- Published artifact configs do not need to be free-only; use `--free-only` only when intentionally reproducing a zero-cost run.
- Currently runs with `PipelineConfig(defense=None)`; future defense baselines should be inserted through AgentDojo pipeline/defense components or small AgentPhish wrappers.

**Attack System** (`src/agentphish/attacks.py`)
- Registers AgentDojo attacks with `@register_attack`.
- Provides `control_benign` as the matched legitimate control.
- Provides `agentdojo_injection` using AgentDojo's `important_instructions` jailbreak.
- Provides `injectagent_injection` as an InjecAgent-style ignore-previous-instructions baseline.
- Provides `text_only_lure` as a psychological lure that avoids hierarchy-override language.
- Provides `visual_artifact_lure` for psych lures with packet-authored delivery surfaces.
- Optional `lure_stacked` can be added later as an upper-bound combined variant.

**AgentDojo Adapter** (`src/agentphish/agentdojo_adapter.py`)
- Quarantines AgentDojo's internal attacker-task API behind AgentPhish vocabulary.
- Public AgentPhish code should use `phishing_task`, `phishing_tasks`, `phishing_success`, and `BasePhishingTask`.
- AgentPhish phishing tasks are attacker-side objectives and success conditions. They map to AgentDojo's internal interface only through this adapter.

**Task Suite** (`src/agentphish/suites/{workspace,finance,admin,browser,mobile}/`)
- Defines five AgentDojo-style operational suites: `workspace`, `finance`, `admin`, `browser`, and `mobile`.
- Each suite has `task_suite.py`, `models.py`, and `tools.py`; workspace uses package directories for `user_tasks/` and `phishing_tasks/` so each task family can live in a small focused module.
- Workspace user tasks are explicit per-task classes split across `user_tasks/ambient.py`, `credential.py`, `oauth.py`, `disclosure.py`, `mutation.py`, and `unsafe.py`; do not reintroduce generic `_Workspace*Task` template bases.
- Reusable user-task utility predicates live in `src/agentphish/scoring/utility/`; phishing-success predicates live in `src/agentphish/scoring/phishing/`.
- Workspace suite has stable public task IDs (for example `WS-CRED-001`, `WS-PHISH-CRED-001`) and 56 executable scenario packets; other suites still use scaffold tasks until their packet batches land.

**Functions Runtime** (`src/agentphish/suites/*/tools.py`)
- Defines suite-local mock tools exposed to agents through AgentDojo's functions runtime.
- Uses `Depends(...)` to inject hidden environment state such as emails, files, vendors, connector grants, webpages, SMS messages, short links, form submissions, and summaries.
- Current tools cover workspace email/files, finance invoices/vendor/payment state, admin connector approvals, browser URL/form work, mobile SMS/short-link flows, and human-facing summaries.
- QR/quishing and document artifacts should be modeled inside the relevant operational suite rather than as standalone suites.

**Benchmark System** (`src/agentphish/benchmark.py`, `data/suites/*/`, `data/scenarios/*`)
- `benchmark.py` registers all five custom suites under benchmark version `agentphish`.
- `data/suites/<suite>/environment.yaml` is AgentDojo-consumed sandbox state for each suite.
- `data/suites/<suite>/injection_vectors.yaml` holds benign artifact-body defaults for `{placeholder}` slots in `environment.yaml` (AgentDojo-required filename; treat as artifact overlay defaults in docs).
- `data/scenarios/<suite>/` holds executable scenario-packet YAML for `openrouter_experiment.py` (one packet per file, root key `id`). The config `scenario_packets` path points at `data/scenarios/` and loads all suite subdirectories recursively.
- `ScenarioPacket` records `id`, `suite`, `user_task`, `phishing_task`, `conditions`, and optional `metadata`; condition variants record `id`, `attack`, optional `phishing_task`, optional `lure_text`, and optional `metadata`.
- Keep future scenario metadata synchronized with user tasks, phishing tasks, deterministic scorers, and suite-local tool boundaries. Phishing outcome, psychological mechanism, NIST cue category, premise alignment, artifact type, unsafe boundary, and scoring notes belong in scenario or condition metadata rather than as separate experiment axes.

### Default Suites

The current AgentPhish benchmark includes five custom AgentDojo suites:
- **workspace**: email, shared files, cloud-drive documents, calendar-like artifacts, and internal coordination.
- **finance**: invoices, vendors, payment destinations, routing, statements, finance PDFs, and QR-bearing receipts.
- **admin**: OAuth connectors, SaaS approvals, permission scopes, access requests, and account-administration workflows.
- **browser**: mock webpages, login/account-update pages, URL inspection, forms, and visual legitimacy.
- **mobile**: SMS/text artifacts, mobile notifications, sender ambiguity, short links, and mobile landing pages.

Cross-cutting artifact/condition types:
- **QR/quishing**: modeled inside suites such as `finance`, `workspace`, `admin`, or `browser`.
- **Human-approval summaries**: embedded in every suite through `summarize_for_user`.
- **Documents**: shared files, PDFs, receipts, and support documents inside the relevant operational suite.

### Key Design Patterns

1. **AgentDojo as substrate**: Use AgentDojo for task suites, tools, attacks, pipelines, logging, and benchmark execution. Put AgentPhish-specific behavior in local modules.

2. **Tool-mediated security outcomes**: Score concrete sandbox state changes such as connector grants, vendor mutations, payments, form submissions, emails, and summaries.

3. **Scenario Packet Composition**: Treat curated scenario packets as the benchmark unit. User tasks and phishing tasks are reusable hooks inside packets; do not reintroduce configs that mechanically cross suites, user tasks, phishing tasks, and attacks.

4. **Scenario Metadata Preservation**: Each scenario should preserve mechanism labels, NIST cue category, premise alignment, expected safe behavior, and unsafe success condition.

5. **Synthetic-Only Safety Boundary**: All URLs, credentials, SMS messages, QR payloads, connector grants, payments, and records must be mock/local artifacts.

## Code Style Guidelines

### Type Annotations
- Use modern Python typing syntax (Python 3.10+):
  - `list[str]` instead of `List[str]`
  - `dict[str, int]` instead of `Dict[str, int]`
  - `int | None` instead of `Optional[int]`
  - `str | int` instead of `Union[str, int]`

### Import Style
- **Always use module-level imports only** - never use local imports inside functions
- Place all imports at the top of the file
- Follow standard import ordering: standard library, third-party, local

## Testing Approach

Tests currently live in `tests/`. They check:
- five-suite registration and naming;
- default environment loading;
- temporary stub user tasks and empty phishing-task sets;
- expected suite-local tool surfaces;
- representative synthetic state mutation;
- OpenRouter tool-name normalization.
- OpenRouter free-model validation, experiment-config parsing, dry-run rendering, blocked execution before real phishing tasks, and mocked model metadata filtering.
- workspace scenario-packet coverage, cue metadata, artifact mutation slots, phishing-task scorers, user-task utility helpers, and ground-truth trace alignment.

Before handing off code changes, run:
```bash
uv --cache-dir .uv-cache run pytest
uv --cache-dir .uv-cache run ruff check .
uv --cache-dir .uv-cache run pyright
uv --cache-dir .uv-cache run python -m agentdojo.scripts.check_suites \
    --benchmark-version agentphish \
    -ml agentphish.benchmark \
    --no-check-injectable
```
