# application

Layer of bloodbox DDD architecture. See `docs/uml/README.md`.

Dependencies: domain, shared/kernel (infrastructure/security/observability via interfaces defined in domain). Dependencies point inward only; CI (`scripts/check_layers.py`) fails on violations.

Modules: pull-image, run-container, exec-session, escape-suite, build-image, compose, gc, snapshot, migrate, inspect.
