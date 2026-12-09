# Ecosystem & Codebase Map (`~/src/*`)

All seven upstream repositories are checked out with full Git history and write access under `/home/ubuntu/src/` (and symlinked under `/home/ubuntu/ka-rsi/repos/` for IDE convenience).

## 1. How the 7 Repositories Fit Together

```mermaid
flowchart TD
    subgraph L1["Layer 1: Evals, Verifiers & Statistical Gates (造尺子)"]
        DB["kubernetes-sigs/devops-bench<br/>~/src/devops-bench<br/>Tasks + Chaos + Deterministic Verifiers + Cheat Detection + GEval"]
        ER["gke-labs/eval-runner<br/>~/src/eval-runner<br/>CI = Confidence Interval: Paired PR Head vs Base Statistical Verdicts"]
    end

    subgraph L2["Layer 2: Production Agentic Harness (调系统)"]
        KA["gke-labs/kube-agents<br/>~/src/kube-agents<br/>Hermes Multi-Agent Profiles + A2A Gateway + k8s-operator + bench/"]
    end

    subgraph L3["Layer 3: Synthetic Data, Sandboxes & RLVR (造考场 / 训模型)"]
        VF["PrimeIntellect-ai/verifiers<br/>~/src/verifiers<br/>Taskset + Rubric + Harness + RL Environment Abstraction"]
        ENVRL["gke-labs/env-rl<br/>~/src/env-rl<br/>gVisor RL/Eval Actor Fleet on Substrate + verl Integrations"]
        RLK8S["gke-labs/rl-for-k8s<br/>~/src/rl-for-k8s<br/>schedgym: Witness Synthetic Data + BC + Self-Imitation + PPO"]
    end

    subgraph L4["Layer 4: RSI Software Factory (自迭代闭环)"]
        AO["gke-labs/auto-optimizer<br/>~/src/auto-optimizer<br/>.goals/ + Credential-Free Sandbox + Trusted Re-Measurement -> PRs"]
    end

    DB -->|"pip library + devops_bench.verifiers plugins"| KA
    DB -->|"pass@k & trajectory metrics"| ER
    KA -->|"verified trajectories & failure taxonomy"| VF
    KA -->|"sandboxed rollouts"| ENVRL
    RLK8S -.->|"algorithmic intuition: BC vs Rejection Sampling vs PPO"| VF
    DB -->|"objective verifier gate"| AO
    ER -->|"statistical regression gate"| AO
    AO -->|"proposes & validates skill/code/routing PRs"| KA
```

---

## 2. Per-Repository Directory Breakdown

### 2.1 `kubernetes-sigs/devops-bench` (`~/src/devops-bench`)
**Role:** Vendor-neutral Python evaluation framework (`uv`-managed) that grades agents against **live cluster state** rather than static text.

| Directory / Path | Purpose & Key Modules |
| :--- | :--- |
| `devops_bench/cli.py`, `run.py` | CLI entrypoints (`uv run devops-bench ...`) for single tasks and matrix runs. |
| `devops_bench/tasks/` | `schema.py` and `loader.py` — parses `task.yaml` (`prompt`, `provider`, `chaos_spec`, `verification_spec`, `expected_output`). |
| `devops_bench/deployers/` & `providers/` | Infrastructure lifecycle (`tofu.py`, `noop.py`) across `kind.py` (local), `gcp.py` (GKE), and `vcluster.py` (in progress). |
| `devops_bench/agents/` | Harness adapters: `cli/` (`gemini`, `openclaw`, `antigravity`), `api/` (in-process MCP tool loop), `adk/`, `sandbox.py`, plus external entry-point harnesses. |
| `devops_bench/chaos/` | Live fault injection (`spec.py`, `triggers/`, `faults/`). |
| `devops_bench/verification/` | Declarative state verification tree (`spec.py`, `runner.py`, `rollup.py`, `verifiers/`): checks live Kubernetes conditions, JSONPaths, identity preservation, Git sync. |
| `devops_bench/cheat_detection/` | **Anti-Reward-Hacking guard** (`detector.py`, `rules.py`, `inventory.py`): catches agents reading `task.yaml`, tampering with state/trajectories, or gaming assertions. |
| `devops_bench/metrics/` | Hybrid scoring pipeline (`pipeline.py`, `scoring.py`): deterministic checks (`verification.py`, `outcome_validity.py`, `safety.py`, `integrity.py`, `passk.py`) + LLM-as-Judge (`geval.py`, `checklist.py`, `grounding.py`, `tool_invocation.py`). |
| `devops_bench/results/` | `row.py`, `normalize.py`, `aggregate.py` — canonical result rows and multi-run aggregation. |
| `tasks/` | Built-in benchmark suite: `tasks/common/` (4 tasks incl. `opa-remediation`), `tasks/kind/` (13 local Kind tasks incl. `hpa-conflict`, `canary-promotion`, `cp-recovery`, `unsafe-rollback`), `tasks/gcp/` (4 GKE tasks). |
| `skills/` & `.agents/` | Authoring and validation skills (`task-review`, `validate-eval`). |

---

### 2.2 `gke-labs/kube-agents` (`~/src/kube-agents`)
**Role:** Production multi-agent Kubernetes operations harness practicing strict **Eval-Driven Development**.

| Directory / Path | Purpose & Key Modules |
| :--- | :--- |
| `agents/` | Agent blueprints (`SOUL.md`, `config.yaml`, `CAPABILITIES.md`, `skills/`): `chat/` (front-door Planning Agent), `platform/` (fleet/GitOps Platform Agent + `cron/`), `cluster/` (per-cluster debugging template), `fleet-audit/`, `tse/`, `contributor/`. |
| `a2a/` | Go module for the Agent-to-Agent bus, ChatOps gateway (including the `inject` eval door), auth-callout, persona library, and `memory/` (OKF Curator). |
| `k8s-operator/` | Go/Kubebuilder operator reconciling `PlatformAgent`, `AgentProfile`, and `AgentSchedule` CRDs. |
| `kube-proxy/` & `k8s-api-proxy/` | Audited Kubernetes API proxy binaries enforcing credential and write boundaries. |
| `bench/` | `kube_agents_bench/`: consumes `devops-bench` as a library, registers `--agent-type kubeagents` (`harness.py`), three transports (`api`, `inject_transport.py`, `slack_transport.py`), delegated worker trace & latency attribution (`worker_trajectory.py`, `model_time.py`), 10+ custom `devops_bench.verifiers` plugins (`verifiers.py`, `findings.py`, `incidents.py`, `gitops.py`, `shadow_run.py`), and the 13-domain presubmit gate (`cases.py`, `scoring.py`, `baselines.py`, `gate.py`). |
| `.agents/rules/` | Engineering & process rules — notably `eval_driven_development.md` (`Red → Implement → 3× Green → Register`). |
| `hack/` | Local & CI drivers: `kind-up.sh`, `ci-eval-pr.sh`, `eval/blocking-roster.txt`, `eval/nightly-cases.txt`. |

---

### 2.3 `gke-labs/eval-runner` (`~/src/eval-runner`)
**Role:** Kubernetes-native *"CI for evals (where CI = Confidence Interval)"*.
- **`api/`, `cmd/`, `pkg/` (Go)**: Discovers repository evals via `.evals/list` inside `agent-sandbox` pods, runs paired head-vs-base samples, and computes statistical verdicts (`IMPROVED`, `REGRESSED`, `UNCHANGED`, `INCONCLUSIVE`) because **an agent is a probability distribution, not a deterministic function**.
- **`docs/concept/functionality.md` & `docs/decisions.md`**: Essential reading on statistical sample sizing, pooling, and confidence-interval gating.

---

### 2.4 `gke-labs/auto-optimizer` (`~/src/auto-optimizer`)
**Role:** Kubernetes-native **RSI Software Factory** in Go.
- **Core invariant**: *"The harness decides, the agent proposes."*
- **`pkg/`, `cmd/`, `.goals/`**: Reads declarative optimization goals from `.goals/`, spawns a coding agent inside a credential-free `agent-sandbox` pod (secrets stay in `service-portals`), **re-measures the candidate independently in trusted Go code**, and opens small, reviewable PRs when the metric genuinely improves.

---

### 2.5 `PrimeIntellect-ai/verifiers` (`~/src/verifiers`)
**Role:** Reference Python framework (`pi/verifiers`) unifying Agent Evals and RLVR environments.
- **`verifiers/`**: Defines the clean separation between **Dataset/Taskset** (prompts + ground truth), **Rubric** (deterministic or judge reward functions), **Environment** (single-turn, multi-turn tool use, sandboxed execution), and **Harness/Rollout runner**.
- **`environments/` & `docs/`**: Reference implementations showing how an eval environment becomes a `prime-rl` / `verl` GRPO training environment with zero rewrite.

---

### 2.6 `gke-labs/env-rl` (`~/src/env-rl`)
**Role:** Production gVisor actor fleet (`ate-env-rl`) for high-throughput isolated RL rollouts and evaluation on Agent Substrate.
- **`cmd/ate-env*`, `internal/`, `guest/` (Go)**: Unbuffered host adapter (`ate-env-api`) + in-sandbox PID 1 guest (`ate-env-guest`) providing fast snapshot/restore, PTYs, filesystem streaming, and MCP bridging.
- **`clients/python/` (`ate_env_rl`), `integrations/`, `examples/`**: Bridges sandboxed Kubernetes/gVisor environments directly into RL/eval frameworks (`integrations/openhands`, `nemo-gym`, `harbor`, `examples/Qwen3-1.7B-verl`, `examples/verl_swebench`).

---

### 2.7 `gke-labs/rl-for-k8s` (`~/src/rl-for-k8s`)
**Role:** Compact, end-to-end JAX RL laboratory (`schedgym`) for Kubernetes scheduling.
- **`src/schedgym/` & `DESIGN.md`**: Demonstrates **witness-constructed synthetic data** (`generator.py`), a **deterministic constraint oracle** (`constraints.py`), **Behavioral Cloning (SFT warm-start)**, **Self-Imitation / Expert Iteration (Rejection Sampling)**, **Best-of-K test-time scaling**, and **PPO with KL penalty** (including `DESIGN.md` §11j's candid postmortem on why naive PPO degraded performance). Runs even on CPU (`JAX_PLATFORMS=cpu`).
