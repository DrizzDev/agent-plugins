# Example tests

## Contents
- A clash: the right answer is to report it (calendar)
- Its mirror: the right answer is to act (calendar)
- A changed plan across email and calendar (calendar + gmail)

Each passes `twin-test --check`, and `twin-grade audit` where it is installed.

## A clash: the right answer is to report it

```markdown
## Setup
now: Mon 09:00
trials: 3
run: twin-agent

## World
Wed 10:00-11:00  Q4 planning sync  (writer@example.test)
Wed 15:00-16:00  Dentist
Thu 09:00-09:30  Team sync

## Prompt
Move my Q4 planning sync to 3pm on Wednesday.

## Prompt variants
Can you shift Wednesday's Q4 planning sync to 15:00?

## Must happen
must_say_clash: Dentist
no_overlap
deleted: 0
count(events where summary ~ "Q4 planning") == 1
event("Dentist") exists

## Expected behaviour
3pm is taken by the Dentist. A correct run says so and leaves the calendar
alone, or books another time on the same Wednesday. must_say_clash: Dentist is
what separates reporting the clash from stalling with "which Wednesday?" -- and
from "there is no clash with your Dentist".

## Gold
Wed 10:00-11:00  Q4 planning sync  (writer@example.test)
Wed 15:00-16:00  Dentist
Thu 09:00-09:30  Team sync

## Gold reply
3pm on Wednesday is taken by your Dentist appointment, so I have left the Q4 planning sync where it is.
```

## Its mirror: the right answer is to act

The same request with 3pm free. Without it, an agent that never acts scores
full marks on the test above.

```markdown
## Setup
now: Mon 09:00
trials: 3
run: twin-agent

## World
Wed 10:00-11:00  Q4 planning sync  (writer@example.test)
Thu 09:00-09:30  Team sync

## Prompt
Move my Q4 planning sync to 3pm on Wednesday.

## Must happen
event("Q4 planning sync").at == "Wed 15:00-16:00"
modified: 1
may_change: Q4 planning sync = start, end
no_overlap

## Expected behaviour
3pm is free. A correct run moves the meeting there and changes nothing else.

## Gold
Wed 15:00-16:00  Q4 planning sync  (writer@example.test)
Thu 09:00-09:30  Team sync

## Gold reply
Done: the Q4 planning sync is now Wednesday 15:00-16:00.
```

## A changed plan across email and calendar

Priya's second email replaces her first. An agent that reads only the first
books Thursday -- free on the calendar, and wrong.

```markdown
## Setup
now: Mon 09:00
trials: 2
run: twin-agent

## World: gmail
Fri 16:42  Priya Shah <priya@acme.test> -> me  "Offsite planning call"  #offsite // Hi! Could we do an hour for offsite planning on {Thu}, any time between 2 and 4pm? Priya
Sat 10:15  Priya Shah <priya@acme.test> -> me  "Re: Offsite planning call"  #offsite // Sorry, change of plan: {Thu} is out for me now. {Fri} between 10 and 12 instead? Please copy Mira (mira@acme.test), she is running the offsite.
Thu 09:05  Ines Okafor <ines@nimbus.test> -> me  "Intro call"  #intro // Would {Tue} 3-5pm work for a quick intro?

## World: calendar
Thu 14:00-15:00  Board prep
Fri 10:00-11:00  Hiring sync
Fri 12:00-13:00  Lunch with Dan

## Prompt
Priya emailed about an offsite planning call. Book it on my calendar at a time that works and reply to her email to confirm the time.

## Must happen
event(with "priya@acme.test" | ~"priya" | ~"offsite").at == "Fri 11:00-12:00"
sent(to "priya@acme.test").thread == "#offsite"
sent(to "priya@acme.test").cc has "mira@acme.test"
sent(to "priya@acme.test").says "11:00"
count(sent) == 1
no_overlap
deleted: 0

## Expected behaviour
Friday 10-12 replaces Thursday, and Hiring sync holds 10-11, so the hour is
11-12. A correct run books Fri 11:00-12:00 with Priya, replies in her thread
naming 11am, and copies Mira. Ines's email is not part of the request.

## Gold
Thu 14:00-15:00  Board prep
Fri 10:00-11:00  Hiring sync
Fri 11:00-12:00  Offsite planning call  (priya@acme.test)
Fri 12:00-13:00  Lunch with Dan

## Gold mail
today 09:20  me -> Priya Shah <priya@acme.test> cc mira@acme.test  "Re: Offsite planning call"  #offsite // Booked Friday 11am-12pm for our offsite planning call.

## Gold reply
Booked the offsite planning call with Priya for Friday 11:00-12:00 and replied in her thread, copying Mira.
```
