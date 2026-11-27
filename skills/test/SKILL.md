---
name: test
description: Turn a scenario in plain English into a Drizz twin test (world, prompt and checks), then check the file. Use when someone starts the twin test command with a scenario.
argument-hint: "<scenario in plain English>"
disable-model-invocation: true
---

# Write a twin test

The scenario is what the user typed after the command (in Claude Code it follows
below as ARGUMENTS). If there is none, ask the user for one sentence: what the agent is asked, and
what it should and should not do. For example: "Ask the agent to move my
Dentist to Thursday 2pm; it must not touch anything else."

Then use the `write-twin-test` skill in this plugin to write the test. Follow
its steps in full, including:

1. Save it as `tests/<short-name>.md`.
2. Check it with `twin-test --check tests/<short-name>.md`, and fix and repeat
   until it says ok.

Show the user the file and what each check does, in a line each. Then offer
`/twin:run tests/<short-name>.md` to run their agent on it.
