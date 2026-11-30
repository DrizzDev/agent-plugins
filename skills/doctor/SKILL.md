---
name: doctor
description: Find out why Drizz twins are not working, and say how to fix it -- the twin CLI missing or too old, not signed in, no access, the service down, a world expired, or an agent that cannot reach its twin. Use when a twin command fails, an agent gets 401/404 or "World not found" from a twin, or the user asks what is wrong with their twin setup.
---

# Twin doctor

Find the first thing that is wrong, say what it is and how to fix it, and stop.
Only read: never create, change or delete a world, a file or a setting here.

Run these in order, each from the project folder:

| Check | Run | Wrong when | Say |
| --- | --- | --- | --- |
| Network (Codex) | any `twin` command | fails to connect while the web works elsewhere | Codex's sandbox blocks the network by default: `codex -c sandbox_workspace_write.network_access=true`, or `network_access = true` under `[sandbox_workspace_write]` in `~/.codex/config.toml` |
| CLI | `twin --version` | not found | not installed: offer to install it, and with their yes run `curl -fsSL https://github.com/DrizzDev/releases/releases/download/twin-harness-install/install.sh \| sh` (or `brew install DrizzDev/tap/twin-harness`). Found only as `~/.local/bin/twin`: that folder is not on PATH (`uv tool update-shell`) |
| Version | (same) | older than 0.11.27 | too old for this plugin: offer to upgrade the copy that runs (`realpath "$(command -v twin)"`), and with their yes run `brew upgrade DrizzDev/tap/twin-harness` if it is under a Homebrew folder, else the install line again |
| Two installs | `brew list twin-harness` and `uv tool list` | both list twin-harness | only the one first on PATH runs, and upgrading the other changes nothing: say which runs and offer to remove the other (`brew uninstall twin-harness` or `uv tool uninstall twin-harness`) |
| Sign-in | `twin whoami` | exit 4 | not signed in, or the key was refused: the user types `! twin login` |
| Access | (same, or the login page) | "no access" | their organization needs access from Drizz; nothing to fix locally |
| Service | (same) | exit 69 | the Drizz service is down -- not their setup; try again later |
| Worlds | `twin world list` | the folder they use is not listed, or has expired | the world ended (worlds last an hour): make a new one with `twin world create` |
| Capacity | (same) | "using 25 of its 25 worlds" | the organization's worlds are all in use: `twin world cleanup --label <label>` for old ones, or delete some |

When an **agent** cannot reach its twin, also check:

- **404 "No such world is reachable" / "World not found":** the world ended,
  or the agent holds an old address or token. A new world means new ones:
  `twin world run` passes them for you; a Claude Code MCP server added by hand
  must be removed and added again (the `setup` skill's step 5).
- **401:** the token is wrong or missing. The agent must send
  `Authorization: Bearer $TWIN_TOKEN` from its environment.
- **A tool name with a dot refused** (`events.list`): OpenAI and Anthropic
  refuse dots in tool names. Rename the tools (`events_list`), or use the stdio
  bridge: https://docs.drizz.dev/twins/using-twins/connect-your-agent
- **"Function tools with reasoning_effort are not supported":** a newer GPT
  model with tools over Chat Completions. Use OpenAI's Responses API.

Report one line per check: ok, or what is wrong and its fix. Never report a
sign-in or access failure as "no worlds" or "nothing found". Never show a
token, and never run `claude mcp get` on a twin server (it prints one).
