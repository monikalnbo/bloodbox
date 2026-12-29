# Module interfaces / 模块接口定义

Planning phase: interfaces are defined here and in each module's `.blood` placeholder. No runtime implementation yet; `implemented()` returns false everywhere. Modules communicate only through these interfaces. Dependencies point inward only (CI: `scripts/check_layers.py`).


## domain (10 modules)

| Module | Interface | Status |
|---|---|---|
| domain/policy | `Policy{ mounts, allow_network, allow_write_root, limits } ; validate(policy) -> Result<(), ClassifiedError>  // hard reject, no prompt` | interface defined, planned |
| domain/permission | `Permission{ allow_network, allow_write_root, capabilities[] } ; deny_all() ; is_default_deny(p)  // no privileged field exists` | interface defined, planned |
| domain/error-taxonomy | `enum Category{UsernsForbidden,MountDenied,SeccompBlocked,NetworkDenied,PrivilegeDenied,ForkLimit,PolicyReject,BackendMissing,Unknown} ; Classified{code,category,root_cause,suggested_fix,raw}` | interface defined, planned |
| domain/container | `Container{id,image,state,policy} ; state machine in docs/uml` | interface defined, planned |
| domain/image | `Image{name,digest,layers[]} ; digest is identity, tag is alias` | interface defined, planned |
| domain/volume | `Volume{name,source,target,readonly} ; mount policy checked by domain/policy` | interface defined, planned |
| domain/network | `NetworkMode{None,HostOptIn,Bridge} ; default None` | interface defined, planned |
| domain/resource | `ResourceLimits{memory_mb,pids_max,timeout_s,cpu_quota} ; all must be set` | interface defined, planned |
| domain/lifecycle | `Created->Running->Exited/Killed->Destroyed ; Created->Rejected` | interface defined, planned |
| domain/identity | `ContainerId / ImageDigest value types, no bare strings across layers` | interface defined, planned |

## application (10 modules)

| Module | Interface | Status |
|---|---|---|
| application/pull-image | `PullImage(ref,digest) -> Image ; digest mismatch = BB-E3xxx hard fail` | interface defined, planned |
| application/run-container | `RunContainer(manifest,argv) -> Outcome{stdout,stderr,exit_code} ; policy validate first` | interface defined, planned |
| application/exec-session | `Exec(container,argv) -> Outcome ; same policy as container` | interface defined, planned |
| application/escape-suite | `RunEscapeSuite() -> CaseResult[] ; exit 5 if any not-blocked` | interface defined, planned |
| application/build-image | `Build(manifest) -> Image (planned, post-MVP)` | interface defined, planned |
| application/compose | `Compose(manifests[]) -> Container[] (planned)` | interface defined, planned |
| application/gc | `Gc() -> freed bytes ; never deletes digest-pinned layers in use` | interface defined, planned |
| application/snapshot | `Snapshot(container) -> Image (planned)` | interface defined, planned |
| application/migrate | `Migrate(container,host) (planned)` | interface defined, planned |
| application/inspect | `Inspect(id) -> JSON report` | interface defined, planned |

## infrastructure (10 modules)

| Module | Interface | Status |
|---|---|---|
| infrastructure/bwrap | `TEMPORARY validation backend only; build_argv(policy,argv), run(...) -> {stdout,stderr,exit_code}; removed after self-developed runtime passes escape suite` | interface defined, planned |
| infrastructure/oci | `fetch_manifest(ref,digest), fetch_layer(digest) -> bytes ; verify digest before store` | interface defined, planned |
| infrastructure/fingerprint | `collect() -> {kernel,distro,lsm,userns_clone} exactly 4 fields` | interface defined, planned |
| infrastructure/overlay | `mount_overlay(lower[],upper,work,merged) via kernel overlayfs` | interface defined, planned |
| infrastructure/cgroup | `apply_limits(cgroup_path,ResourceLimits) via cgroup v2 fs` | interface defined, planned |
| infrastructure/netns | `setup_netns(mode) ; default: unshared, no interfaces except loopback down` | interface defined, planned |
| infrastructure/storage | `content-addressed layer store: put(digest,bytes), get(digest), has(digest)` | interface defined, planned |
| infrastructure/registry-client | `OCI registry HTTP client, self-developed, TLS via audited Blood pkg` | interface defined, planned |
| infrastructure/tarball | `unpack_tar_gz(bytes,target) with path-traversal hard reject` | interface defined, planned |
| infrastructure/sysprobe | `host capability probe: userns, seccomp, cgroup v2, overlayfs availability` | interface defined, planned |

## interfaces (10 modules)

| Module | Interface | Status |
|---|---|---|
| interfaces/cli | `bloodbox run|pull|escape-test|fingerprint|inspect ; exit codes per spec` | interface defined, planned |
| interfaces/json-report | `render(report) -> one JSON object, stable fields, agent channel` | interface defined, planned |
| interfaces/api | `library API mirroring application use cases` | interface defined, planned |
| interfaces/tui | `terminal UI (planned)` | interface defined, planned |
| interfaces/daemon-api | `daemon socket API (planned; daemonless first)` | interface defined, planned |
| interfaces/events-api | `event stream subscription (planned)` | interface defined, planned |
| interfaces/metrics-api | `metrics endpoint (planned)` | interface defined, planned |
| interfaces/plugin-api | `plugin interface, sandboxed by same policy (planned)` | interface defined, planned |
| interfaces/config-api | `manifest parse/validate, schema versioned` | interface defined, planned |
| interfaces/completion | `shell completion generation` | interface defined, planned |

## observability (10 modules)

| Module | Interface | Status |
|---|---|---|
| observability/logging | `log(level,module,event,msg,fields) dual channel human+JSON` | interface defined, planned |
| observability/error-report | `render(ClassifiedError,fingerprint) prominent block + JSON line` | interface defined, planned |
| observability/metrics | `counters/histograms, no external dependency` | interface defined, planned |
| observability/tracing | `span per use case, structured fields` | interface defined, planned |
| observability/health | `healthcheck definition + probe result` | interface defined, planned |
| observability/events | `lifecycle events, append-only` | interface defined, planned |
| observability/log-driver | `stdout/stderr capture routing, rotation` | interface defined, planned |
| observability/diagnostics | `doctor: host probe + fingerprint + classified fixes` | interface defined, planned |
| observability/crash-report | `crash bundle: fingerprint, policy, raw stderr, versions` | interface defined, planned |
| observability/audit-log | `append-only audit records for policy decisions` | interface defined, planned |

## security (10 modules)

| Module | Interface | Status |
|---|---|---|
| security/escape-tests | `Case{id,attempt,script} ; verdict(case,exit_code,stdout) -> blocked|not-blocked+reason ; 6 cases defined` | interface defined, planned |
| security/rulebook | `classify(stderr,exit_code) -> {code,category,root_cause,suggested_fix} ; 5 high-frequency rules first` | interface defined, planned |
| security/seccomp | `default-deny syscall profile generation, named allowlist only` | interface defined, planned |
| security/capability | `drop all capabilities, bounding set cleared` | interface defined, planned |
| security/apparmor | `AppArmor profile generation/detection (planned)` | interface defined, planned |
| security/audit | `security audit checklist + records` | interface defined, planned |
| security/signing | `image signature verification (planned)` | interface defined, planned |
| security/secrets | `secret injection via tmpfs, never in image layers (planned)` | interface defined, planned |
| security/admission | `admission checks before run: policy, digest, signature` | interface defined, planned |
| security/forensics | `post-incident evidence bundle (planned)` | interface defined, planned |

## shared (10 modules)

| Module | Interface | Status |
|---|---|---|
| shared/kernel-types | `shared value types, no logic` | interface defined, planned |
| shared/error-codes | `BB-Exxxx stable codes, see logging spec section 5` | interface defined, planned |
| shared/exit-codes | `exit code convention, see logging spec section 6` | interface defined, planned |
| shared/ids | `id generation/parsing` | interface defined, planned |
| shared/time | `timestamps RFC3339 UTC` | interface defined, planned |
| shared/bytes-fmt | `human byte formatting` | interface defined, planned |
| shared/json-util | `JSON escape/encode helpers` | interface defined, planned |
| shared/result | `Result conventions, classified errors only` | interface defined, planned |
| shared/version | `bloodbox + Blood toolchain version reporting` | interface defined, planned |
| shared/testkit | `test helpers, escape-case fixtures` | interface defined, planned |
