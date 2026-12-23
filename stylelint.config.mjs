/** @type {import('stylelint').Config} */
const stylelintConfig = {
  extends: ["stylelint-config-standard"],
  ignoreFiles: [
    "**/node_modules/**",
    "**/.next/**",
    "**/out/**",
    "**/build/**",
    "**/dist/**",
  ],
  rules: {
    // CSS Modules use camelCase class names (e.g. `styles.navBar`) and global keyframes.
    "keyframes-name-pattern": "^[a-z][a-zA-Z0-9-]*$",
    "selector-class-pattern": "^[a-z][a-zA-Z0-9-]*$",
    // Design tokens in `src/styles/vars.css` include size tokens such as `--2xs` and `--2xl`.
    "custom-property-pattern": "^[a-z0-9][a-z0-9-]*$",
    // Bundler CSS imports use string notation (`@import "..."`).
    "import-notation": "string",
    // Complex responsive/state selectors intentionally layer overrides across breakpoints.
    "no-descending-specificity": null,
    // Preserve exact OKLCH palette token precision in `src/styles/vars.css`.
    "number-max-precision": null,
    // Keep explicit `-webkit-*` prefixes required for Safari without Autoprefixer.
    "property-no-vendor-prefix": null,
    "selector-pseudo-class-no-unknown": [
      true,
      {
        ignorePseudoClasses: ["global"],
      },
    ],
    // Preserve camelCase `@keyframes` names assigned to `--animation-*` tokens.
    "value-keyword-case": [
      "lower",
      {
        ignoreProperties: ["/^--animation-/"],
      },
    ],
  },
};

export default stylelintConfig;
