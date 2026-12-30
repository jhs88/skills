---
name: babysit-pr
description: Use when asked to monitor, watch, or babysit a PR through CI and review.
metadata:
  hermes:
    tags: ["delivery", "github", "ci"]
    related_skills: ["file-pr", "sol-loop"]
---

# Babysit PR

## Waiting

Use one watcher per PR, owned by the parent. Reuse an active watch. Never
combine watchers, poll, or write a sleep loop.

- With native T3 tools, handle current findings first. Register the PR URL with
  `watch_pull_request`, verify `watching: true`, recheck for races and end the
  turn. On a wake, read the live head, base, checks and reviews again. Report
  registration failures rather than silently switching watchers.
- Otherwise run `python3 <absolute-skill-dir>/scripts/pr-wait <pr> [--repo owner/name] [--until ready|green|any-change]`
  with tracked completion or a foreground timeout. Use `ready` (default) for
  CI plus Greptile or Macroscope review and no unresolved threads, `green`
  for CI without those bots, or `any-change` for the next event.
  Exit 0 means the selected condition was met or the PR merged, 1 needs
  action, 2 bad input. Restart after a fix, push or resume if work remains.
  Promise notifications only when armed. See `references/watcher-limitations.md`.
- Before handoff, a blocker or a question, call `unwatch_pull_request` and
  verify `watching: false`, or stop this run's script and verify cleanup.
  Report failures. Waiting for a native wake is not a handoff.

If a wake needs no action, end your turn silently (never post "still waiting").
If watching fails on GitHub rate limits, check
`gh api rate_limit --jq .resources.graphql` and use REST endpoints
(`gh api repos/<owner>/<repo>/pulls/<n>` and `.../commits/<sha>/check-runs`)
when GraphQL is low.

## Reviews and CI

- Act on fresh results for the latest push. Check complete paginated evidence,
  including older unresolved threads. Apply `references/bot-triage.md` to
  verify each finding against current code and separate failures from flakes.
- Read `.macroscope/check-run-agents/*.md` if present before replying to
  Macroscope findings.
- Fix real CodeRabbit findings. Don't wait for it or hold a merge on it
  unless the repository requires it.
- When authorized, dismiss false positives or low-value asks with a written
  reason and resolve the thread (`leaving-pr-comments`).
- Keep the PR small: prove each fix, keep a permanent test only if it clears
  the repo's testing bar, and prefer deleting or narrowing code. If review
  fixes start growing the PR meaningfully, stop immediately and check with the
  user.

## Base branch and merge

- Run `git fetch` and check `main` before calling the PR ready or merging
  (`watch_pull_request` alerts on conflicts, not `BEHIND`). Rebase within scope if `BEHIND`,
  `DIRTY`, or if new base commits touch this PR's files.
- If another PR makes this one obsolete, unwatch, report it, and ask before
  closing unless closure was authorized.
- Verify the live gate independently: exact head and base, mergeability,
  protection, required checks, approvals and draft status. Missing evidence
  blocks readiness. Merge only if explicitly requested. Otherwise unwatch
  and report readiness or blockers.

## Local integration

Follow the requested workflow directly. Full-send is end-to-end authorization
for this task, not a reason to request approval again at every child skill.
Full-stop includes the same preparation but never merging. Runtime/system
approval prompts still apply. Use native tools that actually exist and verify
remote writes by reading back their exact targets. Main is the default branch.
