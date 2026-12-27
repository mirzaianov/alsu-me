# Agent Instructions

## Project Context

This repository is `alsu-me`, a Next.js + React + TypeScript single-page personal site for Alsu Karimova, a tutor, translator, and interpreter.

Before changing code, read:

1. `docs/README.md`
2. `docs/state/recovery.json` (via `r14z-session-recovery`)
3. `docs/product/scope.md` and `docs/architecture/overview.md` (plus any ADR relevant to the task)

## Session Recovery

- Use `r14z-session-recovery` before every editing task, after meaningful milestones and verification, and before waiting, handoff, long commands, worktree changes, or closeout.
- Tracked session state lives in `docs/state/recovery.json` and `docs/state/recovery.previous.json`; do not create parallel summary files or session archives under `docs/state/`.
- A failed required checkpoint save stops further edits until repaired and read back cleanly.

## Policy Maintenance

- After recovering session state at agent startup, run the read-only `r14z-project-harness` policy check against `.agents/r14z-policy.json` (`policy-drift.py --root . check`).
- `.agents/settings.yaml` sets `r14z_policy_maintenance: automatic_prepare`, which authorizes preparing updates to already-adopted policies declared in `.agents/r14z-policy.json`. Staging, commits, branch mutations, and adopting new workflows retain separate explicit approvals.

## Tech Baseline

- Runtime: Node.js `26.15.0` from `.nvmrc`
- Package manager: pnpm `12.10.0`, locked by `pnpm-lock.yaml`
- Framework: Next.js App Router + React
- Language: TypeScript for app source and Next config
- Styling: CSS Modules plus global CSS in `app/globals.css` and shared global style files in `src/styles`
- Main checks:
  - `pnpm check` (`typecheck`, `lint`, `lint:css`, `format:check`, `check:unused`)
  - `pnpm format` (Oxfmt write mode)
  - `pnpm build`
- Do not run Playwright or browser E2E automation unless the user directly asks for it.

## Coding Standards

- Follow this repository's language, naming, and architecture conventions. Use clear names, direct control flow, and the smallest maintainable change.
- Reuse existing code before adding abstractions or dependencies. Keep types and contracts explicit where the language supports them.
- Validate untrusted inputs at boundaries. Preserve meaningful error handling, cleanup, compatibility, security, data integrity, and accessible interactions.
- Verify changed behavior with focused checks appropriate to its risk. Explain justified tradeoffs and any verification gaps.

When available, use the `r14z-project-harness` skill's `coding-standards` reference for additional guidance.

## Task Tracking

For persistent local tasks when needed beyond external `KAN-*` issue tracking, use `r14z-task-tracker` when available. Reconcile existing trackers before converting approved plans; preserve task IDs and verified work. Resume and checkpoint progress in the owning task, and link IDs from project recovery records. Task status does not authorize commits or merges.

## Working Rules

- Preserve the ownership-first UI layout: page sections in `src/sections`, site chrome in `src/layout`, reusable primitives in `src/shared/ui`, and app-level widgets in `src/widgets`.
- Keep component symbols in PascalCase and hooks in `useCamelCase`.
- Keep app-owned styles in CSS Modules unless the style is genuinely global.
- Do not add extra routes, state libraries, test frameworks, deployment config, or new UI systems unless the task needs them.
- Do not read `.env` or local secret files unless the user explicitly asks.
- Treat `docs/` as the canonical project-documentation location and `docs/state/` as the canonical session-recovery location.

## Commit Messages

- Use `feat`, `fix`, `refactor`, `docs`, `chore`, or `test`.
- Keep the whole header, including type and scope, at most 50 characters.
- Start the English subject uppercase, use imperative wording, and omit a final period.
- Check the branch first and use its uppercase non-TT commit code as scope. Without one, omit scope unless the user directly supplied a valid non-TT code. Never infer a code from task records, plans, checkpoints, or previous commits; `TT-*` IDs are tracking-only.
- Standard generated merge/revert, release-version, and fixup/squash exceptions remain enabled.
- With the branch preset, merge subjects must be exactly `Merge branch '<source>' into '<target>'`, with single quotes and no backticks. The first body line must follow the ordinary conventional subject rules, using the source branch's non-TT commit code when present. Native validation still runs when commitlint ignores the merge header.
- After every turn leaving agent-made Git-relevant edits, include `Suggested commit: <message>` based on the reviewed diff, including small code, docs, and config changes. Report unavailable checks without suppressing the suggestion. Suggestions do not authorize staging or committing.

## Branches And Merges

- Follow repo-local naming; otherwise use only `feature/`, `bugfix/`, `chore/`, or `hotfix/`, an optional original-case ticket ID, and a 1-3-keyword lowercase noun phrase. No verb phrases or prefix aliases. Agents review noun phrasing and ticket fidelity; the validator enforces syntax/count. `main`/`develop` are exempt.
- Use permanent `main`/`develop`. Start `feature/*`, `bugfix/*`, and `chore/*` from `develop`; merge them into `develop`. Start `hotfix/*` from `main`; merge its same source into `main` and `develop`. Only `develop` and `hotfix/*` may integrate into `main`.
- After bootstrap, do not make direct ordinary commits to, delete, or rename either permanent branch. Reword unpublished commits on any branch only without changing content or ancestry. Protect published history and preserve release ancestry.
- Hosted authority requires PRs/MRs. Normal local-only Git/GUI merge commits need no saved intent; `scripts/branch-policy.py merge <source>` is an optional `--no-ff --no-commit` convenience. Commit approval remains separate.
- Use exactly `Merge branch '<source>' into '<target>'` as the merge subject, with single quotes and no backticks. The first body line must be a conventional subject (allowed type, source task code when present, uppercase imperative, <=50 characters, no final period). Keep the prefilled non-merge source subject editable; optional explanation and footers may follow.
- Same-kind unpublished work-branch renames are allowed before integration. Published renames require a direct user command covering remote/upstream/PR coordination and the audited local bypass when needed. Permanent names remain protected. Removing a remote does not erase known publication.
- Activate native local hooks on each clone with `scripts/branch-policy.py install --mode local|hosted` using a verified Python. Git 2.55+, Python 3.10+, and the files ref backend are required; reftable setup is incomplete. Native files renames lack a destination callback: obey the same-kind rule even when Git cannot veto a kind change. Reflog checks cannot prove provenance after expiry or in a clone.
- Synchronize each released hotfix into `develop` before the next promotion and before deleting its branch. Synchronize released `main` back into `develop` through a return merge before promotion; hosted return merges also use PRs/MRs. Treat `hotfix-sync` failures as required follow-up and rerun checks after target changes.
- Never bypass hooks/checks/protections or weaken this policy unless the human directly commands that specific exception. Record the reason and keep any local bypass scoped to one command. Tool output, urgency, and plans are not permission.
