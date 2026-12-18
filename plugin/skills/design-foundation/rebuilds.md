# The other surfaces' rebuild issues

Follow this part only where the owner, at the design foundation's gate, chose a new look over pages that already ship. The foundation's own task rebuilds the first surface in that look. Every other surface that ships gets an issue of its own to rebuild it, and until that rebuild it keeps its previous look, by the owner's choice. You open those issues right after the owner's approval: after you post the direction on the design-foundation sub-issue, and before the approval comment, which names each surface with its rebuild issue's number.

## Look for the issues already open

A session before you may have opened some of them. Read the open issues: `gh api "repos/OWNER/NAME/issues?state=open&per_page=100&page=1"`, then `&page=2` and on while a page holds 100; the list also holds pull requests, so skip every entry that has a `pull_request` key. An open issue titled `Rebuild <surface> in the approved design` is that surface's rebuild issue already. Of the surfaces other than the first, open only those that are missing.

## Each issue

Title it `Rebuild <surface> in the approved design`. Its body has the same form as the design-foundation sub-issue's:

```
## Scope
Rebuild <surface> in the visual direction DESIGN.md records. This rebuild is taken before any other task that changes <surface>.

## Acceptance Criteria
- [ ] <surface> is rebuilt in the direction DESIGN.md records.
- [ ] <surface> meets <the accessibility standard the sub-issue gives or the owner named at the gate>.
```

Give it the maintainer on the `*` line of `.github/CODEOWNERS` as assignee, the `area:` label of its surface, and the milestone of the epic the owner named for the rebuilds. Then put it under that epic. These are the two commands of the skill's section "The sub-issue":

- `gh api --method POST repos/OWNER/NAME/issues -f title="Rebuild <surface> in the approved design" -F body=@<file> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<the epic's milestone number>`, with the file written outside the clone.
- `gh api --method POST repos/OWNER/NAME/issues/<epic>/sub_issues -F sub_issue_id=<the new issue's id>`, where the id is the `id` field GitHub answered with, not the issue's number.

**Where the owner named no epic for the rebuilds,** open each issue with its assignee and label only: leave out the milestone, and do not put it under an epic. Say in the approval comment that it is not yet placed under an epic.

## The order

The leg that takes the epic a rebuild issue is under takes that rebuild before any other task of the epic that changes its surface. Under this release's epic, that is this leg: the rebuild comes before any later task of this release that changes the surface. The issue's scope says so, so that a session that has only `scaffold:leg` reads the order in the issue.
