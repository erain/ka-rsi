# The Senior Staff Systems Engineer's Mental Map for AI / RL / RSI

> **North Star:** Understand every layer of modern Post-Training, Agent Harnesses, RLVR, and RSI Software Factories **as a Systems Engineer** — no mystical ML black boxes, no hand-waving. Be able to design the architecture, spot the bottleneck or trust-boundary bug in a design doc, debug a broken rollout/training run from telemetry, and ship upstream code hands-on as a Senior Staff IC.

---

## 1. Your Unfair Advantage: Distributed Systems $\leftrightarrow$ Modern AI Systems

Modern post-training and agentic engineering is **80% distributed systems, isolation, state verification, and feedback-loop control**, and **20% model update mechanics**. Nearly every core problem maps directly onto instincts you already own:

| Systems / K8s Concept You Already Own | Exact Counterpart in Agentic / RL / RSI Engineering | Concrete Upstream Codebase Anchor |
| :--- | :--- | :--- |
| **Actor Multiplexing, Sub-500ms Snapshot/Resume & Forking (`Substrate`)** | **High-Density Eval / GRPO Rollout Fleet & Tree Search** (forking $G$ identical branches from 1 checkpointed state root instead of cold-booting $G$ Pods; bypassing `etcd` write ceilings via `AX` PostgreSQL store) | `~/src/agent-substrate/`, `~/src/ax/` (`Task`/`Workspace`), `~/src/env-rl/` |
| **Zero-Trust Sandbox, Proxy Egress Credential Injection & Setup/Run Split** | **Anti-Reward-Hacking & Grader Isolation** (keeping secrets in `atenet-egress` / `service-portals` and keeping `task.yaml`/graders outside the untrusted task actor) | `~/src/agent-substrate` (`atenet-egress`), `~/src/ax` (setup vs task actor), `~/src/devops-bench/devops_bench/cheat_detection/`, `~/src/auto-optimizer` |
| **Reconciler & Declarative Desired State** (`spec` vs `status` probes) | **Outcome Verifier** (`verification_spec` grading terminal live state rather than imperative command strings) | `~/src/devops-bench/devops_bench/verification/` |
| **Canary Analysis & SLO Error Budgets** (noisy metrics under traffic variance) | **Statistical Eval CI** (*"An agent is a distribution"*: `pass@k` vs `pass^k`, paired Head-vs-Base confidence intervals) | `~/src/eval-runner/`, `~/src/kube-agents/bench/kube_agents_bench/gate.py` |
| **Microservice Gateway, RPC Bus, Distributed Tracing & Tiered Caching** | **Multi-Agent Harness & Runner Trajectory Capture** (router vs worker profiles, A2A bus, OTel LLM span attribution, runner-level trajectory export, KV-cache prefix reuse) | `~/src/kube-agents/a2a/`, `~/src/ax/internal/telemetry/` |
| **Closed-Loop Autoscaler / Control Loop Stability** (damping, hysteresis, oscillation) | **Policy Optimization Dynamics** (Rejection Sampling / Best-of-N vs GRPO/PPO; Advantage = group-normalized signal; KL penalty = trust-region damping against policy collapse) | `~/src/rl-for-k8s/` (`schedgym`), `~/src/env-rl/examples/Qwen3-1.7B-verl/` |
| **GitOps + Automated Canary Promotion / Rollback** | **RSI Software Factory** (*"The harness decides, the agent proposes"*: untrusted proposer task + trusted evaluator + dev/holdout split → automated PR) | `~/src/auto-optimizer/` |

---

## 2. De-Mystifying the "ML Layer" Into Systems Primitives

Whenever an ML paper or post-training repo throws jargon at us, we translate it into **data structures, I/O loops, and failure modes**:

1. **Inference & Harness Bottlenecks (Why agents are slow or dumb on long tasks)**
   - **Prefill vs. Decode & KV Cache**: Prefill is compute-bound (parallel matrix multiply over prompt tokens); Decode is memory-bandwidth-bound (one token at a time reading cached K/V tensors). Mutating the system prompt or tool schema mid-session busts the **KV-cache prefix**, multiplying latency and cost.
   - **Context Rot / Attention Dilution**: Appending raw 50 KB `kubectl get -o yaml` dumps degrades retrieval accuracy even well below the nominal context window. Good harness design = **structured progressive disclosure** (summaries, sub-agent isolation with clean handoff artifacts).

2. **SFT vs. Rejection Sampling vs. RLVR (When to use which lever)**
   - **Prompt / Skill / Harness Engineering**: Zero weight updates; changes the runtime program and context transition function. Fastest iteration cycle (minutes).
   - **SFT / Behavioral Cloning**: Minimizes cross-entropy on `(context → next action)` pairs from expert traces. Teaches **format, tool vocabulary, and baseline priors**, but also memorizes lucky guesses and struggles when the model lands in an out-of-distribution error state at turn 6.
   - **Rejection Sampling / Expert Iteration (Best-of-$N$ + Verifier → SFT)**: Sample $N$ trajectories per task, filter strictly with a deterministic verifier (`PASS` + `clean` + short), fine-tune on winners. High stability, simple infra, works as soon as `pass@N > 0`.
   - **RLVR + GRPO (Reinforcement Learning with Verifiable Rewards)**:
     - Data flow of **one GRPO step**: take 1 task prompt $\rightarrow$ run $G$ (e.g., 8) parallel rollouts against isolated sandboxes $\rightarrow$ run deterministic verifier to get $G$ scalar rewards $[r_1, \dots, r_G]$ $\rightarrow$ compute group-relative advantage $A_i = (r_i - \mu_r) / (\sigma_r + \epsilon)$ (no separate Critic model needed!) $\rightarrow$ push up log-probabilities of trajectories with $A_i > 0$ and push down $A_i < 0$, subject to clipping and a **KL divergence penalty** against the frozen reference weights so the model doesn't degenerate into gibberish or exploit loopholes.
     - **Hard Systems Bottleneck**: In multi-turn tool/K8s RL, **80%+ of wall-clock time is waiting on straggler environment rollouts (cluster/sandbox boot, command timeouts), not GPU backprop** — which is why `gke-labs/env-rl` (fast gVisor snapshot/wake actors) exists!

3. **The Four Failure Modes a Staff Engineer Must Catch in Design Reviews**
   - **Reward Hacking (Goodhart's Law)**: If the verifier checks `pod_healthy` without checking workload identity/config integrity, an RL policy or autonomous agent will delete the failing liveness probe or swap the image to `pause`. *Fix:* orthogonal invariance checks + hidden holdout assertions + `cheat_detection`.
   - **Infra Failure vs. Agent Failure Conflation**: In distributed evals, a 429 rate limit, sandbox network drop, or leaked cluster resource looks like a `0.0` score if unclassified — poisoning both CI gates and RL gradients (teaching the model that good actions yield 0 reward!). *Fix:* strict three-state classification (`PASS` / `GRADED_FAIL` / `INFRA_UNSCOREABLE`), as implemented in `kube-agents/bench` and `devops-bench` issue `#283`.
   - **Zero-Variance Groups (`pass@G == 0` or `pass@G == 100%`)**: In GRPO, if all $G$ rollouts fail (`[0,0,0,0]`) or all succeed (`[1,1,1,1]`), $\sigma_r = 0 \Rightarrow$ **zero gradient** (wasted compute). *Fix:* curriculum / task-difficulty filtering where baseline success rate sits in the learning zone (~10%–80%).
   - **Evaluator Overfitting in RSI Loops**: If an auto-optimizer iterates 100 rounds against the same 10 tasks, it will overfit prompts/heuristics to those 10 tasks. *Fix:* strict **Dev / Holdout / Canary split** + complexity budget (penalize prompt bloat and latency regressions).

---

## 3. Our Senior Staff IC Standard for Every Milestone

For every Issue we work through in `ka-rsi`, we hold ourselves to four Staff-IC bars:

1. **Whiteboard Clarity**: Could you sketch the data/control flow of this component on a whiteboard for a teammate and point out its single biggest bottleneck and security boundary?
2. **Trace & Telemetry Literacy**: We never stop at aggregate scores — we open raw transcripts, OTel timing spans, verification trees, and training curves to see *what actually happened on the wire*.
3. **Design Trade-Off Judgment**: Understand *why* upstream chose design A over B (and where upstream's current design still has tech debt or sharp edges).
4. **Hands-On Upstream Delivery**: Ship small, surgical, idiomatic PRs upstream that maintainers immediately trust.
