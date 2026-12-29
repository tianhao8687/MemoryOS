# MemoryOS

**Local-first memory and reality layer for coding agents.**

MemoryOS V2.3 是一个面向编码 Agent 的本地优先长期记忆系统。它不是把聊天记录简单塞进向量数据库，而是尝试回答更难的问题：

- 这条信息现在还是真的吗？
- 当时知道的事实是什么？
- 代码已经变了，旧记忆是不是过期了？
- 两条记忆冲突时，应该相信哪一条？
- Agent 每一轮到底需要看到多少记忆，而不是把所有历史都重新塞回上下文？

MemoryOS 把 **Memory（记忆）**、**Current Truth（当前事实）**、**Evidence（证据）**、**Temporal History（时间历史）**、**Git Freshness（代码新鲜度）** 和 **Context Compilation（上下文编译）** 放在同一套本地数据层中，并通过 MCP、HTTP、CLI 和 React Workbench 暴露给 Agent 与用户。

当前源码版本：`2.3.0`

---

## 为什么做 MemoryOS

普通 Agent 很擅长处理“现在这一轮”的上下文，但长期使用时会遇到几个真实问题：

1. **记住了，但记错版本。**
   例如项目曾经使用 PostgreSQL 17，后来升级到 PostgreSQL 18。如果旧记忆和新记忆同时被召回，Agent 反而更容易出错。

2. **知道结论，却不知道证据来自哪里。**
   MemoryOS 保存 Source（来源）、Claim（事实声明）和 Evidence（证据），让记忆可以追溯，而不是只剩一段摘要。

3. **代码已经变了，记忆还停留在过去。**
   MemoryOS 会结合 Git 和 Source Anchor（源码锚点）判断记忆是 `fresh`、`moved`、`suspect`、`stale` 还是 `unknown`。

4. **上下文越多，不一定越好。**
   V2.3 新增 Minimum Sufficient Context（最小充分上下文）能力，目标是在满足任务所需证据的前提下，减少重复记忆、无关历史和工具 Schema 带来的上下文成本。

---

## V2.3 核心能力

### 1. 长期记忆与作用域隔离

MemoryOS 保留多级 Scope（作用域）和多种 Memory Type（记忆类型），支持 repository、workspace 等不同范围的记忆隔离。

不同项目、不同工作区之间的记忆不会因为关键词相似就自动混在一起。

### 2. Current Truth（当前事实）

MemoryOS 不只返回“搜到了什么”，还会尝试判断当前事实状态：

- `resolved`：已经得到可采用的当前事实
- `contested`：存在未解决冲突
- `stale`：证据或代码已经明显过期
- `unknown`：现有信息不足

新事实可以 supersede（取代）旧事实，但旧版本不会被直接删除，因此仍然可以重建历史。

### 3. 双时态历史

ClaimIdentity（事实身份）和 ClaimVersion（事实版本）分离，并保存：

- `transaction_from / transaction_to`：系统什么时候知道这件事
- `valid_from / valid_to`：这件事在现实中什么时候有效

因此 MemoryOS 可以区分：

> “现在是什么？”

和：

> “当时我们知道的是什么？”

### 4. Git-aware Freshness（Git 感知的新鲜度）

对于代码相关记忆，MemoryOS 会保存 Source Anchor（源码锚点），并结合 Git 变化判断原证据是否仍然可靠。

Python、TypeScript、JavaScript、Rust 支持 Tree-sitter（语法树解析）锚点；其他语言使用受限的 snippet/context hash（代码片段与上下文哈希）作为降级方案。

### 5. Retrieval 2.0（检索 2.0）

检索流程被拆成明确阶段：

`candidate retrieval → fusion → governance scoring → rerank → diversity`

即：

`候选召回 → 多通道融合 → 治理评分 → 重排 → 去冗余`

生产默认仍使用冻结的 FTS、vector、graph、temporal 基线，并保留明确的降级路径。

### 6. Minimum Sufficient Context（最小充分上下文）

V2.3 新增三种 Context Compiler（上下文编译器）模式：

- `legacy`：兼容旧行为，当前默认
- `msc_shadow`：计算 MSC，但只记录诊断，不改变生产返回
- `msc`：返回瘦化后的最小充分上下文

MSC 会考虑：

- task intent（任务意图）
- truth / freshness（事实状态与新鲜度）
- evidence coverage（证据覆盖）
- utility / cost（价值与成本）
- token budget（Token 预算）
- conflict safety（冲突安全）

在证据门禁没有通过前，MemoryOS **不会自动把 MSC 或 learned retrieval profile 切成默认生产策略**。

### 7. Delta Context（增量上下文）

调用方可以传入 `previous_context_id`，让 MemoryOS 判断这一轮到底发生了什么变化。

如果 Delta（增量）已经不划算、上下文状态不完整或策略发生变化，系统会自动回退到 Full Rebase（完整重建）。

### 8. sqlite-vec（SQLite 向量扩展）

V2.3 支持持久化 sqlite-vec namespace（向量命名空间），按 provider / model / dimension 隔离。

如果扩展不可用，系统有明确的 Exact NumPy（精确 NumPy 检索）降级路径，不会因为 ANN（近似最近邻）不可用而阻止 MemoryOS 启动。

### 9. MCP Profiles（MCP 工具配置档）

V2.3 提供固定 Profile：

- `all`
- `core`
- `context`
- `governance`
- `debug`

其中 `context` 只暴露 `memory_context`，适合希望减少每轮工具 Schema 重复发送成本的只读 Agent。

当前兼容 `all` Profile 共提供 12 个 stdio MCP 工具。

---

## Windows 2.3.0 构建状态

MemoryOS V2.3.0 已经在真实 Windows runner 上完成 PyInstaller（Python 打包）构建，并通过 packaged production smoke test（发行包生产冒烟测试）。

已经验证：

- V1 `0001_initial` 数据库可自动迁移到 `0005_context_efficiency`
- 旧数据在迁移后仍然存在
- HTTP API 可启动
- React UI 可访问
- CLI 可执行
- MCP Profile 与工具集合正确
- sqlite-vec runtime 已打包
- Tree-sitter runtime 已打包
- 重启后数据仍然持久化
- 前端生产资源已包含在发行目录中

当前 Windows 构建形式为 PyInstaller `onedir`（单目录发行）。**必须保留整个 `MemoryOS` 目录，不能只复制 `MemoryOS.exe`。**

> 当前构建已经验证可用，但在正式 merge / tag / GitHub Release 之前，应称为 verified build artifact（已验证构建产物），而不是已经发布的正式 Release（二进制正式版本）。

---

## Windows 发行包运行

解压完整发行目录后：

```powershell
.\MemoryOS\MemoryOS.exe --data-dir .\memoryos-data serve
```

如果不希望启动后自动打开浏览器：

```powershell
.\MemoryOS\MemoryOS.exe --data-dir .\memoryos-data serve --no-open
```

查看状态：

```powershell
.\MemoryOS\MemoryOS.exe --data-dir .\memoryos-data status --json
```

未传 `--data-dir` 时，Windows 默认数据目录为：

```text
%LOCALAPPDATA%\MemoryOS
```

也可以通过 `MEMORYOS_HOME` 覆盖默认目录。

---

## 从源码运行

要求：

- Python 3.12
- Node.js 20.19+
- pnpm 11

Windows PowerShell：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

Set-Location web
pnpm install --frozen-lockfile
pnpm build
Set-Location ..

.\.venv\Scripts\python.exe -m memoryos --data-dir .\data serve --no-open
```

如果需要可选 ANN（近似最近邻）能力：

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[ann]"
```

---

## 常用 CLI

```powershell
# 查看状态
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data status --json

# 提议一条记忆
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data propose `
  --repo my-repo `
  --title "Use FastAPI" `
  --content "Use FastAPI for the local API."

# 查询当前事实
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data current-truth `
  --query "backend framework"

# 调试最终上下文
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data debug-context `
  "current backend constraints" `
  --repo my-repo

# 运行记忆 consolidation（整合）
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data consolidate `
  --scope-key my-repo

# 重建向量索引
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data vector-rebuild

# 根据当前仓库刷新某条代码记忆
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data refresh `
  <memory-id> `
  --repository-path C:\path\to\repo

# 备份
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data backup `
  --output .\backup.zip
```

完整命令：

```powershell
python -m memoryos --help
```

---

## DeepSeek Harness 集成

DeepSeek Harness 的 MemoryOS 集成已经拆分为独立项目：

[dsh-memoryos](https://github.com/tianhao8687/dsh-memoryos)

当前已验证的能力包括：

- 安装与卸载
- Full / Progressive / Explain / Delta 模式
- 自然语言“开启 OS / 关闭 OS”
- 开关状态跨重启保存
- 严格 `no_memory` 模式保持零 MemoryOS Schema
- 跨 Session 写入与重新召回
- Current Truth 更新
- 活动上下文被淘汰后仍可从长期记忆恢复信息

需要强调：这些结果证明了集成链路和部分效率信号，但**目前没有足够的跨任务证据证明 MemoryOS 会稳定提高所有真实 Agent 的成功率**。

完整证据边界见：

- [DeepSeek Harness 实测总览](docs/DEEPSEEK_HARNESS_EVIDENCE.md)
- [Context Efficiency Benchmark](benchmarks/context_efficiency/README.md)

---

## 验证与证据

MemoryOS 区分“功能可用”和“模型效果已经被证明”。

当前可以明确声称：

- 数据库迁移链路可工作
- 记忆写入、读取和重启持久化可工作
- Current Truth / conflict / temporal history 的确定性路径有测试覆盖
- Windows 2.3.0 发行目录可以真实构建并通过 package smoke
- MSC dry-run 与 Context Efficiency 执行器可以复现

当前**不能**声称：

- learned retrieval profile 已经达到生产激活标准
- MSC 已经被真实多模型证据证明应默认开启
- MemoryOS 可以普遍提高任意 Agent、任意代码任务的成功率
- 当前校准数据已经足够支持自动 promotion（自动晋升）

详细报告：

- [V2.3 Minimum Sufficient Context](docs/MINIMUM_SUFFICIENT_CONTEXT.md)
- [V2.2 Hardening Report](HARDENING_REPORT.md)
- [V2.1 Acceptance](docs/ACCEPTANCE.md)
- [Development Problems Retrospective](docs/DEVELOPMENT_PROBLEMS_RETROSPECTIVE.md)
- `docs/verification/v2.1/`
- `docs/verification/v2.2/`
- `docs/verification/v2.3/`

---

## AI calibration readiness

下面这一段由项目脚本自动维护，不应手工修改。

<!-- MEMORYOS:READINESS:START -->
### AI calibration readiness (自动生成)

> 单一事实源: `benchmarks/ai_calibration_v1/readiness.json`。请运行 `python scripts/sync_project_status.py --write` 更新本段; 不要手工修改。

- 状态: `protocol_ready_evidence_pending`
- 生产 profile: `inactive`; 生产权重冻结: `yes`
- 有效 real-agent 配对: `9`
- AI Jury 有效覆盖: `1` 个模型家族 / `1` 个 provider
- Sealed promotion: `0` tasks / `0` repositories / `0` sequences; 批准: `no`

当前阻塞:

1. Need order-swapped pairwise votes from at least three genuinely distinct model families and providers.
2. Need usable train labels across at least three training repositories plus repository-held-out development observations; both the cross-repository and adaptive label-seeking pairs had unchanged outcomes and create no new labels.
3. Need a repository-held-out candidate profile trained without safety-gate leakage.
4. Need paired real-agent frozen-baseline/candidate shadow runs bound to that profile.
5. Need at least 50 sealed tasks across three repositories, ten sequences, and two unseen agent models with complete paired cost data.
6. Need a passing explicit promotion decision before any atomic activation can be considered.
<!-- MEMORYOS:READINESS:END -->

---

## 数据与安全边界

MemoryOS 采用 local-first（本地优先）设计。

- SQLite 是主要事实源
- HTTP 默认只绑定 loopback（本机回环地址）
- 浏览器写操作使用 HttpOnly 同源 cookie
- 外部写客户端使用 `<data-dir>\auth.token`
- Forget（忘却）默认采用逻辑治理流程，而不是无审计地直接改写历史
- Source、Claim、Conflict、Feedback、Consolidation 都保留审计信息

MemoryOS 不是权限系统，也不是云端密钥托管服务。部署到多用户、远程网络或不受信任环境时，需要在 MemoryOS 外层增加对应的认证、访问控制和网络隔离。

---

## 项目结构

```text
memoryos/                Python backend / core engine
web/                     React Workbench
scripts/                 build, verification and benchmark scripts
benchmarks/              benchmark inputs and execution protocols
docs/                    design, evidence and verification documents
integrations/            integration-related assets
.github/workflows/        CI and Windows packaging workflows
```

---

## 开发检查

后端：

```powershell
python -m ruff check memoryos tests scripts
python -m ruff format --check memoryos tests scripts
python -m mypy memoryos
python -m pytest -q
```

前端：

```powershell
Set-Location web
pnpm typecheck
pnpm lint
pnpm test
pnpm build
```

Windows 打包：

```powershell
python scripts/build_windows.py
```

发行包验证：

```powershell
python scripts/production_smoke.py --distribution .\release\MemoryOS
```

V2.3 clean-main smoke：

```powershell
python scripts/main_release_smoke.py --distribution .\release\MemoryOS
```

---

## 当前定位

MemoryOS V2.3 更适合被理解为：

> **一个面向长期编码 Agent 的本地事实与记忆基础层。**

它当前最成熟的部分不是“AI 自动替你决定一切”，而是：

- 把长期记忆保存下来
- 让事实有来源
- 让版本变化可追踪
- 让冲突可见
- 让旧代码记忆能够失效
- 让 Agent 只拿到与当前任务真正相关的证据
- 对尚未被真实模型证据证明的优化保持默认关闭

这也是 V2.3 的设计原则：**先保证记忆可信，再追求记忆更聪明。**

---

## 相关文档

- [Minimum Sufficient Context](docs/MINIMUM_SUFFICIENT_CONTEXT.md)
- [DeepSeek Harness Evidence](docs/DEEPSEEK_HARNESS_EVIDENCE.md)
- [Development Problems Retrospective](docs/DEVELOPMENT_PROBLEMS_RETROSPECTIVE.md)
- [V2.2 Hardening Report](HARDENING_REPORT.md)
- [V2.1 Acceptance](docs/ACCEPTANCE.md)
- [Context Efficiency Benchmark](benchmarks/context_efficiency/README.md)

---

## License

请以仓库中的 `LICENSE` 文件为准。
