"""Behavior probe for the packaged Hermes plugin."""

import importlib.util
import json
import pathlib
import sys


class FakeContext:
    def __init__(self):
        self.hooks = {}

    def register_hook(self, name, callback):
        self.hooks[name] = callback


plugin_path = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("hermes_context_mode", plugin_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

ctx = FakeContext()
module.register(ctx)
pre_tool = ctx.hooks["pre_tool_call"]
pre_llm = ctx.hooks["pre_llm_call"]

build = pre_tool(tool_name="terminal", args={"command": "rtk npm test"})
http = pre_tool(tool_name="terminal", args={"command": "rtk proxy curl https://example.com"})
safe = pre_tool(tool_name="terminal", args={"command": "rtk git status"})
first = pre_llm(session_id="probe")
second = pre_llm(session_id="probe")

print(json.dumps({
    "hooks": sorted(ctx.hooks),
    "build_action": build.get("action") if build else None,
    "http_action": http.get("action") if http else None,
    "safe_passthrough": safe is None,
    "guidance_has_rtk_proxy": "rtk proxy" in first.get("context", ""),
    "guidance_once": second is None,
}))
