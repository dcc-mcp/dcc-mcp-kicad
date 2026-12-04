# Contribution instructions

- Read README.md and docs/architecture.md before changes.
- The standard installation and enablement path is the official `dccmcp` CLI from
  dcc-mcp/dcc-mcp-cli; `dcc-mcp-cli` is only a compatibility alias. Manual Python
  environments exist only to supply the KiCad `pcbnew` ABI.
- Keep `dcc-mcp-core` and `dcc-mcp-server` pinned to 0.22.2 for shared-registry
  stability. This adapter declares Python 3.10+ for KiCad 9; do not lower or
  remove that host constraint as part of a dependency change.
- Keep all pcbnew imports and calls on the Core-owned serialized native lane.
- Keep discovery import-safe without KiCad. No HTTP worker native calls.
- Use DccServerBase, DccServerOptions.from_env, HostExecutionBridge, Core catalog,
  lifecycle and canonical skill envelopes. Do not parse manifests at runtime.
- Prefer bounded typed operations. Do not add a raw script execution surface.
- Preserve workspace containment, no-overwrite defaults and dirty-state guards.
- Run ruff check, ruff format --check, pytest, skill validation and wheel build.
- Native acceptance requires KiCad 9 and its matching Python. Distinguish unit,
  native and real MCP evidence. Do not invent host compatibility or DRC certification.
- Keep test artifacts outside the repository or in ignored build/ directories.
- Do not add publishing workflows; publication is a separate reviewed action.
