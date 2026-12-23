# Architecture Overview

## Runtime Shape

The app is a Next.js App Router single-page frontend. `app/layout.tsx` owns document metadata, local font loading, global CSS, Vercel Analytics (production builds only, keeping local dev CSP free of the external debug-script warning), and portal roots. `app/page.tsx` composes the home page sections in order at `/` and exports static route guardrails so build-time prerendering fails loudly if request-time rendering is introduced.

Browser-dependent behavior is isolated in client components for header/nav state, Base UI mobile menu dialog behavior, hero CTA annotation, testimonials carousel/dialog behavior, shared CTA buttons, and the back-to-top widget.

`public/robots.txt` allows crawlers to access only `/` plus the static Next/image and metadata assets needed to render and preview that route; all other routes are disallowed by default.

## Tooling Baseline

- Node.js `26.15.0` LTS is pinned in `.nvmrc`; `package.json` requires `>=26.15.0`.
- pnpm `12.8.1` is pinned via `packageManager` and `engines.pnpm >=12.8.1`, locked by `pnpm-lock.yaml`, and enforced by `scripts/ensure-pnpm.js` on `preinstall` (accepting pnpm user agents, Corepack's pnpm `.mjs` entrypoint, and Vercel's install environment).
- `pnpm-workspace.yaml` enforces `minimumReleaseAge: 10080` (7 days) and version-scoped `allowBuilds` for `sharp@0.34.5` and `unrs-resolver@1.12.2`.
- Next.js 16 with `next.config.ts` typed by TypeScript, React 19, and strict TypeScript.
- TypeScript 7 (`@typescript/native` npm alias) supplies `tsc`, while `typescript` aliases `@typescript/typescript6` for tools that import the compiler API. `pnpm typecheck` runs `next typegen && tsc --noEmit` targeting `ES2023`; `next-env.d.ts` is gitignored because Next regenerates it across dev/build/typegen contexts.
- Oxlint (`1.98.0`) + Ultracite (`8.3.2`) in `oxlint.config.ts` enforce `core`, `react`, `next`, and all bundled `anti-slop` rules at error (`pnpm lint`).
- Oxfmt (`0.83.0`) + Ultracite (`ultracite/oxfmt`) in `oxfmt.config.ts` and `.gitattributes` enforce consistent formatting, sorted imports/package manifest, and LF line endings (`pnpm format`, `pnpm format:check`), excluding `docs/state/**` so `recovery.py` retains ownership of compact recovery JSON.
- Stylelint (`18.2.0`) + `stylelint-config-standard` (`41.1.0`) in `stylelint.config.mjs` lint all `**/*.css` files (`pnpm lint:css`), preserving CSS Modules camelCase class/keyframe names, `--2xs`/`--2xl` size tokens, exact OKLCH decimal precision, Safari `-webkit-*` prefixes, `:global`, and camelCase `--animation-*` custom property values.
- Varlock + `@varlock/keepass-plugin` manage local dev env variables through commit-safe `.env.schema` (with `KP_DB_PATH`, `KP_PASSWORD`, and `ALLOWED_DEV_ORIGINS` marked `@sensitive`) and gitignored `.env.local`; `pnpm dev` runs through `varlock run --`.
- Husky v9 and commitlint enforce commit messages through `.husky/install.mjs` (`pnpm run prepare`), `.husky/commit-msg`, and `commitlint.config.js` (rejecting `TT-*` scopes, matching branch commit codes, and keeping standard `defaultIgnores`).
- R14Z branch and merge controls are enforced locally through `scripts/branch-policy.py` (native Git hooks installed via `python scripts/branch-policy.py install --mode hosted --remote origin`), in GitHub Actions through `.github/workflows/branch-policy.yml` (`branch-policy` PR route check and `hotfix-sync` check), and on GitHub (`Protect Develop` and `Protect Main` rulesets requiring `branch-policy` with merge commits only, plus strict up-to-date on `main`).
- Startup policy maintenance is opted in via `.agents/r14z-policy.json` and `r14z_policy_maintenance: automatic_prepare` in `.agents/settings.yaml`.

## Component Structure And Content Boundary

Frontend UI code is split by ownership:

- `component-name.tsx` for React implementation files
- `component-name.module.css` for component-local styles
- Page section React components live under `src/sections/<section-name>`
- Site chrome lives under `src/layout/<component-name>`
- Reusable primitives live under `src/shared/ui/<component-name>`
- App-level widgets live under `src/widgets/<widget-name>`
- Shared hooks live in `src/hooks`
- Shared and feature-specific non-component utilities live under `src/utils/<utility-area>`

Russian site content is centralized in typed modules under `src/content/ru`, with shared content contracts in `src/content/types.ts`. Metadata, navigation, footer, section copy, structured cards, testimonials, contact actions, map markers, and static asset references flow through this boundary to prepare for future i18n or selective DB/CMS work.

React component symbols remain `PascalCase`; ordinary source filenames use lowercase kebab-case.

Section anchor ids follow section concepts (`id="pricing"`, `id="contact"`). Normal section anchor offsets align with section vertical margins by breakpoint, while controlled site-nav scrolling reserves the fixed dockbar height plus matching top/bottom visual gap when navigating upward or loading section hashes. The address bar updates the hash on scroll via `history.replaceState`. The Hero nav item points to `/` and scrolls to page top; legacy `/#hero` links normalize back to `/`.

## Styling And Responsive Layout

- CSS Modules are used for component and route-local styles; `app/globals.css` is the global CSS entrypoint and shared global tokens, base styles, and keyframes live in `src/styles`.
- The shared color system lives in `src/styles/vars.css` as OKLCH CSS custom properties, with semantic text tokens aliasing canonical palette tokens.
- Local Inter font files are loaded through `next/font/local` in `app/layout.tsx`.
- Styles follow a mobile-first approach using modern media-query range syntax (e.g., `width >= 577px`):
  - Mobile: `width <= 576px` (`--container-mobile: 432px`)
  - Tablet: `577px` through `1160px` (`--container-tablet: 720px`)
  - Desktop: `1161px` (`--container-desktop: 1300px`)
  - Extra-wide: `1921px+` (`--container-wide: 1600px`, `--container-extra-wide: 1920px`)
  - Back-to-top widget adds a local `1761px` placement threshold.
- The hero fills viewport height on mobile/tablet and uses viewport-aware minimum height floors from `1161px` upward, flexing the desktop main content row to absorb vertical space while keeping CTA and logo rows fixed-size. Visible hero edge spacing targets `40px` on desktop and `56px` at `1921px+`, with extra-wide hero footprint capped at `1600px` including header and top margins. At `1921px+`, root spacing/font tokens scale up while the global section max-width stays capped by `--container-wide` via `--section-max-extra-wide`.

## Interaction Primitives

- Base UI (`@base-ui/react`) is the headless React primitive library for accessible client-side interactions such as the mobile menu dialog (dialog semantics, focus handling, outside dismissal, Escape handling).
- Keep Base UI scoped to interaction semantics and lifecycle behavior; visual motion stays in CSS or GSAP.

## Animation

- GSAP (`gsap`, `@gsap/react`) is the JavaScript animation library for non-trivial motion (continuous loops, measurement-based animation, sequencing, timeline control, and browser-sensitive transform behavior). See `docs/decisions/ADR-001-use-gsap-for-animations.md`.
- `src/styles/animations.css` owns shared global keyframes and exposes animation-name custom properties for CSS Modules.
- CSS transitions and keyframes remain acceptable for simple hover states, small decorative effects, and static animations.
- GSAP setup belongs in client components and cleans up timelines/inline styles via `gsap.context(...).revert()` or `@gsap/react` `useGSAP`.
- The hero role word, note card, and animated stat use a coordinated `@gsap/react` timeline with transform-based movement, mask-softened text edges, shared phase timing, and a reduced-motion fallback.
- Infinite marquees (hero logo marquee and testimonials carousel) share responsive pixel-per-second targets from `src/utils/gsap/responsive-marquee-speed.ts`: `20px/s` on mobile, `28px/s` on tablet, and `44px/s` on desktop. Both are viewport-gated, respect `prefers-reduced-motion`, use delayed/eased non-touch pointer hover pauses, immediate keyboard-focus and modal pauses, and responsive left/right CSS mask fades. The testimonials carousel keeps both visual rows interactive and preserves pause state across responsive timeline rebuilds and dialog closes.
- Animation performance rules: animate `transform`/`opacity` where possible, avoid `transition: all`, disable decorative loops for reduced-motion users, and reserve ScrollTrigger scrub for effects that truly need scroll-position progress.

## Assets And Map

- Product images, testimonial photos, icons, and fonts live under `src/assets`; public web assets live under `public`.
- Raster UI images render through `next/image` with `quality={100}` allowed by `next.config.ts`. Hero and About portraits use mobile assets by default and tablet assets from `577px` via `getImageProps`/`picture` art direction. Services, Pricing, and Testimonials intro illustrations are capped to their `368px` source width at `1921px+` with matching `sizes` hints to avoid upscaling. Height-constrained decorative images keep `width: auto`.
- SVG logo/icon assets render through `next/image` with per-image SVG optimization disabled; the shared brand logo does not request image preload.
- The Contact section uses the vendored Magic UI Dotted Map component under `src/shared/ui/dotted-map` backed by `piri`, with markers for Ufa, Kazan, Naberezhnye Chelny, Moscow, Saint Petersburg, Seattle, Miami, Mexico City, Istanbul, Bursa, Tbilisi, Batumi, Belgrade, Krasnodar, Dubai, Tripoli, and Izhevsk.

## Build And Quality

- `pnpm check`: local non-writing aggregate running `pnpm typecheck && pnpm lint && pnpm lint:css && pnpm format:check && pnpm check:unused`.
- `pnpm typecheck`: runs `next typegen && tsc --noEmit` with TypeScript 7 (`@typescript/native`, `ES2023` target/lib) and the Next TypeScript plugin.
- `pnpm lint`: runs `oxlint --deny-warnings` with Ultracite `core`, `react`, `next`, and `anti-slop` presets (`oxlint@1.98.0`, `ultracite@8.3.2` pinned in `package.json` / `pnpm-lock.yaml`).
- `pnpm lint:css`: runs `stylelint "**/*.css"` (`stylelint@18.2.0`, `stylelint-config-standard@41.1.0` pinned in `package.json` / `pnpm-lock.yaml`, Node `>=26.0.0`).
- `pnpm format` / `pnpm format:check`: runs `oxfmt` / `oxfmt --check` with `ultracite/oxfmt` and `endOfLine: "lf"` (`oxfmt@0.83.0` pinned in `package.json` / `pnpm-lock.yaml`).
- `pnpm check:unused`: runs `knip` (`knip@6.56.2` pinned in `package.json` / `pnpm-lock.yaml`, Node `>=22.12.0` prerequisite satisfied by `.nvmrc` `26.15.0`) to detect unused files, exports, types, and dependencies beyond ordinary typecheck/lint checks. Uses Knip's Next.js, TypeScript, Oxlint, commitlint, and Husky auto-detected entry points. `knip.json` has one justified exclusion: `ignoreDependencies: ["postcss"]`, retained as an explicit Dependabot security pin paired with the `pnpm-workspace.yaml` override and consumed indirectly by Next.js.
- `pnpm build`: runs `next build` and verifies `/` prerenders as static content.
- Deferred external non-Node checkers (not installed on PATH): `osv-scanner`, `betterleaks`, `rumdl`, `typos`, `agnix`, `jactionlint`, and `zizmor`. No automated test runner is configured.
