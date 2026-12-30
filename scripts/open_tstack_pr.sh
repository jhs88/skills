#!/usr/bin/env bash
# Only called after validation in a fresh scheduled checkout of main.
set -euo pipefail
[[ $TSTACK_REVISION =~ ^[0-9a-f]{40}$ ]]
branch="automation/tstack-$TSTACK_REVISION"
repo=jhs88/skills

existing=$(gh api --paginate "repos/$repo/pulls?state=all&per_page=100" \
  --jq '.[] | select(.head.repo.full_name == "jhs88/skills" and (.head.ref | startswith("automation/tstack-"))) | [.number,.state,.head.ref] | @tsv')
while read -r number state name; do
  if [[ $state == open || $name == "$branch" ]]; then
    echo "See Tstack PR #$number ($state). No branch was updated."
    exit 0
  fi
done <<< "$existing"

title="chore: reconcile Tstack at ${TSTACK_REVISION:0:7}"
git add -u -- sources.json ':(glob)skills/tstack/*/SKILL.md'
git diff --cached --check >/dev/null || {
  echo "Fix whitespace or conflict markers in the proposed Tstack diff manually."
  exit 1
}
git -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
  commit -m "$title"

# Empty expected value means the remote ref must not exist, even for a fast-forward.
ref="refs/heads/$branch"
git -c credential.helper='!gh auth git-credential' push --force-with-lease="$ref:" origin "HEAD:$ref" || {
  echo "Check push permissions and inspect $branch. Never replace an existing branch."
  exit 1
}
gh api "repos/$repo/pulls" -f head="$branch" -f base=main -f title="$title" --jq .html_url \
  -f body="Three-way update from https://github.com/t3dotgg/tstack/commit/$TSTACK_REVISION.

Review the instructions, local safeguards and pins in sources.json. Offline Tstack tests, catalog validation and git diff --check ran before publication. Token-created PRs may need a maintainer to run CI. No automatic merge or installation."
