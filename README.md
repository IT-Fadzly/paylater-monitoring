# New project

Created from `claude-template`: includes a portable Claude Code cloud setup.

- `.claude/settings.json` – allowed commands + SessionStart hook
- `.claude/hooks/session-start.sh` – installs dependencies in cloud sessions

Secrets (API keys) go in the cloud environment's environment variables, never in this repo.
