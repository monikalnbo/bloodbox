# application/run-container

Status: interface defined, implementation planned (planning phase; no runtime code yet).

Responsibility: run container within the application layer. Interface is defined in `run-container.blood` (namespace `bloodbox.application.run_container`); other modules communicate only through this interface.

Dependencies: domain, shared/kernel (infrastructure/security/observability via interfaces defined in domain).
