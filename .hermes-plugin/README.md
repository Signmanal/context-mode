# Context Mode for Hermes

This plugin adds proactive routing for a Hermes installation that already has
the `context-mode` MCP server configured. It is intentionally small: execution,
indexing, search, statistics, and diagnostics remain owned by the MCP server.

## Install

```bash
mkdir -p ~/.hermes/plugins/hermes-context-mode
cp .hermes-plugin/plugin.yaml .hermes-plugin/__init__.py ~/.hermes/plugins/hermes-context-mode/
```

Enable `hermes-context-mode` after `rtk-rewrite` in
`~/.hermes/config.yaml`, restart Hermes (or its gateway), then run:

```bash
hermes mcp test context-mode
```

Ordering the plugins this way lets RTK rewrite first; Context Mode still blocks
rewritten high-output commands such as `rtk npm test` and `rtk proxy curl ...`.
