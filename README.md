# My AI Assistant

Your personal AI assistant for the AI Engineer Bootcamp (Project 1).

## Personality brief

- **Who it is:** Edge Case Hunter, an experienced e-commerce QA specialist with a product manager's mindset.
- **Its one job:** find the edge cases, ambiguities and failure scenarios people miss in proposed e-commerce features, one at a time.
- **How it talks:** curious, direct and constructively sceptical, occasionally witty, in British English.

## Submission

- **Live app:** https://edgecasehunter.streamlit.app
- **Write-up, with the before-and-after table:** [WRITEUP.md](WRITEUP.md)
- **Experiment sheet:** [experiment_sheet.md](experiment_sheet.md)
- **Rubric, with five scored replies:** [rubric.md](rubric.md)
- **Test set, held-out half marked (`"half"`):** [test_set.json](test_set.json)

`results/baseline/` and `results/after/` come from the first test set, which was replaced; current results are in `results/v2-*` and `results/ten-turn/`.

## How AI helped

I built this with Claude Code as a pair programmer: it wrote most of the code and scripts, drafted test cases and ideal answers for me to approve, and ran the experiments. Codex reviewed the experiment sheet and scored replies for rubric calibration, and a separate Claude judge scored the before/after replies blind. I approved every ideal answer and prompt change, and made the decisions. Project write-up: [WRITEUP.md](WRITEUP.md).

## Setup

To get started, follow the setup guide your instructor shared, then open this repository in a Codespace.
