---
name: council
description: Use when asked for a three-model council review.
metadata:
  hermes:
    tags: ["review", "models", "feedback"]
    related_skills: ["code-review", "sol-loop"]
---

# Council

Before an audit, address outstanding PR comments, fix known issues, and run
relevant checks. Give council the updated implementation; do not defer known
fixes until reviews return. If the user wants to discard the implementation
and explore new ideas, skip fixes to code being replaced.

Bring in three delegates to help with the user's request, usually for review
or feedback. Use independent fresh contexts and these default members:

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

Give each delegate the request and relevant context. For review or feedback,
keep their work read-only. Collect their responses and summarize the useful
findings, disagreements, and recommended next steps.

Do not wait idle. When a result arrives, check its findings against the code
at once and decide what to fix while the other delegates run. Do not edit
files while a delegate still reviews the same checkout. If the user's
instructions mark a delegate as non-blocking, do not wait for it; treat a
late result as feedback and do not record its score.

For a code review, ask each delegate for a score out of 10.
Tell code-review delegates not to deduct points for missing permanent tests on
narrow fixes, UI polish, or exotic edges when the author provides verification
proof, and to flag low-value or redundant new tests in the diff.
Count each full review pass as one round.
A fresh review after fixes starts a new round.

If the work ends in a pull request, put the results in the PR description.
Put this section before the model and harness line at the end:

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| Claude Opus | 7/10 | 9/10 |
| GPT Sol | 8/10 | 10/10 |
| Local Qwen3.8 Flash Next | 7/10 | 9/10 |
```

If a delegate gives no score, write `no score`. Do not invent one.
If the PR is open, edit the description. Do not post a comment for this.
If there is no PR, put the same results in the final reply only.

If you agree with their recommendations, make the changes and request a fresh
review after. Continue this process until all delegates are satisfied with the
outcome.

Do not let repeated reviews result in scope creep. It is your job to fight to
keep scope limited. Never add tests or extract helpers solely to satisfy
optional nits or chase a higher score once real bugs are fixed.

## Local integration

Follow the requested workflow directly. Full-send is end-to-end authorization
for this task, not a reason to request approval again at every child skill.
Full-stop includes the same preparation but never merging. Runtime/system
approval prompts still apply. Use native tools that actually exist and verify
remote writes by reading back their exact targets. Main is the default branch.
