# observability

Layer of bloodbox DDD architecture. See `docs/uml/README.md`.

Dependencies: shared/kernel. Dependencies point inward only; CI (`scripts/check_layers.py`) fails on violations.

Modules: logging, error-report, metrics, tracing, health, events, log-driver, diagnostics, crash-report, audit-log.
