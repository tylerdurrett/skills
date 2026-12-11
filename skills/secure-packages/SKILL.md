---
name: secure-packages
description: Check JavaScript dependencies and required system packages for known security risks before installing or recommending them. Use when asked to secure dependencies, get a fresh clone ready for development, or set up native tools or test browsers in a JavaScript repo. Supports npm and pnpm; honor requests for a read-only check.
---

# Secure packages

Invocation authorizes local dependency fixes and installation, unless the user requests inspection only. Aim for a usable checkout with no known fixable vulnerabilities, not a general upgrade to the latest packages. Follow the target repository's instructions and available workflow conventions. Use its declared package manager and existing lockfiles; do not convert projects to another package manager.

For development setup, apply this skill before proposing installation commands, including sudo commands the user must run themselves. Include system packages needed for this task; do not expand into an audit of the whole machine.

## Inspect before executing packages

- Read the working-tree diff, manifests, lockfiles, and package-manager configuration. Preserve unrelated edits. Check Node and package-manager requirements and whether each dependency set already has `node_modules`.
- Include separate lockfiles under hidden tooling directories, excluding installed dependencies and directories forbidden by repository instructions. For example, a Chrome helper under `.agents/skills/chrome-devtools/scripts` may have its own manifest and lockfile outside the root install.
- Inspect lifecycle hooks, registry sources, integrity hashes, and unusual Git, URL, or local dependencies. Verify direct dependencies and packages with install hooks against registry metadata; inspect unfamiliar install scripts without executing them. Hashes and familiar names are not proof of safety. Stop installation of a dependency set with unexplained suspicious behavior and report the evidence.
- Run a current audit for each lockfile without installing or executing package code. For npm:

  ```sh
  npm audit --package-lock-only --ignore-scripts --json
  ```

  For pnpm, use `pnpm audit --json`. Include development and optional dependencies. Use the project's intended registry; do not expose registry credentials. Distinguish vulnerability findings from network, authentication, and audit-service failures. Check upstream advisories for affected versions, fixes, and applicability; installation risk and application exposure are different.

## Check system prerequisites before recommending installation

An npm or pnpm audit does not cover OS libraries or downloaded browser binaries. Browser dependency hints establish compatibility, not security clearance.

- Identify the OS release, required browser/tool version, and missing libraries. Explain which feature needs each package and whether it is needed for everyday development or only a particular test suite.
- Inspect the exact package versions and repositories the proposed command would use, including dependencies it would add or upgrade. On Ubuntu/Debian, use `apt-cache policy` and `apt-get --simulate install` for the named packages; refresh stale package metadata before relying on it. Inspect the package list behind wrappers such as `playwright install-deps` before running or recommending them.
- Check current official vendor/distribution security advisories for those packages and that OS release. Compare full distribution versions with the fixed versions: distributions may backport a fix without changing the upstream version. Record relevant CVEs, installed/candidate/fixed versions, and advisory links. No search results alone is not proof of safety.
- Distinguish a fix that does not exist from a published fix unavailable in the machine's enabled repositories or support entitlement. For Ubuntu, check ESM Apps availability and attachment when relevant; do not assume every machine needs Ubuntu Pro. An official image or container is not evidence its packages are patched.
- If a candidate is affected or its status remains unresolved, explain the gap before giving an install command and recommend one supported path with concrete steps. Continue independent setup while any required user action is pending. After installation, verify the installed versions and run the relevant browser/tool smoke check; a passing test does not establish security status.

## Repair the lockfiles

- Prefer targeted patched releases within existing ranges. For npm, a useful starting point is `npm audit fix --package-lock-only --ignore-scripts`; inspect its diff for unrelated churn. For pnpm, use targeted updates with `--lockfile-only --ignore-scripts`, or narrowly scoped overrides with lockfile regeneration under the same flags. Inspect the resulting lockfile. Raise direct dependency minimums when needed to exclude vulnerable releases.
- If remediation needs a major version, review its compatibility requirements and make the smallest supported upgrade explicitly. Do not use `npm audit fix --force` or blanket dependency updates. Keep runtime requirements consistent with the selected packages.
- Respect configured release-age restrictions. Prefer an eligible patched release over disabling the restriction. If no compatible, eligible fix exists, report the remaining issue and continue independent safe work; do not conceal it with an unverified override.
- Re-audit the full lockfiles and inspect new sources and install hooks before installation. Do not report zero vulnerabilities when an audit failed to complete.

## Install or update

Run in each applicable package directory, keeping lifecycle scripts disabled:

| Package manager and state | Command |
| --- | --- |
| npm: fresh checkout without installed packages | `npm ci --ignore-scripts` |
| npm: existing installation | `npm install --ignore-scripts` |
| pnpm: reviewed, consistent lockfile | `pnpm install --frozen-lockfile --ignore-scripts` |

Use `npm ci` only with a consistent lockfile. For an existing installation, update in place instead of deleting `node_modules`; preserve local package patches and do not silently stop running development processes. Inspect any further lockfile changes made during installation.

Handle the root installation with its declared package manager. If the repository only contains tooling packages, operate in those directories without inventing a root manifest. Update separately installed tooling too; install previously absent optional tooling only when requested or needed for validation. A nested package without dependencies does not need a separate install.

If native tools or browser tests need setup, complete the system-prerequisite checks above before recommending or running their installers. Reuse a compatible installed browser when available, or download the matching test browser. Avoid blanket `npm rebuild` or enabling all lifecycle scripts. Explain any setup still missing.

## Verify and report

- Run the repository's available checks, such as `npm run validate` when defined, plus tests for changed optional tooling. Inspect test commands before running them; disabling install scripts does not sandbox later commands. Do not deploy or exercise live recipients as part of validation.
- Investigate failures enough to distinguish an upgrade regression from existing behavior or missing environment setup. Use a disposable baseline when useful, and state which dependencies and browser were held constant. Do not weaken tests or expand into unrelated application fixes just to obtain a green result.
- Recheck audits if installation changed the dependency graph. Review the final diff for credentials, unexpected sources, and unrelated changes.
- Summarize versions changed, fresh installs versus in-place updates, audit results for each dependency set, system-package advisory findings, checks passed or failed, and remaining vulnerabilities or setup. Describe this as basic screening for known issues, not a guarantee against malware. Leave changes local unless publishing or committing was separately requested.
