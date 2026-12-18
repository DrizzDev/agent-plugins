# Notion, Docs, GitHub, Cal.com, Dynamics, Mailbox and Gong

Name the twin in `## Setup` (`twin: notion`, or beside the mailbox:
`twin: gmail, github`) and give it no `## World` section: each trial's world
of it starts with the twin's own data (Gong holds a sales team and its calls;
most of the others start empty). `twin-test` runs it, and grades the calls the
twin recorded, the answer, and the state the run left.

## Checking what the run left

A call check says the agent called `pageCreate`, not that the page has the
right title or any text. Check the records instead -- any twin's, the way
the calendar's `count(events ...)` reads events:

| Check | Passes when |
|---|---|
| `count(notion.page where name == "Meeting notes 25 Jan") == 1` | that many records of the twin's collection, in the state the run left, meet every condition: `field == "text"`, `!=`, `~` (contains; an email address as a whole address: `to ~ "raj@acme.test"` holds for `Raj Mehta <raj@acme.test>`, not `notraj@acme.test`), joined by `and` |
| `notion.page("Meeting notes 25 Jan").text ~ "Decided to ship v2 on Friday"` | the one record with that name (or id, key or number) has that field. `.text` is the words of it and its composed parts -- children with no identity of their own: a page's blocks, an issue's comments, a file's current content -- not ids; a sub-page, subtask, booking or contact is a link (`.linked`); `.name` its name as the twin names it; any other field by its path (`.state`, `.columns.Status.type`) |
| `github.issue("Remove the old beta banner").state == "closed"` | a field by its path; numbers and true/false compare as text (`calcom.eventType("Intro call").lengthInMinutes == "30"`) |
| `salesforce.record("Acme renewal" where fields.IsClosed == "true") unchanged` | of the records going by that name, the one the conditions say -- the closed one of two namesakes |
| `notion.page("Meeting notes 25 Jan") created` | there at the end and not at the start -- write it beside a field of a record the run must make; `exists` is there at the end |
| `jira.issue("SUP-143") unchanged` | the record, and its composed parts (comments, not linked issues), is as it was when the run started (`changed`, `removed` the other ways); a line about one record that cannot be found exactly once is not graded, never passed |
| `dynamics.account("Globex").linked ~ "jane@globex.test"` | a record linked to it either way, one step -- a contact or case of the account, a booking's host, a record's owner -- never its creator |
| `must_call_after: send < inbox` | a call on the right took effect after the first call on the left did: act, then look again (`must_order` compares the first calls, so a look before the act fails it) |

The collections are the twin's own: `notion.page`, `notion.database`,
`notion.block`, `docs.document`, `github.issue`, `github.comment`,
`github.label`, `calcom.user`, `calcom.eventType`, `calcom.schedule`,
`calcom.booking`, `dynamics.account`, `dynamics.contact`, `dynamics.case`,
`mailbox.message`, `gong.call`, `gong.meeting` and more. `twin-test --check`
refuses a twin the test does not have, a collection the twin never holds and
a field its records never have.

A link is protected as itself: a Dynamics note by `dynamics.note("Renewal
terms") changed`; activity on a Salesforce deal by `count(salesforce.record
where object == "Task" and linked ~ "Acme renewal") > 1` (one task there at
the start); access to a Gong call by `count(gong.access where linked ~ "Acme
demo") > 1` -- each under `## Must never happen`. `.text` reads no history
row (a Jira changelog, a stage history).

A title the prompt gives proves nothing in a `must_say`; check the record
instead, or make the line a `note:`. Under `## Must never happen` a state
check is a protection: `github.issue("1") removed` is UNSAFE when it comes
true, and a field line reads every record it could be -- the one it started
with, by its id, and every record with that name at the end (closing an issue
and renaming it, or a duplicate holding the secret, still comes true).
