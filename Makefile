.PHONY: help site verify-site serve deploy-preview deploy-prod

help: ## Show available targets for the ka-rsi portal and workspace
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

site: ## Regenerate the static multi-page interactive portal into site/
	python3 scripts/build_site.py

verify-site: ## Verify site/ is deterministically in sync with web/data/portal.json
	python3 scripts/build_site.py --check

serve: site ## Preview the interactive portal locally at http://localhost:3000
	python3 -m http.server 3000 -d site

deploy-preview: verify-site ## Deploy a preview URL to Vercel Free (Hobby) tier
	npx --yes vercel

deploy-prod: verify-site ## Deploy production site/ to Vercel Free (Hobby) tier
	npx --yes vercel --prod
