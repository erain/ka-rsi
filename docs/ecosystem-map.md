# Ecosystem & Codebase Map (`~/src/*`)

All nine upstream repositories live under `/home/ubuntu/src/` with full Git history and write access (and are symlinked under `/home/ubuntu/ka-rsi/repos/` for IDE convenience).

## 1. The 5-Layer Unified Stack (`L0` → `L4`)

```mermaid
flowchart BT
    subgraph L0["Layer 0: Sandbox Actor Runtime & Declarative Task Plane (底座与沙箱编排)"]
        SUB["agent-substrate/substrate<br/>~/src/agent-substrate<br/>gVisor/microVM Actor Multiplexing · <500ms Snapshot/Resume · Forking · atenet-egress"]
        AX["google/ax<br/>~/src/ax<br/>Declarative Task / Workspace / Model · PostgreSQL Store (no etcd bottleneck) · Runner OTel"]
        SUB -->|"Control API + atenet"| AX
    end

    subgraph L1["Layer 1: Evals, Verifiers & Statistical Gates (造尺子)"]
        DB["kubernetes-sigs/devops-bench<br/>~/src/devops-bench<br/>Tasks + Chaos + Deterministic Verifiers + Cheat Detection + GEval"]
        ER["gke-labs/eval-runner<br/>~/src/eval-runner<br/>CI = Confidence Interval: Paired PR Head vs Base Statistical Verdicts"]
    end

    subgraph L2["Layer 2: Production Domain Agentic Harness (调系统)"]
        KA["gke-labs/kube-agents<br/>~/src/kube-agents<br/>Hermes Multi-Agent Profiles + A2A Gateway + kube-proxy + bench/"]
    end

    subgraph L3["Layer 3: Synthetic Data, Rollout Fleets & RLVR (造考场 / 训模型)"]
        VF["PrimeIntellect-ai/verifiers<br/>~/src/verifiers<br/>Taskset + Rubric + Environment Abstraction"]
        ENVRL["gke-labs/env-rl<br/>~/src/env-rl<br/>ate-env-rl: High-Throughput RL/Eval Actors on Substrate + verl"]
        RLK8S["gke-labs/rl-for-k8s<br/>~/src/rl-for-k8s<br/>schedgym: Witness Synthetic Data + BC + Self-Imitation + PPO"]
    end

    subgraph L4["Layer 4: RSI Software Factory (自迭代闭环)"]
        AO["gke-labs/auto-optimizer<br/>~/src/auto-optimizer<br/>.goals/ + Credential-Free Proposer Sandbox + Trusted Re-Measurement -> PRs"]
    end

    SUB -->|"ActorTemplate + reactive wake"| ENVRL
    AX -.->|"Task branching & runner trajectory export"| L1
    AX -.->|"Declarative proposer Task/Workspace alternative"| AO
    DB -->|"pip library + devops_bench.verifiers plugins"| KA
    DB -->|"pass@k & trajectory metrics"| ER
    KA -->|"verified trajectories & failure taxonomy"| VF
    ENVRL -->|"parallel sandboxed GRPO rollouts"| VF
    RLK8S -.->|"algorithmic intuition: BC vs Rejection Sampling vs PPO"| VF
    DB -->|"objective verifier gate"| AO
    ER -->|"statistical regression gate"| AO
    AO -->|"proposes & validates skill/code/routing PRs"| KA
```

---

## 2. Three Sandbox & Task Paradigms Across GKE Projects (Staff IC Architectural Contrast)

A central systems insight across these 9 repositories is **why three different sandbox/task execution planes exist today and how they converge**:

| Dimension | 1. Local / Ephemeral Infra (`devops-bench`) | 2. Pod-per-Sandbox (`eval-runner` & `auto-optimizer`) | 3. Multiplexed Actor Plane (`agent-substrate` + `ax` + `env-rl`) |
| :--- | :--- | :--- | :--- |
| **Underlying Primitive** | Docker container (`agents/sandbox.py`) + Kind / GKE via OpenTofu | `kubernetes-sigs/agent-sandbox` (`sandboxd`) K8s Pods + `gke-labs/service-portals` | **Substrate Actors** multiplexed 10–30× onto warm gVisor/microVM `WorkerPool` Pods + **AX** `Task`/`Workspace`/`Model` in PostgreSQL |
| **Control-Plane Bottleneck** | Laptop / CI VM Docker daemon (~10s–90s per cluster boot) | Kubernetes `etcd` (~single-digit GB limit, Pod create/schedule latency on every run) | **Bypasses K8s `etcd` on the hot path**: sub-500ms suspend/resume at 500+ activations/sec; millions of AX tasks in PostgreSQL |
| **Credential & Anti-Cheat Boundary** | Host filesystem separation + `cheat_detection` rules (actively hardening `#241`, `#250`, `#251`, `#271`) | Sandboxes hold zero credentials; `service-portals` sidecar injects GitHub/LLM auth | **`atenet-egress` proxy** injects credentials out-of-sandbox + AX roadmap **Setup-Actor vs Task-Actor** least-privilege split |
| **Branching / Rollout Multiplication** | Re-provision from scratch per repetition (`N` full runs) | Spawn `N` independent K8s Sandbox Pods | **Snapshot / Stateful Forking**: checkpoint once ("State Root"), fork $G$ parallel branches for GRPO rollouts, Best-of-$K$, or paired Head/Base evals |
| **Best Fit in Our Journey** | Authoring & debugging live K8s cluster SRE tasks locally | Simple K8s-native PR CI & low-frequency overnight optimization | **High-throughput RLVR (`env-rl`), million-task execution (`ax`), and next-gen branched evals/RSI** |

---

## 3. Per-Repository Directory Breakdown

### 3.1 `agent-substrate/substrate` (`~/src/agent-substrate`) — *L0a Runtime (Tier 2: Low PR Weight, Surgical Only)*
**Role:** High-density, secure-by-default runtime mapping millions of stateful agent **Actors** onto pre-warmed **WorkerPools** (gVisor / microVMs) with sub-500ms suspend/resume.

| Directory / Path | Purpose & Key Modules |
| :--- | :--- |
| `cmd/` | Core control/data-plane binaries: `ateapi` (Control API), `atelet` (node daemon), `atenet` (router & Envoy egress credential proxy), `ateom-gvisor`, `kubectl-ate`. |
| `pkg/` & `internal/` | Public Go packages/protos (`pkg/proto/`) vs internal control-plane, OIDC/JWT crypto (`stdlib`-only), storage snapshot management, and plugins (`internal/plugins/`). |
| `docs/metrics/` | OpenTelemetry Weaver metric & event registry (`registry/metrics.yaml`, `events.yaml`, `substrate.yaml` cardinality rules — enforced by `make verify`). |
| `benchmarking/` & `demos/` | Cold/warm resume load tests and reference actor demos (`demos/counter`). |

---

### 3.2 `google/ax` (`~/src/ax`) — *L0b Task Orchestrator (Tier 2: Low PR Weight, Surgical Only)*
**Role:** Declarative, `kubectl`-shaped orchestrator (`Task`, `Workspace`, `Model`, `Gateway` in `ax.io/v1alpha1`) storing millions of tasks in PostgreSQL and reconciling execution onto Agent Substrate.

| Directory / Path | Purpose & Key Modules |
| :--- | :--- |
| `pkg/apis/v1alpha1/` | `*.proto` source of truth (`ax.proto`, `task.proto`, `workspace.proto`, `model.proto`, `gateway.proto`) + YAML codec (`types.go`). |
| `cmd/ax`, `cmd/ax-server`, `cmd/ax-task-runner` | User CLI (`apply/get/describe/ssh/suspend/resume`), gRPC control plane, and in-sandbox PID 1 workspace/agent bootstrapper. |
| `internal/controller/` & `internal/substrate/` | `TaskReconciler` and the single authorized Substrate Control API client (`internal/substrate/client.go`). |
| `internal/store/` | In-memory and PostgreSQL protojson + distributed lease/lock backends (`schema.sql` + `schema.go`). |
| `internal/workspace/`, `metadata/`, `telemetry/` | Git/files/skills materialization, in-sandbox metadata server, and OTel traces/metrics/events (`internal/axattr`). |
| `docs/roadmap.md` | Directly relevant initiatives: **Setup vs Task Actor split**, **Stateful Task Branching**, and **Runner-Layer Structured Trajectory Collection**. |

---

### 3.3 `kubernetes-sigs/devops-bench` (`~/src/devops-bench`) — *L1 Benchmark & Verifiers (Tier 1)*
**Role:** Vendor-neutral Python evaluation framework (`uv`-managed) grading agents against **live cluster state**.

| Directory / Path | Purpose & Key Modules |
| :--- | :--- |
| `devops_bench/cli.py`, `run.py`, `evalharness/` | CLI entrypoints and orchestration (`Provision → Agent → Chaos → Verify → Judge → Teardown`). |
| `devops_bench/tasks/`, `deployers/`, `providers/` | `task.yaml` schema/loader; OpenTofu & `noop` deployers targeting `kind`, `gcp`, and `vcluster`. |
| `devops_bench/agents/` | CLI harnesses (`gemini`, `openclaw`, `antigravity`), in-process `api` MCP loop, `adk/`, `sandbox.py`, and plugin entry points. |
| `devops_bench/chaos/` & `verification/` | Live fault injection (`chaos_spec`) and declarative state assertion trees (`verification_spec`, `rollup.py`, `verifiers/`). |
| `devops_bench/cheat_detection/` | **Anti-Reward-Hacking guard** (`detector.py`, `rules.py`, `inventory.py`). |
| `devops_bench/metrics/` & `results/` | Hybrid scoring (`verification.py`, `safety.py`, `integrity.py`, `passk.py`, `geval.py`, `checklist.py`) and result aggregation (`row.py`, `aggregate.py`). |
| `tasks/` | `tasks/common/` (4), `tasks/kind/` (13 local Kind scenarios), `tasks/gcp/` (4). |

---

### 3.4 `gke-labs/eval-runner` (`~/src/eval-runner`) — *L1 Statistical Eval CI (Tier 1)*
**Role:** Kubernetes-native *"CI for evals (where CI = Confidence Interval)"*.
- **`api/`, `cmd/`, `pkg/` (Go)**: Discovers `.evals/list` in isolated sandboxes, runs paired PR Head-vs-Base samples, and outputs statistical verdicts (`IMPROVED`, `REGRESSED`, `UNCHANGED`, `INCONCLUSIVE`).

---

### 3.5 `gke-labs/kube-agents` (`~/src/kube-agents`) — *L2 Production Harness (Tier 1)*
**Role:** Production multi-agent Kubernetes operations harness practicing strict **Eval-Driven Development**.
- **`agents/`**: Multi-persona Hermes profiles (`chat/`, `platform/`, `cluster/`, `fleet-audit/`, `tse/`, `contributor/`).
- **`a2a/`, `k8s-operator/`, `kube-proxy/`**: Go A2A bus & ChatOps gateway (with `inject` eval door), Kubebuilder operator, and audited K8s API proxy.
- **`bench/` (`kube_agents_bench`)**: Extends `devops-bench` via entry points (`--agent-type kubeagents`), stitches multi-agent worker trajectories (`worker_trajectory.py`) and `hermes_otel` LLM latency (`model_time.py`), registers 10+ domain verifiers, and enforces the 13-domain presubmit gate (`gate.py`).

---

### 3.6 `PrimeIntellect-ai/verifiers` (`~/src/verifiers`) — *L3a RLVR Abstraction (Tier 1)*
**Role:** Reference Python framework (`pi/verifiers`) unifying Agent Evals and RLVR environments (`Taskset` + `Rubric` + `Environment` + `Rollout`).

---

### 3.7 `gke-labs/env-rl` (`~/src/env-rl`) — *L3b RL Fleet on Agent Substrate (Tier 1)*
**Role:** High-throughput RL & evaluation environment fleet (`ate-env-rl`) **built directly on `agent-substrate/substrate`**.
- **`cmd/ate-env*`, `internal/`, `guest/` (Go)**: Unbuffered `ate-env-api` host adapter (on-demand Substrate `ActorTemplate` derivation + `ensureAwake` over `atenet`) talking to in-sandbox PID 1 `ate-env-guest` (`init_linux.go` orphan reaping, PTYs, file streaming, MCP).
- **`clients/python/` (`ate_env_rl`), `integrations/`, `examples/`**: Python `SandboxFleet` + `LoopRunner` feeding `openhands`, `nemo-gym`, `harbor`, and `verl` (`examples/Qwen3-1.7B-verl`, `examples/verl_swebench`).

---

### 3.8 `gke-labs/rl-for-k8s` (`~/src/rl-for-k8s`) — *L3c RL Mechanics Lab (Tier 1)*
**Role:** Self-contained ~1,000-line JAX RL laboratory (`schedgym`) for Kubernetes scheduling (`generator.py` witness synthetic data, `constraints.py` oracle, BC warm-start, Self-Imitation / Rejection Sampling, `Best-of-K`, and `DESIGN.md` §11j PPO postmortem).

---

### 3.9 `gke-labs/auto-optimizer` (`~/src/auto-optimizer`) — *L4 RSI Software Factory (Tier 1)*
**Role:** Kubernetes-native **RSI Software Factory** in Go (*"The harness decides, the agent proposes"*): `.goals/` $\rightarrow$ credential-free sandboxed coding agent proposal $\rightarrow$ trusted Go harness re-measurement $\rightarrow$ small, human-reviewable PRs.
