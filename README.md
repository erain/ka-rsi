# `ka-rsi` — Kubernetes Agents & Recursive Self-Improvement

A structured learning map, architecture index, and experiment notebook for exploring modern **Eval-Driven ML & Agentic Systems Engineering** — starting from **Evals & Verifiers**, through **Agentic Harness Architecture** and **Synthetic Data / RLVR**, to **RSI Software Factories** — anchored in real upstream Kubernetes AI projects.

## Quick Navigation

- **[AGENTS.md](AGENTS.md)** — Workspace conventions, Senior Staff IC learning workflow, and per-repository upstream PR best practices.
- **[docs/systems-mental-map.md](docs/systems-mental-map.md)** — **Start here for intuition**: translating Distributed Systems / K8s mastery directly into Evals, Harnesses, RLVR/GRPO, and RSI Software Factories (zero black boxes).
- **[docs/ecosystem-map.md](docs/ecosystem-map.md)** — How the 7 upstream repositories fit together across the 4-layer stack, with directory & module breakdowns.
- **[docs/curriculum-plan.md](docs/curriculum-plan.md)** — Step-by-step milestone roadmap (`M0.1` – `M4.2`), pairing every concept and lab with concrete upstream PR opportunities.
- **[GitHub Issues — Source of Truth](https://github.com/erain/ka-rsi/issues)** ([Master Roadmap Epic #1](https://github.com/erain/ka-rsi/issues/1)) — Active milestones, Socratic skill maps (`0–5`), lab logs, and linked upstream PRs.

## Upstream Repositories (`~/src/*`)

All upstream checkouts live directly under `/home/ubuntu/src/` with full write access and Git history (and are symlinked under `./repos/` for local IDE navigation; `repos/` is gitignored):

| Checkout Path | Upstream Repo | Layer in the Loop |
| :--- | :--- | :--- |
| `~/src/devops-bench` | `kubernetes-sigs/devops-bench` | **Evals & Verifiers**: live-cluster tasks, chaos injection, deterministic `verification_spec`, `cheat_detection`, GEval |
| `~/src/eval-runner` | `gke-labs/eval-runner` | **Statistical Eval CI**: paired head-vs-base runs & confidence-interval verdicts |
| `~/src/kube-agents` | `gke-labs/kube-agents` | **Production Harness**: multi-agent Hermes profiles, A2A gateway, `kube-proxy`, and `bench/` plugin gate |
| `~/src/verifiers` | `PrimeIntellect-ai/verifiers` | **RLVR Framework**: `Taskset + Rubric + Environment` abstraction unifying evals and RL |
| `~/src/env-rl` | `gke-labs/env-rl` | **RL Sandbox Fleet**: gVisor actor environments on Agent Substrate + `verl` integrations |
| `~/src/rl-for-k8s` | `gke-labs/rl-for-k8s` | **RL Mechanics Lab**: `schedgym` JAX RL (witness synthetic data, BC, Self-Imitation, PPO) |
| `~/src/auto-optimizer` | `gke-labs/auto-optimizer` | **RSI Software Factory**: `.goals/` + credential-free sandboxes + trusted re-measurement → PRs |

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
