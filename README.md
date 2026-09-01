# MemoryOS

> Persistent, evidence-backed memory for coding agents.

**MemoryOS gives coding agents project memory that survives context loss, restarts, and long-running development work — without pretending every remembered fact is still true.**

[Quick Start](#quick-start) · [What makes it different](#what-makes-memoryos-different) · [Real-agent evidence](#real-agent-evidence) · [Architecture](#architecture) · [DeepSeek Harness](https://github.com/tianhao8687/dsh-memoryos)

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Source](https://img.shields.io/badge/source-v2.3.0-informational)

## Why MemoryOS?

Coding agents are good at solving the task in front of them. Long-running projects expose a different problem:

> **The conversation is temporary. The project is not.**

Across enough sessions, an agent can lose track of:

- why an architectural decision was made;
- which constraints are still active;
- whether a remembered dependency version was later replaced;
- what happened before context compaction or restart;
- whether remembered code evidence is still fresh in the current Git state.

A chat log or a vector store can preserve text. MemoryOS is built around a harder question:

> **What should the agent believe now, and what evidence supports it?**

MemoryOS is a local-first memory intelligence layer with versioned claims, evidence provenance, bitemporal history, Git-aware freshness, conflict handling, scoped retrieval, and token-aware context delivery.

## A concrete example

A controlled context-eviction A/B test stored the codename `Glacier-47`, then verified that the original conversation had left the active context.

```text
Without MemoryOS

old context evicted
      ↓
new session
      ↓
"What was the codename?"
      ↓
Agent: I don't know.
```

```text
With MemoryOS

old context evicted
      ↓
new session
      ↓
MemoryOS retrieves project evidence
      ↓
Agent: Glacier-47.
```

That test supports a narrow claim: **MemoryOS can recover stored project knowledge after the original active conversation is gone.** It does **not** prove that MemoryOS universally improves coding-task success rates.

See the full evidence and failure boundaries in [DeepSeek Harness evidence](docs/DEEPSEEK_HARNESS_EVIDENCE.md).

## What makes MemoryOS different?

| Capability | Chat history | Basic vector memory | MemoryOS |
|---|:---:|:---:|:---:|
| Survives new sessions | ❌ | ✅ | ✅ |
| Local-first storage | — | Depends | ✅ |
| Evidence attached to important memories | ❌ | Sometimes | ✅ |
| Handles replaced facts explicitly | ❌ | Usually no | ✅ |
| Reconstructs historical truth | ❌ | Usually no | ✅ |
| Git-aware source freshness | ❌ | ❌ | ✅ |
| Explicit conflict states | ❌ | Limited | ✅ |
| Scope isolation | ❌ | Depends | ✅ |
| Auditable retrieval traces | ❌ | Limited | ✅ |
| Token-budgeted context compilation | ❌ | Limited | ✅ |

The goal is not to remember the most text. The goal is to deliver the **smallest useful set of trustworthy project knowledge** for the current task.

## Quick Start

### Current source version

The repository source is currently **2.3.0** and requires **Python 3.12+**.

The latest packaged GitHub Release currently published is **v2.1.0**. V2.3 source and evidence exist in `main`, but the repository does not claim that a clean-main V2.3 Windows binary has been formally released yet.

### Run from source on Windows PowerShell

The current verified source setup is:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

Set-Location web
pnpm install --frozen-lockfile
pnpm build
Set-Location ..

.\.venv\Scripts\python.exe -m memoryos --data-dir .\data serve --no-open
```

Requirements:

- Python 3.12+
- Node.js 20.19+
- pnpm 11

Optional SQLite ANN support:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[ann]"
```

If `--data-dir` is omitted on Windows, MemoryOS uses `%LOCALAPPDATA%\MemoryOS` by default. `MEMORYOS_HOME` can override it.

The HTTP service binds to loopback. Browser writes use an HttpOnly same-origin cookie; external write clients use `<data-dir>\auth.token`.

### Useful CLI commands

```powershell
.\.venv\Scripts\python.exe -m memoryos --data-dir .\data status --json

.\.venv\Scripts\python.exe -m memoryos --data-dir .\data propose \
  --repo my-repo \
  --title "Use FastAPI" \
  --content "Use FastAPI for the local API."

.\.venv\Scripts\python.exe -m memoryos --data-dir .\data current-truth \
  --query "backend framework"

.\.venv\Scripts\python.exe -m memoryos --data-dir .\data debug-context \
  "current backend constraints" \
  --repo my-repo
```

Run `python -m memoryos --help` for the full CLI.

## Memory that can change

Project knowledge is not static.

```text
January: PostgreSQL = 17
March:   PostgreSQL = 18
```

A naive memory layer may retrieve both and leave the model to guess.

MemoryOS models claim identity and append-only claim versions. A newer fact can supersede an older one while keeping the old version available for historical reconstruction.

Current Truth can resolve to:

```text
resolved | contested | stale | unknown
```

This is backed by dual time axes (`transaction_from/to` and `valid_from/to`) rather than rewriting one mutable row and guessing what used to be true.

## Evidence before confidence

MemoryOS does not treat model-generated summaries as trusted truth by default.

Important memories retain provenance and evidence references. Explicit conflicts are handled by rules; uncertain claim pairs can be routed through a bounded model judge, and the decision, abstention, provider fingerprint, prompt version, and evidence hash are auditable.

Consolidation and distillation produce candidates rather than silently activating new truth.

## Git-aware memory

Code changes, so memories tied to code need freshness checks.

MemoryOS source anchors use Tree-sitter for:

- Python
- TypeScript
- JavaScript
- Rust

Other languages fall back to bounded snippet/context hashes.

Git freshness is classified as:

```text
fresh | moved | suspect | stale | unknown
```

A refresh creates a replacement candidate instead of mutating the historical memory in place.

## Minimum Sufficient Context

V2.3 adds a context compiler intended to reduce repeated context delivery while preserving safety-critical evidence.

Modes:

```text
legacy
msc_shadow
msc
```

It includes token accounting, deterministic Context Atoms, evidence/history expansion on demand, Delta Context, pinned constraints, contested bundles, and fixed MCP profiles.

The default compiler remains `legacy` because confirmatory real-agent evidence is still insufficient. MemoryOS intentionally does not auto-promote the optimized path from fixture evidence alone.

See [V2.3 Minimum Sufficient Context](docs/MINIMUM_SUFFICIENT_CONTEXT.md).

## Real-agent evidence

MemoryOS separates two questions:

1. **Does the memory system behave as designed?**
2. **Does it improve coding-agent task outcomes in general?**

The first has substantial evidence. The second remains deliberately unproven.

| Validation surface | Frozen result | Supported conclusion |
|---|---:|---|
| DeepSeek Harness full acceptance | 14/14 hidden validations; 13/14 strict protocols | install/control/full/progressive/explain/delta/metering/cache/isolation paths work |
| Natural-language persistent control | 27/27 canonical offline contract + Loader/HMR tests | normal off/on state persists; strict `no_memory` remains schema-free |
| Cross-session memory | strict gate 2/3; 12 fresh-session recall/baseline/wrong-scope checks behaved as expected | restart recall and scope isolation work; one source-write gate remains imperfect |
| Memory update | PASS | PostgreSQL 17 is superseded by 18 and a fresh session returns only the new current fact |
| Context eviction A/B | PASS | no-memory abstains while MemoryOS recovers `Glacier-47` after source context eviction |
| Medium coding tasks | one A/C task passed with C using 16.20% less input; a held-out A/B/C task failed in all arms | directional efficiency evidence exists; no generalized success-rate claim |

The latest frozen update + eviction run recorded 24 provider attempts, 0 retries, 214,165 input tokens, 3,743 output tokens, and 2,206 reasoning tokens. Provider input counts are exact; some MemoryOS component counts are explicitly estimated.

For the detailed protocol, incidents, failed runs, and claim boundaries, read [DeepSeek Harness evidence](docs/DEEPSEEK_HARNESS_EVIDENCE.md).

## AI calibration status

MemoryOS also contains a fail-closed calibration path for learned retrieval behavior. Production learned weights are **not active**.

<!-- MEMORYOS:READINESS:START -->
### AI calibration readiness (generated)

> Single source of truth: `benchmarks/ai_calibration_v1/readiness.json`. Run `python scripts/sync_project_status.py --write` to refresh this block; do not edit it manually.

- Status: `protocol_ready_evidence_pending`
- Production profile: `inactive`; production weights frozen: `yes`
- Valid real-agent ablation pairs: `9`
- AI Jury effective coverage: `1` model family / `1` provider
- Sealed promotion: `0` tasks / `0` repositories / `0` sequences; approved: `no`

Current blockers:

1. Need order-swapped pairwise votes from at least three genuinely distinct model families and providers.
2. Need usable train labels across at least three training repositories plus repository-held-out development observations; both the cross-repository and adaptive label-seeking pairs had unchanged outcomes and create no new labels.
3. Need a repository-held-out candidate profile trained without safety-gate leakage.
4. Need paired real-agent frozen-baseline/candidate shadow runs bound to that profile.
5. Need at least 50 sealed tasks across three repositories, ten sequences, and two unseen agent models with complete paired cost data.
6. Need a passing explicit promotion decision before any atomic activation can be considered.
<!-- MEMORYOS:READINESS:END -->

## Architecture

```text
Coding Agent
     │
     ▼
MCP / HTTP / CLI
     │
     ▼
Candidate Retrieval
  ├─ FTS
  ├─ Vector
  ├─ Graph
  ├─ Temporal
  └─ Source Anchors
     │
     ▼
Fusion + Governance + Rerank + Diversity
     │
     ▼
Current Truth / Conflicts / Freshness / Scope / TTL
     │
     ▼
Context Compiler
     │
     ▼
Small, auditable evidence set for the agent
```

The MCP, HTTP, CLI, and React Workbench surfaces share one SQLite fact source.

MemoryOS currently retains V1 lifecycle/governance behavior while adding:

- five-level scope and six memory classes;
- candidate-first activation;
- provenance, audit, TTL, logical forgetting, and backup;
- equivalent/supports/contradicts/supersedes claim relations;
- persistent `sqlite-vec` namespaces with exact NumPy fallback;
- Current Truth and Possible Conflict inspection;
- explainable Hot/Warm/Cold/Archived memory health;
- retrieval traces and feedback that affect utility rather than truth state;
- deterministic `all/core/context/governance/debug` MCP profiles;
- 12 stdio MCP tools in the compatible `all` profile;
- HTTP API, CLI, and React Workbench.

## DeepSeek Harness integration

The standalone integration lives at:

**[tianhao8687/dsh-memoryos](https://github.com/tianhao8687/dsh-memoryos)**

The current integration snapshot uses `dsh-memoryos 0.2.0` and supports persistent natural-language MemoryOS control. Ordinary off mode keeps only the control capability so the agent can turn MemoryOS back on; strict `no_memory` evaluation remains a separate zero-schema baseline.

## Benchmarks and verification

MemoryOS keeps fixture, integration, and real-agent evidence separate.

Useful entry points:

- [DeepSeek Harness evidence](docs/DEEPSEEK_HARNESS_EVIDENCE.md)
- [V2.3 Minimum Sufficient Context](docs/MINIMUM_SUFFICIENT_CONTEXT.md)
- [V2.2 Hardening Report](HARDENING_REPORT.md)
- [Development problems retrospective](docs/DEVELOPMENT_PROBLEMS_RETROSPECTIVE.md)
- [Acceptance mapping](docs/ACCEPTANCE.md)
- [`benchmarks/context_efficiency`](benchmarks/context_efficiency/README.md)

The project includes a 100,000-record FTS-first RetrievalPipeline + ContextCompiler Tier-1 measurement, but that fixture does not execute embedding, Claim/Relation, or model channels and is not presented as evidence of model improvement.

## What MemoryOS does **not** claim

MemoryOS currently does **not** claim that:

- every coding agent becomes more accurate when memory is enabled;
- V2.3 MSC is ready to replace the legacy compiler by default;
- learned retrieval weights are production-approved;
- synthetic or deterministic benchmark wins prove real-model gains;
- a newer memory can safely erase historical evidence.

Negative results and invalid runs are kept in the repository instead of being rewritten as successes.

## Project status

- Source version: **2.3.0**
- Python: **3.12+**
- License: **MIT**
- Latest published packaged release: **v2.1.0**
- Production compiler default: **legacy**
- Learned retrieval profile: **inactive**
- Production learned weights: **frozen**

The V2.1 packaged release remains historical evidence. Before claiming a V2.3 binary release, the repository requires rebuilding from clean `main` and running:

```powershell
.\.venv\Scripts\python.exe scripts\main_release_smoke.py --distribution .\release\MemoryOS
```

## Who is this for?

MemoryOS is aimed at people building or testing:

- coding agents;
- long-running AI development workflows;
- MCP-based developer tools;
- local-first AI systems;
- agent-memory infrastructure;
- context-engineering and memory evaluation systems.

If your coding agent has ever lost an important project decision after context compaction or a new session, MemoryOS is exploring that problem directly.

## Contributing

MemoryOS is early enough that external usage is especially valuable.

Useful contributions include real-project trials, installation feedback, adversarial memory failures, agent integrations, benchmark reproductions, and cross-platform fixes.

If something breaks or a memory behaves incorrectly, open an Issue with the smallest reproducible case you can provide.

If MemoryOS is useful to your workflow, a ⭐ helps other developers discover the project.

## License

MIT License.
