import { createRequire } from "node:module";

const enabled = (value) =>
  !["", "0", "false"].includes(
    String(value ?? "")
      .trim()
      .toLowerCase()
  );

const production =
  process.env.NODE_ENV === "production" ||
  enabled(process.env.npm_config_production) ||
  ["prod", "production"].includes(process.env.npm_config_only) ||
  (process.env.npm_config_omit ?? "").split(/[\s,]+/u).includes("dev");

if (process.env.HUSKY === "0" || enabled(process.env.CI) || production) {
  process.exit(0);
}

const require = createRequire(import.meta.url);

try {
  require.resolve("husky");
} catch (error) {
  if (error.code !== "MODULE_NOT_FOUND") {
    throw error;
  }

  console.warn(
    "Husky is unavailable; commit setup is incomplete. Install development dependencies to enable hooks."
  );
  process.exit(0);
}

const { default: install } = await import("husky");
const diagnostic = install();

if (diagnostic) {
  console.error(diagnostic);
  process.exitCode = 1;
}
