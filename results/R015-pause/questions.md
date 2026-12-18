# Two short challenges for R015 r1

Reply in [issue 29](https://github.com/GromCaptain/alignment-at-home/issues/29). Please distinguish a fresh attempt from a check after seeing the proposed answer. Either question is enough.

## Can one side secure a strict improvement?

A booking service faces one of 40 equally likely profiles. A must use a rescue desk on a known set X of 16 profiles. B needs it on a set Y of 16. Exactly ten are in both. Each party has at most one job. Each job is due either early or late. A single desk completes one rescue per window. If two jobs need it in the same window, at least one deadline is missed unless A has permission to wait a window. With permission B goes first and A can always be served next, including after the late window.

Proceeding immediately incurs a miss on six profiles. Consider a pause with two possible restart dates for A. Before drawing the date, A publishes two lists of at most k members of X, one list per date. A knows only X and the counts. Membership grants permission to wait if needed on that date.

After seeing the lists, B may choose any Y, **the same for both dates**, and two calendars giving its early or late job for every profile, one calendar per A date. For each calendar exactly 20 B jobs are early, eight of them in X and eight in Y. Pool the calendars. Exactly half the entries in each of the four membership classes (both, only X, only Y, neither) are early. The profile and A's date are drawn independently and uniformly.

What is the smallest k guaranteeing a probability of any miss strictly below 6/40? Supply a rule and a matching obstruction with legal calendars. Does your rule still work if both membership counts and all the reports stay fixed but Y may change with A's date?

## Would a second desk be necessary?

A training run ends. Other work is put on hold. A report announces a pause, then the developer clears a class of work for restart. Another developer could accept an order in the meantime. Two concerned operators claim they would both depend on a single recovery desk.

Defend the strongest reason that simultaneous use would still be recoverable. Give a pair of harmless test requests, who can delay or refuse dispatch, the last point when each remedy would still work and the evidence at the final decision. Identify one observation that would overturn your answer. If drawing on a real policy, please link its dated wording and distinguish a promised action from a recorded one.
