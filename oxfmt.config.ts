import { defineConfig } from "oxfmt";
import ultracite from "ultracite/oxfmt";

export default defineConfig({
  ...ultracite,
  endOfLine: "lf",
  ignorePatterns: [
    ...(ultracite.ignorePatterns ?? []),
    "**/.npm-cache",
    "**/.pnpm-cache",
    "**/.pnpm-store",
    ".agents/r14z-policy.json",
    "docs/state/**",
  ],
});
