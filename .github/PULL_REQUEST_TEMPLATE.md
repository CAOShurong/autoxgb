## What and why

<!-- One or two sentences. Link the issue if there is one (Fixes #123). -->

## How it was tested

<!-- Commands you ran and what they showed. For bug fixes, a test that failed before the fix. -->

## Checklist

- [ ] `OMP_NUM_THREADS=1 uv run pytest` passes
- [ ] `uv run ruff check src tests examples` and `uv run black --check src tests examples` pass
- [ ] `uv run mypy src` passes
- [ ] If the Studio changed: `cd studio-ui/dashboard && npm run build` (type-checks, then builds)
- [ ] Time-ordered code fits only on past rows (no look-ahead), with a test
- [ ] Any metric quoted in docs was produced by code in this repo, with the data and settings named
- [ ] `CHANGELOG.md` updated under `[Unreleased]` for user-visible changes
- [ ] No real customer, borrower or proprietary data in code, tests or fixtures
