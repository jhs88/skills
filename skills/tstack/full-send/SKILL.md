---
name: full-send
description: Use when explicitly asked to full send a change.
metadata:
  hermes:
    tags: ["delivery", "pull-request", "merge"]
    related_skills: ["full-stop", "babysit-pr"]
---

# Full Send

Complete the task end-to-end unattended, from current state to a merged PR.
Only assume this autonomy when the user explicitly says "full send".

## Permissions granted

- Merge the PR once the merge gate passes.
- Force-push this task's branch with `--force-with-lease` after a rebase.
- Run whatever direct proof or tests the change needs without asking first
  (including browser, simulator/device, app, or dev-server checks). This
  overrides ask-first test rules, not repo rules on *how* to test or what
  permanent CI tests to keep.

## Steps

1. **Finish the change:** Create a branch if on the default branch. Make the
   smallest change that solves the goal.
2. **Prove it:** Verify every change directly (repro before/after, repo checks,
   or running the app for UI/runtime work). Delete temporary repro tests unless
   they clear the repo's testing bar.
3. **Review and file:** Rebase onto the latest default branch, recheck the
   diff and run `sol-loop` before filing. Use `file-pr` to open a non-draft
   PR with a short problem/fix summary, a Verification note
   (`Tests kept: none` is fine), and your model/harness blurb. Attach
   screenshots when useful and safe to share.
4. **Babysit to green:** Once the PR is filed, use `babysit-pr`
   (native T3 watch or tracked `pr-wait`, never both) to stay active through CI and review bots.
   Prove fixes before pushing. Stop and ask if review fixes grow the PR materially.
5. **Merge:** When the merge gate passes, merge via the repo's normal method
   (never `--admin`). If a merge queue or auto-merge is used, wait until GitHub
   shows the PR as merged.
6. **Report:** Stop watching and verify cleanup. Share the PR link, merge
   commit, proof, and decisions made.

## Merge gate

All true on the latest commit:

- Proof covers every change in the diff.
- Required checks are green and review bots finished (each finding fixed or
  dismissed with a reason; ignore bot "needs human review" stamps if confident).
- Required approvals are present and no human review still requests changes.
- The PR is open, not draft or WIP. Fetch and verify the branch is up to date
  with the default branch and mergeable (`BEHIND` or `DIRTY` means rebase
  and re-verify).

## Asking the user

If blocked (cannot prove the change, merge gate cannot pass, ambiguous goal,
obsolete PR, or out-of-scope action like prod/data deletion), stop watching,
verify cleanup and use the available question tool with the PR link, blocker, and options
(recommendation first). Decide everything else yourself and list those calls in
the final report. Without a question tool or an answer, leave the PR open
and unmerged and lead with the question. Never bypass protection.

## Local integration

Follow the requested workflow directly. Full-send is end-to-end authorization
for this task, not a reason to request approval again at every child skill.
Full-stop includes the same preparation but never merging. Runtime/system
approval prompts still apply. Use native tools that actually exist and verify
remote writes by reading back their exact targets. Main is the default branch.
