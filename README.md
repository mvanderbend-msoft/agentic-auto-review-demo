# Agentic auto-review + auto-merge demo

A minimal demo of an [agentic workflow](https://github.github.com/gh-aw/) that reviews every pull request and merges it automatically when the review is clean.

## Flow

```
PR opened / updated
   │
   ├─ CI (ci.yml) ─────────────────────── required check "test"
   │
   └─ Agentic review (pr-review.md)
         ├─ findings  → inline comments + review, auto-merge OFF
         └─ no findings → "looks good" review, auto-merge ON
                              │
                              ▼
               GitHub merges (squash) once "test" is green
```

## Why it works (and the usual pitfalls)

| Pitfall | How this repo handles it |
| --- | --- |
| Agent has write access | The agent is read-only. Writes go through safe outputs and one custom safe-output job (`auto-merge`). |
| Agent says "merge" but left comments | The `auto-merge` job counts inline review comments in the agent output and refuses to merge if there are any. |
| PR merges before the review is posted | The `auto-merge` job has `needs: safe_outputs`, so the review is always posted first. |
| Auto-merge merges without CI | A ruleset on `main` requires the `test` check, so GitHub waits for CI before merging. |
| Bot review blocks or approves | Reviews are `COMMENT` only. The bot never approves; the merge gate is CI plus the review result. |
| New commits after auto-merge was enabled | Every push re-runs the review. Findings switch auto-merge off again. |

## Repo setup

- **Settings → General:** "Allow auto-merge" and "Automatically delete head branches" on.
- **Ruleset on `main`:** require a pull request (0 approvals) and require status check `test`.
- **Copilot inference:** `permissions.copilot-requests: write`, so no PAT is needed.

## Try it

1. Open a PR with a clean change, e.g. add a test. The review says it looks good and the PR merges after CI.
2. Open a PR with a bug, e.g. remove the range check in `apply_discount`. The review leaves inline comments and the PR stays open.

## Change the workflow

Edit `.github/workflows/pr-review.md`, then run `gh aw compile` and commit both the `.md` and the `.lock.yml`.
