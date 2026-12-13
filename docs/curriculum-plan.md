# Step-by-Step Learning & Upstream Contribution Plan (`L0` – `L4`)

> **Source of Truth:** Every milestone below is tracked as a dedicated **GitHub Issue in [`erain/ka-rsi`](https://github.com/erain/ka-rsi/issues)** ([Master Epic #1](https://github.com/erain/ka-rsi/issues/1)).
> **Pedagogy:** Taught via Jane Street's [`socratic-tutor`](../.agents/skills/socratic-tutor/SKILL.md) (diagnostic placement $\rightarrow$ `0–5` ASCII Skill Map $\rightarrow$ one-question-at-a-time reasoning $\rightarrow$ earned mastery `>= 4/5`).
> **PR Weight Calibration:**
> - **Tier 1 (Primary PR Targets):** `devops-bench`, `kube-agents`, `eval-runner`, `auto-optimizer`, `env-rl` (plus `rl-for-k8s` / `verifiers`).
> - **Tier 2 (Low-Weight, Surgical Only):** `agent-substrate/substrate` and `google/ax` — mature core runtimes where we avoid large refactors and only propose small, high-consensus bug/observability/doc/benchmark fixes (`ready-for-pr` or clear narrow defects).

---

## Track 0 — Foundation & Wire-Level Baseline

### `[M0.1]` (#2) Bootstrap Local Eval Toolchain (`tofu` + `kind`) and Dissect a Full `devops-bench` Run
- **Focus**: End-to-end live-cluster eval lifecycle (`Provision → Agent → Chaos → Deterministic Verify → Judge → Teardown`), `--no-infra` vs live Kind, `results.json` anatomy, and separating `INFRA_FAILURE` from `GRADED_FAIL`.
- **Repos**: `~/src/devops-bench`
- **Upstream PR Target (Tier 1)**: Small pipeline/CLI/trajectory fix in `devops-bench` (e.g., `#285` partial trajectory retention on timeout, `#286`/`#290` judge fallback, `#291` model ID canonicalization).

---

## Track 1 — Evals, Verifiers, Statistics & L0 Sandbox Planes ("造尺子与看清沙箱底座")

### `[M1.1]` (#3) Deterministic Verifiers, Goodhart's Law, and Anti-Reward-Hacking (`cheat_detection`)
- **Focus**: Outcome vs trajectory grading, `verification_spec` trees, Reward Hacking threat modeling, and comparing post-hoc `cheat_detection` in `devops-bench` against zero-trust structural boundaries (`Substrate` `atenet-egress` & `AX` Setup-vs-Task Actor split).
- **Repos**: `~/src/devops-bench` (contrasted with `~/src/agent-substrate` & `~/src/ax`)
- **Upstream PR Target (Tier 1)**: New reproducible `tasks/kind/<scenario>/task.yaml` or anti-cheating/verifier hardening (`#245`, `#248`, `#249`, `#250`).

### `[M1.2]` (#4) Statistical Eval Engineering: `pass@k` vs `pass^k`, Confidence Intervals, and Paired Verdicts
- **Focus**: *"An agent is a distribution, not a function"* — unbiased `pass@k` (discovery/RL exploration) vs `pass^k` (SRE production reliability), paired Head-vs-Base confidence intervals, and tiered CI cost budgets.
- **Repos**: `~/src/devops-bench`, `~/src/eval-runner`, `~/src/kube-agents/bench/`
- **Upstream PR Target (Tier 1)**: `devops-bench` multi-iteration `Pass@k`/`Pass^k` aggregation (`roadmap.md`) or `eval-runner` statistical/runner unit.

### `[M1.3]` (#12) L0 Sandbox & Task Plane Architecture: `Agent Substrate` + `AX` vs `agent-sandbox` vs `Kind`
- **Focus**: Why running Evals, RLVR rollouts, and RSI factories at 10,000+ episode scale breaks K8s `etcd` and naive Pod-per-task runtimes — and how **`agent-substrate/substrate`** (actor multiplexing, `<500ms` gVisor snapshot/resume, `atenet-egress` credential injection, Actor Forking) + **`google/ax`** (`Task`/`Workspace`/`Model` in PostgreSQL, PID-1 `ax-task-runner`, roadmap Task Branching & Runner Trajectory Collection) solve it. Compare side-by-side with `kubernetes-sigs/agent-sandbox` (`eval-runner` / `auto-optimizer`) and `devops-bench` Docker/Kind sandboxes.
- **Repos**: `~/src/agent-substrate`, `~/src/ax`, `~/src/env-rl` (guest/init comparison), `~/src/eval-runner`
- **Upstream PR Target (Tier 2 — Low Weight, Surgical Only)**: Optional small, high-certainty fix in `google/ax` or `agent-substrate/substrate` (e.g., `ax#863` PID 1 zombie reaping in `ax-runner` compared against `env-rl/cmd/ate-env-guest/init_linux.go`, small `ax` CLI/store edge cases `#854`–`#859`, or a `ready-for-pr` / cold-resume benchmark item in `substrate` `#4521`/`#4534` — zero speculative redesigns).

---

## Track 2 — Production Agentic Harness & Eval-Driven Tuning ("调系统")

### `[M2.1]` (#5) Production Multi-Agent Harness Architecture: `kube-agents`, A2A Bus, and `devops-bench` Seam
- **Focus**: Multi-persona privilege separation (`chat`, `platform`, `cluster`), A2A `inject` transport vs `api` door, gVisor port-forward constraints, distributed `worker_trajectory.py` stitching, `hermes_otel` `model_time.py`, and KV-cache / context economics.
- **Repos**: `~/src/kube-agents`
- **Upstream PR Target (Tier 1)**: Unassigned `bench` / `domain:*` eval case or harness telemetry/verifier fix in `gke-labs/kube-agents`.

### `[M2.2]` (#6) Eval-Driven Harness Engineering: `Red -> Implement -> 3x Green` & Quality/Latency/Cost Matrix
- **Focus**: Failure Taxonomy triage from raw traces, strict EDD loop discipline, progressive disclosure in `SKILL.md`, and tiered model-routing experiments (`pass_rate × p95_llm_s × tokens`).
- **Repos**: `~/src/kube-agents`
- **Upstream PR Target (Tier 1)**: Eval-backed skill, tool compaction, or routing optimization PR in `gke-labs/kube-agents`.

---

## Track 3 — Synthetic Data, Rejection Sampling & RLVR on Substrate ("造考场 / 训模型")

### `[M3.1]` (#7) De-Mystifying Post-Training Mechanics with `rl-for-k8s`: SFT (BC) vs Rejection Sampling vs PPO/GRPO
- **Focus**: Witness-backed synthetic data, deterministic constraint oracles, Behavioral Cloning vs Self-Imitation (Expert Iteration / Rejection Sampling), test-time `Best-of-K`, Advantage, KL damping, Entropy Collapse, and why naive PPO degraded `schedgym` (`DESIGN.md` §11j).
- **Repos**: `~/src/rl-for-k8s`
- **Upstream PR Target (Tier 1)**: GRPO comparison baseline, diagnostic test, or reproducibility improvement in `gke-labs/rl-for-k8s`.

### `[M3.2]` (#8) Verifier-Gated Trajectory Curation, Runner-Level Capture (`AX`), and Small-Model Distillation
- **Focus**: Live-verifier-gated Rejection Sampling (`verification_spec == PASS` + `cheat_detection == CLEAN` + step efficiency + error-recovery diversity), assistant-only loss masking, decontamination, how `AX`'s planned runner-layer trajectory capture automates dataset collection at fleet scale, and closed-loop evaluation of open-weight models (`Ollama` / `vLLM`).
- **Repos**: `~/src/devops-bench`, `~/src/ax` (telemetry/runner trajectory design), `~/src/env-rl` (trajectory formats)
- **Upstream PR Target (Tier 1 / optional surgical Tier 2)**: Trajectory export/replay or open-weight provider ergonomics in `devops-bench` (or small OTel/trajectory hook in `ax` if aligned with active issue).

### `[M3.3]` (#9) RLVR Systems Architecture: `PrimeIntellect/verifiers`, `env-rl` on `Agent Substrate`, and GRPO
- **Focus**: Mapping `Eval == RL Environment` (`verifiers`), tracing how **`gke-labs/env-rl` (`ate-env-rl`) layers directly on `agent-substrate/substrate`** (`ate-env-api` on-demand `ActorTemplate` derivation, `ensureAwake` over `atenet`, `ate-env-guest` PID 1, `LoopRunner` HTTP/2 gRPC channel safety), why Substrate snapshot/forking eliminates the 80% rollout straggler bottleneck in GRPO (`group_size=G`), and reading live RLVR health curves (`examples/Qwen3-1.7B-verl`).
- **Repos**: `~/src/verifiers`, `~/src/env-rl`, `~/src/agent-substrate`
- **Upstream PR Target (Tier 1 / optional surgical Tier 2)**: Criteria-backed improvement/test in `gke-labs/env-rl` or environment adapter in `verifiers` (or small `env-rl`-motivated bug/benchmark fix in `substrate` if `ready-for-pr`).

---

## Track 4 — RSI Software Factories ("自迭代闭环")

### `[M4.1]` (#10) Zero-Trust RSI Software Factory Architecture: `auto-optimizer` vs `AX` Task/Workspace Plane
- **Focus**: *"The harness decides, the agent proposes"*, Goodhart-resistant composite objectives (Dev + Holdout + latency/token/bloat penalties), and architectural comparison between `auto-optimizer` (`agent-sandbox` + `service-portals`) and running RSI proposer sessions as declarative **`AX` `Task` + `Workspace`** workloads on **Agent Substrate** (`atenet-egress` + `Suspend`/`Resume`/Branching).
- **Repos**: `~/src/auto-optimizer`, `~/src/ax`, `~/src/autoresearch`
- **Upstream PR Target (Tier 1)**: Atomic (<200-line) Go PR in `gke-labs/auto-optimizer`.

### `[M4.2]` (#11) Capstone: End-to-End `ka-rsi` Self-Improvement Loop & Validated Upstream PR
- **Focus**: Full 5-layer synthesis (L0 isolated proposer execution $\rightarrow$ L1 deterministic + statistical Dev/Holdout gate $\rightarrow$ L2 `kube-agents` skill/routing target $\rightarrow$ L3 archived verified trajectories $\rightarrow$ L4 automated keep/revert loop) + mixed final `socratic-tutor` mastery check (`5/5`) + shipping a validated win upstream.
