# Contributing & DevOps Conventions

Welcome to `{{name}}`! This document establishes the repository workflow, branch naming, commit conventions, and branch protection standards used to take `{{name}}` cleanly to `v1.0.0` and beyond.

---

## 1. Branch Protection (`main` and release branches)

Where GitHub offers rulesets to this repository, the `main` branch is protected by an active GitHub Repository Ruleset (**Protect main**), every release branch by a second one (**Protect release branches**), and both by these settings; `SECURITY.md` lists any protection GitHub does not offer it:

- **Pull Requests required:** Direct pushes to `main` and to release branches are blocked; every change lands via a PR.
- **Merge methods:** A task PR is squash-merged into its release branch, using the PR title as the commit subject. A release PR is merged into `main` with a merge commit, using the PR title and description; `main` allows no other method. A merge commit into a release branch is used only to bring `main` into it. Rebase merging is disabled.
- **Who merges into `main`:** Only the maintainer. Everyone working in this repository follows this rule; GitHub does not enforce it.
- **Force pushes & deletions blocked:** Neither `main` nor a release branch can be force-pushed. `main` cannot be deleted; a release branch is deleted when its release PR merges.
- **Required status checks:** A PR must pass its tier's checks on an up-to-date branch. The scaffold sub-issue adds the project's checks to each tier, and `AGENTS.md` names them:
  - **Task tier**, required on PRs into a release branch: `PR Conventions` and `Secret scan`, then the project's fast checks.
  - **Release tier**, required on PRs into `main`: `PR Conventions` and `Secret scan`, then the task tier's project checks plus the full matrix of operating systems and runtimes, the dependency audit and end-to-end runs.

  CodeQL runs on every pull request into `main` and reports to the Security tab; it is not a required check until the scaffold sub-issue decides.
- **Conversation resolution:** All review threads on a PR into `main` must be resolved prior to merge.
- **Auto-delete head branches:** Merged PR branches, release branches included, are deleted automatically on GitHub.

---

## 2. Branch Naming Convention

Each release is built on its release branch, `release/vX.Y.Z`, cut from the head of `main` for minor and patch releases alike. Its pull request, the release PR, targets `main`.

Task branches are cut from the release branch and target it. All task branches must follow:

```text
<type>/<issue-number>-<short-kebab-summary>
```

For small maintenance or documentation changes that have no sub-issue, and only for those, `<issue-number>-` is omitted:

```text
<type>/<short-kebab-summary>
```

A pull request from such a branch closes no issue, and targets the release branch like any other.

### Allowed Prefixes (`<type>`)

| Prefix | Purpose |
| :--- | :--- |
| `feat/` | New user-facing feature or capability |
| `fix/` | Bug fix |
| `docs/` | Documentation-only changes |
| `chore/` | Tooling, dependencies, repo hygiene |
| `refactor/` | Code restructuring without behavior change |
| `test/` | Adding or improving tests / fixtures |
| `ci/` | GitHub Actions and automation workflows |
| `perf/` | Performance and throughput improvements |
| `security/` | Security fixes and hardening |

> Automated dependency bots (`dependabot/*`, `renovate/*`) are automatically exempted by CI.

<!-- scaffold:write documents.md#contributing-branch-examples -->

---

## 3. Commit Messages & PR Titles (Conventional Commits)

PR titles and squash commit messages must follow [Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<optional-scope>): <concise imperative summary>
```

The release PR is titled `chore(devops): release vX.Y.Z`.

Allowed types: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `perf`, `security`, `build`, `revert`.
Use `!` before `:` (e.g., `feat(api)!: ...`) for breaking changes.

> **Enforced automatically:** The `PR Conventions` GitHub Actions workflow validates the branch name, the base branch and the PR title on every pull request.

<!-- scaffold:write documents.md#contributing-title-examples -->

---

## 4. Issue & Milestone Workflow

All pre-GA work is tracked under the single **`v1.0.0`** GitHub Milestone:

- **`[v0.N.0]` Parent Issues (`epic`):** Track each vertical release phase and its exit criteria.
- **Patch releases:** A patch release has no phase. Its parent issue, `[vX.Y.Z] <name>`, holds the fixes it ships as sub-issues.
- **Sub-Issues:** Linked natively under their parent phase issue.
- **Metadata:** Every issue and pull request carries the maintainer as assignee, its `area:` labels and the milestone; an issue for a defect also carries `bug`. A pull request takes the labels and milestone of the issue it names, without `epic`; one with no issue takes the `area:` label its title's scope names.
- **Linking PRs:** The pull request that completes a sub-issue uses `Closes #<number>` in its description; when a sub-issue needs a second pull request, the earlier one uses `Refs #<number>`. GitHub does not act on the keyword in a pull request into a release branch, so it is the record of which sub-issue the pull request completes.
- **Closing issues:** A sub-issue closes when its pull request merges into the release branch, with a comment naming the pull request and the branch. An epic closes when its release PR merges into `main`, through the `Closes #<epic>` that begins the release PR's description. A closed sub-issue means merged and reviewed; a closed epic means released.

Each sub-issue is sized for one or two focused pull requests. Each sub-issue owns one branch, named `<type>/<issue-number>-<short-kebab-summary>`. No branch carries work for two issues. Each pull request addresses exactly one sub-issue. The pull request that completes it uses `Closes #<number>`; when a sub-issue needs a second pull request, the earlier one uses `Refs #<number>`.

---

## 5. Pull Request Checklist

Before requesting review or merging a PR, verify:

1. Branch name, base branch and PR title pass the `PR Conventions` check: a task PR targets the release branch, and only a release PR targets `main`.
2. PR links its one sub-issue with `Closes #N`, or `Refs #N` if a later PR will complete it.
3. Tests cover both happy paths and failure/edge cases, and pass.
4. The task has been reviewed by an agent that did not write it, and each finding is fixed, filed as an issue, or dismissed with a reason, before it merges.

<!-- scaffold:write documents.md#contributing-invariants -->

---

## 6. Versioning & Releases

`{{name}}` follows [Semantic Versioning 2.0.0](https://semver.org/):

- `v0.1.0` – `v0.N.0`: Vertical pre-GA phases leading to feature completion, as planned in `docs/ROADMAP.md`.
- `v1.0.0-rc.1`: Feature-complete release candidate for final testing and sign-off.
- `v1.0.0`: General Availability release with the backwards-compatibility guarantees below.

Each release follows the same path:

- **Preparation:** The last sub-issue of each phase prepares its release, on a `chore/` branch like any task. It changes only what later fixes do not: the version and the README's status. A fix that changes something the preparation wrote makes that edit itself.
- **Audit:** The release is audited after its preparation has merged, on the commit that ships.
- **Release PR:** The release reaches `main` in one pull request from `release/vX.Y.Z`, merged by the maintainer with a merge commit. Its description is the release record.
- **Release candidates:** A release candidate is an annotated tag, `vX.Y.Z-rc.N`, on the head of the release branch, made after a clean audit, with the maintainer's approval, and published as a pre-release. Fixes carry on in the same branch, and its one release PR merges as `vX.Y.Z`.

<!-- scaffold:write documents.md#contributing-compatibility -->
