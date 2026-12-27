# Roadmap

## Immediate Goal

- Introduce i18n routing and locale-aware content resolution on top of the `src/content/ru` boundary before adding DB/CMS storage.

## Planned Next Steps

- Decide and implement the i18n route and content resolution model on top of `src/content/ru`, including default-locale behavior for `/`, whether locale-prefixed routes such as `/ru` and `/en` are needed, and localized metadata generation.
- Decide which content records genuinely need database or CMS editing after the i18n model is in place (likely testimonials, pricing/service packages, contact submissions, and booking-related data, while ordinary UI labels remain in locale dictionaries).
- Implement fluid scaling using CSS `clamp()`, starting with typography and spacing tokens in `src/styles/vars.css`, to smooth the `1921px+` transition and reduce repetitive extra-wide overrides.
- Manually visually compare the OKLCH color-token migration against the previous palette across mobile, tablet, ordinary desktop, and `1921px+` (Hero blobs, RoughNotation underline, floating header/menu surfaces, testimonial dialog backdrop, scrollbar colors, masks, and shared button states).
- Continue responsive QA for extra-wide Services, Pricing, and Testimonials intro illustrations plus section navigation and hash behavior.

## Near-Term Maintenance

- Keep component, asset, and style naming consistent.
- Verify typecheck, lint, unused-code checks, and production build after structural or dependency changes.
- Keep `README.md`, `AGENTS.md`, and `docs/` aligned when setup or behavior changes.

## Deferred Unless Requested

- Backend services and authentication
- Database or CMS integration
- Automated test framework or browser E2E suite
- Deployment configuration changes beyond existing Vercel setup

## Open Questions

- Should `/` remain Russian permanently, redirect to `/ru`, or become locale-negotiated when an English locale is added?
- Must testimonials, pricing/service packages, and contact/booking data be editable without a code deploy?
- Does any downstream browser-support policy require fallback colors for OKLCH despite current Next/Turbopack support?
- Should higher-resolution `2x` source illustrations be sourced or generated for Services, Pricing, and Testimonials beyond avoiding layout upscaling?
- Should controlled site-nav scroll behavior be extracted into a reusable scroll utility if more non-nav hash handling is added?
