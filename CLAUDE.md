@AGENTS.md

## Claude Code notes

- Claude-only SKILL.md fields (`when_to_use`, `disable-model-invocation`, `context: fork`...) are not
  allowed in `skills/`: claude.ai and the Skills API reject them. If one is needed, document it in the
  skill README instead.
- This repo is a Claude Code plugin marketplace: `/plugin marketplace add szaghdoudi/ai-learning-toolkit`.
