---
name: "update-portal"
description: "Update and rebuild the ka-rsi multi-page interactive web portal (web/data/portal.json -> site/) and deploy to Vercel whenever Socratic subskill levels change, a milestone lab completes, or an upstream PR is opened."
---

# Update `ka-rsi` Interactive Web Portal

Keep the interactive web portal (`site/`, deployed on Vercel Free Hobby tier via `vercel.json`) synchronized as our living visual record.

## When to Run

1. After a `socratic-tutor` diagnostic or mastery check changes any subskill level (`0–5`).
2. When switching active milestones (`M0.1` -> `M1.1` -> ...) or adding a per-milestone interactive deep-dive (`/milestones/<slug>`).
3. When logging a new hands-on experiment finding, failure taxonomy, or upstream PR (`Tier 1` or `Tier 2 Surgical`).

## Update Procedure

1. **Edit structured state in `web/data/portal.json`**:
   - Update `meta.last_updated` and `meta.active_milestone`.
   - Update `milestones[].status` (`planned` | `active` | `done`) and `milestones[].subskills[].level` (`0`..`5`).
   - Prepend a dated entry to `journal[]` summarizing key insights, lab metrics, or architectural discoveries.
   - Add or update entries in `prs[]` whenever an upstream PR is opened or merged.
2. **(Optional) Add a new milestone deep-dive page**:
   - Add `build_mXY_page(data)` in `scripts/build_site.py`, register `SITE_DIR / "milestones" / "<slug>" / "index.html"` in `generate_expected_files()`, and set `deep_dive_url` on that milestone in `web/data/portal.json`.
3. **Rebuild and verify deterministically**:
   ```bash
   make site
   make verify-site
   ```
4. **Commit & deploy**:
   - Commit both `web/` / `scripts/` and the regenerated `site/` bundle in the same commit (`buildCommand: null` in `vercel.json` serves `site/` directly at the edge with zero build-minute cost).
   - Push to `origin/main` (triggers automatic Vercel Git deployment if linked) or run `make deploy-prod` (`npx --yes vercel --prod`).
