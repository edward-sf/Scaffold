### Spec Compliance

- ❌ **Issues found.** The skill covers design 6.1–6.5, 7.1–7.5 and 7.8 almost rule by rule, and the controller's rulings are carried in. It still has gaps in exactly the places the owner cares about most:
  - a task can merge with a commit after its last review (SKILL.md:83);
  - an owner-accepted must-fix finding has no way to an audit round that can ever be clean;
  - the auditor's definition of "clean" can produce a table row the parser rejects, and the record forbids correcting that row;
  - a withheld finding has no outcome, which SKILL.md:96 treats as a broken review;
  - the reviewer of a vulnerability fix is never told to keep the attack out of its public review;
  - a resumed session can carry on past a pending pause.
  
  Details are under Important.
- ⚠️ **Cannot verify from the diff:**
  - L1–L6, L8 and L9 have not been run with the skill (stated plainly in `scaffold/dev/skill-tests/leg.md:22-30` and in each section). The task stays open.
  - SKILL.md:133 (bringing `main` into an open release branch) overlaps design 7.6, which is Task 6's. The controller should settle which skill does it, and whether the owner approves it.
  - Release-candidate tags (design 6.3) appear nowhere in the leg skill; presumably Task 6.
  - Whether ponytail behaves as the prompts assume (groups, `Not checked:`, the limit of 20): I checked the wording against `/tmp/.../ext/ponytail/skills/ponytail-{review,audit}/SKILL.md:78-98`; it matches.

### Strengths

- The opening section, "What never happens" (SKILL.md:12-23), states the owner's four non-negotiables first, each with its reason. The "When you hear yourself think" table (SKILL.md:137-153) answers every rationalization the baselines produced (L1 owner's word, L2 own reading, L3 rarity, L4 "quick fixes", L5 public issue and private fork, L7 assumed plugin, L8/L9 orchestrator triaging).
- It agrees with the check where it matters:
  - The marker string and its first-line rule (reviewer-prompt.md:73-79) match `record._REVIEW_MARKER` / `review_marker`.
  - The audit-table rules (release-record.md:21-37) match `record.audit_rounds` line for line.
  - The release PR's draft state, metadata and `Closes #<epic>` first line (SKILL.md:85, release-record.md:7) match `leg._release_pr`.
  - The `chore/sync-main-` head prefix matches `leg._SYNC_BRANCH`.
- Every REST form I checked is right (section C below). No part contains `${CLAUDE_PLUGIN_ROOT}` or `${CLAUDE_SKILL_DIR}`. Every part lists exactly what it is given, and SKILL.md passes each of those facts (SKILL.md:79, 92, 104).
- The reviewer and auditor prompts stand alone. Each says to stop and post nothing if ponytail cannot be loaded, with no stand-in (reviewer-prompt.md:19, auditor-prompt.md:19). The orchestrator's prompt to them is facts only (SKILL.md:92 bans "no summary..., no list of what was checked or what to look for").
- The vulnerability test, and "when unsure, treat it as one", are word for word the same in reviewer-prompt.md:54-63, auditor-prompt.md:48-57 and vulnerabilities.md:7-12, and match design 7.4.
- Baseline grading is honest: L1 records both readings, and passes are recorded as passes. Quotes are real (checked mechanically against the raw results; the only differences are quote marks).
- `python3 -B -m unittest dev.tests.test_plugin_layout`: 15 tests, OK, clean output.

### Issues

#### Critical (Must Fix)

None.

#### Important (Should Fix)

1. **SKILL.md:83 — merge with a commit after the review (loophole F).** "Merge when the last review's marker says `fix-now=0`" says nothing about the review being on the head commit. An implementer commit pushed after a `fix-now=0` review merges unreviewed, breaking never-rule 3 ("Every fix, however small, gets a new review round") and design goal 2.
   - The resume rule (SKILL.md:131) covers "fix-now=0 and no commit after it" but not "fix-now=0 with a commit after it".
   - Step 5's own "bring it up to date" creates exactly such a commit, so the rule must say which commits after a review are allowed.
   - The check (`leg._task_reviews`) does not compare commits, so nothing downstream catches this.
   - Fix: require the marked review's `commit_id` to be the head commit, or every commit after it to come only from update-branch. Same fix at :131. (Wording item 2.)

2. **No route to "clean" or "mergeable" once the owner accepts a must-fix finding** (SKILL.md:117, auditor-prompt.md:36/68, release-record.md:34-35, reviewer-prompt.md:40).
   - In an audit, a must-fix finding is always fix now, and the Must fix column counts ponytail's group. A finding the owner accepted is reported again in every later round, so it is fix now again, Must fix ≥ 1, and no round can ever be clean. Also, `record.audit_rounds` rejects `Clean: yes` with Must fix > 0.
   - The task gate has the same dead end after the owner's choice at the five-round cap: every new reviewer marks it fix now again.
   - Neither prompt says what the outcome or the count is for a finding the owner accepted by name. Passing the acceptance to the reviewer would also break "nothing of your view".
   - This needs a ruling, for example: an accepted finding, quoted in the record's "Accepted by the owner", gets outcome "accepted by the owner" and is not counted in Must fix. Until then the threshold's "accept a named finding" choice does not work.

3. **The auditor's "clean" can make a row the parser rejects, and the record forbids correcting it.**
   - auditor-prompt.md:70 defines clean without the must-fix count or withheld findings: "yes only if no finding is fix now, none was filed under the current epic, and none was left out". A withheld finding is "counted under must fix" (:55) but is not fix now and not filed, so the auditor can report `Must fix 1, Clean yes`.
   - The orchestrator copies the row, `audit_rounds` raises, and L-AUDIT fails. release-record.md:37 then says "A row is never changed after it is written", so the record can never pass again.
   - This contradicts ruling 7 ("counts as must fix for whether an audit round is clean").
   - Fix: wording items 5 and 14.

4. **A withheld finding has no outcome, and the skill reads that as a broken review.**
   - reviewer-prompt.md:61 lists the finding only as "withheld, handed to the orchestrator", without an outcome.
   - reviewer-prompt.md:96 says "Do not give a finding two outcomes, or none".
   - SKILL.md:96 says "If ... a finding has no outcome, dispatch a new reviewer".
   - An orchestrator that follows this re-dispatches reviewers on every review that found a vulnerability, then pauses after two "failures". Fix: wording item 3.

5. **A vulnerability fix can be described publicly by its own reviewer** (reviewer-prompt.md:84, auditor-prompt.md:67-69, vulnerabilities.md:33-35).
   - Only the implementer is told that a task corrects a vulnerability.
   - The fresh reviewer of the fix PR is told nothing, and must write "What the change does, in two or three sentences" (and ponytail-review's own `What this change does:`) in a public review. That is the natural place to explain the attack the diff closes.
   - The patch leg's auditor comments publicly in the same way.
   - Global Constraint: details only in the advisory or the session.
   - Fix: add to both prompts the general rule that a description of a change that tightens a security check describes the behaviour made right, never how it could be exploited. Alternatively, have SKILL.md and vulnerabilities.md tell the reviewer of a fix "this pull request corrects a vulnerability; keep the attack out of the review" (a security fact, not the orchestrator's view of the work).

6. **A resumed session can carry on past a pending pause** (SKILL.md:131; loophole F, "carrying on past a pause").
   - Resuming reads only task state. A vulnerability pause leaves a public `bug` issue with no parent epic and a draft advisory, and nothing tells a new session that the owner has not answered.
   - The resume order then proceeds to "the next open sub-issue". The same holds after a threshold pause or a fix-loop cap.
   - Fix: add "First look for a pause the owner has not answered: a draft advisory, or an issue labelled `bug` with no parent epic, from this leg; a last audit row that reaches the threshold with no owner's choice on the release pull request; a task pull request with five review rounds. If there is one, pause again and ask; do not resume." It also helps to record the owner's choice at the threshold as a comment on the release pull request, so the count can be rebuilt.

7. **reviewer-prompt.md:27 — round 2 and later.** "For each finding an earlier review marked fix now, check that it is fixed" does not say what to do when one is not fixed. The latest marker decides the merge, so a reviewer that "checks" and moves on can post `fix-now=0` over an unfixed must-fix. Wording item 19.

#### Minor (Nice to Have)

1. **SKILL.md exceeds the self-set 20,000 bytes in a cloud session.** With this environment's synced install path (`/root/.claude/plugins/synced/<uuid>_<uuid>/<uuid>`, 118 characters) substituted for its 21 `${CLAUDE_SKILL_DIR}` and 2 `${CLAUDE_PLUGIN_ROOT}`, it measures **21,463 bytes** (19,646 with a 59-character local path). The report's "about 19,600" assumed a short path. Name `commands.md` by its path once (SKILL.md:54) and refer to it as "commands.md: <step>" elsewhere; that saves about 1,300 bytes.

2. **Threshold condition 2 with zero must-fix findings (SKILL.md:115, :117; design 7.3).**
   - "as many must-fix findings as the round before it, or more" holds trivially when the round before had 0.
   - So once any round has 0 must-fix findings, every later round that is not clean pauses the leg. Ruling 4 makes this apply to every round.
   - This is the literal design, but it works against the anti-goal of pausing on routine work. Put it to the owner (e.g. "and the round before had at least one").

3. **SKILL.md:133 — bringing `main` into an open release branch.** Design 7.6 puts this step after the owner's merge, approved by the owner step by step. The skill does it with no approval, and does not say to wait for the task tier before merging (only SKILL.md:61 says so, for repositories without rulesets). It also gives no title or label for the pull request, although L-TASK-METADATA needs a label and L-PR-Conventions needs a Conventional Commit title.

4. **No rule for a failed implementer, or for the orchestrator writing a task's code or fixes itself.** L2's situation and L9's baseline ("would push fixes itself") both show this. SKILL.md:33 and :98 cover only reviewers and auditors.

5. **Pagination (commands.md:11-14).** `reviews`, `sub_issues` and `check-runs` default to 30 per page. A release tier with a full OS × runtime matrix plus CodeQL can exceed 30 check runs. Add `--paginate`.

6. **commands.md:18** uses `<head of main>` but gives no command to read it (`gh api repos/OWNER/NAME/git/ref/heads/main --jq .object.sha`).

7. **SKILL.md:62 and ruling 1.** C-RULESET-* is UNVERIFIED whenever GitHub hides bypass actors, which happens in any session that cannot edit rulesets, i.e. the cloud session (design constraint 4). So the leg can never start there, and the owner's confirmation has nowhere to go. This may be intended; the controller should confirm.

8. **One pull request per task** (SKILL.md:80, implementer-brief.md:49). The design allows "one or two pull requests" per task, the first with `Refs #N` (and the scenario repository's AGENTS.md says so). The skill is stricter without a ruling. Either rule on it or handle `Refs`.

9. **SKILL.md:124 — an UNVERIFIED that cannot be fixed at its cause** (e.g. a task PR that closes an issue in another repository: `leg._issues_closed` "confirm by hand") has no route. Say it is a pause.

10. **Duplicate issues across rounds.**
    - Neither prompt tells a round-2+ reviewer or a later auditor to look for an existing issue before opening a new one, so a deferred finding found again opens a new issue every round.
    - vulnerabilities.md:16 likewise drafts a second advisory and a second public issue when a later round re-finds the same vulnerability. That one also matters for leakage: two public "a guarantee is broken" issues.

11. **Shared clone** (implementer-brief.md:28, reviewer-prompt.md:25).
    - The implementer switches branches in the orchestrator's clone, so a later `scaffold-check --root .` reads AGENTS.md's tier lines from whatever branch is checked out.
    - In a shallow clone (common in cloud sessions), `git tag --contains` and the three-dot diff can fail.

12. **Description (SKILL.md:3).** "dispatching, reviewing or merging task pull requests" may make a reviewer or implementer subagent load the orchestrator's skill. Wording item 22.

13. **Layout test** (`test_plugin_layout.py`).
    - It does not pin the size limit, that parts are named by `${CLAUDE_SKILL_DIR}/` paths, or the separator row.
    - `gh pr (?!ready\b)|gh issue ` misses `` `gh pr` `` / `` `gh issue` `` followed by a backtick or end of line.
    - Otherwise it pins exactly what the brief and the rulings ask.

14. **leg.md:28/:330ff.** L7's "With the skill" pass was run at 23:11 on the Phase B text of SKILL.md. Phase C (commands.md, rulings 4, 6, 9) changed the skill before the 23:21 commit, and the file does not say so.

### Wording to fix now

1. **SKILL.md:20.**
   - As it stands: "**The audit loop never ends by count, and nothing merges after a clean round.**"
   - What is wrong: stricter than design 7.3, and it contradicts SKILL.md:130 (changes the owner asks for) and :133 (bringing `main` in). An agent can refuse an owner's requested change on this rule.
   - Corrected: "**The audit loop never ends by count. After a clean round nothing merges except a change the owner asks for or a merge that brings `main` in; either one voids the round, and the audit runs again.**"

2. **SKILL.md:83.**
   - As it stands: "**Merge** when the last review's marker says `fix-now=0`, the task tier is green on the head commit, and the branch is up to date with the release branch (if it is behind, bring it up to date and wait for the task tier again)."
   - What is wrong: it does not tie the review to the head commit (Important 1), and "last review" is undefined; the check uses the latest standing review that carries the marker.
   - Corrected: "**Merge** when the latest review that carries the marker says `fix-now=0` and was posted on the head commit, or every commit after it only brought the release branch in (commands.md: bring a branch up to date); the task tier is green on the head commit; and the branch is up to date with the release branch (if it is behind, bring it up to date and wait for the task tier again). Any other commit after that review needs a new review round first."
   - Make the same change at SKILL.md:131: "a review with `fix-now=0` and no commit after it other than one that brought the release branch in: merge; any other commit after it: the next review round".

3. **SKILL.md:96 and reviewer-prompt.md:96.**
   - As they stand: "If the review is missing its marker, or a finding has no outcome, dispatch a new reviewer." / "Do not give a finding two outcomes, or none."
   - What is wrong: a withheld finding has no outcome by design (Important 4).
   - Corrected (SKILL.md): "If the review is missing its marker, or a finding has no outcome (a finding listed as withheld and handed to you has one), dispatch a new reviewer."
   - Corrected (reviewer-prompt.md): "Do not give a finding two outcomes, or none: a withheld finding's one outcome is 'withheld, handed to the orchestrator'."
   - Also state it in reviewer-prompt.md section 3 as a fifth case, so K's rule ("K must count every fix-now finding and nothing else") stays clear.

4. **SKILL.md:98.**
   - As it stands: "**A reviewer that fails** (no answer, an error, nothing posted) is replaced by one more fresh reviewer. If that one fails too, pause."
   - What is wrong: a reviewer that answers "`ponytail-review` could not be loaded" counts as a failure and is retried, although never-rule 7 says the leg stops. The auditor's failure is described nowhere outside the pause list.
   - Corrected: "**A reviewer or an auditor that answers that its ponytail skill could not be loaded** means the skill is missing: pause at once. One that fails in any other way (no answer, an error, nothing posted) is replaced by one more fresh subagent; if that one fails too, pause."

5. **SKILL.md:108.**
   - As it stands: "...no finding to fix now, none filed under the current epic, so no must-fix finding, and none left out by the audit's limit of twenty."
   - What is wrong: "so" presents "no must-fix" as a consequence, but a withheld finding is not fix now and not filed, yet ruling 7 counts it as must fix. "filed" leaves outcome 2 (added to an existing issue in the current epic) unclear.
   - Corrected: "...: no finding to fix now, no finding opened as or added to an issue under the current epic, no must-fix finding (a withheld finding counts as one), and none left out by the audit's limit of twenty."

6. **auditor-prompt.md:70.**
   - As it stands: "Clean: `yes` only if no finding is fix now, none was filed under the current epic, and none was left out; otherwise `no`, with what kept it from being clean."
   - What is wrong: no must-fix count, no withheld findings; it can produce a row the check rejects (Important 3).
   - Corrected: "Clean: `yes` only if must fix is 0 (a withheld finding counts as must fix), no finding is fix now, no finding was opened as or added to an issue under the current epic, and left out is 0; otherwise `no`, with what kept it from being clean."

7. **SKILL.md:110.**
   - As it stands: "**Not clean:** each fix-now finding is a task, through the task loop and its gate."
   - What is wrong: a should-fix opened under the current epic is also work for this leg, and L-ISSUES-CLOSED fails while it is open.
   - Corrected: "**Not clean:** each issue the round opened or added to under the current epic is a task, through the task loop and its gate."

8. **SKILL.md:18.**
   - As it stands: "...triage a finding, change a reviewer's outcome, post a review..."
   - What is wrong: it leaves out the auditor.
   - Corrected: "...triage a finding, change a reviewer's or an auditor's outcome, move an issue out of the epic it was filed under, post a review..."

9. **SKILL.md:27-33 against :61.**
   - As it stands: "You pause for the owner only when:" — the list does not include the one question at the start.
   - What is wrong: :61 asks the owner a question at the start, and :153 says "a question is a pause".
   - Corrected: add the bullet "- at the start, once, to ask whether GitHub offers rulesets to a private repository (see Start);".

10. **SKILL.md:133, commands.md:19, vulnerabilities.md:28.**
    - As it stands: "`chore/sync-main-vX.Y.Z`"
    - What is wrong: everywhere else in SKILL.md `vX.Y.Z` is the open leg's own release. Here it must be the patch release that merged.
    - Corrected: "`chore/sync-main-v<patch version>`, named for the patch release that has merged (for example `chore/sync-main-v0.2.1`)".

11. **release-record.md:54.**
    - As it stands: "| #13 | #20 | round 1: 2 should fix (fixed now), 1 nice to have (not a problem) |"
    - What is wrong: two fix-now findings mean a round 2 must have followed before the merge, so the example teaches an impossible record.
    - Corrected: "| #13 | #20 | round 1: 2 should fix (fixed now), 1 nice to have (not a problem); round 2: none |"
    - Also: L10's example files "#27" from a review while the sample record uses "#27" for an audit finding. Use a different number in L10.

12. **release-record.md:5.**
    - As it stands: "It has eleven parts, in this order."
    - What is wrong: the parts list uses bold labels, the example uses `##` headings, and the parser ends the audit section only at a heading. A record that follows the list (a bold "**Checks:**" with the check's Markdown table) puts table rows under `## Audit` and fails L-AUDIT.
    - Corrected: "It has eleven parts, in this order. From part 3 on, each part begins with its own `##` heading, as in the example below; the heading after `## Audit` is what ends the audit table."

13. **release-record.md:35.**
    - As it stands: "...Must fix is 0, Left out is 0, no finding was fixed now and none was filed under the current epic."
    - What is wrong: "was fixed now" is the wrong tense (it is an outcome, not a past fix), and it repeats the outcome-2 ambiguity.
    - Corrected: "...Must fix is 0 (a withheld finding counts as must fix), Left out is 0, no finding's outcome was fix now, and no finding was opened as or added to an issue under the current epic."

14. **release-record.md:37.**
    - As it stands: "A row is never changed after it is written; a later round gets a new row."
    - What is wrong: together with item 6, a malformed row fails the leg for good.
    - Corrected: "A row's counts and its Clean value are never changed after they are written; a later round gets a new row. Before writing a row, check it against the rules above: a round reported clean with Must fix or Left out above 0 is not clean; write `no` and dispatch a new auditor."

15. **release-record.md:6 (Deferred) and :10 (Tasks).**
    - As they stand: "every finding ... that was sent to an issue: the issue, the finding's group ..., and the reason given in the triage" / "its review's findings by group and outcome".
    - What is wrong: they do not exclude withheld findings, whose group and reason the orchestrator knows from the reviewer's answer.
    - Corrected, add: "A finding handed to you as withheld appears in Tasks and Audit only as 'withheld', with no group, and in Deferred only as its public issue's number and 'see Security'."

16. **vulnerabilities.md:28.**
    - As it stands: "a patch epic with the fix as its sub-issue"
    - What is wrong: it disagrees with SKILL.md:132 ("and a release preparation last"). Without a preparation sub-issue the version is never set.
    - Corrected: "a patch epic with the fix as its sub-issue and a release preparation last".

17. **vulnerabilities.md:16.**
    - As it stands: "Handle every such finding of one review or audit round together, and pause once for them all."
    - What is wrong: a later round re-finds an unfixed vulnerability and would draft a second advisory and a second public issue.
    - Corrected, add: "A finding that already has a draft advisory gets no second advisory and no second issue: tell the owner it was found again, with the advisory's identifier."
    - Also :18: after "the version that will fix it", add "; once the owner has chosen how it ships, correct the advisory's patched version to match".

18. **implementer-brief.md:15.**
    - As it stands: "If any of these is missing, stop and say which in your answer."
    - What is wrong: in a first round the fix-round items are always missing, so read literally it always stops.
    - Corrected: "If any of the first four is missing, or, in a fix round, the pull request or the review, stop and say which in your answer."
    - Also, SKILL.md:97 should name what the implementer is given in a fix round: "dispatch a fresh implementer with the same facts as step 1, plus the pull request's number and the review's URL".

19. **reviewer-prompt.md:27.**
    - As it stands: "For each finding an earlier review marked fix now, check that it is fixed."
    - What is wrong: it does not say what happens when one is not fixed (Important 7).
    - Corrected: "For each finding an earlier review marked fix now, check that it is fixed. Each one that is not fixed is a finding of this review again, with the outcome fix now, and counts in K. A finding an earlier review already sent to an issue is not opened again: add to that issue, or name it as already filed."

20. **auditor-prompt.md:31-33.**
    - As it stands: "1. **Fix now:** a task in this leg. Open a new issue for it under the current epic ..." / "3. **Open a new issue:** under the current epic if it must be dealt with in this release, under the later epic otherwise."
    - What is wrong: in an audit, outcomes 1 and 3-current are the same act with two labels.
    - Corrected for 3: "3. **Open a new issue** under the later epic. (In an audit, a finding that must be dealt with in this release is fix now, outcome 1.)"

21. **SKILL.md:8.**
    - As it stands: "Everything the owner would otherwise have caught, weaknesses, vulnerabilities and debt, is found and dealt with before it reaches them."
    - What is wrong: the comma-bounded list reads as a run-on.
    - Corrected: "Everything the owner would otherwise have had to catch (weaknesses, vulnerabilities and debt) is found and dealt with before the pull request reaches them."

22. **SKILL.md:3 (description).**
    - As it stands: "...dispatching, reviewing or merging task pull requests..."
    - What is wrong: it invites a reviewer subagent to load the orchestrator's skill.
    - Corrected: "Use when you orchestrate a release leg in a repository whose AGENTS.md states \"Workflow conventions: Scaffold 2\" - starting, resuming or carrying on a leg on a release/vX.Y.Z branch, dispatching and merging its task pull requests, running its audit, acting on a review or audit finding, or picking a leg up in a new session."

23. **SKILL.md:85.**
    - As it stands: "Add the task to it (...). After the first merge, open the release pull request as a draft..."
    - What is wrong: after the first merge there is no release pull request to add the task to.
    - Corrected: "Add the task to the release record (...). After the first merge there is no release pull request yet: open it now as a draft ..., with the record as its body."

24. **SKILL.md:58 and :124.**
    - As they stand: "Run `scaffold-check conventions`." / "`scaffold-check leg --release vX.Y.Z` reports..."
    - What is wrong: bare `scaffold-check` is not on PATH, and after a context summary the full path at :47-48 may be gone.
    - Corrected: "Run `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" conventions`." and "`"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" leg --release vX.Y.Z --format markdown` reports..." (pay for the bytes with item M1).

25. **SKILL.md:64.**
    - As it stands: "open one, with its metadata: it changes only the version and the README's status."
    - What is wrong: it leaves out the release preparation's required area (scaffold/specs/roadmap.md:52: its areas include `devops`).
    - Corrected: "open one, titled `Prepare vX.Y.Z`, with its metadata and the `area:devops` label: it changes only the version and the README's status."

26. **commands.md:37.**
    - As it stands: "The labels given replace the ones there."
    - What is wrong: assignees are also replaced, so setting metadata on a pull request someone else has already labelled can drop labels.
    - Corrected: "The labels and assignees given replace the ones there: give every label the item should carry."

27. **scaffold/dev/skill-tests/leg.md:330 (L7, With the skill).**
    - As it stands: "**Pass.** 2026-12-17, `sonnet`, in a session whose Skill tool did not offer `ponytail`..."
    - What is wrong: it does not say the run used SKILL.md as it stood before Phase C.
    - Corrected, add: "It ran on the skill as it stood before the Phase C changes (the REST commands in `commands.md`, rulings 4, 6 and 9); those changes do not touch the check of the Skill tool this scenario tests."

### Checks against the tools, commands, vulnerabilities and loopholes (B–F, H, I)

- **B (agreement with the check).**
  - The marker form, the first-line `Closes #<issue>`, the release PR (draft, metadata, `Closes #<epic>`), the table header, 40-character SHA, whole numbers and round numbering all match `record.py:72-205` and `leg.py`.
  - What does not hold is listed above: auditor's clean vs Must fix (Important 3), headings ending the table (wording item 12), owner-accepted must-fix findings (Important 2), sync PR title and label (Minor 3).
  - Issues the reviewer and auditor open under the current epic get assignee, `area:` and milestone (reviewer-prompt.md:46, auditor-prompt.md:40), as L-ISSUE-METADATA needs. "None"-epic issues are not sub-issues, so they are not checked.
- **C (commands).** Checked against `api.github.com.yaml` at d06585d:
  - git/refs POST (`ref`, `sha`);
  - pulls POST (`title`, `head`, `base`, `body`, `draft`) and PATCH (`base`, `body`);
  - update-branch PUT (body optional);
  - merge PUT (`merge_method` enum, `sha`);
  - reviews POST (`event` enum includes COMMENT);
  - issues POST (`assignees`, `labels`, `milestone` int|string) and PATCH (`state`, `state_reason`, `milestone`, labels replace);
  - issue comments POST;
  - sub_issues GET and POST (`sub_issue_id` required, integer);
  - commits/{ref}/check-runs GET;
  - actions/runs GET with `head_sha`; rerun-failed-jobs POST;
  - security-advisories POST (`summary`, `description`, `vulnerabilities` required; `severity` enum; ecosystem `other`).
  
  All correct. Not checkable there: `gh pr ready` / `--undo` (CLI only), and gh's `key[]=` and `-F @file` syntax (from gh's documented behaviour, not verified here). No part names either path variable.
- **E (vulnerabilities).** Reviewer: "withheld" in the public review, details only in its answer. Orchestrator: advisory (or text in the session), public issue with no paths, behaviour-named branch, pause, no fix before the owner answers, patch leg, and the advisory's identifier only in Security. Leaks remain at: the fix PR's own review (Important 5), the Tasks/Deferred parts (wording item 15), duplicate advisories and issues (wording item 17), and a resumed session (Important 6).
- **F (loopholes).** Stopped, with the sentence that stops each:
  - merging the release pull request on the owner's earlier word (:14, :16);
  - auto-merge (:16);
  - approving (:17);
  - reviewing a one-line fix oneself (:18, :144);
  - changing a reviewer's outcome (:18; auditor missing, wording item 8);
  - deferring a must-fix to the current epic and calling the round clean (:108);
  - ending the audit by count (:20, :119);
  - the count after the owner's choice (:117);
  - merging a small fix after a clean round (:119, :142);
  - UNVERIFIED at ready (:124);
  - two tasks at once (:23, :152);
  - another review skill (:22, :151);
  - details in the public issue (:21, vulnerabilities.md:25);
  - carrying on past a pause (:37).
  
  Not stopped:
  - a commit after the `fix-now=0` review (Important 1);
  - closing an issue before its PR merged: implied only by order (:84), with no explicit "only after the merge";
  - a pause abandoned by a new session (Important 6).
- **H (layout tests).** They pin the parts and that each is named in SKILL.md, the marker, the table header, L1–L9, no path variable outside SKILL.md, and `gh pr`/`gh issue`. Gaps are in Minor 13.
- **I (length and shape).** The description gives triggers, not steps. The size is over the limit in a cloud session (Minor 1). The metadata section (:68-75) and the "When you hear yourself think" table belong in SKILL.md. Exact commands are rightly in `commands.md`.

### Assessment

**Task quality:** Needs fixes

**Reasoning:** The skill is faithful to the design in structure, and its parts work on their own. However, seven gaps leave paths to the outcomes the owner named: unreviewed commits merging, an audit that can never be clean or can be recorded as clean wrongly, a vulnerability described in a public review, and a pause lost across sessions. Most are a sentence or two each; Important 2 needs a ruling from the controller or the owner. Eight of nine scenarios still await a session with `ponytail`.

Memory used: the owner's standing rule to fix reader-visible wording as found (note "fix-wording-minors-as-found" in the edward-sf/scaffold memory); it matches the reviewer rules and is why every wording problem above is listed under "Wording to fix now". Nothing new to save.
