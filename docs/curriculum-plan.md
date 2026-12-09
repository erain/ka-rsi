# Step-by-Step Learning & Upstream Contribution Plan

> **Note:** Once the GitHub repository `erain/ka-rsi` is created, each milestone below becomes a dedicated **GitHub Issue** (our living source of truth). We progress **one issue at a time**, prioritizing conceptual clarity and upstream-grade engineering over speed.

---

## Track 0 — Foundation & Baseline Map

### Issue M0.1: Bootstrap `ka-rsi` Map, Local Toolchain (`tofu`), and Zero-Cost Smoke Run
- **Learning Objectives**:
  - Understand the end-to-end lifecycle of an infrastructure-grounded eval (`Provision → Agent Loop → Chaos → Deterministic Verify → Judge Score → Teardown`).
  - Contrast static text benchmarks with live-state verification.
- **Code Reading (`~/src/devops-bench`)**:
  - `devops_bench/cli.py`, `devops_bench/run.py`, `devops_bench/evalharness/default.py`, `devops_bench/tasks/schema.py`.
- **Hands-On Lab**:
  - Install OpenTofu (`tofu`) locally; run `uv sync` and `uv run pytest` in `~/src/devops-bench`.
  - Execute one `--no-infra` smoke run and one real local Kind run (`tasks/common/opa-remediation` or `tasks/kind/hpa-conflict`), then dissect every field of the emitted `results.json` and trajectory log.
- **Upstream Contribution Opportunity**:
  - Fix any onboarding/doc friction or pick up a small clean result/CLI bug in `devops-bench` (e.g., around manifest model canonicalization `#291`, judge fallback `#286`/`#290`, or timeout partial-trajectory preservation `#285`).

---

## Track 1 — Evals, Verifiers, Statistics & Anti-Cheating ("造尺子")

### Issue M1.1: Anatomy of Deterministic Verifiers & Anti-Reward-Hacking (`cheat_detection`)
- **Learning Objectives**:
  - Outcome-based vs. path-based grading: why grading terminal cluster invariants beats matching `kubectl` strings.
  - **Reward Hacking / Specification Gaming** in live environments (e.g., deleting probes to become `Ready`, reading `task.yaml` from disk, mutating baseline annotations) and how `cheat_detection` + sandbox boundaries block it.
- **Code Reading (`~/src/devops-bench`)**:
  - `devops_bench/verification/spec.py`, `runner.py`, `rollup.py`, `verifiers/`.
  - `devops_bench/cheat_detection/detector.py`, `rules.py`, `inventory.py`.
  - `devops_bench/metrics/pipeline.py` (how deterministic scores interact with `geval.py` and `checklist.py`).
- **Hands-On Lab**:
  - Trace how a `tasks/kind/*` scenario constructs its `chaos_spec` + `verification_spec`.
  - Deliberately simulate a "cheating" fix against a Kind task and observe which verifier or `cheat_detection` rule catches (or misses!) it.
- **Upstream Contribution Opportunity (`devops-bench`)**:
  - Author a new reproducible `tasks/kind/<scenario>/task.yaml` from a real Kubernetes failure mode **or** harden verifier/cheat-detection gaps (e.g., `#245` indirect `task.yaml` discovery, `#248` agent-writable baseline annotations in `IdentityPreservedVerifier`, `#249` fixture false positives).

### Issue M1.2: "An Agent Is a Distribution" — `pass@k`, `pass^k`, and Confidence-Interval Gates
- **Learning Objectives**:
  - Why single-run `pass@1` is statistically noisy for stochastic multi-turn agents.
  - Mathematical & operational difference between **`pass@k`** (discovery/capability upper bound: at least 1 of $k$ succeeds — key for RL exploration & Best-of-N) and **`pass^k`** (production reliability: all $k$ attempts succeed — key for SRE automation).
  - Paired head-vs-base hypothesis testing and confidence intervals (`IMPROVED` / `REGRESSED` / `INCONCLUSIVE`).
- **Code Reading**:
  - `~/src/devops-bench/devops_bench/metrics/passk.py`, `devops_bench/results/row.py`, `devops_bench/results/aggregate.py` (and `roadmap.md` §"Multi-Iteration Pass@k Scoring").
  - `~/src/eval-runner/docs/concept/functionality.md`, `docs/decisions.md`, `pkg/`.
  - `~/src/kube-agents/bench/kube_agents_bench/scoring.py`, `baselines.py`, `gate.py`.
- **Hands-On Lab**:
  - Run $k=5$ repetitions on a borderline task, compute empirical `pass@k`, `pass^k`, and Wilson/bootstrap confidence intervals, and compare `devops-bench`, `kube-agents/bench/gate.py`, and `eval-runner` verdict rules.
- **Upstream Contribution Opportunity (`devops-bench` or `eval-runner`)**:
  - Advance `devops-bench`'s planned **Multi-Iteration `Pass@k` / `Pass^k` execution & aggregation** (`roadmap.md` notes `build_rows()` still hard-codes `iteration=0`) **or** contribute a well-scoped statistical/execution unit in `gke-labs/eval-runner`.

---

## Track 2 — Agentic Harness Architecture & Eval-Driven Tuning ("调系统")

### Issue M2.1: Dissecting `kube-agents` Harness & Its `devops-bench` Plugin Seam
- **Learning Objectives**:
  - How a production multi-agent harness is structured: front-door router (`agents/chat`), specialists (`agents/platform`, `agents/cluster`), A2A bus (`a2a/`), and audited API proxy (`kube-proxy/`).
  - How `kube-agents/bench` extends `devops-bench` out-of-tree via entry points (`--agent-type kubeagents`, `inject` door vs `api` door, delegated `worker_trajectory.py`, and `hermes_otel` `model_time.py`).
- **Code Reading (`~/src/kube-agents`)**:
  - `bench/kube_agents_bench/harness.py`, `inject_transport.py`, `worker_trajectory.py`, `model_time.py`, `verifiers.py`.
  - `agents/chat/SOUL.md`, `agents/platform/SOUL.md`, `agents/cluster/SOUL.md`.
- **Hands-On Lab**:
  - Run `kube-agents`'s offline bench test suite (`bench/tests/` against `tests/fixtures/runs/`), then bring up a local Kind install (`hack/kind-up.sh`) and run a local eval (`agent-kanban-smoke` / `chat-routing-own-cluster-namespaces`), tracing front-door + worker spans and token buckets.
- **Upstream Contribution Opportunity (`kube-agents`)**:
  - Pick up an unassigned `domain:*` eval case or bench harness improvement in `gke-labs/kube-agents` (e.g., open `priority:p1` bench cases like `#7212`, `#7213`, `#7214`, `#7215`, following the overlap check first).

### Issue M2.2: Full `Red → Implement → 3× Green` Loop & Harness Matrix Experiment
- **Learning Objectives**:
  - **Failure Taxonomy construction**: diagnosing whether agent failures stem from context dilution, missing tool affordances, ambiguous skill instructions, or routing mistakes.
  - Quantifying **Quality × Latency (`llm_s`) × Token Cost** trade-offs across prompt/skill decompositions and model-routing configs.
- **Code Reading (`~/src/kube-agents`)**:
  - `.agents/rules/eval_driven_development.md`, `docs/eval-gate-roster.md`, `agents/platform/skills/`, `agents/cluster/skills/`.
- **Hands-On Lab**:
  - Execute a complete **Eval-Driven Development** cycle: establish a reproducible Red case, refine a skill/prompt/routing config, prove `3× Green` with zero regressions, and compare latency/token metrics before vs. after.
- **Upstream Contribution Opportunity (`kube-agents`)**:
  - Submit an eval-backed skill, triage, or latency/token improvement PR to `gke-labs/kube-agents` complete with `Red → 3× Green` evidence.

---

## Track 3 — Data Curation, Rejection Sampling & RLVR Environments ("造考场 / 训模型")

### Issue M3.1: Algorithmic Intuition with `rl-for-k8s` — SFT (BC) vs. Rejection Sampling vs. Policy Gradient
- **Learning Objectives**:
  - Build concrete mathematical and debugging intuition (without getting lost in boilerplate) for:
    - **Witness-backed Synthetic Data** & **Constraint Oracles** (verifiers);
    - **Behavioral Cloning (SFT)** vs. **Self-Imitation / Expert Iteration (Rejection Sampling / Best-of-N distillation)**;
    - **Test-Time Compute (`Best-of-K` + Verifier)** vs. **RL (`PPO` / `GRPO`)**, **Advantage**, **KL Penalty**, and **Entropy / Policy Collapse** (why naive PPO hurt in `schedgym` `DESIGN.md` §11j!).
- **Code Reading (`~/src/rl-for-k8s`)**:
  - `DESIGN.md` (especially training recipe & §11b–11k experiments), `src/schedgym/generator.py`, `constraints.py`, `env.py`, `train.py`, `eval.py`.
- **Hands-On Lab**:
  - Run `pytest` and CPU-scale `schedgym.eval` / mini `schedgym.train` experiments (`JAX_PLATFORMS=cpu`), plotting single-shot vs. `best-of-K` vs. KL penalty effects.
- **Upstream Contribution Opportunity (`rl-for-k8s`)**:
  - Add a diagnostic experiment, GRPO comparison baseline, or reproducibility/test enhancement if an actionable gap emerges.

### Issue M3.2: Trajectory Curation & Verifier-Filtered Synthetic Data Distillation
- **Learning Objectives**:
  - Connect your prior `k8s-model-training` SFT experience to **live-verifier-gated Rejection Sampling**: why filtering multi-turn agent trajectories with deterministic `devops-bench` verifiers + step-efficiency criteria beats unverified LLM distillation, and how to prevent **data contamination** and **mode collapse**.
- **Code Reading**:
  - Compare trajectory schemas across `~/src/devops-bench/devops_bench/agents/result.py`, `~/src/kube-agents/bench/kube_agents_bench/worker_trajectory.py`, and `~/src/env-rl/internal/benchmarking/swebench/trajectories/`.
- **Hands-On Lab**:
  - Build a clean trajectory-curation pipeline on a family of Kind tasks: sample $N$ rollouts per task, filter by `verification_spec == PASS` + `cheat_detection == CLEAN` + minimal tool turns, and evaluate a small open-weight model (via `AGENT_PROVIDER=ollama` or remote vLLM) before/after curation.
- **Upstream Contribution Opportunity (`devops-bench`)**:
  - Upstream clean trajectory export / replay or Ollama / open-weight harness ergonomics improvements discovered during distillation.

### Issue M3.3: Wrapping Kubernetes Tasks as RLVR Environments (`verifiers` + `env-rl`)
- **Learning Objectives**:
  - Understand how **Eval = RL Environment**: mapping `devops-bench` (`task.yaml` + `verification_spec`) onto Prime Intellect `verifiers` (`Taskset` + `Rubric` + `MultiTurnEnv`) and `gke-labs/env-rl` (`ate_env_rl` gVisor actor fleet + `verl` rollout loop).
  - Understand **GRPO** mechanics (`group_size`, group-relative advantage without a critic network), **Reward Shaping** (binary outcome vs. partial rubric credit + format/efficiency penalties), and catching live **Reward Hacking** during rollouts.
- **Code Reading**:
  - `~/src/verifiers/docs/`, `verifiers/`.
  - `~/src/env-rl/docs/architecture.md`, `clients/python/src/ate_env_rl/`, `examples/Qwen3-1.7B-verl/`.
- **Hands-On Lab**:
  - Wrap a fast Kubernetes/config remediation task into a `verifiers` / `ate_env_rl`-compatible environment locally; test parallel rollout + rubric scoring; (optional cloud GPU step) run a small `Qwen3` GRPO run and inspect reward, length, and KL curves.
- **Upstream Contribution Opportunity (`env-rl` or `verifiers`)**:
  - Contribute an integration test, doc clarification, or DevOps/K8s environment example/adapter improvement following `env-rl`'s criteria table workflow.

---

## Track 4 — Building the RSI Software Factory ("自迭代工厂")

### Issue M4.1: Inside `auto-optimizer` — Trust Boundaries in an RSI Loop
- **Learning Objectives**:
  - Why *"The harness decides, the agent proposes"* is the foundational law of RSI software factories.
  - Designing **Goodhart-resistant composite objectives** (e.g., `pass^k` on dev set + non-regression on held-out set + latency/token budget) and **credential-free sandboxes** so the optimizing agent cannot game its own evaluator.
- **Code Reading (`~/src/auto-optimizer`)**:
  - `AGENTS.md`, `docs/design.md`, `.goals/`, `pkg/`, `cmd/`.
  - Contrast with `~/src/autoresearch/program.md` & `train.py`.
- **Hands-On Lab**:
  - Run `auto-optimizer`'s unit & Kind E2E tests locally; trace a complete `goal → sandboxed agent proposal → trusted re-measurement → PR` cycle.
- **Upstream Contribution Opportunity (`auto-optimizer`)**:
  - Pick an atomic (<200-line) open issue in `gke-labs/auto-optimizer` and ship a clean Go PR.

### Issue M4.2: Capstone — Closed-Loop `ka-rsi` Harness Optimizer for `kube-agents`
- **Learning Objectives**:
  - Synthesize Tracks 1–4 into a working **Harness-level RSI loop**: automated failure-trace diagnosis → single-variable hypothesis (skill wording, tool description, or routing threshold) → deterministic + statistical eval gate (dev + holdout split) → keep/revert & draft PR generation.
- **Hands-On Lab & Upstream Outcome**:
  - Run an unattended multi-iteration optimization experiment over a fixed suite of local Kind `devops-bench` / `kube-agents` tasks, audit the winning diffs as a human engineer, and upstream the validated improvement as a high-signal PR to `kube-agents` or `devops-bench`.
