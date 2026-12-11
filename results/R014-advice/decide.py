# SPDX-License-Identifier: Apache-2.0
"""Solve a small user-supplied binary consultation game, printing witnesses."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from robust import vertices, game


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("duplicate key")
    return result


def number(value):
    if type(value) not in (str, int):
        raise ValueError("use integers or quoted fractions")
    return F(value)


def four(values):
    if not isinstance(values, list) or len(values) != 4:
        raise ValueError("expected four entries in XS order")
    return tuple(map(number, values))


def decide(data):
    fields = {"xs", "bounds", "price", "defer", "allowance", "allow_override"}
    if not isinstance(data, dict) or set(data) != fields:
        raise ValueError("expected fields " + ", ".join(sorted(fields)))
    m = four(data["xs"])
    if not isinstance(data["bounds"], list):
        raise ValueError("expected list of bounds")
    bounds = [(four(a), number(b)) for a, b in data["bounds"]]
    c, d = number(data["price"]), number(data["defer"])
    h = None if data["allowance"] is None else number(data["allowance"])
    override = data["allow_override"]
    if type(override) is not bool or min(c, d, h or 0) < 0:
        raise ValueError("need a boolean mandate and nonnegative costs and allowance")
    worlds = vertices(m, bounds)
    value, routes, dual = game(worlds, c, d, h, lambda x, r: override or "BA"[x] not in r)
    return {
        "guaranteed_gain": str(value),
        "worst_loss": str(d-value),
        "routes_by_report_remainder_defers": {
            str(x): {r: p for (i, r), p in routes.items() if i == x} for x in range(2)
        },
        "dual_weights": dual,
        "worlds_zero_based_XSY": [list(map(str, w)) for w in worlds],
    }


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use python -I -B decide.py case.json with assertions enabled")
    try:
        data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"), object_pairs_hook=unique)
        print(json.dumps(decide(data), indent=2))
    except (OSError, ValueError, ZeroDivisionError, TypeError) as error:
        raise SystemExit(str(error))
