# Project Documentation

This directory holds persistent project support files and architecture documentation for `alsu-me`.

## Read Order

1. `state/recovery.json` (through `r14z-session-recovery`) for active session recovery and handoff state
2. `product/scope.md` for product boundaries
3. `architecture/overview.md` for implementation structure, runtime baseline, and quality checks
4. `product/roadmap.md` for planned direction and open product questions
5. `decisions/` for accepted architecture decision records (ADRs)

## Directory Roles

- `state/recovery.json` and `state/recovery.previous.json`: tracked session-recovery records owned by `r14z-session-recovery`. Keep only these two files in `docs/state/`; do not create parallel handoff summaries or session archives.
- `product/`: product scope, roadmap, and open product questions.
- `architecture/`: durable architecture overview, tooling baseline, responsive/animation contracts, and quality-check documentation.
- `decisions/`: durable Architecture Decision Records (`ADR-*.md`).
