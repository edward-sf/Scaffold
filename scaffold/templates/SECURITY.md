# Security Policy

<!-- scaffold:write documents.md#security-intro -->

## Supported Versions

During pre-`v1.0.0` development, security fixes for `{{name}}` land through pull requests like any change and ship in a release, as a patch release where a published version is affected. Once `v1.0.0` is released, security patches will be supported for the latest `v1.x` release line.

## Reporting a Vulnerability

**Please do not report security vulnerabilities via public GitHub Issues.**

Instead, please report them privately using **GitHub Private Vulnerability Reporting** (under the repository's **Security** tab -> **Report a vulnerability**) or by contacting the maintainer directly.

Please include:
- A clear description of the vulnerability and affected component(s).
- Steps to reproduce or a minimal proof-of-concept.
- Potential security impact (e.g., data exposure, privilege escalation, secret disclosure).

You can expect an initial acknowledgment within **48 hours** and a remediation timeline once reproduced.

A reported vulnerability is handled privately in a GitHub security advisory, which alone holds its details. The fix ships in a release, and the advisory is published with that release. Any public issue, branch or pull request for the fix names the behaviour it corrects, not the attack.

## Core Security Invariants in Scope

<!-- scaffold:write documents.md#security-invariants -->
