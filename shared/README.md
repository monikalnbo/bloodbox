# shared

Layer of bloodbox DDD architecture. See `docs/uml/README.md`.

Dependencies: nothing (kernel). Dependencies point inward only; CI (`scripts/check_layers.py`) fails on violations.

Modules: kernel-types, error-codes, exit-codes, ids, time, bytes-fmt, json-util, result, version, testkit.
