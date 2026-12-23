# Recent Changes

Status: project-state recent implementation and documentation history

Keep only the 10 most recent entries.

## Entries

- 2026-12-23: Aligned adopted R14Z project harness config: updated `.agents/settings.yaml` runtime/commands and removed stale personal `safe_directory`, aligned commitlint/Husky (`TT-*` rejection, branch-code scope check, `.husky/install.mjs`, `AGENTS.md` commit rules), and marked `ALLOWED_DEV_ORIGINS` as `@sensitive` in `.env.schema`. [Reason why added: bring already-adopted R14Z tooling and instructions in line with current harness requirements without adopting unrequested workflows.]
- 2026-12-23: Updated Node.js to `26.15.0` LTS in `.nvmrc`, `package.json`, and project documentation to match the system Node version. [Reason why added: keep the pinned project runtime aligned with the installed system Node.js version.]
- 2026-10-03: Replaced deprecated `svg-dotted-map` with its maintained successor `piri@1.3.2` and adjusted the map's marker type for its API. [Reason why added: remove the install deprecation warning using the maintainer's recommended package while retaining the map component.]
- 2026-10-03: Updated dependencies across major versions under the seven-day release policy, refreshed the lockfile and PostCSS/fast-uri overrides, and added the documented TypeScript 7/6 aliases plus ESLint's compatibility helper. [Reason why added: use the latest eligible releases while retaining working compiler-API tooling and existing lint rules.]
- 2026-10-01: Updated Node.js to `24.21.0` LTS and pnpm to `12.8.1` stable in the toolchain configuration and documentation. [Reason why added: refresh the pinned toolchain to the latest Node.js LTS and stable pnpm releases.]
- 2026-06-02: Added a typed local content layer under `src/content/ru` and wired app metadata, navigation, site chrome, section copy, structured cards, testimonials, contact actions, map markers, and static asset references through it. [Reason why added: the project needs a stable content boundary before adding i18n routing or deciding which records should move to a database/CMS.]
- 2026-06-01: Replaced the Contact raster artwork with the Magic UI Dotted Map component and markers for Kazan, Moscow, Bursa, Antalya, Mexico City, Seattle, Florida, Bali, Phuket, Dubai, and Doha. [Reason why added: the Contact section should show the requested global location map using the named component, with styling adapted to the project's CSS Modules setup.]
- 2026-05-31: Added responsive left/right CSS mask fades to the hero logo marquee and testimonials marquee. [Reason why added: the moving items should disappear softly at viewport edges across mobile, tablet, desktop, and extra-wide layouts without overlaying pointer-blocking elements.]
- 2026-05-31: Updated the pnpm build-script allowlist from `unrs-resolver@1.11.1` to `unrs-resolver@1.12.2`. [Reason why added: the lockfile now resolves `unrs-resolver@1.12.2`, so pnpm 11's strict build-script review rejected the package until the version-scoped approval matched.]
- 2026-05-31: Added delayed/eased pointer-hover pause handling for the hero logo marquee and testimonials marquee. [Reason why added: hover pause should feel less abrupt by waiting briefly, easing into the stop, and easing back out after the pointer leaves while preserving immediate focus/modal/offscreen pause semantics.]
