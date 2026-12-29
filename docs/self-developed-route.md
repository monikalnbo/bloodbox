# 自研路线 / Self-developed route

原则（lnbo 定）：**最好自己写，用别人的怕漏洞和后门。**
bloodbox 的运行时子系统全部自研；只借 Linux 内核机制本身
（namespace / cgroup v2 / seccomp / overlayfs 是内核接口，不是第三方代码）。
bubblewrap 只作临时验证底座，用来在自研运行时就绪前验证策略与逃逸测试
设计，文档与代码中必须标明「临时」，自研替换完成后移除。

## 哪些自研，哪些借内核机制

| 子系统 | 路线 | 说明 |
|---|---|---|
| 策略引擎 / 权限模型 | 自研 | domain/policy、permission，声明式清单、硬拒绝 |
| 容器运行时（clone/mount/pivot_root/prctl 编排） | 自研 | 直接调内核 syscall，不依赖 runc/crun/bwrap |
| namespace 隔离 | 借内核机制 | CLONE_NEW* 标志，内核实现 |
| seccomp 过滤 | 自研策略 + 内核机制 | 过滤器程序自研生成，内核执行 |
| capability 收回 | 借内核机制 | capset / PR_CAPBSET_DROP |
| cgroup v2 限额 | 借内核机制 | 写 cgroupfs 接口文件 |
| overlay 文件层 | 借内核机制 | overlayfs mount，自研层管理逻辑 |
| OCI 镜像拉取 / registry 客户端 | 自研 | HTTP 客户端自研或 Blood 官方 pkg，digest 校验自研 |
| tar / gzip 解包 | 自研或 Blood 官方包 | 官方 tar 包 + std.compress，审计后使用 |
| 层存储 / 内容寻址 | 自研 | digest 锁定、去重、GC |
| 网络（netns/veth/端口） | 自研编排 + 内核机制 | 默认无网络，opt-in 才建 |
| 日志 / 报错 / 报告 | 自研 | observability 层，规范见 logging-and-errors.md |
| 逃逸测试集 / 规则库 | 自研 | security 层，真实失败样本驱动 |
| 构建 / 编排 / 插件 | 自研（后期） | MVP 之后 |

## bwrap 临时底座与替换路线

1. 阶段 0（当前，规划）：bwrap 只用于验证逃逸测试设计与策略语义，
   不进入正式依赖清单；文档标注临时。
2. 阶段 1：自研运行时最小闭环——user/pid/mount/net namespace +
   pivot_root + capability 全收 + seccomp 默认档，逃逸测试集在自研
   运行时上全绿后，bwrap 适配层删除。
3. 阶段 2：cgroup v2 限额、overlay 层管理、OCI 拉取自研闭环。
4. 阶段 3：网络 opt-in、exec、健康检查、事件/指标。

替换判据：同一套逃逸测试集在自研运行时与 bwrap 上结果一致或更严，
且错误分类报告不退化，才允许删除 bwrap 路径。

## 供应链审计与后门防范原则

- **依赖最小化**：运行时零第三方依赖为目标；Blood 官方包逐个审计后
  才可引入，引入时记录版本、digest、审计结论。
- **不信任二进制**：所有进入仓库的二进制必须可从源码复现构建；
  发布物附 SHA-256 与构建记录。
- **源码可审计**：自研代码全部在仓内，无混淆、无生成代码黑箱；
  生成代码必须附生成器源码。
- **权限最小化**：bloodbox 自身不需要 root；需要特权的操作逐项列明
  理由，能用 unprivileged user namespace 的绝不用 root。
- **默认拒绝**：策略、网络、capability、seccomp 全部默认拒绝，
  放行必须在策略文件里显式声明；运行时不弹确认框。
- **失败不降级**：禁止 `|| true` 式吞错；错误必须分类、报根因、
  给修复建议（见 logging-and-errors.md）。
- **更新渠道**：只从本仓库 release 更新，校验签名与 digest；
  不自动执行远程脚本。
- **审计记录**：每次引入/升级依赖，在 `docs/audit-log.md` 记一行：
  日期、依赖、版本、digest、审计人、结论。

## Blood 能力核实结论（2026-12-30，本地 Blood 0.0.21 实测）

| 能力 | 结论 | 证据 |
|---|---|---|
| 子进程捕获 stdout/stderr/exit_code | ✅ 可用 | `std.sys.Process.run` + `std.sys.command`，实测调 bwrap 跑 `echo out; echo err >&2; exit 7`，三件套准确返回 out/err/7 |
| HTTP | ✅ 可用 | `std.sys.Net` socket 层 + 官方 `pkg/http`（含 TLS 包）；blood-net 已有实证 |
| JSON | ✅ 可用 | `std.json` encode/decode + `@derive(std.Json)` |
| tar | ✅ 官方包 | 官方 `tar` 包（USTAR/PAX/GNU） |
| gzip | ✅ 标准库 | `std.compress` 含 Gzip/Deflate/Zstandard |
| FFI | ✅ 可用，成本中等 | `extern service` + `ffi: Ffi { symbols: [...] }` 声明，`std.os.Libc`；调 clone/mount/seccomp 需逐个声明符号并审计 |
| 原生 syscall 绑定 | ⚠️ 无现成封装 | clone/mount/pivot_root/prctl/seccomp 无 std 封装，自研运行时走 FFI 逐个绑定，这是阶段 1 的主要工程量 |
| 子目录命名空间 | ✅ 可用 | `domain/policy/policy.blood` -> `bloodbox.domain.policy`，check/test 通过 |

本机环境实测：bubblewrap 0.9.0 可用，unprivileged user namespace
开启（`kernel.unprivileged_userns_clone=1`）；但挂载 /proc 被拒
（`Can't mount proc: Operation not permitted`），去掉 --proc 后正常。
这正是错误规则库 BB-E1002 的真实样本。

结论：Blood 写策略/编排/报告层无硬障碍；自研运行时卡点在 FFI
绑定 syscall 的工程量，不在语言能力。定位说准：当前是规划与接口
阶段，无运行时实现，不冒充已实现。
