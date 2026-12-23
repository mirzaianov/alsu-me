# Agent Instructions

## Project Context

This repository is `alsu-me`, a Next.js + React + TypeScript single-page personal site for Alsu Karimova, a tutor, translator, and interpreter.

Before changing code, read:

1. `.agents/project-files/README.md`
2. `.agents/project-files/state/current-status.md`
3. `.agents/project-files/state/next-steps.md`
4. Any product or architecture file relevant to the task

## Tech Baseline

- Runtime: Node.js `26.15.0` from `.nvmrc`
- Package manager: pnpm `12.8.1`, locked by `pnpm-lock.yaml`
- Framework: Next.js App Router + React
- Language: TypeScript for app source and Next config
- Styling: CSS Modules plus global CSS in `app/globals.css` and shared global style files in `src/styles`
- Main checks:
  - `pnpm typecheck`
  - `pnpm lint`
  - `pnpm build`
- Do not run Playwright or browser E2E automation unless the user directly asks for it.

## Working Rules

- Preserve the ownership-first UI layout: page sections in `src/sections`, site chrome in `src/layout`, reusable primitives in `src/shared/ui`, and app-level widgets in `src/widgets`.
- Keep component symbols in PascalCase and hooks in `useCamelCase`.
- Keep app-owned styles in CSS Modules unless the style is genuinely global.
- Do not add extra routes, state libraries, test frameworks, deployment config, or new UI systems unless the task needs them.
- Do not read `.env` or local secret files unless the user explicitly asks.
- Treat `.agents/project-files/state` as the canonical project-state location.

## Commit Messages

- Use `feat`, `fix`, `refactor`, `docs`, `chore`, or `test`.
- Keep the whole header, including type and scope, at most 50 characters.
- Start the English subject uppercase, use imperative wording, and omit a final period.
- Check the branch first and use its uppercase non-TT commit code as scope. Without one, omit scope unless the user directly supplied a valid non-TT code. Never infer a code from task records, plans, checkpoints, or previous commits; `TT-*` IDs are tracking-only.
- Standard generated merge/revert, release-version, and fixup/squash exceptions remain enabled.
- After every turn leaving agent-made Git-relevant edits, include `Suggested commit: <message>` based on the reviewed diff, including small code, docs, and config changes. Report unavailable checks without suppressing the suggestion. Suggestions do not authorize staging or committing.
