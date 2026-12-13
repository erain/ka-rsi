# `ka-rsi` — Kubernetes Agents & Recursive Self-Improvement

A structured learning map, architecture index, and experiment notebook for exploring modern **Eval-Driven ML & Agentic Systems Engineering** — starting from **Evals & Verifiers**, through **Agentic Harness Architecture** and **Synthetic Data / RLVR**, to **RSI Software Factories** — anchored in real upstream Kubernetes AI projects.

## Quick Navigation

- **[AGENTS.md](AGENTS.md)** — Workspace conventions, Senior Staff IC learning workflow, and per-repository upstream PR best practices.
- **[docs/systems-mental-map.md](docs/systems-mental-map.md)** — **Start here for intuition**: translating Distributed Systems / K8s mastery directly into Evals, Harnesses, RLVR/GRPO, and RSI Software Factories (zero black boxes).
- **[docs/ecosystem-map.md](docs/ecosystem-map.md)** — How the 9 upstream repositories fit together across the 5-layer stack (`L0` Runtime/Tasks → `L4` RSI Factory), with directory & module breakdowns.
- **[docs/curriculum-plan.md](docs/curriculum-plan.md)** — Step-by-step milestone roadmap (`M0.1` – `M4.2`, 11 issues), pairing every concept and lab with calibrated upstream PR opportunities.
- **[GitHub Issues — Source of Truth](https://github.com/erain/ka-rsi/issues)** ([Master Roadmap Epic #1](https://github.com/erain/ka-rsi/issues/1)) — Active milestones, Socratic skill maps (`0–5`), lab logs, and linked upstream PRs.

## Upstream Repositories (`~/src/*`)

All upstream checkouts live directly under `/home/ubuntu/src/` with full write access and Git history (and are symlinked under `./repos/` for local IDE navigation; `repos/` is gitignored):

| Checkout Path | Upstream Repo | Layer & PR Weight |
| :--- | :--- | :--- |
| `~/src/agent-substrate` | `agent-substrate/substrate` | **`L0` Sandbox Actor Runtime** *(Tier 2: low weight, surgical PRs only)*: sub-500ms gVisor/microVM actor multiplexing, snapshots/forking, `atenet-egress` credential injection |
| `~/src/ax` | `google/ax` | **`L0` Task & Workspace Orchestrator** *(Tier 2: low weight, surgical PRs only)*: declarative `Task`/`Workspace`/`Model` (`PostgreSQL` + Substrate), branching & trajectory export |
| `~/src/devops-bench` | `kubernetes-sigs/devops-bench` | **`L1` Evals & Verifiers** *(Tier 1)*: live-cluster tasks, chaos injection, deterministic `verification_spec`, `cheat_detection`, GEval |
| `~/src/eval-runner` | `gke-labs/eval-runner` | **`L1` Statistical Eval CI** *(Tier 1)*: paired head-vs-base runs & confidence-interval verdicts |
| `~/src/kube-agents` | `gke-labs/kube-agents` | **`L2` Production Harness** *(Tier 1)*: multi-agent Hermes profiles, A2A gateway, `kube-proxy`, and `bench/` plugin gate |
| `~/src/verifiers` | `PrimeIntellect-ai/verifiers` | **`L3` RLVR Framework** *(Tier 1)*: `Taskset + Rubric + Environment` abstraction unifying evals and RL |
| `~/src/env-rl` | `gke-labs/env-rl` | **`L3` RL Sandbox Fleet on Substrate** *(Tier 1)*: `ate-env-rl` gVisor actors on Agent Substrate + `verl` integrations |
| `~/src/rl-for-k8s` | `gke-labs/rl-for-k8s` | **`L3` RL Mechanics Lab** *(Tier 1)*: `schedgym` JAX RL (witness synthetic data, BC, Self-Imitation, PPO) |
| `~/src/auto-optimizer` | `gke-labs/auto-optimizer` | **`L4` RSI Software Factory** *(Tier 1)*: `.goals/` + credential-free sandboxes + trusted re-measurement → PRs |

## Repository Layout (`ka-rsi`)

```text
.
├── .agents/skills/
│   └── socratic-tutor/       # Jane Street's Socratic Tutor skill (MIT, janestreet/agent_skills)
├── AGENTS.md                 # Operating rules, Socratic workflow & upstream PR standards
├── README.md                 # Project directory & entry point
├── docs/
│   ├── systems-mental-map.md # Distributed Systems <-> Eval / RLVR / RSI translation guide
│   ├── ecosystem-map.md      # 7-repo architecture & directory reference
│   └── curriculum-plan.md    # Milestone & GitHub Issue blueprint (M0–M4)
├── notes/                    # Socratic skill-map state blocks, trace postmortems, mastery notes
├── experiments/              # Lightweight cross-repo analysis scripts & benchmark configs
└── repos/                    # (gitignored) convenience symlinks -> ~/src/<repo>
```
