# Task 5, fix round 1: report

Worktree `/home/user/Scaffold/.claude/worktrees/task5-fix`, branch `sdd-task5-fix`, from ff3246e. Not pushed.

Commits, in order:
- `dd228df` fix(plugin): fail a task pull request whose last review was not made on its head commit
- `bad591f` fix(plugin): apply the first review of the leg skill

Status: DONE_WITH_CONCERNS (concerns at the end). The task stays open: eight scenarios still have no with-skill run, and L7 is to be run again on this skill by the controller.

## Tests

- Python 3.13, `scaffold/dev/run-tests`: 485 tests, OK, output pristine (was 482 before the round's new script tests, plus layout tests).
- Python 3.11, `cd scaffold && python3.11 -B -m unittest discover -s dev/tests -t .`: 485 tests, OK.
- `claude plugin validate .`: Validation passed.
- `git status --short` empty after the commits.

`SKILL.md`: 19,075 bytes as written; **19,889 bytes** with `${CLAUDE_SKILL_DIR}` (6 uses) and `${CLAUDE_PLUGIN_ROOT}` (3 uses) replaced by a 120-character path. Pinned under 20,000 in the layout test.

## TDD evidence

### R1, the script (`L-TASK-REVIEWS`)

RED, first run (`cd scaffold && python3 -B -m unittest dev.tests.test_check_leg dev.tests.test_fake_github`): 5 failures and 3 errors; the errors were `FakeGitHub.add_review() got an unexpected keyword argument 'commit_id'`, expected since the fake did not take one. After giving the fake an optional `commit_id` (the test of the fake then passing), the second RED run, against `leg.py` unchanged:

```
FAIL: test_a_review_not_made_on_the_head_commit_fails_by_number_and_commits
AssertionError: <Status.PASS: 'PASS'> != <Status.FAIL: 'FAIL'>
FAIL: test_a_review_whose_commit_cannot_be_read_is_unverified (commit_id=None)
AssertionError: <Status.PASS: 'PASS'> != <Status.UNVERIFIED: 'UNVERIFIED'>
FAIL: test_a_review_whose_commit_cannot_be_read_is_unverified (commit_id=7)
AssertionError: <Status.PASS: 'PASS'> != <Status.UNVERIFIED: 'UNVERIFIED'>
FAIL: test_a_review_whose_commit_cannot_be_read_is_unverified
AssertionError: <Status.PASS: 'PASS'> != <Status.UNVERIFIED: 'UNVERIFIED'>
FAIL: test_a_task_whose_head_commit_cannot_be_read_is_unverified
AssertionError: <Status.PASS: 'PASS'> != <Status.UNVERIFIED: 'UNVERIFIED'>
Ran 63 tests
FAILED (failures=5)
```

Expected: the check compared no commits. GREEN after the change to `leg._task_reviews`: `Ran 63 tests ... OK`, then the whole suite OK.

New tests, each in its `TestCase` and visible in `-v`:
- `test_check_leg.Leg`: `test_a_review_not_made_on_the_head_commit_fails_by_number_and_commits`, `test_only_the_latest_marked_review_needs_the_head_commit`, `test_a_review_whose_commit_cannot_be_read_is_unverified`, `test_a_task_whose_head_commit_cannot_be_read_is_unverified`, `test_a_pull_request_that_brings_main_in_needs_no_review_on_any_commit` (this last one passed from the start: the sync exemption already held; it pins it for the new rule).
- `test_fake_github.Fake`: `test_a_review_is_made_on_the_commit_given_or_else_on_the_head`.

The FAIL detail: `#12's last scaffold review was made on aaaaaaaa, not on its head commit 01234567; a task merges only on a review round run on its head commit, and #12 has merged, so that round can no longer be run: tell the owner, and record it in the release record under "Could not check"`. A review's `commit_id` that is missing, null or not a string, and a task's `head.sha` that cannot be read, are UNVERIFIED with the shaped "expected form" remedy. Only the latest standing review that carries the marker is compared; `chore/sync-main-` pull requests are skipped before their head commit or reviews are read. Only GET requests (unchanged; the existing GET-only test passes).

### Layout tests

RED (`python3 -B -m unittest dev.tests.test_plugin_layout`, before any skill edit):

```
FAIL: test_every_skill_has_a_frontmatter_a_strict_yaml_parser_reads
AssertionError: False is not true : plugin/skills/leg/SKILL.md: a description holding ': ' or ' #' is quoted
FAIL: test_the_leg_skill_stays_under_its_size_once_its_paths_are_filled_in
AssertionError: 20795 not less than 20000
Ran 18 tests
FAILED (failures=2)
```

The new pattern for `gh pr` / `gh issue` is a class attribute with its own test of examples; the old pattern, run on those examples, missed four of six (`` `gh pr` ``, `use gh pr`, `` `gh issue` ``, `a gh issue` all `False`), so the example test fails with the old pattern. The scan of the skill files uses the new pattern. GREEN: 18 tests OK after the skill edits.

## Item by item

### Rulings

- **R1.** `SKILL.md` Each task step 5 (merge only on the latest standing marked review made on the head commit; any commit after it, the update-branch commit included, needs a new round; `sha` is the commit the review was made on); Resuming in "Also" (`fix-now=0` whose commit is the head: merge; any commit after the latest review: the next round); a new row in the table. `commands.md`: update-branch says it makes a commit needing a new round; squash-merge's `sha` is the reviewed head. `reviewer-prompt.md` section 5 posts with `-f commit_id=<head.sha>` (checked: `POST /repos/{owner}/{repo}/pulls/{pull_number}/reviews` takes `commit_id`, a string, defaulting to the latest commit; the review object's `commit_id` is a nullable string). Script, fake and tests as above; `scaffold/dev/README.md` says the stand-in records the `commit_id` given. `plugin/README.md` `L-TASK-REVIEWS` line. Design 7.2 and 7.8, and a "Refined while building" entry.
- **R2.** `SKILL.md`: rule 4 (no acceptance the owner did not give; covers only the named finding), gate step 2 (outcome "accepted by the owner"), gate step 5 (at the cap the owner has the three threshold choices), the paragraph "An acceptance by the owner", clean-round definition. `reviewer-prompt.md`: given the release pull request's number or "none yet"; reads the record's part and the task pull request's comments; outcome 5; not counted in K; not-deferred list excepts it; output string. `auditor-prompt.md`: reads the record's part (during an audit the release pull request always exists, so every acceptance is in the record); outcome 5, not under must fix, does not keep a round from clean; counts line. `release-record.md` part 7 (title and place, then the quoted words; the move from a task pull request comment) and the Clean rule. Design entry.
- **R3.** `SKILL.md` threshold, second bullet. Design entry (says it is put to the owner).
- **R4.** `SKILL.md` "To pause", "Before anything else" step 2 (standing pause), Resuming, threshold count restarts from the `Leg resumed` comment, table row. `commands.md` "Pause and resume" (exact first lines; where to post; how to find a standing pause: comments, draft advisories, open `bug` issues). `vulnerabilities.md` step 4. Design entry.
- **R5.** `SKILL.md` Start step 1: the private-repository question and the bypass-list question, each once; the pause bullet "at the start, once, a question the conventions check cannot settle (see Start)". `release-record.md` part 9 sentence for the bypass list. Design entry. Checked against `conventions.py`: the two UNVERIFIED messages are "no ruleset ...; ask the owner whether GitHub offers rulesets to this private repository" and `_BYPASS_HIDDEN`.
- **R6 and R6a.** `SKILL.md` rule 5 (with Wording 1), the pause bullet "bringing `main` in stops on a conflict", audit loop "Bringing `main` in" (without asking, named for this leg's release, no review, conflict means abort and pause, audit again; the one clause on `scaffold:release`), Ready step 1. `commands.md` "Bring `main` in": how to tell `main` has moved (`git merge-base --is-ancestor`), a worktree cut from the release branch's head, the merge, on conflict the file list, `merge --abort` and the pause, the push, the pull request's title, metadata and issue-free body, merge with a merge commit once the task tier is green. `vulnerabilities.md` step 5. Design entry, one entry for R6 with the amendment.
- **R7.** `SKILL.md` "Each task" opening; `implementer-brief.md` section 4 (too large: stop and say so). Design entry.
- **Y1.** Description wrapped in single quotes (it holds double quotes and no single quote); layout test `test_every_skill_has_a_frontmatter_a_strict_yaml_parser_reads`, seen failing first.

### Important

1. R1. 2. R2. 3. Wording 5, 6, 13 and 14 applied, with accepted findings left out of the counts. 4. Wording 3 applied; "withheld, handed to the orchestrator" stated as a finding's one outcome in both prompts' outcome sections and their "Never". 5. Both prompts: public-writing rule (section 5 of each); reviewer given the fact where it applies; `vulnerabilities.md` "What the reviewer of the fix is told"; `SKILL.md` gate step 1 passes it. 6. R4. 7. Wording 19 applied.

### Minor

1. Parts named by path once in "The parts", afterwards by file name and "`commands.md`: <step>"; size pinned (above). The three dispatch prompts say "Read and follow <the full path of `x.md`>", the path being the one listed in "The parts".
2. R3. 3. R6. 4. `SKILL.md` Each task step 1 and the pause bullet. 5. `commands.md` "Reading": every list asks `per_page=100` and pages on until a page holds fewer; the prompts' list reads do the same. No `--paginate`. The draft-advisory list has no page numbers in the REST description (cursor parameters), which the text says. 6. `commands.md`: `gh api repos/OWNER/NAME/git/ref/heads/main --jq .object.sha`. 7. R5. 8. R7. 9. `SKILL.md` Ready step 2 and the pause bullet. 10. Both prompts: look for an open issue holding the finding before opening one; Wording 17 in `vulnerabilities.md`. 11. Implementer works in its own worktree (and a detached one for a fix round, pushing `HEAD:<head.ref>`, so that a branch name a first implementer left in the shared clone does not block it); orchestrator runs the check with the release branch checked out at its fetched head (`commands.md` "Check out for the check"); reviewer and auditor `git fetch --unshallow --tags origin` in a shallow clone before the vulnerability test. 12. Wording 22. 13. Pattern and size pin (above). 14. L7's result not edited.

### Wording

1. Rule 5, agreeing with R6. 2. Replaced by R1. 3. Done (SKILL gate step 4; reviewer "Never" and section 3). 4. SKILL gate step 6. 5. SKILL "A clean round", plus R2. 6. Auditor comment item 4. 7. SKILL "Not clean". 8. Rule 3. 9. Replaced by R5's bullet. 10. Replaced by R6. 11. Example row ends "round 2: none"; the Tasks example issue changed from #27 to #26 (I took "L10" to mean `release-record.md` line 10). 12. Part list intro. 13. Clean rule. 14. Row rule. 15. Sentence after part 11. 16. Patch epic with a release preparation last. 17. Both sentences, and the PATCH command to correct the patched version (below). 18. Implementer brief, and SKILL fix-loop step naming the pull request and the review's URL; the brief says how to find the review by its `html_url`. 19. Reviewer section 2. 20. Auditor outcome 3; outcome 1 also covers adding to an open issue under the current epic. 21. Intro. 22. Description. 23. Each task step 7. 24. Full script path at Start and Ready, and once in "The mechanical check". 25. Start step 3. 26. `commands.md` metadata. 27. Not edited (Minor 14).

### The scenario file

L2 point 5, L3 point 4 (and a note that R3 does not change L3's outcome), L9 point 6: each added, with a note that it came after the baseline and why, and that the baseline was graded against the earlier points only. Situations unchanged, so no prompt file regenerated.

## REST calls checked against the description (rest-api-description d06585d)

New or changed: `POST pulls/{n}/reviews` with `commit_id`; `GET git/ref/{ref}` (`heads/main`, `object.sha`); `GET security-advisories` with `state=draft` and `per_page` (cursor paging, no `page`); `PATCH security-advisories/{ghsa_id}` (`vulnerabilities` with `package`, `vulnerable_version_range`, `patched_versions`); `GET issues` with `labels`, `state`, `per_page`, `page`; `GET issues/{n}/comments`, `GET issues/{n}/sub_issues`, `GET commits/{ref}/check-runs`, `GET actions/runs` (with `head_sha`), `GET pulls` (`base`, `state=all`), `GET pulls/{n}/reviews`: each takes `per_page` and `page`; `PUT pulls/{n}/update-branch` (unchanged form). The review object's `html_url` is a required field (used by the implementer to find its review).

## Self-review

Read `SKILL.md` and every part together after the changes: the parts' "given" lists match what `SKILL.md` passes (reviewer: seven facts with the optional security fact; auditor: seven; implementer: five, plus two in a fix round). No part names either path variable. No `gh pr` other than `gh pr ready`, no `gh issue`. The terms are the design's.

## Decisions for the controller (said with the smallest text I could)

1. **An unfixable FAIL from R1.** `L-TASK-REVIEWS` now fails, for good, a merged task whose last review was on another commit. The skill makes this a pause at Ready under Minor 9's rule ("an item that cannot be fixed at its cause"), which Minor 9 stated only for UNVERIFIED. The check stays FAIL even after the owner is told, so such a leg cannot pass the check; the owner would have to decide what then.
2. **A question at the start, before any pull request exists,** is asked in the session only (R4 names no place to post it). A new session asks it again at Start.
3. **Where an acceptance is read in an audit.** The auditor reads only the record's part: by the time of an audit the release pull request exists and every acceptance has been moved into it.
4. **Reading draft advisories** to find a standing pause: where they cannot be read (a cloud session), the skill goes by the comments and the `bug` issues.
5. **Minor 4 in the design:** the existing "Refined while building" entry names a reviewer or auditor failing twice; I did not add the implementer there, as the rulings did not list Minor 4 among the rule changes.
6. **R7's design entry** says only that it narrows section 2's "one or two pull requests" for a leg; the ruling gave no reason, so I gave none.

## Concerns

- `SKILL.md` has 111 bytes of room under the limit with a 120-character path. Any later addition needs a matching cut or a move into a part.
- The rehearsal stand-in (`scaffold/dev/fake_github.py`) does not serve some reads the skill now names: `GET git/ref/heads/main`, `GET security-advisories`, `GET actions/runs`. A rehearsal that follows the skill will get 404 for them. Not changed here (outside the rulings); worth a task before Task 8's rehearsal.
- `commit_id` of a merged task's review can become `null` if GitHub garbage-collects the commit (the REST description says so); the check then reads it as UNVERIFIED, which is the rule, but an old leg could meet it.

## Memory

Used the owner's note "fix-wording-minors-as-found" (edward-sf/scaffold memory): it agrees with the task. Nothing new to save.
