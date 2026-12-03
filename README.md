# Drizz Twins for coding agents

A plugin for [Drizz Twins](https://docs.drizz.dev/twins): private, realistic
copies of Google Calendar, Gmail, Jira, Drive and Salesforce, for testing AI
agents without touching a real account. One plugin, `twin`, for Claude Code,
Codex, GitHub Copilot, Cursor, Gemini CLI and the agents that read Agent
Skills.

## First, the twin CLI

```bash
curl -fsSL https://github.com/DrizzDev/releases/releases/download/twin-harness-install/install.sh | sh
```

## Add the plugin to your agent

### Claude Code

```bash
claude plugin marketplace add DrizzDev/agent-plugins
claude plugin install twin@drizz
```

### OpenAI Codex CLI

```bash
codex plugin marketplace add DrizzDev/agent-plugins
codex plugin add twin@drizz
```

The `twin` CLI needs the network, which Codex's sandbox blocks by default.
Start Codex with `codex -c sandbox_workspace_write.network_access=true`, or
set `network_access = true` under `[sandbox_workspace_write]` in
`~/.codex/config.toml`.

### GitHub Copilot CLI

```bash
copilot plugin marketplace add DrizzDev/agent-plugins
copilot plugin install twin@drizz
```

### GitHub Copilot in VS Code

With `chat.plugins.enabled` on, run **Chat: Install Plugin from Source** and
paste `https://github.com/DrizzDev/agent-plugins`. Or add `DrizzDev/agent-plugins`
under `chat.plugins.marketplaces` in your settings, then install `twin`.

### Cursor

In a chat, type `/add-plugin https://github.com/DrizzDev/agent-plugins`.
From the Cursor CLI: `agent plugin marketplace add https://github.com/DrizzDev/agent-plugins`
(`cursor-agent` on older installs), then `/plugins` in a session to install it.

### Gemini CLI

```bash
gemini extensions install https://github.com/DrizzDev/agent-plugins
```

Moved to Antigravity CLI (Google's replacement for most Gemini CLI users)?
`npx skills add DrizzDev/agent-plugins -a antigravity-cli` installs the skills.

### Every other agent (OpenCode, Cline, Goose, Zed, Roo, Kiro, Amp, Junie ...)

```bash
npx skills add DrizzDev/agent-plugins
```

copies the skills into the folders your agent reads (`.agents/skills/` and
its own).

## Use

| Command | What it does |
| --- | --- |
| `setup` | Checks the CLI and your sign-in, makes a world from a seed file, and connects your agent to it |
| `test <scenario>` | Turns a scenario in plain English into a test, and checks the file |
| `run <file>` | Runs your agent on a test or seed file in a fresh world, and shows every call it made |
| `doctor` | Finds out why twins are not working, and says how to fix it |

How you start one depends on the agent: `/twin:setup` in Claude Code, Copilot
and Gemini, `$twin:setup` in Codex, `/setup` in Cursor and the rest. Your agent
also uses the `write-twin-test` skill on its own when you ask it to write seed
data or a test.

## What it does on its own

Two hooks, in Claude Code and Codex (Gemini CLI: the first):

- **At the start of a session:** if the `twin` CLI is missing, or older than
  the plugin, your agent is told once, and `/twin:setup` fixes it. If either
  is behind the newest release, it is told which, with how to update it
  (checked once a day; `TWIN_NO_UPDATE_NOTIFIER=1` turns the check off).
  Otherwise it says nothing.
- **After `twin world run`, failed runs included:** your agent is told what
  the run did in the world, for example `3 calls so far; 1 changed something
  (calendar events.create); 0 failed`, or that no call reached the twin.

They say nothing in CI. `TWIN_PLUGIN_HOOKS=off` turns them off. Codex asks
you to trust a plugin's hooks once (`/hooks`), and again after an update.

## Update

Claude Code: `claude plugin marketplace update drizz` then
`claude plugin update twin@drizz`. Codex: `codex plugin marketplace upgrade drizz`.
Copilot: `copilot plugin update twin`. Gemini: `gemini extensions update twin`.
`npx skills update`.

## Docs

[docs.drizz.dev/twins](https://docs.drizz.dev/twins)

This repository is built from the twin-harness release of the same version.
Changes made here directly are replaced by the next release.
