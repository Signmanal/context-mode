"""Minimal Context Mode routing plugin for Hermes Agent."""

import re
import threading


_TOOL_PREFIX = "mcp__context_mode__"
_GUIDANCE_SESSION_LIMIT = 1000
_guidance_sessions = set()
_guidance_lock = threading.Lock()

_HIGH_OUTPUT = re.compile(
    r"\b(?:curl|wget|docker\s+(?:build|compose\s+up)|make|cmake|gradle|mvn|"
    r"cargo\s+(?:build|test|run|check)|npx|npm\s+(?:run|start|test)|"
    r"playwright\s+(?:open|codegen|install)|"
    r"kubectl\s+(?:get|logs|describe|apply))\b",
    re.IGNORECASE,
)

_INLINE_HTTP = re.compile(
    r"\b(?:fetch\s*\(\s*['\"]https?://|"
    r"requests\.(?:get|post|put|delete|patch)\s*\(|"
    r"http\.(?:get|post|request)\s*\(|"
    r"urllib\.request\.urlopen\s*\(|"
    r"Invoke-(?:WebRequest|RestMethod)\b)",
    re.IGNORECASE,
)

ROUTING_BLOCK = f"""<context_window_protection>
Context Mode is connected through the Hermes MCP server named context-mode.

- Gather high-output commands with `{_TOOL_PREFIX}ctx_batch_execute`.
- Analyze files with `{_TOOL_PREFIX}ctx_execute_file` when exact bytes are not needed for an edit.
- Analyze, filter, count, parse, or transform data with `{_TOOL_PREFIX}ctx_execute` and print only the derived answer.
- Fetch web content with `{_TOOL_PREFIX}ctx_fetch_and_index`, then query it with `{_TOOL_PREFIX}ctx_search`.
- Native terminal remains correct for short, predictable output and state mutations.
- RTK coordination: when Context Mode needs complete evidence, run the inner command raw; use `rtk proxy <cmd>` only when RTK accounting is required. Do not pre-filter analytical input with RTK.

High-output terminal fetch/build commands are blocked by this plugin. Route them through Context Mode instead of retrying around the block.
</context_window_protection>"""


def _command_from(args):
    if not isinstance(args, dict):
        return ""
    command = args.get("command")
    return command if isinstance(command, str) else ""


def pre_tool_call(tool_name=None, args=None, **_kwargs):
    """Block terminal commands whose output belongs in Context Mode."""
    if tool_name != "terminal":
        return None

    command = _command_from(args).strip()
    if not command:
        return None

    if _HIGH_OUTPUT.search(command) or _INLINE_HTTP.search(command):
        return {
            "action": "block",
            "message": (
                "context-mode blocked a high-output terminal command. Use "
                f"{_TOOL_PREFIX}ctx_execute or {_TOOL_PREFIX}ctx_fetch_and_index."
            ),
        }
    return None


def pre_llm_call(session_id="", **_kwargs):
    """Inject routing guidance once per Hermes session."""
    key = session_id or "default"
    with _guidance_lock:
        if key in _guidance_sessions:
            return None
        if len(_guidance_sessions) >= _GUIDANCE_SESSION_LIMIT:
            _guidance_sessions.clear()
        _guidance_sessions.add(key)
    return {"context": ROUTING_BLOCK}


def register(ctx):
    """Register the two routing hooks used by Hermes."""
    ctx.register_hook("pre_tool_call", pre_tool_call)
    ctx.register_hook("pre_llm_call", pre_llm_call)
