import { execFileSync } from "node:child_process";

const commitCodePattern = /^(?!TT-)[A-Z]+-\d+$/u;

const localRules = {
  "task-code-scope": ({ scope }) => [
    !scope || commitCodePattern.test(scope),
    "scope must be empty or an uppercase commit code like ABC-123; TT-* is tracking-only",
  ],
  "subject-starts-uppercase": ({ subject }) => [
    !subject || /^[A-Z]/u.test(subject),
    "subject must start with an uppercase letter",
  ],
  "branch-task-scope": ({ scope }) => {
    let branch;

    try {
      branch = execFileSync(
        "git",
        ["symbolic-ref", "--quiet", "--short", "HEAD"],
        {
          encoding: "utf-8",
          stdio: ["ignore", "pipe", "pipe"],
        }
      ).trim();
    } catch (error) {
      // Detached HEAD has no branch commit code.
      if (error.status === 1) {
        return [true];
      }

      return [false, "cannot determine the Git branch; verify the Git runtime"];
    }

    const matches = branch.matchAll(
      /(?:^|[/_-])(?<code>[A-Z]+-\d+)(?=$|[/_-])/gu
    );

    const commitCodes = [
      ...new Set(
        [...matches].flatMap((match) => {
          const code = match.groups?.code;

          return code && commitCodePattern.test(code) ? [code] : [];
        })
      ),
    ];

    if (commitCodes.length > 1) {
      return [
        false,
        "branch has multiple commit codes; use an unambiguous branch name",
      ];
    }

    const [expected] = commitCodes;

    return [
      !expected || scope === expected,
      expected
        ? `scope must match branch commit code ${expected}`
        : "invalid branch scope",
    ];
  },
};

const commitlintConfig = {
  extends: ["@commitlint/config-conventional"],
  defaultIgnores: true,
  plugins: [
    {
      rules: localRules,
    },
  ],
  rules: {
    "header-max-length": [2, "always", 50],
    "subject-case": [0],
    "subject-full-stop": [2, "never", "."],
    "subject-starts-uppercase": [2, "always"],
    "task-code-scope": [2, "always"],
    "branch-task-scope": [2, "always"],
    "type-enum": [
      2,
      "always",
      ["feat", "fix", "refactor", "docs", "chore", "test"],
    ],
  },
};

export default commitlintConfig;
