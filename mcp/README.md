# MCP registry metadata

| File | Target | Purpose |
| --- | --- | --- |
| `server.json` | [registry.modelcontextprotocol.io](https://registry.modelcontextprotocol.io) | Official MCP registry entry `io.github.esploro-group/autoxgb` (schema 2025-12-11) |

Usage and client configuration are in [docs/mcp.md](../docs/mcp.md).

## Before submitting to the registry

`server.json` points at the PyPI distribution **`autoxgboost`** (the import
package and CLI stay `autoxgb`; the PyPI name `autoxgb` belongs to an unrelated
project). `pyproject.toml` already uses that name and ships an `autoxgboost`
console script, so `uvx autoxgboost mcp` works once the package is on PyPI.
Until then, install from GitHub
(`uvx --from git+https://github.com/esploro-group/autoxgb autoxgb mcp`).

Checklist:

- [x] Distribution name `autoxgboost` in `pyproject.toml`, with an
      `autoxgboost` console script.
- [x] `<!-- mcp-name: io.github.esploro-group/autoxgb -->` is the first line of
      the README that ships on PyPI.
- [ ] Configure PyPI trusted publishing for `.github/workflows/release.yml`
      (environment `pypi`), then push a `v<version>` tag. The workflow checks
      that the tag, `autoxgb.__version__` and `server.json` agree.
- [ ] Validate: `uv run --with jsonschema python -c "..."` against
      `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`.
- [ ] `mcp-publisher login github && mcp-publisher publish`
