---
name: sol-loop
description: Use when explicitly asked for a Sol review loop.
metadata:
  hermes:
    tags: ["review", "feedback", "iteration"]
    related_skills: ["code-review", "babysit-pr"]
---

# sol-loop

Have a second model review your code in a loop before (or after) opening a PR.

Make the smallest possible changes to satisfy the reviewer. Push back on scope
creep. If the PR size starts to grow meaningfully from review changes, stop
immediately.

## Reviewer

Use one read-only reviewer at a time. No nested delegation. Honor an explicit
alternative model only through a verified native route with the requested
settings. Otherwise use Sol as follows.

In T3, call `orchestrator_capabilities` when available. Pick the latest supported
genuine OpenAI GPT Sol unless the user named a supported version. Verify
provider, driver, originating model ID and native support, not labels; compare
versions numerically. Do not hardcode an ID or substitute a model/version.
Record actual provider, model, and effort only if exposed. Preserve existing
reasoning. Use `delegate_task` every round when supported (`role: "review"`,
`mode: "async"`). Save `taskId`. New `clientRequestId` per round.
`childThreadId` is storage, not the next target. Do not use ordinary threads,
`t3_thread_send`, `create_threads`, or `t3_thread_launch` for review.

If T3 tools are unavailable, or outside T3, use native model discovery and
supported native Sol subagents and keep the child ID. Inspect schemas and agent
types; use supported overrides, not invented commands or options. Inherit Sol
only if its verified identity matches the selection. In Claude Code, use a
custom subagent only if it is set up to run Sol. If no route runs the selected
Sol version, report the blocker. Do not substitute a model.

Do not edit scoped files while review runs. Wait for the notice. Do not
poll or start a second reviewer. Timeout, error, or no reply is not
approval. On failure, cancel, verify stop, restart with the ledger.

## Budget

- Up to 3 rounds (up to 5 for security, auth, permissions, data loss, or
  concurrency, or if the user asks).
- Stop early if a round only has nits, or if your edits are only docs,
  comments, formatting, or deleting redundant tests.

## 1. Scope

Check `git status --short` and keep unrelated changes out of scope (stop and
ask if they overlap). Find the base commit (`git merge-base HEAD
origin/<base-branch>` after `git fetch origin`, or `HEAD` for uncommitted work
only). For PR work, confirm the base and exact head and account for local
changes. Run the relevant checks before sending for review.

## 2. Review brief

Send this brief in round 1:

```
Review only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path>
Base: <sha> (diff with `git diff <base> [-- <paths>]`, plus untracked files in `git status --short`)
Intent: <1-2 sentences>
Out of scope: <scope>
Checks: <results; note missing or pre-failing>

Read surrounding code. Find real bugs, broken callers, or mismatches with intent.
Skip style unless it hides a bug. Favor the smallest change.
Flag unneeded code, guards, or low-value tests (say whether to delete, trim, or fold).
Do not ask for tests on rare edge cases, UI polish, or nits. Only ask for a test if you name the realistic regression and why existing checks miss it.

Severity: blocker (intent is broken), should (real bug callers will hit), nit (everything else).
Reply format:
VERDICT: APPROVE or CHANGES
S1 [blocker|should|nit] <file>:<line> <issue>. Fix: <suggestion>
```

## 3. Handle findings

Verify each finding and its severity yourself. Rare edge cases, other paths,
or bare "add a test" asks are nits no matter how they are labeled.

- **Agree:** Make the smallest fix (prefer deleting or narrowing code over
  adding helpers, caches, or options) and prove it works. Keep a permanent test
  only if it clears the repo's testing bar.
- **Disagree:** Reply with concrete evidence (`file:line`, test, or output).
- **Nit or out of scope:** Decline in one line and note it as a follow-up.

Re-run checks and `git diff --shortstat <base>`. If the PR grew meaningfully
from review changes, stop immediately and check with the user before doing more.

## 4. Follow-up rounds

Update the findings ledger (ID, severity, outcome, evidence). Re-review only
if a blocker or `should` is still open, or if behavior code changed after
the last review.

Send a fresh review task (or follow up the saved native ID outside T3) with the original
brief, what you fixed or disputed (with evidence), and the diff since the last
round. Ask the reviewer to check only open findings and changed code, and mark
each old ID as `resolved` or `still open: <reason>`.

## 5. Finish

- **Approved:** Explicit approval on the current behavior diff, no open
  blockers or `should` items and no concerns of your own.
- **Stuck after two disputed replies or out of rounds:** Summarize both sides in 2-3 lines each and let
  the user decide. Hitting the round limit is not approval.

Do not push during the loop. Push after approval only if asked. When pushing to
a PR, add above the model blurb:

`Reviewed with sol-loop: <N> rounds with <model display name>. Verdict: approved.`

Summarize: rounds, model used, usage if exposed, diff size before/after, what changed, declined
findings, and whether you pushed.

## Local integration

Follow the requested workflow directly. Full-send is end-to-end authorization
for this task, not a reason to request approval again at every child skill.
Full-stop includes the same preparation but never merging. Runtime/system
approval prompts still apply. Use native tools that actually exist and verify
remote writes by reading back their exact targets. Main is the default branch.
