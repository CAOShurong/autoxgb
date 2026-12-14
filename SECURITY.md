# Security policy

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security problems.
Email **hello@esploro.group** with:

- a description of the issue and its impact,
- steps to reproduce (synthetic data only, please),
- the AutoXGBoost version or commit you tested.

We aim to acknowledge reports within 5 business days, agree a scope within 10,
and ship a fix or mitigation for high-severity issues within 30 days.
Coordinated disclosure is preferred; we will credit you unless you ask us not to.

## Supported versions

AutoXGBoost is pre-1.0. Security fixes land on `main` and in the next release.

## Things to know when deploying

| Area | What to know |
| --- | --- |
| **Model files are pickles** | `AutoXGBTrainer.load()` and the Studio API unpickle model files, and unpickling can execute code. Only load models you trained yourself or got from a trusted source. The MCP server loads models only by id from its own workspace directory, never from a path supplied by the client. |
| **MCP server file access** | The MCP tools read CSV/Parquet files at paths the client supplies, with the permissions of the user running the server. Set `AUTOXGB_ALLOWED_DIRS` (colon-separated on Linux/macOS) to restrict reads to specific directories. |
| **MCP over HTTP** | `autoxgb mcp --transport streamable-http` binds to `127.0.0.1` by default and has **no authentication**. Do not expose it on a network interface without an authenticating reverse proxy. |
| **Studio API** | `autoxgb serve` binds to `127.0.0.1` by default and has no authentication. It refuses browser requests from origins other than the Studio's (`http://localhost:3000`, `http://127.0.0.1:3000`; change with `--cors-origin`) and, on loopback, `Host` headers other than `localhost`, `127.0.0.1` and `::1` (DNS rebinding). It is a single-user, local tool. Put it behind an authenticating proxy before sharing it. Uploaded datasets and models are stored unencrypted under `--data-dir`. |
| **Data in issues** | Never attach real customer, borrower or proprietary market data to issues or pull requests. |
