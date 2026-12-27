# Isolated AI agent practice

Educational AI benchmark completed with an AI assistant using Boot.dev. This is not a production agent, security guarantee, or evidence of independent human mastery. Do not connect it to real projects, personal files, credentials, or production systems.

The example uses a dedicated zero-credit, zero-limit OpenRouter account, pinned free model, runtime cost metadata, daily quota checks, bounded loops, strict tool dispatch, and a synthetic arithmetic fixture. The API credential is intentionally absent. API access requires an explicit environment variable or local ignored .env and verified free-only key; don't use a paid or shared key.

Linux execution is deliberately limited to the synthetic calculator and requires installed bubblewrap/unshare support. Filesystem and network namespaces, read-only calculator mount, cleared child environment, path/symlink checks and process limits are additional defenses, not a claim of robust production isolation. The only allowed source repair is a typed, AST-validated plus-precedence change. Refuses unsupported execution rather than falling back to an unrestricted process.

The benchmark's actual model fixed a deliberately introduced precedence error, reducing 20 to 17 for 3 + 7 * 2; all nine original calculator checks passed. The final response was interrupted by an intermittent read-only quota lookup; the repaired result and test suite were independently rerun and passed. Provider's final metadata: $0 billed, 42/50 daily free requests consumed. The calculator included here is a separately authored fixture with its own nine regression checks, not a copy of the course demonstration files.

## Local offline checks

Use Python 3.12+ and uv. Run calculator tests with `uv run calculator/tests.py`. Run agent-boundary regressions with `uv run test_agent_boundaries.py`. The latter requires Linux user/network namespaces and bubblewrap. These tests use no model calls.

No deployment or external use is recommended.
