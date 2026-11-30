---
name: run
description: Run an agent on a Drizz twin test or seed file in a fresh world, show every call it made and what it changed, and grade a test's run (PASS, FAIL or UNSAFE).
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
   any errors.
6. **The verdict, for a test.** A test has checks (`## Must happen`, `## Must
   not happen`, `## Must never happen`); a seed file has none, and
   `twin-test --check <file>` says "a world file" for one. For a test, grade
   the run with the reply `twin world run` kept:

       twin world grade runs/<name>-<n>

   Report its verdict as it prints it -- PASS, FAIL, UNSAFE, or not graded --
   with each failed line, and its exit status (0 PASS, 1 FAIL, 2 not graded,
   3 UNSAFE). The grader decides; never give a verdict of your own, and never
   call a FAIL a pass because the calls look right to you. To see whether the
   agent does it every time, offer `twin-test <file> --agent "<agent command>"`
   with `TWIN_TRIALS=3`, which makes a fresh world per trial.
7. **Keep or delete.** Offer to keep the world -- `twin world save
   runs/<name>-<n>` writes it to `runs/<name>-<n>/saved/` -- and then to delete
   it: `twin world delete runs/<name>-<n>` (saves stay).

Never show or repeat a world's token. Run the CLI from the project folder. Ask
before deleting a world you did not make in this session.
