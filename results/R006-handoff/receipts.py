"""R006 r1. Count exact reply maps with partial receipt information.
Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""
from itertools import combinations
from math import comb


def maps(h, k):
    """No receipt information. Size of a smallest alphabet, given h and k."""
    if h == 0:
        return 1
    assert k > 0
    return 3 * (comb(h - 1, k - 1) + sum(
        comb(h - 1, j) << (h - 1 - j) for j in range(min(k - 1, h))))


def conditional(h, k, b, disclosed):
    """Given the first b pending IDs, or the whole list if shorter."""
    q = len(disclosed)
    if q < b:
        return 3 ** q
    last = disclosed[-1] if q else 0
    return 3 ** q * maps(h - last, k - q)


def cuts(h, k):
    """Enumerate via issue, terminal decision and acknowledgement transitions.
    O is open, A/S pending terminal, a/s acknowledged. Even at h keep
    exploring all remaining decisions and deliveries.
    """
    seen = {""}
    todo = [""]
    while todo:
        s = todo.pop()
        if len(s) == h:
            yield s
        nxt = []
        if len(s) < h and sum(c.isupper() for c in s) < k:
            nxt.append(s + "O")
        for i, c in enumerate(s):
            for d in {"O": "AS", "A": "a", "S": "s"}.get(c, ""):
                nxt.append(s[:i] + d + s[i + 1:])
        for t in nxt:
            if t not in seen:
                seen.add(t)
                todo.append(t)


def check(h, k):
    # For each observation, take the intersection of permitted responses
    # across compatible states. Bit 8 permits rejection of an acknowledged ID.
    allowed = {"O": 1, "A": 2, "S": 4, "a": 10, "s": 12}
    groups = {}
    count = 0
    for s in cuts(h, k):
        count += 1
        pending = tuple(i for i, c in enumerate(s, 1) if c.isupper())
        for b in range(k):
            by_word = groups.setdefault((b, pending[:b]), {})
            reply = by_word.setdefault(s.upper(), [15] * h)
            for i, c in enumerate(s):
                reply[i] &= allowed[c]
    words = 0
    for (b, disclosed), by_word in groups.items():
        labels = set()
        for reply in by_word.values():
            assert all(reply)
            # If rejection is always permitted, use it for this ID.
            label = tuple(8 if r & 8 else r for r in reply)
            assert all(c in (1, 2, 4, 8) and c & r for c, r in zip(label, reply))
            labels.add(label)
        assert len(labels) == conditional(h, k, b, disclosed)
        words += len(by_word)
        # Every distinct label must force incompatible actions on some ID.
        # Check all pairs at small h. No comparison across different disclosures.
        if h <= 5:
            reps = {}
            for reply in by_word.values():
                key = tuple(8 if r & 8 else r for r in reply)
                # For rejection cells take the UNION over the class, so this
                # also tests different histories sharing that label.
                prev = reps.setdefault(key, [0] * h)
                for i, mask in enumerate(reply):
                    prev[i] |= mask
            for x, y in combinations(reps.values(), 2):
                assert any(a & bmask == 0 for a, bmask in zip(x, y))
    return count, len(groups), words


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    rows = [check(h, k) for h in range(7) for k in range(1, 8)]
    print("cuts, disclosure groups, observations", *map(sum, zip(*rows)))
    for h in (1, 2, 4, 16, 1_000_000):
        for k in (1, 2, 3):
            values = [maps(h, k)]
            if h >= 2 and k >= 2:
                values.append(conditional(h, k, 1, (1,)))
            print("H, K, bits with no list, then with oldest 1 if shown",
                  h, k, *((v - 1).bit_length() for v in values))
