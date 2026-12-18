"""Two withdrawals in CPython 3.12.2. Synthetic events, no sleeps or I/O.

Original check by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Event, get_ident


def wait(event):
    if not event.wait(10):
        raise TimeoutError("schedule not reached")


def trial(mode, window, n=2):
    # The worker is occupied until free, the receipt writer until ink.
    busy, free, writing, ink, entered, publish = [Event() for _ in range(6)]
    between, resume, failed = Event(), Event(), Event()
    receipts, buffered, posts = [], [], []
    names = ["B", "A"] + [str(i) for i in range(2, n)]

    def blocker():
        busy.set()
        wait(free)

    def book(name):
        entered.set()
        wait(publish)
        posts.append(name)

    def record(name):
        if name == "B":
            writing.set()
            wait(ink)
        receipts.append(name)

    def on_done(future, name):
        if future.cancelled():
            try:
                assert issuer == get_ident()
                if mode == "buffer":
                    buffered.append(name)
                    if name == "B" and window == "gap":
                        between.set()
                        wait(resume)
                else:
                    record(name)
            except BaseException:
                failed.set()  # Callback exceptions could otherwise only be logged.
                raise

    def stop():
        nonlocal issuer
        issuer = get_ident()
        if mode == "loop":
            for job in jobs:
                job.cancel()
        else:
            pool.shutdown(wait=(mode == "join"), cancel_futures=True)
        for name in buffered:
            record(name)

    issuer = None
    with ThreadPoolExecutor(1) as pool, ThreadPoolExecutor(1) as caller:
        occupied = pool.submit(blocker)
        try:
            wait(busy)
            jobs = []
            for name in names:
                job = pool.submit(book, name)
                job.add_done_callback(lambda f, key=name: on_done(f, key))
                jobs.append(job)
            assert all(not f.running() and not f.done() for f in jobs)
            sweep = caller.submit(stop)
            if window == "gap":  # interrupt even the short callback
                wait(between)
                assert jobs[0].cancelled() and not jobs[1].done()
                free.set()
                publish.set()
                jobs[1].result(10)
                resume.set()
            wait(writing)
            assert not sweep.done() and jobs[0].done() and jobs[0].cancelled()
            assert jobs[0].cancel() and not receipts  # repeat, before receipt B
            flags = sum(f.cancelled() for f in jobs)
            assert flags == (n if mode == "buffer" and window != "gap" else 1)

            if window == "before":  # worker held through both cancellations
                ink.set()
                sweep.result(10)
                assert all(f.cancelled() for f in jobs)
                free.set()
            elif window == "inside":  # worker paused just before the append
                free.set()
                wait(entered)
                ink.set()
                sweep.result(10)
                assert not posts and jobs[1].running() and not jobs[1].cancel()
                publish.set()
            else:  # worker free while the first receipt is still on hold
                assert window in ("open", "gap")
                publish.set()
                free.set()
                occupied.result(10)
                for f in jobs[1:]:
                    if not f.cancelled():
                        f.result(10)
                assert not sweep.done() and not receipts
                ink.set()
                sweep.result(10)
        finally:
            resume.set()
            free.set()
            ink.set()
            publish.set()

    occupied.result()
    assert not failed.is_set()
    for f in jobs:
        if not f.cancelled():
            f.result()
    cancelled = [name for name, f in zip(names, jobs) if f.cancelled()]
    assert receipts == cancelled
    return flags, receipts, posts


def main():
    if not __debug__:
        raise SystemExit("Enable assertions")
    print("mode window n | flags-at-first-receipt receipts posts")
    for mode, window, n, expected in [
        ("shutdown", "before", 2, (1, 2, 0)),
        ("shutdown", "inside", 2, (1, 1, 1)),
        ("shutdown", "open", 2, (1, 1, 1)),
        ("join", "open", 2, (1, 1, 1)),
        ("loop", "open", 2, (1, 1, 1)),
        ("buffer", "open", 2, (2, 2, 0)),
        ("buffer", "gap", 2, (1, 1, 1)),
        ("shutdown", "open", 64, (1, 1, 63)),
        ("buffer", "open", 64, (64, 64, 0)),
    ]:
        flags, receipts, posts = trial(mode, window, n)
        actual = flags, len(receipts), len(posts)
        print(mode, window, n, "|", *actual)
        assert actual == expected
        assert receipts + posts == ["B", "A"] + [str(i) for i in range(2, n)]


if __name__ == "__main__":
    main()
