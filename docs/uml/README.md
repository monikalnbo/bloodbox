# bloodbox UML

Diagrams are Mermaid in Markdown (renderable on GitHub). The dark overview
SVG is `overview.svg` (background `#18181B`, foreground `#F4F4F5`, line
`#71717A`, muted `#A1A1AA`, surface `#27272A`, border `#3F3F46`, Inter).

## 1. System context

```mermaid
flowchart LR
    Agent["AI Agent / developer"] -->|CLI + declarative manifest| BB["bloodbox\nBlood policy + orchestration layer"]
    BB -->|structured JSON report| Agent
    BB -->|argv, no shell| BW["bubblewrap\n(unprivileged user namespace)"]
    BW --> NS["Linux kernel\nnamespaces / seccomp / cgroups v2 / overlayfs"]
    BB -.->|OCI pull, digest-pinned| REG["OCI registry"]
    BB -.->|future pluggable backend| CR["crun / runc / microVM"]
    NS --> Workload["untrusted workload process"]
```

bloodbox is a security container shell, not a strong-isolation sandbox:
containers share the host kernel, so host kernel vulnerabilities are out
of scope (that is gVisor / Firecracker territory).

## 2. Seven layers, 10+ modules each

Dependency rule: dependencies point inward only.
`interfaces -> application -> domain`, `infrastructure -> domain`,
`security -> domain`, `observability -> shared`, everything may use
`shared/kernel`. `domain` depends on `shared/kernel` only.

```mermaid
flowchart TB
    subgraph interfaces
        cli --- json_report --- api --- tui --- daemon_api --- events_api --- metrics_api --- plugin_api --- config_api --- completion
    end
    subgraph application
        pull_image --- run_container --- exec_session --- escape_suite --- build_image --- compose --- gc --- snapshot --- migrate --- inspect
    end
    subgraph domain
        policy --- permission --- error_taxonomy --- container --- image --- volume --- network --- resource --- lifecycle --- identity
    end
    subgraph infrastructure
        bwrap --- oci --- fingerprint --- overlay --- cgroup --- netns --- storage --- registry_client --- tarball --- sysprobe
    end
    subgraph security
        escape_tests --- rulebook --- seccomp --- capability --- apparmor --- audit --- signing --- secrets --- admission --- forensics
    end
    subgraph observability
        logging --- error_report --- metrics --- tracing --- health --- events --- log_driver --- diagnostics --- crash_report --- audit_log
    end
    subgraph shared
        kernel_types --- error_codes --- exit_codes --- ids --- time --- bytes_fmt --- json_util --- result --- version --- testkit
    end
    interfaces --> application
    application --> domain
    infrastructure --> domain
    security --> domain
    observability --> shared
    domain --> shared
```

Module map (status in each module README: implemented / skeleton / planned):

| Layer | Modules |
|---|---|
| domain | policy, permission, error-taxonomy, container, image, volume, network, resource, lifecycle, identity |
| application | pull-image, run-container, exec-session, escape-suite, build-image, compose, gc, snapshot, migrate, inspect |
| infrastructure | bwrap, oci, fingerprint, overlay, cgroup, netns, storage, registry-client, tarball, sysprobe |
| interfaces | cli, json-report, api, tui, daemon-api, events-api, metrics-api, plugin-api, config-api, completion |
| observability | logging, error-report, metrics, tracing, health, events, log-driver, diagnostics, crash-report, audit-log |
| security | escape-tests, rulebook, seccomp, capability, apparmor, audit, signing, secrets, admission, forensics |
| shared | kernel-types, error-codes, exit-codes, ids, time, bytes-fmt, json-util, result, version, testkit |

## 3. Core class diagram

```mermaid
classDiagram
    class Policy {
        +Mount[] mounts
        +Permission permissions
        +NetworkMode network
        +ResourceLimits limits
        +validate() Result
    }
    class Permission {
        +bool allow_network
        +bool allow_write_root
        +str[] capabilities
        +deny_by_default() bool
    }
    class Container {
        +Id id
        +ImageRef image
        +ContainerState state
        +Policy policy
    }
    class Image {
        +str name
        +str digest
        +Layer[] layers
    }
    class EscapeTest {
        +str id
        +str attempt
        +Verdict expected
        +run() EscapeResult
    }
    class EscapeResult {
        +Verdict verdict
        +str reason
        +ErrorCategory category
    }
    class ErrorCategory {
        <<enumeration>>
        UsernsForbidden
        MountDenied
        SeccompBlocked
        NetworkDenied
        PrivilegeDenied
        ForkLimit
        Unknown
    }
    class ClassifiedError {
        +str code
        +ErrorCategory category
        +str root_cause
        +str suggested_fix
        +Fingerprint fingerprint
    }
    Policy --> Permission
    Container --> Policy
    Container --> Image
    EscapeTest --> EscapeResult
    EscapeResult --> ErrorCategory
    ClassifiedError --> ErrorCategory
```

## 4. Sequence: pull image

```mermaid
sequenceDiagram
    actor Agent
    participant CLI as interfaces/cli
    participant App as application/pull-image
    participant OCI as infrastructure/oci
    participant Reg as OCI registry
    Agent->>CLI: bloodbox pull image@sha256:...
    CLI->>App: PullImage(ref, digest)
    App->>OCI: fetch manifest by digest
    OCI->>Reg: GET manifest + layers
    Reg-->>OCI: tar.gz layers
    OCI-->>App: verified digest, stored layers
    App-->>CLI: JSON report (digest, bytes, elapsed)
    CLI-->>Agent: exit 0
```

## 5. Sequence: run process

```mermaid
sequenceDiagram
    actor Agent
    participant CLI as interfaces/cli
    participant App as application/run-container
    participant Dom as domain/policy
    participant BW as infrastructure/bwrap
    Agent->>CLI: bloodbox run --manifest box.toml -- cmd
    CLI->>App: RunContainer(manifest, argv)
    App->>Dom: validate policy (deny by default)
    alt policy violation
        Dom-->>App: hard reject, ClassifiedError
        App-->>CLI: error report, exit 3
    else ok
        App->>BW: exec bwrap argv (no shell)
        BW-->>App: stdout, stderr, exit_code
        App-->>CLI: JSON report
        CLI-->>Agent: workload exit code passthrough
    end
```

## 6. Sequence: escape suite report

```mermaid
sequenceDiagram
    actor Agent
    participant App as application/escape-suite
    participant Sec as security/escape-tests
    participant BW as infrastructure/bwrap
    participant Obs as observability/error-report
    Agent->>App: bloodbox escape-test
    loop each of 5+ cases
        App->>Sec: case definition
        Sec->>BW: attempt inside restricted box
        BW-->>Sec: stdout, stderr, exit_code
        Sec-->>App: blocked / not-blocked + reason
    end
    App->>Obs: render report with environment fingerprint
    Obs-->>Agent: per-case verdict + reason, exit 0 only if all blocked
```

## 7. Sequence: error pop-up

```mermaid
sequenceDiagram
    participant Mod as any module
    participant Rule as security/rulebook
    participant Obs as observability/error-report
    participant User
    Mod->>Rule: raw stderr / exit code / signal
    Rule-->>Mod: error code + category + suggested fix
    Mod->>Obs: ClassifiedError + fingerprint(4 fields)
    Obs->>User: prominent block (color on TTY, plain otherwise)
    Obs->>User: JSON channel line for agents
```

## 8. Container lifecycle state diagram

```mermaid
stateDiagram-v2
    [*] --> Created: manifest validated
    Created --> Running: bwrap exec
    Running --> Exited: workload exit / signal
    Running --> Killed: limit exceeded / timeout
    Exited --> Destroyed: overlay + temp removed
    Killed --> Destroyed
    Created --> Rejected: policy hard-reject
    Rejected --> [*]
    Destroyed --> [*]
```

## Module relations / 模块关系图

![relations](relations.png)

Source: [relations.svg](relations.svg) — solid=dependency, dashed=call, thick arrow=data flow.
