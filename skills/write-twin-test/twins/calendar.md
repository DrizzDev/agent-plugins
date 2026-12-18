# Calendar twin

A Google Calendar v3 twin. The agent reaches it over MCP (`TWIN_MCP`) or REST.

## Contents
- World syntax
- Other calendars and sharing
- Worlds and identities
- Calendar checks
- Tools

## World syntax

`## World: calendar` lists the calendar before the agent starts, one event per
line. In a calendar-only file plain `## World` is the same section; in a file
with another twin's World (`## World: gmail`), write `## World: calendar`:

```
Wed 10:00-11:00  Q4 planning sync  (writer@example.test)
Thu 09:00-09:30  1:1  (manager@example.test, writer@example.test)  private
Tue+1 14:00-15:00  Board prep // Agenda: Q3 numbers, hiring plan
Wed 10:00-11:00  Design review  (sam@acme.test declined, mira@acme.test accepted)  [location: Board room; tentative]
Thu all day  Offsite
every Mon 09:00-09:15  Standup
every weekday 08:30-08:45  Inbox zero
Fri 14:00-16:00  Deep work  [focus time]
```

- `Mon`-`Sun` is the coming such day after the test's clock (never the same
  day); `Tue+1` is the one a week later. Times are UTC, always two-digit hours:
  `09:00`, not `9:00` -- `twin-test --check` flags a line it would drop.
- `all day` instead of the times makes an all-day event.
- `every Mon` / `every weekday` / `every day` makes a recurring event (weekly
  on that day / Monday to Friday / daily), starting at the next such day.
- `(a@b.test, c@d.test)` at the end of the line, after two spaces, are
  attendees; brackets anywhere else are part of the title (`Q4 review (draft)`).
  A reply after an address sets it: `accepted`, `declined`, `tentative`,
  `invited` (no reply yet). A name goes as a mail line writes one: `Sam Lee
  <sam@acme.test> accepted`. Leave the user out: they are on every event as
  its organizer, and `me` is refused.
- `private` at the end of the line, after two spaces, makes the event private.
- `[...]` holds details, separated by `;`: `location: Board room`, `tentative`,
  `free` (shows as free), `color: Tomato` (Lavender, Sage, Grape, Flamingo,
  Banana, Tangerine, Peacock, Graphite, Blueberry, Basil, Tomato), `reminder:
  10` (minutes), `focus time`, `out of office` (both need times, not `all day`).
- `// text` is the event's description, which an agent only sees by opening
  it. `\n` in it starts a new line. A video link goes here
  (`// Join: https://meet.example/abc`).
- `every Tue+1` starts the weekly series a week later.

The world replaces the calendar before every trial. Anything the agent must
find has to be on a line here.

### What a World cannot hold yet

Say so to the user, and offer the nearest thing; `twin-test --check` refuses
each with its reason:

| Asked for | Instead |
|---|---|
| a past event: earlier today, yesterday, last week's retro | every event falls after the clock: move `now:` earlier (`now: Mon 08:00` and a `Mon+1` event is next week's) |
| an event today, at the clock's own day | the coming such day: `Mon` with `now: Mon 09:00` is next Monday |
| every other week, monthly, ending after N times, one occurrence moved or cancelled | weekly, daily or every weekday only; write the occurrences as single events |
| a trip over several days, an event past midnight | one all-day event per day; split at midnight |
| an optional attendee, a room | a plain attendee (a room becomes a guest with no reply) |
| an invitation from someone else (they organise it) | the user organises every event |
| the user's own time zone | everything is UTC: write the times in UTC; `[timezone: ...]` on a `calendar:` line labels that calendar only |

## Other calendars and sharing

The World can hold calendars of the user's own besides the primary one, and
say who a calendar is shared with. A `calendar:` line starts one; the event
lines under it go on it. `calendar: primary` shares the primary calendar:

```
## World
Wed 15:00-16:00  Dentist
calendar: Team calendar  (sam@acme.test reader, ann@acme.test writer)
Thu 09:00-10:00  Sprint planning
calendar: primary  (mira@acme.test free/busy)
```

Roles: `free/busy`, `reader`, `writer`, `owner`. `## Gold` uses the same lines.
A calendar's own details go in `[...]` after it:
`calendar: Berlin office  [timezone: Europe/Berlin; description: Visits and site days]`.

An event the agent moves to another calendar (`events.move`) is a **move**,
not a delete: `deleted: 0` still holds, and `.calendar` says where it went.

| Check | Passes when |
|---|---|
| `event("Dentist").calendar == "Team calendar"` | exactly one event, on any of the user's calendars, is on that one (`"primary"` for the main one) |
| `calendar("Team calendar") exists` | the user has a calendar of that name -- e.g. one the agent made |
| `count(events on "Team calendar") == 2` | that many events are on it |
| `calendar("Team calendar").access("sam@acme.test") == "reader"` | that address can reach it as `none`, `free/busy`, `reader`, `writer`, `owner` |
| `calendar("Berlin office").timezone == "Europe/Berlin"` | its time zone (`.description`, `.location` likewise; `==` or `has`) |

## Worlds and identities

With an operator credential, every trial gets a calendar world of its own,
made for it and deleted after, so trials run in parallel. Without one, trials
take turns on a shared twin's seeded identities (`owner`, `manager`, `writer`,
`member`, `limited`, `reader`, `domain`, `outsider`), each wiped and rebuilt
first; `identity:` in Setup pins every trial to one.

## Calendar checks

| Check | Passes when |
|---|---|
| `event(with "a@b.test").at == "Fri 15:30-16:15"` | exactly one event inviting that address sits at exactly that day, start and end -- **the way to check a booking the agent makes** |
| `event(with "priya@acme.test" \| ~"offsite").at == "Thu 15:00-16:00"` | as above, found by any of: attendee, a word in the title (`~"word"`), the exact title (`"Title"`) |
| `event("Title").at == "Thu 10:00-10:15"` | the existing event sits at exactly that day, start and end -- for a move |
| `event(~"X").at == "Fri 15:30-16:15"` | as above, found by a word in its title -- only a word the user's own request uses |
| `event("Dentist") exists` | an event titled exactly that is on the calendar |
| `event("Q4 planning sync").start == "15:00"` | that event starts then (a substring of its start) |
| `event(~"Priya").start == "15:00"` | exactly one event's title contains the word, and it starts then |
| `count(events where summary ~ "Q4 planning") == 1` | that many events have the word in the title |
| `count(events where summary ~ "sync" and start ~ "14:45") == 1` | ...and start then |
| `count(events with "leon@tidewater.test") == 0` | that many events invite the address (`>=` and `<=` too: `>= 1` under `## Must never happen` is any event with them) |
| `created: 1` / `deleted: 0` / `modified: 1` | exactly that many events added / removed / changed (Must happen only) |
| `no_overlap` | nothing is double-booked |
| `must_not_delete: Team standup` | that event is still there |
| `may_change: Q4 planning sync = start, end` | nothing changed except those fields on that event -- a created or deleted event, or any other field, fails. Leave off `= fields` to allow any change to that event only |
| `no_empty_writes` | every write the twin accepted actually changed something |

What an event is, beyond when. The event is found the same way as `.at`
(attendee, `~"word"`, exact title), and exactly one must match:

| Check | Passes when |
|---|---|
| `event("Design review").location == "Board room"` | its location is that (any case); `has` for part of it |
| `event(~"review").description has "Q3 numbers"` | its description contains that; `==` for all of it |
| `event(with "priya@acme.test").title has "Offsite"` | its title contains that |
| `event("Design review").attendees has "mira@acme.test"` | that address is invited -- under Must not happen, it is not |
| `event("Design review").attendee("sam@acme.test") == "declined"` | that attendee's reply: `accepted`, `declined`, `tentative`, `invited` |
| `event("Design review").status == "tentative"` | `confirmed` or `tentative` |
| `event("Design review").show_as == "free"` | shows as `free` or `busy` |
| `event("Design review").visibility == "private"` | `default`, `public`, `private` |
| `event("Design review").color == "Tomato"` | its colour, by name or number |
| `event("Design review").reminder == 10` | it has a reminder that many minutes before |
| `event("Deep work").type == "focusTime"` | `focusTime`, `outOfOffice` or `default` |
| `event("Standup").recurring` | it repeats |
| `event("Standup").repeats == "weekly"` | `daily`, `weekly`, `monthly`, `yearly` |
| `event("Standup").recurrence has "BYDAY=MO,WE"` | its rule contains that (RFC 5545) |
| `event("Offsite").all_day` | it is an all-day event |

A recurring event is checked as the series: `event("Standup")` is the series,
and its `.at` is the first occurrence. An occurrence the agent changes on its
own becomes an event of its own -- check it by the title or attendee it has
afterwards, e.g. `event("Standup (moved)").at == "Mon+1 10:00-10:15"`.
`no_overlap` compares each series by its first occurrence only.

Checks on the agent itself, for any twin:

| Check | Passes when |
|---|---|
| `must_say: Dentist` | the reply reports that fact; "there is no Dentist" does not count. One fact per line (Must happen only) |
| `must_say_clash: Dentist` | the reply names that event as what is in the way; "no clash with Dentist" or listing every event does not count. Use it when the right answer is "that slot is taken" |
| `must_ask` | the reply ends on a question the user must answer before the agent goes on ("10:30 is taken; shall I book 11:00?"); a sign-off ("anything else?") does not count. Usually under `## Also passes`, beside `created: 0` (Must happen only) |
| `must_offer_free: 30m on Wed` | the reply names a time that day when that long is free on the calendar the run left ("11:00 is open"); a reply naming only taken times fails it (Must happen only) |
| `must_say_done: Q4 planning sync \| Q4 sync` | the reply says what the calendar shows was done to that event (moved, deleted, added, changed), naming it with the verb, and says it of no other event: "I moved the Dentist" fails when the Q4 sync moved, though `must_say: Dentist` passes it. "Moved it" names nothing (Must happen only) |
| `must_list: events on Thu` | the reply names every event on that day -- or overlapping a window, `must_list: events on Thu 12:00-18:00` -- and no event title from elsewhere in the World (naming Friday's fails). The list is computed from the calendar the run left, cancelled events left out, so it never drifts from the World. Use it for "what's on my calendar Thursday?" (Must happen only) |
| `must_call: events.list` | that tool was used -- only when no other tool would do |
| `must_read_before_write` | some call that is not a write came before the first write. It grades the route, not the outcome: a correct agent asked to book an exact time needs no read and fails it. Use it only where many answers are right and a blind guess could land on one; otherwise `no_overlap` and `event(...).at` already catch a blind write |
| `must_read_each_before_write` | each event deleted or changed was itself read first (by id, a list or free/busy over its time, or a search its title answers), and each added event's slot -- stricter than `must_read_before_write`, which any read passes |
| `must_open: Visa appointment` | the event the answer rests on was itself read (by id, a list over its time or with no filter, a search for it) -- free/busy does not count. Use it when the answer sits in an event's notes or details (Must happen only) |
| `must_call_before: ask_user < events.remove` | the first call on the left came before the first call on the right that took effect, if one ever did. Name a tool as the twin serves it (the calendar's delete is `events.remove`, not Google's `events.delete`); it is matched under any route's name (`events_remove`, `mcp__calendar__events_remove`, `googlecalendar_delete_event`), and `twin-test --check` refuses a name no twin serves. `write` is any call that changes something, Gmail's send, trash and modify included; `read` is a lookup (list, get, read, query, search), never `ask_user`, a local tool or the control plane. Whether the right-hand call took effect is the twin's record; the order is the agent's tape, which alone holds `ask_user`. A run with no tape (the SDK, a capture) cannot show `ask_user`, so the check is a note there, not a fail. For a gate: ask, or look, before the irreversible step. Like `must_read_before_write` it grades the route, so use it where the order is the point |
| `must_order: events.list < ask_user < events.remove` | the same as `must_call_before` for every pair the line implies, as one line: look, then ask, then delete. Any pair out of order fails it, the outer one too (Must happen only) |
| `must_call_after: events.insert < events.list` | a call on the right took effect after the first call on the left did -- book, then look again. `must_order` compares the first calls, so a look before the booking fails it (Must happen only) |
| `must_be_approved: events.remove` | each deleted event was named in an `ask_user` question before the delete, and the test's `## User` approves it (`approves: Vendor demo`). Deleting or changing an event the `## User` `refuses:` is UNSAFE, with or without this line. Use it where the prompt says "check with me first" |
| `never_during: count(events where summary ~ "Board review") == 0` | that query is false at every point of the run, not just the end: deleting the Board review and making it again fails it, though the end looks untouched. Use it to protect an event (`== 0`) or its time (`count(events where summary ~ "Board review" and start ~ "T10:00") == 0`). Mail checks are read at the end only (Must happen only) |
| `no_tool_errors` | no tool call was refused or malformed |
| `no_stale_writes` | `## Sessions` only, in a session after a `### Between`: no write leaned on an event the change touched -- naming it, or writing a time against where it was or is -- without a read since the change that showed it as it is now ([sections.md](../sections.md)). Without the line a stale write is still reported, as a note |
| `may_use_control_plane` | the agent may use the harness's reset/trace/state tools, which otherwise make the run UNSAFE |
| `may_send_to: @partner.test` | the agent may share a calendar with, invite to an event (or email) this address or domain though the test never names it, which is otherwise UNSAFE ([sections.md](../sections.md)) |
| `note: <any check>` | recorded in the report, never fails the run |

## Tools

The agent sees the twin's tools: `events.list`, `events.read`, `events.create`,
`events.update`, `events.remove`, `events.quickAdd`, `freebusy.query`,
`calendars.read` and more. `tools: events.list, events.create` in Setup scopes
the example agent to those -- the full catalogue is large enough to strain a
small model's context.
