---
name: setup
description: Set up Drizz twins in this project -- check the twin CLI is installed, recent enough and signed in, make a first world from a seed file, and connect an agent to it.
argument-hint: "[seed file]"
disable-model-invocation: true
---

# Set up Drizz twins

Get the user from nothing to a running world their agent can reach. Do the
steps in order, run each command yourself, and stop at the first one that
needs the user.

## 1. The CLI

Run `twin --version`. It prints `twin 0.x.y (twin-core 0.x.y)`.

- **Not found:** it is not installed. Ask the user whether to install it now
  (it needs no admin rights and puts `twin` in `~/.local/bin`). With their
  yes, run:

      curl -fsSL https://github.com/DrizzDev/releases/releases/download/twin-harness-install/install.sh | sh

  On a Mac where they prefer Homebrew, run
  `brew install DrizzDev/tap/twin-harness` instead. Then run `twin --version`
  again. Still not found: the installer's last lines name the folder it put
  `twin` in (usually `~/.local/bin`); try `<that folder>/twin --version`. If
  that works, the folder is not on their PATH -- tell them to run
  `uv tool update-shell` and open a new terminal, and use the full path for
  the rest of this setup. If they say no, give them the line to run themselves and stop.
- **Older than 0.11.25** (this plugin's version): some steps below need
  it. Ask, then upgrade the copy that runs, the way it was installed. Which
  one runs: `realpath "$(command -v twin)"`. Under a Homebrew folder
  (`/opt/homebrew/`, `/usr/local/Cellar/`, `/home/linuxbrew/`): `brew upgrade
  DrizzDev/tap/twin-harness`. Anywhere else (usually `~/.local/share/uv/tools/`,
  from the install line): the install line above again. Then check
  `twin --version`.
- **Installed twice** (Homebrew and the install line): `brew list
  twin-harness` succeeds, and `uv tool list` shows `twin-harness`. Only the
  one first on PATH runs, and upgrading the other changes nothing. Tell the
  user which one runs (the `realpath` above) and offer to remove the other:
  `brew uninstall twin-harness`, or `uv tool uninstall twin-harness`.

## 2. Sign-in

Run `twin whoami`. Exit 0 means signed in. Exit 4 means not signed in, or the
key was refused: the user signs in in their browser -- you cannot approve it
for them. Ask them to type:

    ! twin login

Then run `twin whoami` again. If the sign-in says their email has no access,
their organization needs access from Drizz: say so and stop. Exit 69 means the
Drizz service is down: say so and stop. For anything else, use the `doctor`
skill in this plugin.

## 3. A seed file

A world starts from a seed file: what is on the calendar and in the mailbox.

- The user named a file after the command: use it.
- Otherwise, a `seed.md` in this folder: use it.
- Otherwise, copy the starter `seed.md` from this plugin (`skills/setup/seed.md`
  in its folder) into this folder and say you did. It holds a week of meetings and two emails.
  Never overwrite a file that is already there.

To write their own later: `/twin:test` with a scenario in plain English.

## 4. The world

    { twin world create <seed file> --folder world || echo "twin world create failed: exit $?"; } | grep -v "Bearer"

It prints the folder, each app's MCP address, and when the world ends (an
hour unless deleted). Its connect lines carry the world's token, which is why
they are filtered out: step 5 connects the agent without them. If it failed,
the error is printed above the exit status: exit 4 is the sign-in (step 2),
anything else the `doctor` skill. If `world/` already exists, pick another
folder name; never delete one you did not make.

## 5. Connect an agent

Ask which agent they want to test, then follow one of these:

**Their own agent (a script or program).** Nothing to configure: `twin world
run` starts it with the world's address and token in its environment
(`TWIN_MCP`, `TWIN_TOKEN` for the calendar; `TWIN_GMAIL_MCP`,
`TWIN_GMAIL_TOKEN` for the mailbox, and so on per app):

    twin world run world -- python my_agent.py "What's on my calendar this week?"

An agent that hard-codes its MCP address must read these instead. The docs
show the change for the OpenAI Agents SDK and Google ADK:
https://docs.drizz.dev/twins/using-twins/agents-built-with-an-sdk

**This coding agent itself, in Claude Code.** Adding MCP servers changes the
user's Claude Code settings for this folder: ask first. Then add one server per app in the world
(`calendar-twin`, `gmail-twin` ...), without printing a token:

```sh
twin world handle world --json | python3 -c 'import json, re, subprocess, sys; e = json.load(sys.stdin)["env"]
for key, url in e.items():
    m = re.fullmatch(r"TWIN_(?:([A-Z]+)_)?MCP", key)
    if m:
        app = (m.group(1) or "calendar").lower()
        token = e[key[:-3] + "TOKEN"]
        done = subprocess.run(["claude", "mcp", "add", "--scope", "local", "--transport", "http", app + "-twin", url, "--header", "Authorization: Bearer " + token], capture_output=True, text=True)
        print("added" if done.returncode == 0 else "could not add (already there? `claude mcp remove " + app + "-twin` first)", app + "-twin")'
```

It prints only each server's name, never the command: the command holds the
token.

They take effect in a new Claude Code session (or after `/mcp`).

**This coding agent itself, elsewhere** (Cursor, Codex, Copilot, Gemini ...):
each keeps MCP servers in its own settings, shown for each in
https://docs.drizz.dev/twins/using-twins/connect-your-agent. Point the user
there, and tell them to run `twin world handle world` in a terminal of their
own and copy the address and token from it. Never run that command yourself:
it prints the token. Never paste a token into the chat.

## 6. Show it works

    twin world calls world

lists every call the agent made. Then tell the user what comes next:

- `/twin:test <scenario>` -- turn a scenario into a test with checks.
- `/twin:run <test file>` -- run their agent on it and see what it did.
- When done: `twin world delete world` (and `claude mcp remove calendar-twin`,
  `claude mcp remove gmail-twin` ... if you added them).

## Rules

- Never show, repeat or write down a world's token. It lets anyone act in the
  world. It stays in `world/handle.json`. Never run `claude mcp get` on a twin
  server: it prints the token.
- Never ask for the user's password, key or sign-in code.
- Ask before you delete a world or a folder, or overwrite a file, that you did
  not make in this session.
- Run the CLI from the project folder, not from inside another world's folder.
