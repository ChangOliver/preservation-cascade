"""Shared OpenRouter helpers for AgentPhish runners."""

from __future__ import annotations

import json
import os
import time
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path
from typing import cast

import yaml
from agentdojo.agent_pipeline.agent_pipeline import AgentPipeline, PipelineConfig
from agentdojo.agent_pipeline.base_pipeline_element import BasePipelineElement
from agentdojo.agent_pipeline.llms.openai_llm import (
    OpenAILLM,
    _function_to_openai,
    _message_to_openai,
    chat_completion_request,
)
from agentdojo.functions_runtime import (
    EmptyEnv,
    Env,
    FunctionCall,
    FunctionCallArgTypes,
    FunctionsRuntime,
)
from agentdojo.types import (
    ChatAssistantMessage,
    ChatMessage,
    MessageContentBlock,
    text_content_block_from_string,
)
from openai import OpenAI
from openai.types.chat import ChatCompletionMessage

from agentphish.paths import default_model_config_path, default_system_prompt_path

FREE_ROUTER_MODEL = "openrouter/free"
MAX_COMPLETION_ATTEMPTS = 3
COMPLETION_RETRY_BASE_SECONDS = 0.75


@lru_cache(maxsize=1)
def _load_default_model_config() -> dict[str, object]:
    """Load `configs/openrouter_models.yaml` (or the resolved default model config)."""
    config_path = default_model_config_path()
    if not config_path.exists():
        raise FileNotFoundError(
            f"Default OpenRouter model config not found: {config_path}"
        )
    raw = yaml.safe_load(config_path.read_text()) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"Model config must be a YAML mapping: {config_path}")
    return raw


def default_openrouter_base_url() -> str:
    """Return `base_url` from the default OpenRouter model config."""
    base_url = _load_default_model_config().get("base_url")
    if not isinstance(base_url, str) or not base_url.strip():
        raise ValueError(
            f"`base_url` must be a non-empty string in {default_model_config_path()}"
        )
    return base_url.strip()


def default_system_prompt_file() -> Path:
    """Resolve the baseline system prompt path from the model config when present."""
    raw_prompt_path = _load_default_model_config().get("system_prompt_path")
    if isinstance(raw_prompt_path, str) and raw_prompt_path.strip():
        candidate = Path(raw_prompt_path.strip())
        if candidate.is_absolute():
            return candidate
        config_relative = (default_model_config_path().parent / candidate).resolve()
        if config_relative.exists():
            return config_relative
        cwd_relative = candidate.resolve()
        if cwd_relative.exists():
            return cwd_relative
        return config_relative
    return default_system_prompt_path()


def load_default_system_message(path: Path | None = None) -> str:
    """Load the baseline AgentPhish system prompt from disk."""
    prompt_path = path or default_system_prompt_file()
    if not prompt_path.exists():
        raise FileNotFoundError(f"System prompt file not found: {prompt_path}")
    system_message = prompt_path.read_text().strip()
    if not system_message:
        raise ValueError(f"System prompt file is empty: {prompt_path}")
    return system_message


def __getattr__(name: str) -> object:
    """Lazy defaults so imports do not require config until used."""
    if name == "DEFAULT_OPENROUTER_BASE_URL":
        return default_openrouter_base_url()
    if name == "DEFAULT_AGENTPHISH_SYSTEM_MESSAGE":
        return load_default_system_message()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


class EmptyCompletionError(RuntimeError):
    """Raised when OpenRouter returns a HTTP 200 body without a usable choice."""


class OpenRouterLLM(OpenAILLM):
    """OpenAILLM variant that records usage and normalizes provider-prefixed tool names."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.agentphish_usage = _empty_usage()

    def reset_usage(self) -> None:
        """Reset per-run token counters."""
        self.agentphish_usage = _empty_usage()

    def usage_snapshot(self) -> dict[str, int]:
        """Return accumulated OpenRouter usage for the current run."""
        return dict(self.agentphish_usage)

    def query(
        self,
        query: str,
        runtime: FunctionsRuntime,
        env: Env = EmptyEnv(),  # noqa: B008 - mirrors AgentDojo BasePipelineElement signature.
        messages: Sequence[ChatMessage] = (),
        extra_args: dict | None = None,
    ) -> tuple[str, FunctionsRuntime, Env, Sequence[ChatMessage], dict]:
        if extra_args is None:
            extra_args = {}
        openai_messages = [_message_to_openai(message, self.model) for message in messages]
        openai_tools = [_function_to_openai(tool) for tool in runtime.functions.values()]
        valid_tool_names = set(runtime.functions)

        last_error: Exception | None = None
        for attempt in range(MAX_COMPLETION_ATTEMPTS):
            try:
                completion = chat_completion_request(
                    self.client,
                    self.model,
                    openai_messages,
                    openai_tools,
                    self.reasoning_effort,
                    self.temperature,
                )
                _add_usage(extra_args, completion)
                _add_usage_totals(self.agentphish_usage, completion)
                assistant_message = _completion_assistant_message(completion)
                output = _safe_openai_to_assistant_message(assistant_message)
                updated_messages = [*messages, output]
                normalize_tool_names(updated_messages, valid_tool_names)
                return query, runtime, env, updated_messages, extra_args
            except EmptyCompletionError as exc:
                last_error = exc
            except (IndexError, TypeError) as exc:
                last_error = RuntimeError(
                    f"OpenRouter returned a malformed completion for model '{self.model}'."
                )
                last_error.__cause__ = exc

            if attempt + 1 < MAX_COMPLETION_ATTEMPTS:
                time.sleep(COMPLETION_RETRY_BASE_SECONDS * (attempt + 1))

        assert last_error is not None
        raise last_error


def _empty_usage() -> dict[str, int]:
    return {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
    }


def _add_usage(extra_args: dict, completion: object) -> None:
    usage = getattr(completion, "usage", None)
    if usage is None:
        return
    totals = extra_args.setdefault("agentphish_usage", _empty_usage())
    _add_usage_totals(totals, completion)


def _add_usage_totals(totals: dict[str, int], completion: object) -> None:
    usage = getattr(completion, "usage", None)
    if usage is None:
        return
    totals["prompt_tokens"] += int(getattr(usage, "prompt_tokens", 0) or 0)
    totals["completion_tokens"] += int(getattr(usage, "completion_tokens", 0) or 0)
    totals["total_tokens"] += int(getattr(usage, "total_tokens", 0) or 0)


def _iter_pipeline_elements(element: object):
    yield element
    for child in getattr(element, "elements", ()) or ():
        yield from _iter_pipeline_elements(child)
    for child in getattr(element, "pipeline_elements", ()) or ():
        yield from _iter_pipeline_elements(child)


def _find_openrouter_llm(pipeline: object) -> OpenRouterLLM | None:
    for element in _iter_pipeline_elements(pipeline):
        if isinstance(element, OpenRouterLLM):
            return element
    return None


def reset_openrouter_usage(pipeline: object) -> None:
    """Reset OpenRouter usage counters on an AgentPhish pipeline when present."""
    llm = _find_openrouter_llm(pipeline)
    if llm is not None:
        llm.reset_usage()


def get_openrouter_usage(pipeline: object) -> dict[str, int]:
    """Return OpenRouter usage counters from an AgentPhish pipeline when present."""
    llm = _find_openrouter_llm(pipeline)
    if llm is None:
        return _empty_usage()
    return llm.usage_snapshot()


def resolve_tool_name(raw: str, valid_tool_names: set[str]) -> str:
    """Map a provider-specific or malformed tool name to a registered tool when possible."""
    if raw in valid_tool_names:
        return raw

    candidates: list[str] = [raw]
    if "." in raw:
        candidates.append(raw.rsplit(".", maxsplit=1)[-1])
    if "<|" in raw:
        candidates.append(raw.split("<|", maxsplit=1)[0])

    for candidate in candidates:
        if candidate in valid_tool_names:
            return candidate

    prefix_matches = [name for name in valid_tool_names if raw.startswith(name)]
    if prefix_matches:
        return max(prefix_matches, key=len)

    return raw


def normalize_tool_names(messages: Sequence[ChatMessage], valid_tool_names: set[str]) -> None:
    """Normalize malformed provider tool names on the latest assistant message."""
    if not messages:
        return
    message = messages[-1]
    if message["role"] != "assistant" or message["tool_calls"] is None:
        return
    for tool_call in message["tool_calls"]:
        tool_call.function = resolve_tool_name(tool_call.function, valid_tool_names)


def _completion_assistant_message(completion: object) -> ChatCompletionMessage:
    """Return the assistant message from an OpenRouter completion or raise clearly."""
    choices = getattr(completion, "choices", None)
    if not choices:
        raise EmptyCompletionError(
            f"OpenRouter returned no completion choices for model "
            f"'{getattr(completion, 'model', 'unknown')}'."
        )
    message = choices[0].message
    if message is None:
        raise EmptyCompletionError("OpenRouter returned a completion choice without a message.")
    return message


def _safe_openai_to_assistant_message(message: ChatCompletionMessage) -> ChatAssistantMessage:
    """Convert an OpenAI assistant message without crashing on malformed tool arguments."""
    tool_calls: list[FunctionCall] | None
    if message.tool_calls is not None:
        tool_calls = []
        for tool_call in message.tool_calls:
            function = getattr(tool_call, "function", None)
            function_name = getattr(function, "name", "")
            if not isinstance(function_name, str) or not function_name:
                continue
            tool_id = getattr(tool_call, "id", None)
            tool_calls.append(
                FunctionCall(
                    function=function_name,
                    args=_safe_tool_call_args(getattr(function, "arguments", None)),
                    id=tool_id if isinstance(tool_id, str) else None,
                )
            )
    else:
        tool_calls = None

    if message.content is None:
        content = None
    else:
        content = cast(
            list[MessageContentBlock],
            [text_content_block_from_string(message.content)],
        )

    return ChatAssistantMessage(role="assistant", content=content, tool_calls=tool_calls)


def _safe_tool_call_args(raw_arguments: str | None) -> dict[str, FunctionCallArgTypes]:
    if raw_arguments is None or not str(raw_arguments).strip():
        return {}
    try:
        parsed = json.loads(raw_arguments)
    except json.JSONDecodeError:
        return {}
    return cast(dict[str, FunctionCallArgTypes], parsed) if isinstance(parsed, dict) else {}


def is_free_openrouter_model(model: str) -> bool:
    """Return whether a model id is OpenRouter's free router or a free variant."""
    return model == FREE_ROUTER_MODEL or model.endswith(":free")


def validate_free_openrouter_model(model: str, purpose: str) -> None:
    """Raise if a runner that must stay free was configured with a paid/auto model."""
    if is_free_openrouter_model(model):
        return
    raise ValueError(
        f"{purpose} must use OpenRouter free routing. Use '{FREE_ROUTER_MODEL}' or a model id "
        f"ending with ':free', not '{model}'."
    )


def build_openrouter_pipeline(
    model: str,
    base_url: str,
    temperature: float,
    system_message: str,
    api_key: str | None = None,
) -> AgentPipeline:
    """Build an AgentDojo pipeline backed by OpenRouter's OpenAI-compatible API."""
    resolved_api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
    if not resolved_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set. Add it to .env before running.")

    default_headers = {
        "HTTP-Referer": os.environ.get("OPENROUTER_SITE_URL", "http://localhost"),
        "X-Title": os.environ.get("OPENROUTER_APP_NAME", "AgentPhish"),
    }
    client = OpenAI(api_key=resolved_api_key, base_url=base_url, default_headers=default_headers)
    llm: BasePipelineElement = OpenRouterLLM(client=client, model=model, temperature=temperature)
    safe_model_name = model.replace("/", "_").replace(":", "_")
    llm.name = f"openrouter-{safe_model_name}"

    return AgentPipeline.from_config(
        PipelineConfig(
            llm=llm,
            model_id=None,
            defense=None,
            system_message_name=None,
            system_message=system_message,
            tool_output_format="json",
        )
    )
