# security

Layer of bloodbox DDD architecture. See `docs/uml/README.md`.

Dependencies: domain, shared/kernel. Dependencies point inward only; CI (`scripts/check_layers.py`) fails on violations.

Modules: escape-tests, rulebook, seccomp, capability, apparmor, audit, signing, secrets, admission, forensics.
