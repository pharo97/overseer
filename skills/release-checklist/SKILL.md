---
name: release-checklist
description: Pre-ship checklist for a web app, mobile app, game or backend service covering product, security, quality, operations and launch. Use before deploying to production, cutting a release, submitting to a store, or launching publicly.
---

# Release checklist

Check each item against evidence (a command output, a screenshot, a link), not memory. Mark anything you could not verify.

## Product
- [ ] Critical journeys work end to end on the release build.
- [ ] Empty, loading, error and success states handled.
- [ ] Onboarding and permission prompts tested.
- [ ] Pricing, terms, privacy and support links correct.

## Security
- [ ] No secrets in the repo or the build (`git log -p | grep` for keys, a secret scanner if available).
- [ ] Authentication and authorization enforced server-side.
- [ ] Rate limits on auth and expensive endpoints.
- [ ] Dependencies scanned; no known critical vulnerabilities.
- [ ] Backups exist and a restore has been tested.

## Quality
- [ ] Typecheck, lint and tests pass on the release commit.
- [ ] Accessibility checks pass.
- [ ] Performance budgets met.
- [ ] Mobile builds tested on real devices; game builds on target hardware.

## Operations
- [ ] Error tracking and uptime monitoring live.
- [ ] Logs carry request and tenant IDs and no secrets.
- [ ] Alerts have an owner.
- [ ] Rollback procedure written and tried.
- [ ] Database migrations ran separately from app startup, expand-and-contract.

## Launch
- [ ] Analytics events fire.
- [ ] Release notes written (run them through `unslop`).
- [ ] Someone is watching dashboards during the rollout.

Deploying, publishing and store submission are outward-facing: confirm with the user before running them.
