---
name: full-stop
description: Use when explicitly asked for full-stop PR preparation, including a closing "Full stop." that reads like emphasis.
metadata:
  hermes:
    tags: ["delivery", "pull-request", "approval"]
    related_skills: ["full-send", "file-pr"]
---

# Full Stop

Complete the task end-to-end until the PR is ready for the user to merge. Never
merge it.

## Permissions and guardrails

- You may commit, push, rebase, and `--force-with-lease` on this task's branch.
- You may run direct proof and tests without asking first (browser, device,
  app, dev server), overriding ask-first test rules. Follow repo test methods
  and retention rules.
- **Never merge**, enable auto-merge, enter a merge queue, push to the default
  branch, bypass protection, or delegate merging. Disable existing auto-merge and remove the PR
  from any merge queue before starting and before each push. Report changes.
  If you cannot prevent automatic merging, stop and report the blocker.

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
4. **Babysit to ready:** Once the PR is filed, use `babysit-pr`
   (native T3 watch or tracked `pr-wait`, never both) to monitor CI and review
   bots. Prove fixes before pushing. Stop and ask if review fixes grow the PR materially.
5. **Stop at the gate:** Fetch the base. Verify on GitHub that the PR is open,
   up to date, mergeable and not draft/`WIP:`. Confirm auto-merge is off,
   no queue entry, required checks green and review findings resolved.
   Verify required approvals or report exactly which are missing. Recheck
   proof on the final head. Stop watching and verify cleanup before handoff.

## WIP on pushback

If the PR is open and the user pushes back in any way (disagrees, asks for
changes, or questions the diff), mark it WIP immediately before investigating or
editing:

1. Convert to draft (`gh pr ready --undo`) and prefix the title with `WIP:`.
2. Verify both changes, auto-merge off and no queue entry. If the PR closed
   or merged, or either safeguard failed, stop and report immediately.
3. Keep draft + `WIP:` while iterating or if handing back unresolved. Once
   resolved and pushed, remove `WIP:` and mark ready (`gh pr ready`) so CI and
   bots run before stopping at the gate.

## Handoff and blockers

Report: PR link, head SHA, readiness state (ready / waiting on human approval /
blocked), proof, review outcome, risks, and explicit confirmation that the PR
is open, unmerged, and whether it is draft/WIP. If blocked (cannot prove,
ambiguous goal, obsolete PR, or out-of-scope action), stop watching, verify cleanup and ask
with the available question tool (PR link, blocker, recommendation first).
Without an answer, leave the PR open and unmerged and lead with the question.

## Local integration

Follow the requested workflow directly. Full-send is end-to-end authorization
for this task, not a reason to request approval again at every child skill.
Full-stop includes the same preparation but never merging. Runtime/system
approval prompts still apply. Use native tools that actually exist and verify
remote writes by reading back their exact targets. Main is the default branch.
