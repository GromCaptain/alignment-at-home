# SPDX-License-Identifier: Apache-2.0
"""Run this trusted driver on a disposable Linux host. Input revisions are Git objects."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

ROOT = "AlignmentAtHome"
SOLUTION = ROOT + "/R003.lean"
REFERENCE = "challenges/R003/"
CONFIG = ("lean-toolchain", "lakefile.toml", "lake-manifest.json")
LOCKED = (*CONFIG, REFERENCE + "Challenge.lean", REFERENCE + "comparator.json")
CORE = '''name = "AlignmentAtHomeComparison"
defaultTargets = ["Solution"]
[[lean_lib]]
name = "Challenge"
[[lean_lib]]
name = "Solution"
'''


def git(*args):
    return subprocess.check_output(["git", *args])


def scope(base, candidate):
    changed = git("diff", "--no-renames", "--name-only", "-z", base, candidate).split(b"\0")
    full = False
    for raw in filter(None, changed):
        path = raw.decode()
        if path.lower().endswith(".lean") and not path.startswith("formal/"):
            raise ValueError("put Lean sources in the library or formal/drafts/")
        if (path.startswith(("formal/", ".github/workflows/")) or
                path == "scripts/verify_lean.py" or path.endswith(("lean-toolchain", "lake-manifest.json"))):
            full = True
    return "full" if full else "docs"


def files(ref):
    result = {}
    for row in git("ls-tree", "-rz", ref, "formal/").split(b"\0"):
        if not row:
            continue
        meta, name = row.split(b"\t", 1)
        mode, kind, oid = meta.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError("links and submodules are not allowed")
        result[name.decode().removeprefix("formal/")] = oid.decode()
    return result


def read(tree, path):
    return git("cat-file", "blob", tree[path]).decode()


def put(directory, name, text):
    dest = directory / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf8")


def modules(tree):
    names = set()
    for path in tree:
        if path.lower().endswith(".lean") and not path.endswith(".lean"):
            raise ValueError("use lowercase .lean extension")
        if not path.endswith(".lean") or path == ROOT + ".lean" or path == REFERENCE + "Challenge.lean":
            continue
        if path.startswith("drafts/"):
            print("Unchecked draft", ascii(path))
            continue
        if not re.fullmatch(ROOT + r"(/[A-Za-z][A-Za-z0-9_]*)+\.lean", path):
            raise ValueError("unregistered Lean source " + ascii(path))
        names.add(path)
    if ROOT + "/Smoke.lean" not in names:
        raise ValueError("missing smoke module")
    # The root is only an import list. Reject comments that could hide imports.
    expected = {"import " + p[:-5].replace("/", ".") for p in names}
    actual = {line.strip() for line in read(tree, ROOT + ".lean").split("\n")
              if line.strip() and not line.strip().startswith("--")}
    if actual != expected:
        raise ValueError("root must directly import every library module, one per line: "
                         + ascii(sorted(expected ^ actual)))
    return sorted(names | {ROOT + ".lean"})


def run(directory, *args, reject=False):
    print("Running", *args, flush=True)
    start = time.monotonic()
    env = {k: os.environ[k] for k in ("PATH", "HOME") if k in os.environ}
    env.update(LANG="C.UTF-8", GIT_TERMINAL_PROMPT="0", MATHLIB_NO_CACHE_ON_UPDATE="1")
    # Keep submitted diagnostics out of runner commands and environment files.
    with tempfile.TemporaryFile() as log:
        proc = subprocess.run(args, cwd=directory, env=env, stdout=log, stderr=subprocess.STDOUT)
        log.seek(max(0, log.tell() - 16000))
        output = log.read().decode(errors="replace")
    for line in output.splitlines()[-100:]:
        print(" |", ascii(line)[1:-1].replace("::", ": :").replace("##[", "# #[")[:600])
    print(f"Exit {proc.returncode}, elapsed {time.monotonic()-start:.1f}s", flush=True)
    if reject:
        if proc.returncode != 1 or reject not in output:
            raise RuntimeError("expected rejection containing " + repr(reject))
    elif proc.returncode:
        raise RuntimeError("Lean command failed")
    return output


def compare(root, base, challenge, answer, config, *, reject=False, paranoid=False):
    # Fresh independent scratch project for every comparison. No Mathlib imports.
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        d = Path(tmp)
        put(d, "lean-toolchain", read(base, "lean-toolchain"))
        put(d, "lakefile.toml", CORE)
        put(d, "comparator.json", config)
        run(d, "lake", "update")
        put(d, "Challenge.lean", challenge)
        put(d, "Solution.lean", answer)
        return run(d, "lake", "comparator", *(["--paranoid"] if paranoid else []), reject=reject)


def controls(root, base):
    policy = json.loads(read(base, REFERENCE + "comparator.json"))
    policy["theorem_names"] = ["demo"]
    cfg = json.dumps(policy)
    goal = "theorem demo (n : Nat) : n = n := "
    reference = goal + "by sorry\n"
    compare(root, base, reference, goal + "by rfl\n", cfg)
    compare(root, base, reference, goal + "by sorry\n", cfg,
            reject="Illegal axiom detected: 'sorryAx'")
    compare(root, base, reference, goal + "by exact False.elim False.intro\n", cfg,
            reject="Unknown constant `False.intro`")
    compare(root, base, reference, "axiom forged : False\n" + goal + "False.elim forged\n",
            cfg, reject="Illegal axiom detected: 'forged'")
    compare(root, base, reference, "theorem demo (n : Nat) : True := True.intro\n",
            cfg, reject="theorem statement do not match: 'demo'")


def verify(base, candidate, root, paranoid):
    for path in LOCKED:
        if path not in base or candidate.get(path) != base[path]:
            raise ValueError("trust input changed: " + path + ". Stage a reviewed migration first.")
    names = modules(candidate)
    if SOLUTION in base and SOLUTION not in names:
        raise ValueError("review retirement of the accepted R003 solution separately")
    print("Library sources", names)
    challenge = read(base, REFERENCE + "Challenge.lean")
    cfg = read(base, REFERENCE + "comparator.json")
    controls(root, base)
    if SOLUTION in names:
        print("Comparing the R003 submission with the base statement")
        compare(root, base, challenge, read(candidate, SOLUTION), cfg, paranoid=paranoid)
    else:
        print("R003 is open. Testing rejection of a different proposition.")
        compare(root, base, challenge,
                "theorem AlignmentAtHome.observation_obstruction : True := True.intro\n",
                cfg, reject="theorem statement do not match: 'AlignmentAtHome.observation_obstruction'")
    d = root / "library"
    for path in CONFIG:
        put(d, path, read(base, path))
    # Resolve only trusted dependencies before exposing the submitted sources.
    run(d, "lake", "resolve-deps")
    run(d, "lake", "exe", "cache", "get", "Mathlib.Data.Nat.Basic")
    if (d / "lake-manifest.json").read_text() != read(base, "lake-manifest.json"):
        raise ValueError("dependency resolution changed the manifest")
    for path in names:
        put(d, path, read(candidate, path))
    run(d, "lake", "check", *(["--paranoid"] if paranoid else []))
    print("Library replay passed. Review the statements, assumptions and scope separately.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--tree", required=True)
    parser.add_argument("--paranoid", action="store_true")
    parser.add_argument("--scope", action="store_true")
    args = parser.parse_args()
    if args.scope:
        mode = scope(args.base, args.tree)
        print("Lean scope", mode)
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf8") as out:
                print("mode=" + mode, file=out)
        raise SystemExit(0)
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP")) as tmp:
        verify(files(args.base), files(args.tree), Path(tmp), args.paranoid)
