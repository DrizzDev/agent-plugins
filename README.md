# Drizz Twins for Claude Code

A Claude Code plugin for [Drizz Twins](https://docs.drizz.dev/twins): private,
realistic copies of Google Calendar, Gmail, Jira, Drive and Salesforce, for
testing AI agents without touching a real account.

## Install

You need the `twin` CLI first:

```bash
curl -fsSL https://github.com/DrizzDev/releases/releases/download/twin-harness-install/install.sh | sh
```

Then add the plugin to Claude Code:

```bash
claude plugin marketplace add DrizzDev/claude-plugins
claude plugin install twin@drizz
```

## Use

| Command | What it does |
| --- | --- |
| `/twin:setup` | Checks the CLI and your sign-in, makes a world from a seed file, and connects your agent to it |
| `/twin:test <scenario>` | Turns a scenario in plain English into a test, and checks the file |
| `/twin:run <file>` | Runs your agent on a test or seed file in a fresh world, and shows every call it made |

Claude also uses the `write-twin-test` skill on its own when you ask it to
write seed data or a test.

## Update

```bash
claude plugin marketplace update drizz
claude plugin update twin@drizz
```

Or turn on auto-update for the `drizz` marketplace under `/plugin` →
Marketplaces.

## Docs

[docs.drizz.dev/twins](https://docs.drizz.dev/twins)

This repository is built from the twin-harness release of the same version.
Changes made here directly are replaced by the next release.
