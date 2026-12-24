"""Fresh attempt at R015-pause question 1, written before opening the proposed answer.

Reading used: date 1 puts A's job early, date 2 late.  A miss on date d is a
profile in both X and Y where B's calendar for that date has the same window
and the profile is not on that date's list.
"""
from itertools import product

def worst(s1, s2, t, same_y=True):
    """Largest number of (profile, date) misses out of 80 that B can force."""
    regions = (s1 - t, s2 - t, t, 16 - s1 - s2 + t)  # only list 1, only list 2, both, neither
    def picks():
        for i in product(*(range(r + 1) for r in regions)):
            if sum(i) == 10:
                yield i
    best = 0
    for e in range(2, 9):          # early entries in the shared class of calendar 1
        # calendar 1 collides on its e early shared entries, calendar 2 on its 10 - (10 - e) = e late ones
        if same_y:
            for i in picks():
                open1 = 10 - i[0] - i[2]
                open2 = 10 - i[1] - i[2]
                best = max(best, min(e, open1) + min(e, open2))
        else:
            m1 = max(min(e, 10 - i[0] - i[2]) for i in picks())
            m2 = max(min(e, 10 - i[1] - i[2]) for i in picks())
            best = max(best, m1 + m2)
    return best

for same in (True, False):
    print("same Y for both dates" if same else "Y may depend on the date")
    for k in range(0, 17):
        options = []
        for s1 in range(k + 1):
            for s2 in range(k + 1):
                for t in range(max(0, s1 + s2 - 16), min(s1, s2) + 1):
                    options.append((worst(s1, s2, t, same), s1, s2, t))
        value = min(options)
        print(f"  k={k:2d}: best lists (sizes, overlap) {value[1:]}, worst misses {value[0]}/80",
              "below 12" if value[0] < 12 else "")
