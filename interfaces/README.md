# interfaces

Layer of bloodbox DDD architecture. See `docs/uml/README.md`.

Dependencies: application, observability, shared/kernel. Dependencies point inward only; CI (`scripts/check_layers.py`) fails on violations.

Modules: cli, json-report, api, tui, daemon-api, events-api, metrics-api, plugin-api, config-api, completion.
