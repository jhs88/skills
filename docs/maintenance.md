# Maintain the collection

## Validate changes

Use Python 3.10+, Git, and the Node.js version required by [package.json](../package.json). From the repository root, run:

```sh
npm ci --ignore-scripts --no-audit --no-fund
python3 -m unittest discover -s tests -v
python3 scripts/sync_mattpocock.py --check
python3 scripts/validate_adaptations.py
```

The tests use disposable fixtures and mocked GitHub responses. Both validators run offline. They check catalog structure and license notices, not upstream byte identity or skill execution in a host agent.

## Update Matt Pocock skills

Commit or stash changes before syncing. The updater refuses uncommitted changes in the collection, metadata, tooling, or maintenance docs.

```sh
python3 scripts/sync_mattpocock.py
```

To import a specific commit, add `--revision FULL_40_CHARACTER_COMMIT_SHA`. The updater copies only the engineering and productivity skills explicitly listed in the upstream publication manifest. It reconciles additions, updates, and removals in `skills/mattpocock/` and records the revision in `sources.json`.

The import uses the pinned npm CLI in a disposable project. It compares copied bytes and file modes before replacement and does not execute upstream helpers. Invalid inputs or fetch failures abort without pruning. If the upstream license changes, review it and update [LICENSES.md](../LICENSES.md) before retrying.

After checking the CLI copy, sync carries forward only `metadata.hermes` for matching skill names. It stops on conflicting Hermes settings. For new skills, add a category as the first tag, then topic tags and `related_skills` by name. Use the existing two-space indentation and inline JSON lists. Check links to removed skills.

Review the resulting diff, including removals. If a process or host interruption stops replacement, inspect Git status and recover any partial changes before retrying.

The [Matt sync workflow](../.github/workflows/sync-mattpocock.yml) runs weekly and opens a review PR. It requires repository permission for Actions to create PRs. It never auto-merges. Checks on token-created PRs may need a maintainer to trigger them.

## Update adapted skills

Tstack and Pstack are maintained copies. Check for upstream changes without rewriting local files:

```sh
python3 scripts/check_adapted_updates.py
```

Add `--json` for structured output. Exit codes are `0` for current, `1` for updates, and `2` for failed or incomplete checks. The [weekly workflow](../.github/workflows/check-adapted-upstreams.yml) publishes the full report, including unselected skills. Drift alone doesn't fail the report job. Manual dispatch only runs the read-only job.

### Tstack review PRs

A separate scheduled job on `main` prepares Tstack updates even if the Pstack check fails. To reproduce the proposal locally, run this in a clean, disposable checkout:

```sh
python3 scripts/sync_tstack.py
git diff --check
git diff -- skills/tstack sources.json
```

The script reads Git objects without checking out upstream code. For each selected skill, it merges our copy with upstream `main` using its [pinned upstream revision](../sources.json) as the base. It validates the staged Tstack catalog before copying changes back. If unselected files also changed, only the affected skill pins advance so the checker still reports unrelated drift.

Only existing, non-executable `SKILL.md` bodies qualify. A conflict, changed frontmatter, support file, license, mode, removal, unsafe input or change to read-only `catch-up` stops the proposal. Use the failed job's summary and comparison link to inspect each affected path at its pin and at the reported head. Reconcile manually on a new branch, preserve local permissions, routing, Hermes metadata and helpers, then update only the reviewed pins and rerun validation. Review license changes against [LICENSES.md](../LICENSES.md).

The scheduled job uses the repository token to create one `automation/tstack-<revision>` branch and review PR. It won't update an existing branch, replace an open proposal or reopen a declined revision. If publishing fails after a push, inspect the branch and open the PR manually if appropriate. Check that Actions may create PRs. Token-created PRs may need a maintainer to run CI.

A clean text merge doesn't prove that the instructions are safe. Review the diff and run the full checks above before approving a merge. No automation merges or installs skills. After an approved merge, [refresh each installation](../README.md#refresh-your-installation) separately with authorization. Track offline installations for later.

Pstack updates remain manual. Preserve runtime-neutral invocation wording, license notices and helper modes.

## Verify updater changes

Run a pinned Matt import in a disposable clean Git repository with the installed npm CLI. Use `--source /path/to/trusted/checkout --revision FULL_40_CHARACTER_COMMIT_SHA` for local fixtures. Review and commit any first-run changes there, then repeat the import and confirm `unchanged`.

Run the adapted upstream checker against the real upstream repositories as a separate read-only check.

## Keep contributions portable

Exclude credentials, private profiles, transcripts, and workstation configuration. Review imported instructions and executable support files before merging updates.

For issue work, use the repository's [issue-tracker settings](agents/issue-tracker.md) and [triage label mapping](agents/triage-labels.md).
