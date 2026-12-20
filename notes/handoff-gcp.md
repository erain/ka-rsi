# Handoff Checkpoint: Transitioning `ka-rsi` Execution to Full GCP / GKE / GPU Environment

**Date:** 2026-12-20  
**Repository:** `https://github.com/erain/ka-rsi`  
**Live Portal:** `https://ka-rsi.vercel.app`  
**Master Tracker:** [GitHub Issue #1](https://github.com/erain/ka-rsi/issues/1)  
**Active Milestone:** [Issue #2 — `[M0.1]`](https://github.com/erain/ka-rsi/issues/2)

---

## 1. Why We Are Moving to the GCP Environment

On the previous single-host workstation (no NVIDIA GPU, small local Multipass cluster), we completed repository mapping, GitHub Issue planning (`#1`–`#12`), portal setup, and the initial offline `devops-bench` baseline. Moving execution to an environment with **full GCP access, managed GKE, Vertex AI, and cloud GPUs** unlocks the full stack cleanly without maintaining local clusters by hand:

- **L1 (`devops-bench`, `eval-runner`)**: Run real GKE stacks (`tasks/gcp/*`, Vertex AI judge via `GCP_PROJECT_ID` + ADC, `eval-runner/dev/tasks/deploy-to-gke`, GCS artifact buckets, Workload Identity Federation).
- **L2 (`kube-agents`)**: Run the real `eval_driven_development.md` loop (`Red → Implement → 3× Green`) on a GKE dev cluster via Cloud Build (`deploy/docker/cloudbuild-ci.yaml`), seeded fleet (`bench/tf/fleet/`), and the A2A `inject` door.
- **L0 + L3 (`agent-substrate`, `google/ax`, `env-rl`, `verifiers`)**: Deploy Substrate + AX onto GKE (`substrate-gke`, `ax` `make images && make deploy`) and run real multi-GPU SFT (`M3.2`) and GRPO/RLVR rollouts (`M3.3` `examples/Qwen3-1.7B-verl` / `prime-rl`).
- **L4 (`auto-optimizer`)**: Run `agent-sandbox` + `service-portals` + Vertex AI IAM (`dev/tasks/setup-vertex-iam`) on GKE.

---

## 2. Exact Current State & Baseline Findings

### Completed in `erain/ka-rsi`
- Mapped all 9 upstream repositories across layers `L0`–`L4` ([`docs/ecosystem-map.md`](../docs/ecosystem-map.md), [`docs/curriculum-plan.md`](../docs/curriculum-plan.md), [`docs/systems-mental-map.md`](../docs/systems-mental-map.md)).
- Created Master Epic `#1` and Milestones `#2` (`M0.1`) through `#12` (`M1.3`) on GitHub Issues as the single source of truth.
- Vendored Jane Street's [`socratic-tutor`](../.agents/skills/socratic-tutor/SKILL.md) and built [`update-portal`](../.agents/skills/update-portal/SKILL.md) + the static multi-page portal in `site/` (auto-deployed from `main` to `https://ka-rsi.vercel.app` via `vercel.json` with `buildCommand: null`).
- All 54 Socratic subskills remain at `0/5` (diagnosis has not started yet — levels are strictly earned, never given).

### Completed Locally in `[M0.1]` (Pre-Handoff Verification)
- Verified `devops-bench` `uv sync --frozen`, `uv run ruff check .`, `uv run python hack/boilerplate.py --dry-run`.
- Ran full pytest suite (`2,363 passed, 12 skipped` in ~21s with clean `HOME` and unset `GEMINI_API_KEY`).
- Ran an isolated `--no-infra` plumbing smoke test on `tasks/kind/readonly-quota`, verifying `manifest.json` (`schemaVersion: 2`), `rows.json` (`iteration: 0`), and `unscoreable` handling when an agent errors out without completing a turn (`status: "success"`, `errors: [...]`, `outcomeScore: null`).
- **Two real upstream bugs uncovered in `kubernetes-sigs/devops-bench` during baseline run (verify open issues/PRs before touching)**:
  1. `VClusterProvider.sandbox_network_plan` (`devops_bench/providers/vcluster.py` + `ClusterInfo` default_factory in `devops_bench/core/context.py`) + `tests/unit/providers/test_providers.py::test_vcluster_plan_refuses_without_a_kubeconfig_path`: `ClusterInfo(name="c1")` populates `kubeconfig_path` from `~/.kube/config` if present, so `sandbox_network_plan` silently reads `~/.kube/config` and returns the host cluster context instead of raising `SandboxError`.
  2. `tests/unit/agents/test_agents_cli_openclaw.py` (`test_effective_provider_accepts_an_agreeing_alias`, `test_build_env_threads_api_key_by_provider`) fails when `GEMINI_API_KEY` is exported in the ambient shell because those two tests omit `monkeypatch.delenv("GEMINI_API_KEY", raising=False)`.

---

## 3. Bootstrap Checklist for the Takeover Agent on GCP

1. **Clone `erain/ka-rsi` and read its contracts first**:
   - `AGENTS.md`, `docs/systems-mental-map.md`, `docs/ecosystem-map.md`, `docs/curriculum-plan.md`, `.agents/skills/socratic-tutor/SKILL.md`, `.agents/skills/update-portal/SKILL.md`.
2. **Clone the 9 upstream repositories under `~/src/<repo>`** (preserving `upstream` + `erain/<repo>` fork remotes; do not modify `erain/ka-rsi` to hardcode local host paths):
   - Tier 1 (Primary PR Targets): `kubernetes-sigs/devops-bench`, `gke-labs/kube-agents`, `gke-labs/eval-runner`, `gke-labs/auto-optimizer`, `gke-labs/env-rl`, `gke-labs/rl-for-k8s`, `PrimeIntellect-ai/verifiers`.
   - Tier 2 (Low Weight, Surgical PRs Only): `google/ax`, `agent-substrate/substrate`.
3. **Check GCP / GKE readiness**:
   - Inspect `gcloud config list`, active project, IAM/ADC, quota, and available GKE / GPU capacity with the user before provisioning cloud resources.
   - Prefer GKE + OpenTofu (`devops-bench` GCP stacks, `kube-agents` `terraform/examples/full-install`, `eval-runner` `deploy-to-gke`, `substrate-gke`) rather than managing local Multipass/Kind clusters manually.
4. **Resume directly at Issue `#2 [M0.1]`**:
   - Confirm with the user whether to start the **`socratic-tutor` diagnostic for `[M0.1]`** (3–5 questions, ONE at a time, zero lecturing) or first run one real live GKE/Kind `devops-bench` task (`results.json` with a full `trajectory` + `verification_report`) and then enter the Socratic loop.
   - Keep `web/data/portal.json` → `site/` updated via `make site && make verify-site` and pushed to `erain/ka-rsi` `main` (auto-deploys to `https://ka-rsi.vercel.app`, or run `vercel --prod` if logged into Vercel on the new host).
