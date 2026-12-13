# MCP registry metadata

| File | Target | Purpose |
| --- | --- | --- |
| `server.json` | [registry.modelcontextprotocol.io](https://registry.modelcontextprotocol.io) | Official MCP registry entry `io.github.esploro-group/autoxgb` (schema 2025-12-11) |

Usage and client configuration are in [docs/mcp.md](../docs/mcp.md).

## Before submitting to the registry

`server.json` points at a PyPI package called **`autoxgboost`**. That package does
not exist yet: the name `autoxgb` on PyPI belongs to an unrelated older project, so
AutoXGBoost needs a distinct distribution name before it can be published. Until
then, install from GitHub (`uvx --from git+https://github.com/esploro-group/autoxgb autoxgb mcp`).

Checklist:

- [ ] Decide the PyPI distribution name. If it is not `autoxgboost`, update
      `identifier` in `server.json`.
- [ ] Rename `[project].name` in `pyproject.toml` and add a console script with the
      same name (`uvx <name> mcp` runs the script named after the package).
- [ ] Add `<!-- mcp-name: io.github.esploro-group/autoxgb -->` to the README that
      ships on PyPI (the registry uses it to verify package ownership).
- [ ] Publish to PyPI and check that `version` in `server.json` matches.
- [ ] Validate: `uv run --with jsonschema python -c "..."` against
      `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`.
- [ ] `mcp-publisher login github && mcp-publisher publish`
