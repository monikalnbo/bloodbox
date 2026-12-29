# bloodbox

A Blood-native container policy and orchestration layer: default-deny
isolation for AI agents running untrusted code, with an escape-test
report out of the box.

**Honest positioning:** bloodbox is a security container shell, not a
strong-isolation sandbox. Containers share the host kernel; host kernel
vulnerabilities are out of scope (that is gVisor / Firecracker territory).
There is no privileged mode. Policy boundaries are locked in a manifest
beforehand and violations are hard rejects — bloodbox never prompts at
runtime.

**Status: planning and interface definition.** No runtime implementation
yet; every module's `implemented()` returns `false`. This repository
currently contains the architecture, UML, module interfaces, logging /
error-report spec, and the self-developed route. bubblewrap appears only
as a temporary validation backend in the plan and will be removed once
the self-developed runtime passes the same escape suite.

Principle: **build it ourselves; other people's code may carry
vulnerabilities and backdoors.** Runtime subsystems are self-developed;
only Linux kernel mechanisms (namespaces, cgroup v2, seccomp, overlayfs)
are borrowed. See `docs/self-developed-route.md` for the subsystem table,
supply-chain audit principles, dependency minimisation, and the verified
Blood capability assessment.

## Architecture

Seven DDD layers, 10+ modules each (70 modules), dependencies point
inward only, enforced in CI:

- `domain/` policy, permission, error-taxonomy, container, image, volume,
  network, resource, lifecycle, identity
- `application/` pull-image, run-container, exec-session, escape-suite,
  build-image, compose, gc, snapshot, migrate, inspect
- `infrastructure/` bwrap (temporary), oci, fingerprint, overlay, cgroup,
  netns, storage, registry-client, tarball, sysprobe
- `interfaces/` cli, json-report, api, tui, daemon-api, events-api,
  metrics-api, plugin-api, config-api, completion
- `observability/` logging, error-report, metrics, tracing, health,
  events, log-driver, diagnostics, crash-report, audit-log
- `security/` escape-tests, rulebook, seccomp, capability, apparmor,
  audit, signing, secrets, admission, forensics
- `shared/` kernel-types, error-codes, exit-codes, ids, time, bytes-fmt,
  json-util, result, version, testkit

## Docs

- `docs/uml/README.md` — system context, seven-layer module map, core
  class diagram, sequence diagrams (pull, run, escape suite, error
  pop-up), container lifecycle state diagram (Mermaid) +
  `docs/uml/overview.svg` dark overview
- `docs/interfaces.md` — every module's interface definition
- `docs/logging-and-errors.md` — log levels, structured fields, human +
  JSON dual channel, prominent error pop-up, error codes, exit codes
- `docs/self-developed-route.md` — self-developed vs kernel mechanisms,
  temporary bwrap replacement route, supply-chain audit, Blood
  capability verification
- `docs/audit-log.md` — dependency audit records

## MVP (implementation phase, not started)

1. Pull an OCI image, digest-pinned.
2. Run a process restricted: fake root, read-only root, capabilities
   dropped, seccomp, cgroup limits.
3. Escape test suite in CI with per-case blocked / not-blocked + reason.
4. Declarative manifest: reproduce and destroy an environment in one step.

## License

APACHENC-1.0 (source-available), same as the Blood packages.
