---
name: run
description: Run an agent on a Drizz twin test or seed file in a fresh world, then show every call it made and what it changed.
argument-hint: "<test or seed file> [-- agent command]"
disable-model-invocation: true
---

# Run an agent on a twin

The arguments are what the user typed after the command (in Claude Code they
follow below as ARGUMENTS).

1. **The file.** The first argument is a test or seed file. If none is given,
   list the `.md` files under `tests/` and in this folder, and ask which.
2. **The agent.** The command after `--`, if given. Otherwise ask the user how
   their agent is started, e.g. `python my_agent.py {prompt}`. `{prompt}` is
   replaced with the test's prompt.
3. **A fresh world**, named after the file so runs do not collide (pick the
   next free number):

       { twin world create <file> --folder runs/<name>-<n> || echo "twin world create failed: exit $?"; } | grep -v "Bearer"

   Its connect lines carry the world's token; the agent does not need them.
   If it failed, use the `doctor` skill in this plugin.
4. **Run the agent** in it. It gets the world's address and token in its
   environment; what it prints is its reply:

       twin world run runs/<name>-<n> -- <agent command>

5. **What it did.** Every call, then only the ones that changed something:

       twin world calls runs/<name>-<n>
       twin world calls runs/<name>-<n> --writes

   Summarize: what it read, what it changed (event moved, mail sent ...), and
   any errors. If the test says what should happen, say whether the changes
   match it, call by call.
6. **Keep or delete.** Offer to keep the world -- `twin world save
   runs/<name>-<n>` writes it to `runs/<name>-<n>/saved/` -- and then to delete
   it: `twin world delete runs/<name>-<n>` (saves stay).

Never show or repeat a world's token. Run the CLI from the project folder. Ask
before deleting a world you did not make in this session.
