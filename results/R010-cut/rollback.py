# SPDX-License-Identifier: Apache-2.0
"""R010 r1 A. One synthetic request, one worker at a time, two local files."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


def existing(path):
    # A missing authority must not silently become an empty one.
    return sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)


def answer(bit, y):
    x = "23"[bit]  # fixed withdrawals 01, first approval 4567
    return "".join(sorted((set("4567") - {y}) | {x}))


def issue(mode, cut):
    def stop(point):
        if cut == point:
            os._exit(17)

    stop("before")
    with closing(existing(Path("record.db"))) as record:
        record.execute("BEGIN IMMEDIATE")
        record.execute("INSERT INTO choice VALUES(1, '4', ?)",
                       (0 if mode == "split" else None,))
        stop("pending")
        if cut == "early":
            print(answer(0, "4"), flush=True)
            stop("early")
        record.commit()
    stop("prepared")
    with closing(existing(Path("cache.db"))) as cache:
        cache.execute("INSERT INTO reply VALUES(1, ?)", (answer(0, "4"),))
        cache.commit()
    stop("cached")
    print(answer(0, "4"), flush=True)
    stop("sent")


def recover(cache_path, record_path, mode):
    with closing(existing(cache_path)) as cache:
        assert cache.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        cached = cache.execute("SELECT value FROM reply WHERE id=1").fetchone()
    try:
        db = existing(record_path)
    except sqlite3.OperationalError:
        return "hold"
    with closing(db):
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        db.execute("BEGIN IMMEDIATE")
        saved = db.execute("SELECT y, bit FROM choice WHERE id=1").fetchone()
        if saved is None:
            if cached:
                return "hold"
            # A different possible draw. Only safe if empty really means empty.
            db.execute("INSERT INTO choice VALUES(1, '5', ?)",
                       (1 if mode == "split" else None,))
            db.commit()
            return answer(1, "5")
        y, bit = saved
        if bit is None:
            return cached[0] if cached else "hold"
        return answer(bit, y)


def trial(root, mode, cut, view):
    for name, schema in [
        ("cache", "reply(id INTEGER PRIMARY KEY, value TEXT NOT NULL)"),
        ("record", "choice(id INTEGER PRIMARY KEY, y TEXT NOT NULL, bit INTEGER)"),
    ]:
        with closing(sqlite3.connect(root / (name + ".db"))) as db:
            db.execute("CREATE TABLE " + schema)
            db.commit()
            with closing(sqlite3.connect(root / ("old-" + name + ".db"))) as old:
                db.backup(old)

    proc = subprocess.run([sys.executable, "-I", "-S", "-B", "-W", "error",
                           str(Path(__file__).resolve()), "issue", mode, cut],
                          cwd=root, text=True, stdout=subprocess.PIPE, timeout=15)
    assert proc.returncode == (0 if cut == "normal" else 17)
    seen = proc.stdout.strip()
    assert seen == ("2567" if cut in ("sent", "normal", "early") else "")
    cache = "cache.db" if view == "current" else "old-cache.db"
    record = {"both-old": "old-record.db", "missing": "missing.db"}.get(view, "record.db")
    again = recover(root / cache, root / record, mode)
    assert not (root / "missing.db").exists()
    if view == "missing":
        expected = "hold"
    elif cut in ("before", "pending", "early") or view == "both-old":
        expected = "3467"
    elif mode == "split" or view == "current":
        expected = "2567"
    else:
        expected = "hold"
    assert again == expected
    if seen and again != "hold" and seen != again:
        assert set("0123") - set(seen + again) == set("01")
    return (seen or "-") + "/" + again


def main():
    print(sys.version.split()[0], sqlite3.sqlite_version)
    print("cut view label-only split")
    cases = [(c, "old-cache") for c in ("before", "pending", "prepared", "cached", "sent", "early")]
    cases += [("normal", v) for v in ("current", "old-cache", "missing", "both-old")]
    for cut, view in cases:
        row = []
        for mode in ("label", "split"):
            with tempfile.TemporaryDirectory() as tmp:
                row.append(trial(Path(tmp), mode, cut, view))
        print(cut, view, *row)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 4 and sys.argv[1] == "issue":
        issue(*sys.argv[2:])
    else:
        raise SystemExit("Run without arguments.")
