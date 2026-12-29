# infrastructure

Layer of bloodbox DDD architecture. See `docs/uml/README.md`.

Dependencies: domain, shared/kernel. Dependencies point inward only; CI (`scripts/check_layers.py`) fails on violations.

Modules: bwrap, oci, fingerprint, overlay, cgroup, netns, storage, registry-client, tarball, sysprobe.
