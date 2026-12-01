---
name: secure-packages
description: Check npm dependencies for basic security risks, fix known vulnerabilities, and install or update packages locally. Use when asked to secure dependencies or prepare a fresh or existing npm checkout; honor requests for a read-only check.
---

# Secure packages

Invocation authorizes local dependency fixes and installation, unless the user requests inspection only. Aim for a usable checkout with no known fixable vulnerabilities, not a general upgrade to the latest packages. Follow the target repository's instructions and available workflow conventions. Use its existing npm lockfiles; do not convert projects from another package manager.

## Inspect before executing packages

- Read the working-tree diff, manifests, lockfiles, and package-manager configuration. Preserve unrelated edits. Check Node/npm requirements and whether each dependency set already has `node_modules`.
- Include separate lockfiles under hidden tooling directories, excluding installed dependencies and directories forbidden by repository instructions. For example, a Chrome helper under `.agents/skills/chrome-devtools/scripts` may have its own manifest and lockfile outside the root install.
- Inspect lifecycle hooks, registry sources, integrity hashes, and unusual Git, URL, or local dependencies. Verify direct dependencies and packages with install hooks against registry metadata; inspect unfamiliar install scripts without executing them. Hashes and familiar names are not proof of safety. Stop installation of a dependency set with unexplained suspicious behavior and report the evidence.
- Run a current audit for each lockfile without installing or executing package code:

  ```sh
  npm audit --package-lock-only --ignore-scripts --json
  ```

  Include development and optional dependencies. Use the project's intended registry; do not expose registry credentials. Distinguish vulnerability findings from network, authentication, and audit-service failures. Check upstream advisories for affected versions, fixes, and applicability; installation risk and application exposure are different.

## Repair the lockfiles

- Prefer targeted patched releases within existing ranges. A useful starting point is `npm audit fix --package-lock-only --ignore-scripts`; inspect its diff for unrelated churn. Raise direct dependency minimums when needed to exclude vulnerable releases.
- If remediation needs a major version, review its compatibility requirements and make the smallest supported upgrade explicitly. Do not use `npm audit fix --force` or blanket dependency updates. Keep runtime requirements consistent with the selected packages.
- Respect configured release-age restrictions. Prefer an eligible patched release over disabling the restriction. If no compatible, eligible fix exists, report the remaining issue and continue independent safe work; do not conceal it with an unverified override.
- Re-audit the full lockfiles and inspect new sources and install hooks before installation. Do not report zero vulnerabilities when an audit failed to complete.

## Install or update

Run in each applicable package directory, keeping lifecycle scripts disabled:

| State | Command |
| --- | --- |
| Fresh checkout without installed packages | `npm ci --ignore-scripts` |
| Existing installation | `npm install --ignore-scripts` |

Use `npm ci` only with a consistent lockfile. For an existing installation, update in place instead of deleting `node_modules`; preserve local package patches and do not silently stop running development processes. Inspect any further lockfile changes made during installation.

Handle the root installation when it is an npm project. If the repository only contains tooling packages, operate in those directories without inventing a root manifest. Update separately installed tooling too; install previously absent optional tooling only when requested or needed for validation. A nested package without dependencies does not need a separate install.

If native tools or browser tests need setup, inspect and run only the specific required setup after the dependency check. Reuse a compatible installed browser when available, or download the matching test browser. Avoid blanket `npm rebuild` or enabling all lifecycle scripts. Explain any setup still missing.

## Verify and report

- Run the repository's available checks, such as `npm run validate` when defined, plus tests for changed optional tooling. Inspect test commands before running them; disabling install scripts does not sandbox later commands. Do not deploy or exercise live recipients as part of validation.
- Investigate failures enough to distinguish an upgrade regression from existing behavior or missing environment setup. Use a disposable baseline when useful, and state which dependencies and browser were held constant. Do not weaken tests or expand into unrelated application fixes just to obtain a green result.
- Recheck audits if installation changed the dependency graph. Review the final diff for credentials, unexpected sources, and unrelated changes.
- Summarize versions changed, fresh installs versus in-place updates, audit results for each dependency set, checks passed or failed, and remaining vulnerabilities or setup. Describe this as basic screening for known issues, not a guarantee against malware. Leave changes local unless publishing or committing was separately requested.
