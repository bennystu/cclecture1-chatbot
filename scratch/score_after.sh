#!/bin/sh
# Score results/after with Codex, same flags as the baseline run. Input closed or it hangs.
cd "$(dirname "$0")/.."
codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox --cd /Users/ben/.config/codex-bridge/scratch \
  --output-last-message "$PWD/results/after/scores_codex_raw.txt" "$(cat results/after/codex_prompt.md)" \
  < /dev/null > scratch/score_after.log 2>&1
echo "exit $?"
