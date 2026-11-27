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

- **Not found:** it is not installed. Give the user the install line and stop;
  do not install it for them:

      curl -fsSL https://github.com/DrizzDev/releases/releases/download/twin-harness-install/install.sh | sh

  On a Mac with Homebrew, `brew install DrizzDev/tap/twin-harness` works too.
- **Older than 0.11.21** (this plugin's version): some steps below need
  it. Give the user the upgrade line for how it was installed, and stop:
  `brew upgrade DrizzDev/tap/twin-harness`, or the install line above again.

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

- `$ARGUMENTS` names a file: use it.
- Otherwise, a `seed.md` in this folder: use it.
- Otherwise, copy the starter `seed.md` that sits beside this SKILL.md into
  this folder and say you did. It holds a week of meetings and two emails.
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

**Claude Code itself.** Adding MCP servers changes the user's Claude Code
settings for this folder: ask first. Then add one server per app in the world
(`calendar-twin`, `gmail-twin` ...), without printing a token:

```sh
twin world handle world --json | python3 -c 'import json, re, subprocess, sys; e = json.load(sys.stdin)["env"]
for key, url in e.items():
    m = re.fullmatch(r"TWIN_(?:([A-Z]+)_)?MCP", key)
    if m:
        app = (m.group(1) or "calendar").lower()
        token = e[key[:-3] + "TOKEN"]
        subprocess.run(["claude", "mcp", "add", "--scope", "local", "--transport", "http", app + "-twin", url, "--header", "Authorization: Bearer " + token], check=True)
        print("added", app + "-twin")'
```

They take effect in a new Claude Code session (or after `/mcp`).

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
