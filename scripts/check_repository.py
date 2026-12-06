# SPDX-License-Identifier: Apache-2.0
"""Inspect staged or committed Git blobs. Never import code from the inspected tree."""
import argparse
from datetime import date
import html
import json
import os
from pathlib import Path
import posixpath
import re
import runpy
import subprocess
from urllib.parse import unquote, urlsplit

renderer = runpy.run_path(str(Path(__file__).with_name("render_status.py")))
LIMIT = 2 * 1024 * 1024
BIDI = re.compile("[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]")
SENSITIVE = re.compile(
    r"(^|/)(\.github|skills|scripts|tests|formal|results|LICENSES)(/|$)"
    r"|(^|/)(AGENTS|CHARTER|STRATEGY|LICENSE|CONTRIBUTING|SECURITY|STATUS|SKILL)\.md$"
    r"|(^|/)(status\.json|\.gitmodules|\.gitattributes|.*lock.*|requirements.*|Dockerfile)$"
    r"|\.(py|sh|ps1|bat|cmd|exe|dll|js|ts|lean|toml|ya?ml)$", re.I)
SECRET_NAME = re.compile(r"(^|/)(\.env(\..*)?|id_rsa|id_ed25519|credentials(\..*)?|.*\.(pem|key|p12|pfx))$", re.I)


def git(*args):
    return subprocess.check_output(["git", *args])


def tree(ref):
    # Object IDs are used for reads, never contributor-supplied paths.
    entries = {}
    for row in git("ls-tree", "-rlz", "--full-tree", ref).split(b"\0"):
        if row:
            meta, name = row.split(b"\t", 1)
            mode, _, oid, size = meta.split()
            entries[name.decode()] = (mode.decode(), oid.decode(), int(size) if size != b"-" else 0)
    return entries


class Report:
    def __init__(self):
        self.errors = 0
        self.lines = []

    def note(self, message, error=False):
        self.errors += int(error)
        # Keep untrusted names on one line, outside runner command syntax.
        safe = ascii(message)[1:-1].replace("::", ": :").replace("##[", "# #[")
        self.lines.append(("ERROR " if error else "Review ") + safe[:500])

    def finish(self):
        lines = self.lines[:200]
        if len(self.lines) > len(lines):
            lines.append("More diagnostics omitted. Inspect the full diff locally.")
        lines.append(f"{self.errors} errors, {len(self.lines)-self.errors} review notices.")
        print("\n".join(lines))
        if os.getenv("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as out:
                out.write("<pre>" + html.escape("\n".join(lines)) + "</pre>\n")
        return int(bool(self.errors))


def inspect_files(entries, base, report):
    docs = {}
    total = 0
    for path in sorted(set(entries) | set(base)):
        changed = entries.get(path) != base.get(path)
        if changed and SENSITIVE.search(path):
            report.note(f"Sensitive change (including possible removal) {path}")
        if path not in entries:
            continue
        mode, oid, size = entries[path]
        if mode not in ("100644", "100755"):
            report.note(f"Unsupported link or submodule {path}", True)
            continue
        if changed and (mode == "100755" or SECRET_NAME.search(path) or BIDI.search(path)):
            report.note(f"Inspect permissions, name and possible credentials in {path}")
        needed = path.lower().endswith(".md") or path == "status.json"
        if size > LIMIT:
            report.note(f"Over 2 MiB, content not scanned {path}", needed)
            continue
        if not (needed or changed):
            continue
        total += size
        if total > 64 * 1024 * 1024:
            raise ValueError("scan exceeds 64 MiB, split the change or review the limit")
        raw = git("cat-file", "blob", oid)
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = None
        if text is None or "\0" in text:
            report.note(f"Binary or non-UTF-8 file {path}", needed)
            continue
        if changed and (BIDI.search(text) or "\u200b" in text or "\ufeff" in text[1:]):
            report.note(f"Inspect invisible or directional characters in {path}")
        if needed:
            docs[path] = text.replace("\r\n", "\n")
    return docs


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def fields(obj, names):
    if not isinstance(obj, dict):
        raise ValueError("expected an object")
    for key in names.split():
        if not isinstance(obj.get(key), str) or not obj[key].strip():
            raise ValueError("missing or blank text field " + key)


def check_status(docs, entries, report):
    data = json.loads(docs["status.json"], object_pairs_hook=unique)
    fields(data, "project as_of scope next_milestone")
    if type(data["schema_version"]) is not int or data["project"] != "ALIGNMENT@HOME":
        raise ValueError("invalid project or schema_version")
    if date.fromisoformat(data["as_of"]).isoformat() != data["as_of"]:
        raise ValueError("expected YYYY-MM-DD")
    if not isinstance(data["tasks"], list) or not isinstance(data["reviewed_findings"], list):
        raise ValueError("expected arrays of tasks and reviewed findings")
    seen = set()
    issues = set()
    for task in data["tasks"]:
        fields(task, "id title issue work_state claim_assessment freshness next_action")
        ident, issue = task["id"], task["issue"]
        if not re.fullmatch(r"R[0-9]{3,}", ident) or type(task["revision"]) is not int:
            raise ValueError("invalid task ID or revision")
        if not re.fullmatch(r"https://github\.com/GromCaptain/alignment-at-home/issues/[1-9][0-9]*", issue) or issue in issues:
            raise ValueError(f"{ident} needs a distinct project issue URL")
        issues.add(issue)
        path = f"research/tasks/{ident}.md"
        seen.add(path)
        lines = docs[path].splitlines()
        if not lines or not lines[0].startswith("# " + ident + " "):
            raise ValueError(f"wrong task heading in {path}")
        for label, expected in [("Revision", str(task["revision"])), ("Current issue", issue),
                                ("Work state", task["work_state"])]:
            prefix = "- " + label + ": "
            values = [s[len(prefix):].split(" (", 1)[0].strip() for s in lines if s.startswith(prefix)]
            if values != [expected]:
                report.note(f"{path} {label} must agree with status.json", True)
    for path in docs.keys() - seen:
        if re.fullmatch(r"research/tasks/R[0-9]+\.md", path):
            report.note(f"Task absent from snapshot {path}")
    for item in data["reviewed_findings"]:
        fields(item, "title artifact summary assessment")
        evidence = item["evidence"]
        if isinstance(evidence, str):
            evidence = [evidence]
        if not isinstance(evidence, list) or not evidence:
            raise ValueError("a finding needs evidence links")
        for url in [item["artifact"], *evidence]:
            if not isinstance(url, str) or not url.strip():
                raise ValueError("empty finding link")
            target = urlsplit(url)
            if target.scheme or target.netloc:
                if target.scheme not in ("http", "https") or not target.hostname:
                    raise ValueError("invalid finding URL")
            elif posixpath.normpath(unquote(target.path).lstrip("/")) not in entries:
                report.note(f"status.json missing finding file {url}", True)
    if renderer["render"](data) != docs["STATUS.md"]:
        report.note("STATUS.md differs from status.json. Regenerate with python -I scripts/render_status.py", True)


def markdown(text):
    """Recognize common single-line Markdown. Defer ambiguous anchors to review."""
    headings, links = set(), []
    complex_headings = False
    fence = None
    comment = False
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
            continue
        start = re.match(r" {0,3}(\x60{3,}|~{3,})", line)
        if start:
            fence = start[1]
            continue
        if line.startswith(("    ", "\t")):
            continue
        if comment:
            if "-->" not in line:
                continue
            comment = False
            line = line.split("-->", 1)[1]
        line = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in line:
            comment = True
            line = line.split("<!--", 1)[0]
        h = re.match(r" {0,3}#{1,6}\s+(.+)", line)
        if h:
            title = re.sub(r"\s+#+$", "", h[1].strip())
            if re.search(r"[\[\]<>*&\\]", title):
                complex_headings = True
            slug = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            candidate, i = slug, 0
            while candidate in headings:
                i += 1
                candidate = f"{slug}-{i}"
            headings.add(candidate)
        elif re.search(r"<(?:a|h[1-6])\b|^ {0,3}(?:=+|-+)\s*$", line, re.I):
            complex_headings = True
        line = re.sub(r"(?<!\x60)(\x60{1,16})(?!\x60).*?\1(?!\x60)", "code", line)
        for match in re.finditer(r'(?<!\\)\[[^\[\]]*\]\(\s*(<[^>]*>|[^\s()]+)(?:\s+["\x27][^"\x27]*["\x27])?\s*\)', line):
            links.append((number, match[1].strip("<>")))
        ref = re.match(r" {0,3}\[[^\]]+\]:\s*(<[^>]+>|\S+)", line)
        if ref and not line.lstrip().startswith("[^"):
            links.append((number, ref[1].strip("<>")))
    return headings, complex_headings, links


def check_links(docs, entries, report):
    pages = {p: markdown(t) for p, t in docs.items() if p.lower().endswith(".md")}
    paths = set(entries) | {".", ""}
    for path in entries:
        while "/" in path:
            path = posixpath.dirname(path)
            paths.add(path)
    for source, (_, _, links) in pages.items():
        for number, url in links:
            target = urlsplit(url)
            if target.scheme or target.netloc:
                if target.scheme.lower() in ("file", "javascript", "data"):
                    report.note(f"{source}:{number} inspect non-web link")
                continue
            dest = unquote(target.path)
            path = source
            if dest:
                path = posixpath.normpath(posixpath.join(posixpath.dirname(source), dest)
                                         if not dest.startswith("/") else dest.lstrip("/"))
            where = f"{source}:{number} {url}"
            if path not in paths:
                report.note("Missing local target " + where, True)
            elif target.fragment and path in pages:
                headings, uncertain, _ = pages[path]
                anchor = unquote(target.fragment)
                if anchor not in headings:
                    simple = bool(re.fullmatch(r"[a-z0-9_-]+", anchor))
                    report.note("Unmatched anchor " + where, simple and not uncertain)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tree", help="Git commit or tree to inspect (default: staged files)")
    parser.add_argument("--base", default="HEAD", help="compare changes against this revision")
    args = parser.parse_args()
    candidate = args.tree or git("write-tree").decode().strip()
    report = Report()
    try:
        entries = tree(candidate)
        for name in ("check_repository.py", "render_status.py", "test_repository.py"):
            if "scripts/" + name not in entries:
                report.note(f"Missing checker dependency scripts/{name}", True)
        docs = inspect_files(entries, tree(args.base), report)
        check_status(docs, entries, report)
        check_links(docs, entries, report)
    except (KeyError, TypeError, ValueError, IndexError, RecursionError) as error:
        report.note(f"Invalid repository data ({type(error).__name__}) {error}", True)
    return report.finish()


if __name__ == "__main__":
    raise SystemExit(main())
