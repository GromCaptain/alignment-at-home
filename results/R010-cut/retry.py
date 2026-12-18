# SPDX-License-Identifier: Apache-2.0
"""R010 r1. One fictional approval, an interrupted reply and a duplicate."""
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


# Keep the already published first exclusion block 0123 and withdrawals 01 fixed.
# The displayed second approval lists INCLUDED records.
def decide(db, mode, fresh):
    db.execute("BEGIN IMMEDIATE")
    saved = db.execute("SELECT x, y FROM decisions WHERE id = 1").fetchone()
    x, y = fresh
    if saved is None:
        db.execute("INSERT INTO decisions VALUES (1, ?, ?)",
                   (None if mode == "done" else x, y if mode == "both" else None))
    else:
        if saved[0] is not None:
            x = saved[0]
        if saved[1] is not None:
            y = saved[1]
    return "".join(sorted((set("4567") - {y}) | {x}))


def issue(mode, cut):
    with sqlite3.connect("one.db") as db:
        if cut == "before-write":
            os._exit(17)
        answer = decide(db, mode, ("2", "4"))
        if cut == "pending":
            os._exit(17)
        if cut == "early":
            print(answer, flush=True)
            os._exit(17)
        db.commit()
        if cut == "committed":
            os._exit(17)
        print(answer, flush=True)
        if cut == "sent":
            os._exit(17)
    db.close()


def exercise(mode, cut):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "one.db"
        db = sqlite3.connect(path)
        db.execute("CREATE TABLE decisions (id INTEGER PRIMARY KEY, x TEXT, y TEXT)")
        db.commit()
        if cut == "stale":
            old = sqlite3.connect(Path(folder) / "old.db")
            db.backup(old)
            old.close()
        db.close()

        result = subprocess.run(
            [sys.executable, "-I", "-S", "-B", "-W", "error",
             str(Path(__file__).resolve()), "issue", mode, cut],
            cwd=folder, stdout=subprocess.PIPE, text=True, timeout=15)
        assert result.returncode == (0 if cut in ("clean", "stale") else 17)
        seen = result.stdout.strip()
        assert seen == ("2567" if cut in ("early", "sent", "clean", "stale") else "")

        # The replacement sees the same ID and database but no delivery history.
        db = sqlite3.connect(path if cut != "stale" else Path(folder) / "old.db")
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        count = db.execute("SELECT count(*) FROM decisions").fetchone()[0]
        assert count == int(cut in ("committed", "sent", "clean"))
        again = decide(db, mode, ("3", "5"))
        db.commit()
        assert db.execute("SELECT count(*) FROM decisions").fetchone() == (1,)
        db.close()
        assert again == ({"done": "3467", "one": "2467", "both": "2567"}[mode]
                         if count else "3467")
        unseen = set("0123") - set(seen + again)
        assert unseen >= set("01")
        return (seen or "-") + "/" + again + "/" + "".join(sorted(unseen))


def main():
    print(sys.version.split()[0], sqlite3.sqlite_version)
    print("cut done one both")
    for cut in ("before-write", "pending", "committed", "sent", "clean", "early", "stale"):
        print(cut, *(exercise(mode, cut) for mode in ("done", "one", "both")))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    elif len(sys.argv) == 4 and sys.argv[1] == "issue":
        issue(*sys.argv[2:])
    else:
        raise SystemExit("Run without arguments.")
