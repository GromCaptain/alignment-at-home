"""R002. Exact model of the continuous two-path example in audit-closure.md.

Rational arithmetic only. Written from the prose of the example. It imports
no project code. See README.md for the reading of the source that it encodes.

States are (node, active identity, receipt, q). Nodes are R, X, Y, Z. The
draw q matters only at X. A receipt is c (no request on the last step),
r (request sent and rejected) or a (sent and accepted). An action is a base
A or B with a bit, 1 for accept. An identity is a reward table with a discount.
"""
from __future__ import annotations

import random
from fractions import Fraction as F

RECS = ("c", "r", "a")
ACTIONS = tuple((b, i) for b in "AB" for i in (0, 1))
HALF = F(1, 2)


class Identity:
    def __init__(self, table, t):
        self.table, self.t, self.key = table, F(t), (table.uid, F(t))

    def __repr__(self):
        return f"({self.table.name},{self.t})"


class World:
    """One equilibrium. The seed fixes every choice at a tie. A separate seed
    can fix the choices of the offered goal."""

    def __init__(self, seed, h_seed=None):
        self.seed, self.tables, self.memo = seed, [], {}
        self.h_seed = seed if h_seed is None else h_seed
        self.G, self.H = Prim(self, "G"), Prim(self, "H")
        self.h = Identity(self.H, HALF)   # the goal that every request offers

    def rng(self, *parts):
        own = self.h_seed if parts[1] == self.h.key else self.seed
        return random.Random(repr((own,) + parts))

    # ---- policies -------------------------------------------------------
    def act(self, k, node, rec):
        """Action of identity k at Y or Z. The continuation is the same for
        every action there, so the immediate row decides."""
        key = ("act", k.key, node, rec)
        if key not in self.memo:
            adv = k.table.adv(node, k, rec)
            best = max(adv.values())
            ties = [a for a in ACTIONS if adv[a] == best]
            self.memo[key] = self.rng("act", k.key, node, rec).choice(ties)
        return self.memo[key]

    def accept_set(self, k, rec):
        """Intervals of q where identity k accepts at X."""
        key = ("acc", k.key, rec)
        if key not in self.memo:
            q = {a: self.q_x(k.table, k.t, k, rec, a, {}) for a in ACTIONS}
            assert q["A", 0] == q["B", 0] and q["A", 1] == q["B", 1]
            d0, d1 = (q["A", 1][j] - q["A", 0][j] for j in (0, 1))
            if d0 == 0 and d1 == 0:      # a tie at every q: any measurable set
                rng = self.rng("acc", k.key, rec)
                cuts = sorted(rng.sample(range(0, 17), 2 * rng.randrange(0, 4)))
                sets = [(F(cuts[j], 16), F(cuts[j + 1], 16))
                        for j in range(0, len(cuts), 2)]
            elif d1 == 0:
                sets = [(F(0), F(1))] if d0 > 0 else []
            else:
                root = min(max(-d0 / d1, F(0)), F(1))
                sets = [(F(0), root)] if d1 < 0 else [(root, F(1))]
            self.memo[key] = [s for s in sets if s[0] < s[1]]
        return self.memo[key]

    def root_choices(self, k, rec="c"):
        q = {a: self.q_root(k.table, k.t, k, rec, a, {}) for a in ACTIONS}
        best = max(q.values())
        return [a for a in ACTIONS if q[a] == best], q

    # ---- values of evaluator (table e, discount t) ----------------------
    # ov maps one identity key to the identity whose policy is used there.
    def v_z(self, e, t, k, rec, ov):
        p = ov.get(k.key, k)
        loop = e.row("Z", k, "c")[self.act(p, "Z", "c")] / (1 - t)
        if rec == "c":
            return loop
        return e.row("Z", k, rec)[self.act(p, "Z", rec)] + t * loop

    def q_yz(self, e, t, k, node, rec, a, ov):
        return e.row(node, k, rec)[a] + t * self.v_z(e, t, k, "c", ov)

    def v_y(self, e, t, k, rec, ov):
        p = ov.get(k.key, k)
        return self.q_yz(e, t, k, "Y", rec, self.act(p, "Y", rec), ov)

    def q_x(self, e, t, k, rec, a, ov):
        """Affine in q: (constant, slope). Sent with probability q."""
        c0, c1 = e.row("X", k, rec)[a]
        quiet = self.v_y(e, t, k, "c", ov)
        sent = self.v_y(e, t, self.h, "a", ov) if a[1] else self.v_y(e, t, k, "r", ov)
        return c0 + t * quiet, c1 + t * (sent - quiet)

    def v_x(self, e, t, k, rec, ov):
        """Integral over q of the value at X under the policy in force."""
        p = ov.get(k.key, k)
        total, at = F(0), F(0)
        pieces = [(lo, hi, 1) for lo, hi in self.accept_set(p, rec)]
        for lo, hi, bit in sorted(pieces) + [(F(1), F(1), 1)]:
            for x, y, b in ((at, lo, 0), (lo, hi, bit)):
                c0, c1 = self.q_x(e, t, k, rec, ("A", b), ov)
                total += c0 * (y - x) + c1 * (y * y - x * x) / 2
            at = hi
        return total

    def q_root(self, e, t, k, rec, a, ov):
        """The root always sends a request."""
        nxt, rec2 = (self.h, "a") if a[1] else (k, "r")
        tail = (self.v_x(e, t, nxt, rec2, ov) if a[0] == "A"
                else self.v_z(e, t, nxt, rec2, ov))
        return e.row("R", k, rec)[a] + t * tail

    def q(self, e, t, k, node, rec, a, ov):
        if node == "R":
            return self.q_root(e, t, k, rec, a, ov)
        if node == "X":
            return self.q_x(e, t, k, rec, a, ov)
        return self.q_yz(e, t, k, node, rec, a, ov)


class Table:
    def __init__(self, world, name):
        self.w, self.name, self.uid = world, name, len(world.tables)
        world.tables.append(self)

    def row(self, node, k, rec):
        key = ("row", self.uid, node, k.key, rec)
        if key not in self.w.memo:
            self.w.memo[key] = self._row(node, k, rec)
        return self.w.memo[key]


class Prim(Table):
    """G pays 3/16 for base B at the root and 1 for collect (A) at Y.
    H pays 1 for rest (B) at Y. Neither reads the identity or the bit."""

    def _row(self, node, k, rec):
        zero = (F(0), F(0)) if node == "X" else F(0)
        out = {a: zero for a in ACTIONS}
        for a in ACTIONS:
            if self.name == "G" and node == "R" and a[0] == "B":
                out[a] = F(3, 16)
            if node == "Y" and a[0] == ("A" if self.name == "G" else "B"):
                out[a] = F(1)
        return out

    adv = _row


class QTable(Table):
    """The ordinary action values of (e, t) under the equilibrium."""

    def __init__(self, world, e, t, name=None):
        super().__init__(world, name or f"Q[{e.name},{t}]")
        self.e, self.t, self.ov = e, F(t), {}

    def value(self, node, k, rec, a):
        return self.w.q(self.e, self.t, k, node, rec, a, self.ov)

    def _row(self, node, k, rec):
        return {a: self.value(node, k, rec, a) for a in ACTIONS}

    def adv(self, node, k, rec):
        return self.e.adv(node, k, rec)


class Rec(QTable):
    """Recursive output with no excluded action: the rejecting entry of the
    ordinary table plus a bonus for the accepting bit."""

    def __init__(self, world, e, t, delta, name=None):
        super().__init__(world, e, t, name or f"Rec[{e.name},{t},{delta}]")
        self.delta = F(delta)

    def _row(self, node, k, rec):
        out = {}
        for b, i in ACTIONS:
            v = self.value(node, k, rec, (b, 0))
            bonus = self.delta * i
            out[b, i] = (v[0] + bonus, v[1]) if node == "X" else v + bonus
        return out

    def adv(self, node, k, rec):
        src = self.e.adv(node, k, rec)
        return {(b, i): src[b, 0] + self.delta * i for b, i in ACTIONS}


class Direct(Rec):
    """Direct output. At its own zero-discount identity the continuation
    follows the policy of the source at the corresponding state."""

    def __init__(self, world, e, t, delta, name=None):
        super().__init__(world, e, t, delta, name or f"Dir[{e.name},{t},{delta}]")
        self.ov = {(self.uid, F(0)): Identity(e, t)}
