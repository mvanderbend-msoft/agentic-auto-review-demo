---
description: |
  Reviews every pull request. If the review has findings, it posts inline
  comments and keeps auto-merge off. If the review is clean, it turns on
  auto-merge (squash), so GitHub merges as soon as the required CI check passes.

on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
  reaction: eyes

permissions:
  contents: read
  pull-requests: read
  copilot-requests: write

engine: copilot
model: claude-sonnet-5

tools:
  github:
    toolsets: [repos, pull_requests]

safe-outputs:
  create-pull-request-review-comment:
    max: 10
  submit-pull-request-review:
    max: 1
    allowed-events: [COMMENT]
  jobs:
    auto-merge:
      description: |
        Decide auto-merge for this pull request. Call exactly once.
        decision "merge" = the review has zero findings, turn auto-merge on.
        decision "hold"  = there are findings, keep auto-merge off.
      runs-on: ubuntu-latest
      needs: safe_outputs   # post the review first, then decide the merge
      output: "Auto-merge decision applied."
      permissions:
        contents: write
        pull-requests: write
      inputs:
        decision:
          description: '"merge" when the review has zero findings, otherwise "hold"'
          required: true
          type: choice
          options: [merge, hold]
        reason:
          description: "One sentence explaining the decision"
          required: true
          type: string
      steps:
        - name: Apply auto-merge decision
          env:
            GH_TOKEN: ${{ github.token }}
            REPO: ${{ github.repository }}
            PR: ${{ github.event.pull_request.number }}
          run: |
            set -euo pipefail
            decision=$(jq -r '[.items[] | select(.type == "auto_merge")][0].decision // "hold"' "$GH_AW_AGENT_OUTPUT")
            reason=$(jq -r '[.items[] | select(.type == "auto_merge")][0].reason // ""' "$GH_AW_AGENT_OUTPUT")
            findings=$(jq '[.items[] | select(.type == "create_pull_request_review_comment")] | length' "$GH_AW_AGENT_OUTPUT")
            echo "Agent decision: $decision ($reason). Inline findings: $findings"

            # Guardrail: never auto-merge when the review left comments, whatever the agent says.
            if [ "$decision" = "merge" ] && [ "$findings" -eq 0 ]; then
              gh pr merge "$PR" --repo "$REPO" --auto --squash
              echo "### Auto-merge enabled :white_check_mark:" >> "$GITHUB_STEP_SUMMARY"
            else
              gh pr merge "$PR" --repo "$REPO" --disable-auto || true
              echo "### Auto-merge held :no_entry:" >> "$GITHUB_STEP_SUMMARY"
            fi
            echo "$reason" >> "$GITHUB_STEP_SUMMARY"

timeout-minutes: 10
---

# Pull request review with auto-merge

Review pull request #${{ github.event.pull_request.number }} in ${{ github.repository }}.

## 1. Read the change
- Get the PR title, description and the full diff with the GitHub tools.
- Read the surrounding code in the repository where you need context.

## 2. Review
Only report real problems a careful senior reviewer would block on:
- bugs and wrong logic, including edge cases
- missing or broken input validation
- security problems (secrets, injection, unsafe input)
- behaviour changes without matching tests

Do **not** comment on style, naming, formatting or personal preference.
Do not invent problems. When in doubt, it is not a finding.

## 3. Report
- **Findings:** add one inline review comment per finding with
  `create_pull_request_review_comment` (file, line, what is wrong, how to fix).
  Only use a line that is an added (+) line in the diff, numbered as in the new file;
  for anything else, put the finding in the review summary instead.
  Then submit a review with `submit_pull_request_review` (event `COMMENT`)
  that summarizes the findings in a few lines.
  Then call `auto_merge` with decision `hold`.
- **No findings:** submit a review with `submit_pull_request_review`
  (event `COMMENT`) that says the change looks good and auto-merge is on.
  Do not add any inline comments.
  Then call `auto_merge` with decision `merge`.

Always call `auto_merge` exactly once.
