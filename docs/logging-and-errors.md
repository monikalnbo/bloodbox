# bloodbox 日志与报错规范 / Logging & error-report spec

Status: normative. Code must conform; CI checks log/error format against
this spec (`scripts/check_format.py`).

## 1. Log levels

| Level | Use |
|---|---|
| `debug` | internal steps, argv construction, rule matching |
| `info` | lifecycle: pull, run, exit, destroy |
| `warn` | degraded but continuing: stale verdict, fallback backend |
| `error` | operation failed, classified error attached |
| `fatal` | cannot continue; process exits non-zero |

Default level `info`. `--log-level` / `BLOODBOX_LOG` overrides.

## 2. Structured fields (every log record)

`ts` (RFC3339 UTC), `level`, `module` (layer/module path, e.g.
`infrastructure/bwrap`), `event` (snake_case verb), `msg` (human readable),
plus optional `container_id`, `image_digest`, `exit_code`, `elapsed_ms`,
`error_code`.

## 3. Dual channel

- Human channel (stderr, TTY): `HH:MM:SS LEVEL module event — msg`
  with color per level (debug muted, info default, warn yellow,
  error/fatal red bold). No TTY or `NO_COLOR` set: plain text, no ANSI.
- JSON channel (stdout with `--json`, or fd 3): one JSON object per line,
  fields as in §2. Agents consume this; humans never have to parse it.
- The two channels carry the same records; neither is a degraded copy.

## 4. Error pop-up (must be obvious)

Every classified error prints a prominent block on the human channel:

```
================================================================
ERROR BB-E1001  userns-forbidden
----------------------------------------------------------------
root cause : unprivileged user namespaces are disabled on this host
suggested  : sysctl kernel.unprivileged_userns_clone=1, or run on a
             host that allows unprivileged user namespaces
fingerprint: kernel=7.0.0-58-generic distro="Ubuntu 24.04.5 LTS"
             lsm=apparmor userns_clone=1
================================================================
```

Rules:
- Separator lines of `=` (64 chars) above and below; `ERROR <code> <category>`
  is the first line. On TTY the block header is red bold; without TTY it is
  plain text with the same layout (never color-only signalling).
- Fields, always present: error code, root-cause category, root cause,
  suggested fix, environment fingerprint (exactly 4 fields: kernel
  version, distro, AppArmor/SELinux state, unprivileged-userns sysctl).
- Raw stderr from the child is attached under `raw:` when present, never
  swallowed and never the only explanation.
- The same error is emitted on the JSON channel with fields `error_code`,
  `category`, `root_cause`, `suggested_fix`, `fingerprint{...}`, `raw`.

## 5. Error codes

`BB-E1xxx` host/environment, `BB-E2xxx` policy, `BB-E3xxx` image/registry,
`BB-E4xxx` runtime/backend, `BB-E5xxx` security test failure.
Codes are stable; categories are the domain error taxonomy
(`domain/error-taxonomy`).

## 6. Exit codes

| Code | Meaning |
|---|---|
| 0 | success (for `run`: workload exited 0) |
| 1 | generic failure |
| 2 | usage / manifest parse error |
| 3 | policy hard-reject (boundary locked by policy file, no prompt) |
| 4 | host environment cannot support isolation |
| 5 | escape test found a not-blocked case |
| 6 | image pull / digest verification failure |
| 128+n | workload killed by signal n (passthrough) |
| other | workload exit code passthrough for `run` |

Policy violations are hard rejects with exit 3. bloodbox never prompts
for confirmation at runtime; boundaries are locked in the policy file
beforehand.
