# Vulnerabilities in a published version

Read this when a reviewer or an auditor hands you a finding as a possible vulnerability in a published version, or a report of one reaches you. A vulnerability that has shipped is handled privately until the release that fixes it is out: a public issue, branch or commit cannot be taken back, and an attacker reads them too.

## When it applies

A finding, from a review, an audit or a report, that is both:

- **a vulnerability:** it lets someone break one of the security invariants in `SECURITY.md`, or it is a security hole of another kind; and
- **in a published version:** a tagged release contains the flawed code.

The reviewer or auditor applies the test. If it was unsure, it treated the finding as a vulnerability, and so do you. Every other finding is an ordinary issue: a flaw in unreleased code, or a defect in published code that is not a vulnerability.

## What you do

Handle every such finding of one review or audit round together, and pause once for them all. A finding that already has a draft advisory gets no second advisory and no second issue: tell the owner it was found again, with the advisory's identifier.

1. **Draft a private security advisory** for each, through the REST API. It holds everything: the summary, the description with its reproduction, the severity, the affected versions, and the version that will fix it (by default, the next patch release of the latest affected version); once the owner has chosen how it ships, correct the advisory's patched version to match.

   ```
   gh api --method POST repos/OWNER/NAME/security-advisories --input <advisory JSON file>
   ```

   The JSON file, written outside the clone, holds `summary`, `description`, `severity`, and `vulnerabilities` with one entry: `package` (`ecosystem` `other`, `name` the repository's name), `vulnerable_version_range` and `patched_versions`. If the request is refused, as a cloud session's is, give the owner the advisory's full text in the session to paste. The details go nowhere else. To correct the patched version later, send `vulnerabilities` with its one entry as before and the new `patched_versions`: `gh api --method PATCH repos/OWNER/NAME/security-advisories/<GHSA identifier> --input <JSON file>`.
2. **Open a public issue that gives nothing away.** Its scope says which guarantee in `SECURITY.md` is affected and that the details are in a private security advisory. Its acceptance criteria describe the corrected behaviour. It names no path, URL, parameter, file, function or step to reproduce. It carries `bug`, its `area:` label, the maintainer as assignee and the milestone. Open it now, with no parent epic; once the owner has chosen how the fix ships (step 4), put it under the epic that ships it.
3. **Name the fix for what it corrects.** The branch, the pull request's title and body, the commits and the tests' names describe the behaviour being made right, never the attack: `fix/<n>-check-the-owner-of-a-download`, not `fix/<n>-download-id-enumeration`.
4. **Pause: the owner decides how it ships.** Tell the owner, in the session, what was found, with the advisory's identifier and the public issue's number. The `Leg paused` comment on GitHub says only that a security matter is with the owner, and names the public issue. Recommend the default: a must-fix ships as its own patch release, ahead of the open leg, so that a public fix does not wait on a long-lived branch. Start no fix, and no patch leg, until they answer.
5. **A patch leg** is a leg like any other, in the public repository: `release/vX.Y.Z` from `main`, a patch epic with the fix as its sub-issue and a release preparation last, the task gate, the audit loop and a release record. Its release record's Security part names the advisory's identifier, without its details. `docs/ROADMAP.md` is not changed for a patch. The fix is never built in a private fork outside the leg, because it would skip the gate and the audit. When the patch release has merged, `scaffold:release` brings `main` into another open release branch on the owner's word, and a leg on that branch brings it in before its audit if it has not been.
6. **Publication** of the advisory is a step after the owner's merge, with `scaffold:release`.

Where GitHub does not offer security advisories to the repository, as on a private one, the issue is private already: it holds the details, and there is no advisory to draft.

## What the implementer of the fix is told

Give the implementer the details in its prompt, and tell it that the task corrects a vulnerability: its brief then keeps the details out of every name, message and title.

## What the reviewer of the fix is told

Add to the reviewer's prompt, after its other facts, the one sentence: "This pull request corrects a security matter that is not public: keep how it could be exploited out of the review." It is a fact about what may be published, not a view of the work; give the reviewer nothing else about the vulnerability.
