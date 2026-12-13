# Contributing to AutoXGBoost

Thanks for helping. Bug reports, docs fixes, new finance templates, integrations
and validation improvements are all welcome.

## Set up

```bash
git clone https://github.com/esploro-group/autoxgb.git
cd autoxgb
uv sync --all-extras          # core + dev + mcp + integrations
uv run pre-commit install     # optional
```

The Studio UI lives in `studio-ui/dashboard` (Vue 3 + Vite):

```bash
cd studio-ui/dashboard && npm ci && npm run dev
```

## Before you open a pull request

```bash
OMP_NUM_THREADS=1 uv run pytest   # full suite, about 2 minutes on one core (what CI runs)
uv run ruff check src tests
cd studio-ui/dashboard && npm run build   # if you touched the UI
```

- Put unit tests in `tests/unit/`, integration tests in `tests/integration/`,
  MCP tests in `tests/mcp/`. Keep `n_trials` tiny (2-3) in tests.
- New features need a test. Bug fixes need a test that failed before the fix.
- Mark anything that takes more than ~10 s with `@pytest.mark.slow`.
- Tests that need network access must skip cleanly when offline.

## Ground rules for finance-facing code

- **No look-ahead.** Anything that touches time-ordered data must fit
  preprocessing, encoders and models on past rows only. If you add a validation
  scheme, add a test that asserts test windows start after train windows end.
- **No invented numbers.** Docs and examples may only quote metrics produced by
  code in this repo, with the dataset and settings that produced them.
- **No advice framing.** AutoXGBoost estimates models; it does not recommend
  trades, credit decisions or investments. Keep docs and tool descriptions that way.
- **No private data.** Use synthetic data or datasets whose licence allows
  redistribution (or download them at runtime).

## Commit style

Short imperative subject line (`Add walk-forward gap to CLI`), a body that
explains *why* when it is not obvious. One logical change per commit.

## Licence

By contributing you agree that your contributions are licensed under the
[MIT License](LICENSE).
