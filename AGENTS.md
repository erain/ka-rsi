# AGENTS.md — `ka-rsi` Operating & Learning Guide

`ka-rsi` (**Kubernetes Agents — Recursive Self-Improvement**) is a personal research map, learning curriculum, and experiment index for mastering modern **Eval-Driven ML / Agentic Systems Engineering** (`Evals & Verifiers` → `Harness Architecture` → `Synthetic Data & RLVR` → `RSI Software Factories`) while shipping real improvements upstream.

## 1. Workspace Topology (`ka-rsi` vs `~/src/`)

- **This repository (`/home/ubuntu/ka-rsi`)** holds **only** the project map, architecture notes, concept syntheses, and cross-repo experiment scripts (`docs/`, `notes/`, `experiments/`).
- **All upstream repositories live in `/home/ubuntu/src/<repo>`** with full read/write Git checkouts (and convenience symlinks under `repos/<repo>` gitignored here):
  - `/home/ubuntu/src/devops-bench` (`kubernetes-sigs/devops-bench`)
  - `/home/ubuntu/src/kube-agents` (`gke-labs/kube-agents`)
  - `/home/ubuntu/src/eval-runner` (`gke-labs/eval-runner`)
  - `/home/ubuntu/src/auto-optimizer` (`gke-labs/auto-optimizer`)
  - `/home/ubuntu/src/env-rl` (`gke-labs/env-rl`)
  - `/home/ubuntu/src/verifiers` (`PrimeIntellect-ai/verifiers`)
  - `/home/ubuntu/src/rl-for-k8s` (`gke-labs/rl-for-k8s`)
- Because upstream repositories move quickly, always fetch `upstream/main` inside `/home/ubuntu/src/<repo>` and cut a fresh feature branch before making any upstream change.

## 2. Planning & Execution Pattern (GitHub Issues as Source of Truth)

GitHub Issues in `ka-rsi` are the **single source of truth** for our roadmap and active work.

**Target Persona & North Star**: Our goal is **Senior Staff Systems Engineer IC mastery** in the Agentic / Post-Training / RSI domain — stripping away ML black-box mysticism by mapping every mechanism onto concrete **systems primitives** (control/data plane boundaries, state invariants, zero-trust sandboxes, tail-latency/KV-cache bottlenecks, statistical SLOs, and feedback-loop stability; see [`docs/systems-mental-map.md`](docs/systems-mental-map.md)). Even operating hands-on as a solo Senior Staff IC, the human author should be able to design, critique, debug, and ship any piece of this stack independently.

Because deep architectural intuition paired with real upstream impact beats rushing, we move deliberately ("慢慢来") and structure every milestone Issue around **six mandatory sections**:

1. **Systems Mental Model & De-Mystification**: What this component *actually does* on the wire in systems engineering terms, and how it maps onto distributed systems / K8s primitives we already know.
2. **Learning Objectives & Core Concepts**: The exact evaluation, statistical, RLVR, or harness architecture concepts to internalize.
3. **Code Reading Targets**: Specific files, types, state machines, and execution paths in `~/src/<repo>` to read and trace together.
4. **Hands-On Lab / Telemetry Inspection**: Reproducible local commands, raw traces/OTel spans/curves to inspect, and experiments to run.
5. **Staff IC Design & Mastery Check**: Concrete whiteboard-level architecture questions, failure modes (Reward Hacking, infra-vs-graded-fail conflation, bottlenecks at 100× scale), and design trade-offs the human author can explain clearly before closing the issue.
6. **Upstream Contribution Target**: A focused, well-scoped upstream PR (bug fix, new eval/verifier, statistical/`pass@k` support, cheat-detection hardening, RL sandbox integration, or harness optimization) prepared according to upstream best practices.

**Pacing & Pedagogy Rule (Jane Street [`socratic-tutor`](.agents/skills/socratic-tutor/SKILL.md))**:
- Whenever we enter the learning / code-understanding phase of an Issue (or whenever the user asks to learn, master, or be quizzed on a milestone), **activate and strictly follow [`.agents/skills/socratic-tutor/SKILL.md`](.agents/skills/socratic-tutor/SKILL.md)**:
  - Break the milestone into **4–8 concrete subskills** and run a **3–5 question pre-teaching diagnostic (ONE question per turn, stop immediately and wait — zero lecturing during diagnostic)** to establish initial levels (`0–5`).
  - Maintain and render the **ASCII Skill Map** (`█` / `░`, levels `0–5`, target `4/5` or `5/5`) after every level change, and persist `save state` blocks in `notes/` or the GitHub Issue thread so sessions resume seamlessly.
  - Teach via the **maieutic / Socratic loop**: ask **ONE question at a time** (predicting code behavior in `~/src/<repo>`, finding flaws in plausible-but-broken verifier/RL designs, defending trade-offs under devil's-advocate pressure). Do not lecture or hand out answers on first mistake — narrow the question to expose contradictions, explain briefly only for genuinely new facts or after 2–3 failed attempts, and require unprompted recall + spaced review to earn level-ups.
  - Support all built-in escape hatches anytime (`"show progress"`, `"harder"` / `"easier"`, `"just tell me"`, `"save state"`, `"resume from:"`).
- When transitioning from learning to upstream coding: never dump an opaque multi-hundred-line patch. Ensure every line proposed upstream can be explained line-by-line by the human author in code review.

## 3. Upstream Pull Request Best Practices

Before touching any upstream repository in `~/src/<repo>`, **always re-read that repository's own `AGENTS.md` and `CONTRIBUTING.md`** in addition to global engineering rules:

### Universal Rules (All Upstream Repos)
- **Zero AI attribution in commits**: Never add `Co-Authored-By:`, `Assisted-by:`, `Generated with ...`, or similar trailers to commit messages (breaks CNCF/Kubernetes CLA checks).
- **Transparent PR disclosure**: Include one plain sentence in the PR description (e.g., *"Drafted with an AI coding assistant; I reviewed and tested every change."*).
- **Overlap check first**: Search open upstream issues and PRs via `gh` before coding so we do not duplicate active work.
- **Draft mode & small scope**: Push feature branches to the `erain/<repo>` fork. Keep PRs small and single-purpose (ideally S/M/L, under 200–500 lines). Always open PRs as `--draft` and never mark ready or merge without explicit user instruction.
- **Author's first review**: Run the repository's full test, lint, and boilerplate targets locally and re-read the complete `git diff` before proposing.

### Repo-Specific Contracts
- **`kubernetes-sigs/devops-bench` (CNCF `kubernetes-sigs`)**:
  - Exclusively use `uv` (`uv sync`, `uv run pytest`, `uv run ruff check --fix && uv run ruff format`, `uv run pre-commit run --all-files`).
  - Every Python file requires complete type hints and the Apache 2.0 license header (`uv run python hack/boilerplate.py --dry-run`).
  - Strictly preserve **cloud-vendor neutrality** in generic framework code and user-facing strings (`devops_bench/providers/<vendor>` owns vendor terms).
  - **CNCF human-initiation rule**: Prepare the tested branch on `erain/devops-bench` and draft the PR description locally; let the human initiate issue/PR submission on `github.com/kubernetes-sigs/devops-bench`.
- **`gke-labs/kube-agents`**:
  - Follow `.agents/rules/` (`core_engineering.md`, `eval_driven_development.md`, `pre_pr_review.md`, `documentation.md`).
  - Conventional Commits (`type(scope): outcome`) and no magic constants (declare named constants at top of file).
  - Use `.github/PULL_REQUEST_TEMPLATE.md` (never `gh pr create --fill`), completing `Self-Review` (adversarial + docs-drift checks in a clean context) and `Testing → Live validation`.
  - Any change affecting agent behavior requires the **Eval-Driven Development loop**: `Red` case → `Implement` → `3× Green` → register case (or documented exemption).
- **`gke-labs/auto-optimizer` & `gke-labs/eval-runner`**:
  - Go standard library first; active-voice technical writing; strict PR line budget (~200 lines max including tests in `auto-optimizer`).
  - Run `gofmt -l .`, `go vet ./...`, `go test ./...`, and `ap` targets (`ap generate //...`, `ap lint`, `ap test`) where configured.
- **`gke-labs/env-rl`**:
  - Acceptance-criteria-first workflow (`docs/plans/<name>/acceptance-criteria.md` ID cited in tests and `## Criteria` PR section).
  - Run `make verify-boilerplate verify-gofmt verify-go-client-deps verify-docs verify-protos verify-layers vet test` and `ruff check` / `pytest` on touched Python modules.
