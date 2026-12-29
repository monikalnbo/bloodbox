# bloodbox

用 Blood 写的容器策略与编排层：默认拒绝特权、开箱带逃逸验证报告的
安全容器外壳，专为 AI Agent 跑不可信代码设计。

**定位说准：** 不是强隔离沙箱。容器共享宿主内核，宿主内核漏洞不在
防护范围（那是 gVisor / Firecracker 的位置）。没有特权模式。策略边界
提前锁在清单文件里，越界硬拒绝，运行时不弹确认框。

**当前状态：规划与接口定义阶段。** 尚无运行时实现，每个模块的
`implemented()` 都返回 `false`。本仓现在包含架构、UML、模块接口、
日志/报错规范与自研路线。bubblewrap 只作临时验证底座出现在规划里，
自研运行时通过同一套逃逸测试后移除。

原则：**最好自己写，用别人的怕漏洞和后门。** 运行时子系统全部自研，
只借 Linux 内核机制（namespace / cgroup v2 / seccomp / overlayfs）。
子系统表、供应链审计、依赖最小化、Blood 能力核实结论见
`docs/self-developed-route.md`。

## 架构

七层 DDD，每层 10+ 模块（共 70 个），依赖只能向内，CI 校验：

- `domain/` 策略、权限、错误分类、容器、镜像、卷、网络、资源、生命周期、身份
- `application/` 拉镜像、跑容器、exec、逃逸测试、构建、编排、GC、快照、迁移、inspect
- `infrastructure/` bwrap（临时）、OCI、环境指纹、overlay、cgroup、netns、存储、registry、tarball、sysprobe
- `interfaces/` CLI、JSON 报告、API、TUI、daemon API、事件、指标、插件、配置、补全
- `observability/` 日志、报错、指标、追踪、健康检查、事件、日志驱动、诊断、崩溃报告、审计日志
- `security/` 逃逸测试、规则库、seccomp、capability、AppArmor、审计、签名、密钥、准入、取证
- `shared/` 内核类型、错误码、退出码、ID、时间、字节格式、JSON 工具、Result、版本、测试工具

## 文档

- `docs/uml/README.md` 系统上下文、七层模块图、核心类图、时序图
  （拉镜像/跑进程/逃逸测试/报错弹出）、容器生命周期状态图 + 深色 SVG 总览
- `docs/interfaces.md` 每模块接口定义
- `docs/logging-and-errors.md` 日志分级、结构化字段、人类+JSON 双通道、
  醒目报错弹出、错误码、退出码
- `docs/self-developed-route.md` 自研与借内核机制、bwrap 临时底座替换
  路线、供应链审计、Blood 能力核实
- `docs/audit-log.md` 依赖审计记录

## MVP（实现阶段，未开始）

1. 拉 OCI 镜像，digest 锁定。
2. 受限跑进程：假 root、只读根、capability 全收、seccomp、cgroup 限额。
3. 逃逸测试集进 CI，逐条拦截/未拦截+原因。
4. 声明式清单一键复现/销毁环境。

## 许可证

APACHENC-1.0（source-available），与 Blood 五包一致。
