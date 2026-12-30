---
name: council
description: Use when asked for a council review or "council N" with a target score.
metadata:
  hermes:
    tags: ["review", "models", "feedback"]
    related_skills: ["code-review", "sol-loop"]
---

# Council

Before auditing, address outstanding PR comments, fix known issues, and run
checks (skip fixes to code being replaced).

Run three independent read-only delegates in parallel. Give each the same
request, scope and evidence. Use these default routes:

- Latest genuine OpenAI GPT Sol via native Codex: `reasoningEffort: high`.
- Latest genuine Claude Opus via native Claude Code subscription: `effort: high`.
- Local Qwen3.8 Flash Next via existing Pi/CLIProxyAPI: `thinking: xhigh`.

If the user's instructions name members or settings, use supported overrides
within these routes. Qwen's `xhigh` is a local choice, not upstream guidance;
its Pi catalog has no `high`.

In T3 Code, use available `orchestrator_capabilities` to resolve the models, then
`delegate_task` to start one delegate per model in parallel. Elsewhere, use
the harness's supported native subagent tools. Verify provider, driver,
originating model ID and native per-child support, not labels; compare Sol/Opus
versions numerically. Confirm subscription and local backend from approved
metadata. No proxy/SDK-token Opus route.

Check each member and exact option key/value before launch. If any member,
provenance, native model selection or option is unavailable or unverified,
report it and stop. No model, cloud Qwen or lower/default effort fallback.
Do not add subscriptions or change provider configuration. Delegates must not
start further delegates. Record actual provider, model and effort when exposed;
keep requested and observed settings separate.

For code reviews or `council N`, ask each delegate for a score out of 10. Tell
them to flag low-value or redundant tests and not deduct points for missing
permanent tests on narrow fixes or UI polish when proof is provided.

## Running rounds

- Verify each delegate's findings against the code as results arrive, but do
  not edit files until all delegates finish the round.
- Fix real bugs and run fresh rounds until every delegate hits `N/10` (or is
  satisfied when no threshold was requested).
- Fight scope creep: never add tests or helpers just to chase nits or higher
  scores. If the PR size starts to grow meaningfully from review changes, stop
  immediately and check with the user.

## Reporting

Report all results in the thread. If authorized, edit the open PR description,
not a comment. Place the table before the final attribution line. Otherwise
keep it in the thread. Check for private details before publishing:

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| Claude Opus | 7/10 | 9/10 |
| GPT Sol | 8/10 | 10/10 |
| Local Qwen3.8 Flash Next | 7/10 | 9/10 |
```

Write `no score` if a delegate omits one; never invent a score or
count a missing score toward N. If blocked, report the gap and stop.

## Local integration

Follow the requested workflow directly. Full-send is end-to-end authorization
for this task, not a reason to request approval again at every child skill.
Full-stop includes the same preparation but never merging. Runtime/system
approval prompts still apply. Use native tools that actually exist and verify
remote writes by reading back their exact targets. Main is the default branch.
