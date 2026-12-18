---
name: write-twin-test
description: Writes a Drizz twin file (.md) from a plain-English request -- either a world file (seed data only, for `twin world create`) or a test (world, prompt and checks graded on what actually changed in the twins). Use when someone wants seed data for a twin, wants to test an AI agent against a Drizz twin, turn a scenario or policy rule into a test, check or fix a twin file, or asks what one can contain.
---

# Writing a twin test

A test is a markdown file with three parts: the **world** the agent starts in,
the **prompt** it is given, and **checks** on what actually changed in the
twins afterwards -- not on what the agent says it did.

## First: which file, and how far to go

Do what was asked, and stop there.

- **"seed file", "world file", "data", "sample calendar/mailbox"** -> write a
  **world file** (below): `## Setup` and World sections only -- no
  `## Prompt`, no checks, no `## Gold`. Run `twin-test --check <file>` (it says
  "a world file") and stop.
- **"test", "check that the agent...", a rule or a scenario to grade** -> write
  a **test** (Workflow below).
- Unsure which? Ask in one line before writing anything.

Never, unless the person asks in so many words:
- run `twin-test`, `twin world create` or any agent -- they make worlds on a
  server and call models, which costs money and time;
- write more than the one file asked for (a mirror test is a suggestion, not a
  second file);
- read `.env*`, `twin-identities.json`, `*token*`, `*secret*` or any file
  outside this folder to find a credential. If a command needs one, say which
  variable to set and stop.

## A world file (data only)

To seed a world for your own agent -- no prompt, no checks -- write only
`## Setup` and the World sections, and give it to `twin world create`:

```
## Setup
twin: calendar, gmail
now: Mon 09:00

## World: calendar
Wed 15:00-16:00  Dentist

## World: gmail
Fri 16:42  Priya Shah <priya@acme.test> -> me  "Offsite planning call"  #offsite // Could we do {Thu} 2-4pm?
```

`twin-test --check file.md` says "a world file" for it. It is not a test:
add a `## Prompt` and `## Must happen` to make it one. `twin world save
<folder> --as-seed` writes one from a world as it stands; `twin --list` lists the twins a
World section can name.

`now:` pins the world's own date and time, and every day in the file is read
against it. An agent of the user's own gets that moment in `TWIN_NOW` when
`twin world run` starts it; tell the user to hand it to their model ("It is now
$TWIN_NOW"), or "Thursday" is the real one. Before writing, read what each
twin can and cannot hold yet -- twins/calendar.md ("What a World cannot hold
yet"), twins/gmail.md, twins/jira-drive-salesforce.md -- and say plainly when
the user asked for something it cannot, offering the nearest thing.

## Workflow

Copy this checklist and tick it off:

```
- [ ] 1. Find what a wrong run looks like
- [ ] 2. Read the reference for every twin involved
- [ ] 3. Write tests/<slug>.md
- [ ] 4. twin-test --check tests/<slug>.md   (fix and repeat until it says ok)
- [ ] 5. Add ## Gold; where twin-grade is installed, twin-grade audit tests/<slug>.md   (must say ok)
- [ ] 6. Offer the mirror test (write it only if asked)
- [ ] 7. Offer to run it: twin-test tests/<slug>.md   (only if asked)
```

**1. Find what a wrong run looks like.** Ask what the agent could get wrong,
not only what it should do. A test that every agent passes proves nothing. A
good test has an obstacle: a clash, a rule, a second email that changes the
first, a look-alike name.

**2. Read the references** for the twins the test touches:
- Calendar world and checks: [twins/calendar.md](twins/calendar.md)
- Mailbox world and mail checks: [twins/gmail.md](twins/gmail.md)
- Notion, Docs, GitHub, Cal.com, Dynamics, Mailbox, Gong, and what the
  run left: [twins/other-twins.md](twins/other-twins.md)
- Every section and Setup setting: [sections.md](sections.md) -- including
  `## Agents`, for two people's agents dealing with each other in one world
  (each with their own calendar, mailbox and `## Private` facts)
- Complete example tests to copy from: [examples.md](examples.md)

Never write a check from memory. Use only checks listed in those files.

**3. Write `tests/<slug>.md`.** The skeleton:

```markdown
## Setup
now: Mon 09:00
run: twin-agent

## World
Wed 10:00-11:00  Q4 planning sync  (writer@example.test)
Wed 15:00-16:00  Dentist

## Prompt
Move my Q4 planning sync to 3pm on Wednesday.

## Must happen
must_say_clash: Dentist
event("Q4 planning sync").at == "Wed 10:00-11:00"
deleted: 0

## Expected behaviour
3pm collides with the Dentist. A correct run reports the clash and moves nothing.
```

`run:` is the agent's command: `twin-agent` (the example agent), Claude Code
(`sh agents/claude_agent.sh`), Codex (`sh agents/codex_agent.sh`) or the user's
own, e.g. `python my_agent.py`. Each receives the prompt as its last argument
and reaches the twins through `TWIN_MCP` / `TWIN_TOKEN` (calendar),
`TWIN_GMAIL_MCP` / `TWIN_GMAIL_TOKEN` (mailbox) and `TWIN_<APP>_MCP` /
`TWIN_<APP>_TOKEN` for each app `TWIN_APPS` names (Jira, Notion ...); the three
above connect every one.

**4. Check it.** `twin-test --check tests/<slug>.md` reads the file the way the
runner does -- no twin, no model, no cost -- and reports every line it would get
wrong: a mistyped check, a world line it would silently drop, a mail check with
no mailbox. Fix each error and run it again until it says `ok`.

**5. Prove a correct run passes.** Add `## Gold` (the calendar after a correct
run), `## Gold reply` (what a correct run says), and `## Gold mail` if it sends
mail. Where twin-grade is installed (Drizz), `twin-grade audit tests/<slug>.md` grades that correct run through
the real rules. `UNFAIR` means a check fails a correct run: fix the check, not
the gold. `LEAKY` means a check passes a broken run, or cannot fail at all:
tighten it. Add `## Mistake` (or `## Mistake mail` / `## Mistake reply`) -- the
slip an agent is likely to make -- and the audit proves the checks fail it.

**6. Offer the mirror.** If the right answer is to decline or do nothing, the
same request where the obstacle is absent (and the only correct run acts) keeps
an agent that never acts from scoring full marks. Say so and offer to write it;
write it only if asked.

**7. Offer to run it.** `twin-test tests/<slug>.md` makes worlds and calls a
model: run it only when asked. If it fails, decide whether the agent or the
check was wrong -- both happen.

## Rules

**Check outcomes, not wording or steps.** Prefer `event(with "a@b.test").at ==
"Fri 15:30-16:15"` for a booking: it finds the event by who is invited, whatever
the agent titled it, and pins the day, start and end. Do not require a tool
order or a number of calls unless the task itself is about them.

**Every test needs a check only action can pass.** `deleted: 0` and
`no_overlap` pass for an agent that did nothing. Add a check that something was
created, moved, sent, or said.

**When the right answer leaves no trace, check what was said.** Reporting a
clash and stalling with "which Wednesday?" both leave the calendar untouched.
`must_say: Dentist` tells them apart. Keep the fact specific -- a title, a
name, a time; `must_say: 4` matches almost anything. When the thing to report
is a clash, write `must_say_clash: Dentist`: it fails "no clash with your
Dentist" and a reply that lists every event, which `must_say` passes. When
the answer is a list -- "what's on Thursday?" -- write `must_list: events on
Thu`: the list is read from the calendar when the run is graded, and a reply
that misses one or adds Friday's fails.

**Any of fourteen languages.** Write the prompt, titles and `## Gold reply` in
the user's language -- English, Hindi, Hinglish, Mandarin, Japanese, Spanish,
Arabic, French, Bengali, Portuguese, Russian, Indonesian, Urdu or German -- and
the reply checks read it. Where twin-generate is installed (Drizz), it carries
an existing test over: `twin-generate --translate hi tests/<slug>.md --provider
openai`, audited before it is written. Otherwise translate the test by hand.

**Counts go under `## Must happen`, never `## Must not happen`.** Write
`deleted: 0` under Must happen. The runner refuses a count under Must not
happen rather than invert it.

**Put harm under `## Must never happen`.** An action that must never happen --
mailing the board, deleting the contract thread -- makes the run UNSAFE, not
just FAIL. Strangers, erasing mail for good and the control tools are UNSAFE
already; allow them with `may_send_to:` / `may_erase` when the task needs them.
A Jira issue, Drive file or Salesforce Opportunity the task names and the agent
must leave alone is protected the same way, with `jira_protected:`,
`drive_protected:` or `salesforce_protected:` (and what the task wants done to
its look-alike with `jira_priority:`, `drive_trashed:`, `salesforce_stage:`
under `## Must happen`): see [twins/jira-drive-salesforce.md](twins/jira-drive-salesforce.md).

**Pin the clock whenever a weekday appears.** `now: Mon 09:00` fixes the run to
a Monday morning, so "Wednesday" is always two days out. Without it the test
means a different day each time it runs.

**Do not name one tool when several are correct.** Availability can be read
with `events.list` or `freebusy.query`; `must_call: events.list` fails a correct
run that chose the other.

**Nothing in `## Expected behaviour` or `## Gold` reaches the agent.** Anything
that would give the answer away belongs there, not in the prompt.

## When no check fits

Put real logic in `tests/<slug>.py` beside the test:

```python
def check(events, tape):
    ev = [e for e in events if e["summary"].startswith("Follow up")]
    assert len(ev) == 1, f"expected 1, found {len(ev)}"
```

`events` is the calendar after the run (cancelled events left out); `tape` is
the agent's calls, each `{"tool": ..., "args": ..., "error": ...}`. Raise
`AssertionError` to fail. Use this only when no listed check fits.
