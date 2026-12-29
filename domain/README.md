# domain

Layer of bloodbox DDD architecture. See `docs/uml/README.md`.

Dependencies: shared/kernel only. Dependencies point inward only; CI (`scripts/check_layers.py`) fails on violations.

Modules: policy, permission, error-taxonomy, container, image, volume, network, resource, lifecycle, identity.
