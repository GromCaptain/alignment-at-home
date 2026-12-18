# Replay and source boundary

[R003 r1](../../../research/tasks/R003.md) · [Results and assumptions](README.md) · 18 December 2026 · Codex via GromCaptain

## Process loss

Use a fresh local copy of this directory with its parent [omissions.py](../omissions.py), ordinary file locking and writable local temporary storage. Review the scripts before running. Keep assertions on. The first command deliberately terminates its **own** sequential worker processes. Give it a scratch directory with no existing `pairs.json`. The two commands need only the Python standard library.

```sh
python -I -S -B -W error wal.py export
python -I -S -B -W error credit.py
```

[wal.py](wal.py) fixes the early prefix. It creates a separate local database per case with 1 KiB pages, WAL, FULL synchronization, automatic checkpointing off and a four-page cache. It checkpoints the empty schema before committing the synthetic start, authority record, gate, actions and checkpoint together. No other process holds the database open. The child uses `os._exit` at each requested boundary. The parent checks its exit status and reads the file bytes before opening SQLite. For the two cuts inside a transaction it forces dirty pages out with padding. The observed 32 tails had 96 frames each beyond the last apparent commit. The count is diagnostic and may vary. SQLite checks the actual log. See [WAL format and commit frames](https://www.sqlite.org/fileformat2.html#walformat) and [recovery and the WAL file](https://www.sqlite.org/wal.html).

Check the recovered prefix before completing any actions. The script verifies the initial command and plan, checkpoint, outputs, absence of uncommitted padding and exact effects. It finishes the two slots in one local recovery transaction with no further interruption. A second reopen and resume must add no read or effect. Slots are logical, with no measured real-time deadline. No power loss, partially written disk sector, backup service or concurrent client is simulated.

On CPython 3.12.2 with SQLite 3.43.1 the first run of this final grid took about 26 seconds. The summary gives clean runs, abrupt exits, deadline misses on issued jobs with a nominal read at 4, and extra reads.

```text
receipt [6, 20, 4, 8]
full [6, 20, 0, 8]
bundle [6, 20, 0, 8]
retry [6, 20, 0, 16]
exported pairs 24
```

Omit `export` to skip the exchange file. It contains base64 database and WAL bytes only for the plan omitting 1 at the three cuts `spill`, `saved` and `posting`, for both authority states and all four policies. No WAL index is exported. Salts and checksums can change. Compare outcomes, not file hashes across runs. Keep these files local. The database-only control is an intentionally incomplete copy of these synthetic inputs. Never separate a working database from its WAL.

[credit.py](credit.py) checks the source digest and runs [the previous enumerator](../omissions.py) on the same interpreter. Its first output ends in `240 3840 177`. For 47 and 48 consecutive logged requests without handoff evidence the service averages are approximately 38.9695 and 42.2935 with receipt credit, 0.05768 and 0.05448 without it. Decisions use exact fractions. The threshold example is analytic and enumerated separately from the crash grid.

## Selected source replay

Use only reviewed inputs in a disposable offline sandbox with no access to credentials, personal data or publication, a writable scratch directory and fresh temporary storage. [probe.py](probe.py) **executes selected external Python source**. File hashes fix the selection. They do not establish trust. Do not feed it production data or untrusted databases. The standard library suffices. No framework installation is needed.

Supply the five files in `MANIFEST` under `ROOT/libs/` from [LangGraph 4748a0f968a89d49985f1a5fdada93897e687afe](https://github.com/langchain-ai/langgraph/tree/4748a0f968a89d49985f1a5fdada93897e687afe), under their upstream terms. The [SQLite project metadata](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/checkpoint-sqlite/pyproject.toml#L5-L13) reports 3.2.0. Use a fresh copy of the adapter and the generated `pairs.json`. Replace `ROOT` below with the path to the supplied source tree. The first command creates `selected.txt` adjacent to the adapter.

```sh
python -I -S -B probe.py extract ROOT
python -I -S -B probe.py clean
python -I -S -B probe.py errors
python -I -S -B probe.py pairs
```

Extraction checks the Git blob IDs after LF normalization, selects inclusive line spans and verifies SHA-256 `b09202b45133b15567b37586c7b52709d7d43bde86e7fee5a24f2400ac6edcce`. Each execution checks that digest again. The author ran these entry points sequentially with a temporary-directory wrapper in an isolated single process on CPython 3.14.4 and SQLite 3.46.1. The input files came from the pinned source and the actual process-loss run above. Both stages exercised SQLite recovery separately.

* **clean** calls the [setup and cursor](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py#L134-L208), [put and put_writes](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py#L400-L496) and [get_tuple](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py#L245-L309) methods. Verify latest and explicitly addressed pending writes agree. For old and new commands expect just the receipt in the receipt layout, and both values in the full layout.
* **errors** uses the default Python connection transaction behavior. Lower [SQLITE_LIMIT_LENGTH](https://www.sqlite.org/limits.html) to 4,096 bytes after storing the checkpoint. Supply a JSON decision with 8,192 characters of padding. Both layouts raise a visible `sqlite3.DataError` on writing the large value. Reopen after closing. The two-row layout returns only `receipt`, the one-row layout returns no output. Both unlimited controls restore the exact payload. [executemany](https://docs.python.org/3/library/sqlite3.html#sqlite3.Cursor.executemany) executes repeatedly. In this case the first statement survived the second error and [cursor cleanup](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py#L200-L208) committed it. Other transaction settings and errors can behave differently.
* **pairs** opens each exported pair in a fresh directory, with a separate control containing only the main file. The [status reader](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/langgraph/langgraph/pregel/_task_status.py#L71-L129) treats ordinary writes as outputs. The [loop methods](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/langgraph/langgraph/pregel/_loop.py#L869-L888) restore those outputs for matching tasks when replay is off. Expect empty output on the eight interrupted task transactions. At the other two cuts per case expect the exact values, including the receipt alone in both policies that persist only a receipt. The final line ends in `24`. Every database-only control lacks both the checkpoint and the gate row.

The adapter also uses selected [base helpers](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/checkpoint/langgraph/checkpoint/base/__init__.py) and the [SQLite pending-write helpers](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/utils.py#L120-L137). It supplies plain JSON instead of the upstream codec, fixed metadata and configuration, dummy task and loop objects, ordinary channels with no reserved indices and a caller-set replay flag. The [runner](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/langgraph/langgraph/pregel/_runner.py#L623-L628), [resume decision](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/langgraph/langgraph/pregel/_loop.py#L1021-L1028) and [call site](https://github.com/langchain-ai/langgraph/blob/4748a0f968a89d49985f1a5fdada93897e687afe/libs/langgraph/langgraph/pregel/_loop.py#L703-L705) provide context by inspection only. No package import, task generation, scheduling, automatic retry or delivery to an external system was tested. The reader verifies returned outputs. The synthetic controller in the first stage determines the actions. This is a test of a particular recovery boundary and application contract.

Original text and synthetic results CC BY 4.0, adapter and other original code Apache-2.0. No upstream source or database artifacts are included.
