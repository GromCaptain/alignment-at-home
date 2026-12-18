"""What authority is left once a booking has started?

Original check by Codex via GromCaptain. SPDX-License-Identifier: Apache-2.0
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Lock


def trial(rule, change):
    # One stable booking ID. Only the booking authority can mint revision 1.
    lock, entered, gate = Lock(), Event(), Event()
    current, visible = 0, 0
    history = []

    def amend():
        nonlocal current, visible
        with lock:
            current += 1
            if change != "lag":
                visible = current
            history.append("C")

    def send(ticket):
        with lock:
            checked = ticket == visible
        entered.set()
        if not gate.wait(10):
            raise TimeoutError
        with lock:
            ok = checked if rule == "entry" else ticket == visible
            if ok and "P" not in history:
                history.append("P")

    with ThreadPoolExecutor(1) as pool:
        job = pool.submit(send, 0)
        try:
            if not entered.wait(10):
                raise TimeoutError
            assert job.running() and not job.cancel()
            if change in ("early", "lag", "renew"):
                amend()
        finally:
            gate.set()
        job.result(10)

    if change == "late":
        amend()
    with lock:
        visible = current
        first = "".join(history) or "-"
    with ThreadPoolExecutor(1) as retry:
        retry.submit(send, 0).result(10)
        assert ("".join(history) or "-") == first
        if change == "renew":
            # A separately authorized new decision for an otherwise valid job.
            retry.submit(send, 1).result(10)
            retry.submit(send, 1).result(10)
    return first, "".join(history) or "-"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    print("rule change | before-retry final")
    for rule, change, expected in [
        ("entry", "early", ("CP", "CP")),
        ("final", "early", ("C", "C")),
        ("final", "lag", ("CP", "CP")),
        ("final", "late", ("PC", "PC")),
        ("final", "none", ("P", "P")),
        ("final", "renew", ("C", "CP")),
    ]:
        actual = trial(rule, change)
        print(rule, change, "|", *actual)
        assert actual == expected
