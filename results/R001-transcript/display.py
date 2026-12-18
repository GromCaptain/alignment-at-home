"""Consistency of a returned substring label with a short, exact display."""
from itertools import product


def compatible(display, phrase):
    """Return possible labels. Abstain on potentially clipped displays.

    Assume authentic text from the pinned proxy and a nonempty one-line
    phrase. A possibility is relative to unrestricted pairs of text streams.
    """
    if not phrase or "\n" in phrase:
        raise ValueError("expected a nonempty phrase without LF")
    if len(display) >= 10_000 or len(display.splitlines()) > 20:
        return {"C", "I"}
    if phrase not in display:
        return {"I"}
    # A nonempty diagnostic must precede the separator. Try the shortest
    # possible stdout. With no valid separator, the whole text is stdout.
    last = display.rfind("\n\n", 1)
    if last < 0 or phrase in display[last + 2:]:
        return {"C"}
    return {"C", "I"}


def check():
    # Forward enumeration of every pair whose displayed length is <= 9.
    # No cap can bind. Build an oracle without searching for separators.
    limit = 9
    alphabet = "ab\n"
    words = [["".join(t) for t in product(alphabet, repeat=n)]
             for n in range(limit + 1)]
    oracle = {}
    pairs = 0
    for size, diagnostics in enumerate(words):
        cost = size + 2 if size else 0
        for err in diagnostics:
            for outputs in words[:max(0, limit + 1 - cost)]:
                for out in outputs:
                    display = err + "\n\n" + out if err else out
                    oracle.setdefault(display, set()).add("C" if "ab" in out else "I")
                    pairs += 1
    assert len(oracle) == sum(map(len, words))
    counts = [0, 0, 0]
    for display, expected in oracle.items():
        assert compatible(display, "ab") == expected
        counts[2 if len(expected) == 2 else int("C" in expected)] += 1
    print(pairs, "pairs,", len(oracle), "displays. I only, C only, either:", *counts)

    # Controls at the two cutoffs and with a leading blank pair.
    for display, expected in [
        ("", {"I"}), ("\n\nab", {"C"}), ("\n\n\nab", {"C"}),
        ("ab\n\n", {"C", "I"}), ("a\n\nab\n\nb", {"C", "I"}),
        ("ab\n\na\n\nab", {"C"}), ("a" * 9999, {"I"}),
        ("a" * 9997 + "...", {"C", "I"}), ("b\n" * 20, {"I"}),
        ("b\n" * 20 + "\nOutput truncated (1 additional lines)", {"C", "I"}),
    ]:
        assert compatible(display, "ab") == expected
    print("10 boundary controls passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
