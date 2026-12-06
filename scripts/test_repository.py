# SPDX-License-Identifier: Apache-2.0
"""Regression tests for the trusted checker. No network or project dependencies."""
import copy
import json
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

check = runpy.run_path(str(Path(__file__).with_name("check_repository.py")))
Report = check["Report"]


class Checks(unittest.TestCase):
    def setUp(self):
        self.task = dict(id="R001", title="Example", revision=1, work_state="ready",
                         claim_assessment="unreviewed", freshness="current", next_action="Check",
                         issue="https://github.com/GromCaptain/alignment-at-home/issues/1")
        self.data = dict(schema_version=1, project="ALIGNMENT@HOME", as_of="2026-12-06",
                         scope="Example", next_milestone="Review", tasks=[self.task], reviewed_findings=[])
        self.docs = {"research/tasks/R001.md": "# R001 Example\n- Revision: 1\n- Work state: ready (open)\n- Current issue: " + self.task["issue"],
                     "STATUS.md": check["renderer"]["render"](self.data)}

    def valid(self, data=None, docs=None):
        files = dict(self.docs if docs is None else docs)
        files["status.json"] = json.dumps(data or self.data)
        report = Report()
        try:
            check["check_status"](files, files, report)
        except (KeyError, ValueError, TypeError):
            return False
        return not report.errors

    def test_snapshot(self):
        self.assertTrue(self.valid())
        self.assertFalse(self.valid(docs={**self.docs, "STATUS.md": "stale"}))
        self.assertFalse(self.valid(docs={"STATUS.md": self.docs["STATUS.md"]}))
        for key, value in [("revision", True), ("work_state", "unknown"), ("title", " "),
                           ("issue", "invalid"), ("id", "../x"), ("claim_assessment", "proven")]:
            with self.subTest(key=key):
                self.assertFalse(self.valid(dict(self.data, tasks=[dict(self.task, **{key: value})])))
        self.assertFalse(self.valid(dict(self.data, tasks=[self.task, self.task])))
        self.assertFalse(self.valid(dict(self.data, as_of="2026-02-30")))
        with self.assertRaises(ValueError):
            json.loads('{"id":1,"id":2}', object_pairs_hook=check["unique"])

    def test_finding(self):
        data = copy.deepcopy(self.data)
        finding = dict(title="Result", artifact="research/tasks/R001.md", summary="Bounded",
                       assessment="supported_in_scope", evidence=["https://example.org/paper"])
        data["reviewed_findings"].append(finding)
        self.docs["STATUS.md"] = check["renderer"]["render"](data)
        self.assertTrue(self.valid(data))
        finding["evidence"] = ["missing.md"]
        self.assertFalse(self.valid(data))
        finding["evidence"] = []
        self.assertFalse(self.valid(data))

    def test_links(self):
        for text, expected in [
            ("[ok](../Page.md#same-1) ![img](/img%20one.png)", 0),
            ("[x](../page.md)", 1), ("[x](../Page.md#absent)", 1),
            ("[x]: ../missing", 1), ("[x](../../outside)", 1),
            ("[x](https://example.org) [dir](../sub/)", 0),
            ("\x60[x](missing)\x60\n~~~py\n[x](missing)\n~~~\n<!-- [x](missing) -->", 0),
        ]:
            with self.subTest(text=text):
                docs = {"Page.md": "# Same\n## Same", "sub/a.md": text}
                report = Report()
                check["check_links"](docs, [*docs, "img one.png"], report)
                self.assertEqual(report.errors, expected, report.lines)

    def test_special_files_and_safe_output(self):
        entries = {"link": ("120000", "a", 1), "module": ("160000", "b", 0),
                   "run": ("100755", "c", 1), "x\n::error::": ("100644", "d", 1),
                   ".env": ("100644", "e", 1), "a.bin": ("100644", "f", 1)}
        report = Report()
        with patch("subprocess.check_output", return_value=b"\0") as read:
            check["inspect_files"](entries, {"CHARTER.md": ("100644", "g", 1)}, report)
        self.assertEqual(read.call_count, 4)
        self.assertEqual(report.errors, 2)
        self.assertIn("CHARTER.md", str(report.lines))
        self.assertNotIn("::", str(report.lines))
        self.assertFalse(any("\n" in line for line in report.lines))

    def test_unicode_and_size(self):
        report = Report()
        with patch("subprocess.check_output", return_value="∀ x → y\u202e".encode()):
            check["inspect_files"]({"x.lean": ("100644", "a", 9),
                                    "big.bin": ("100644", "b", 3000000)}, {}, report)
        self.assertEqual(report.errors, 0)
        self.assertIn("directional", str(report.lines))
        self.assertIn("2 MiB", str(report.lines))


if __name__ == "__main__":
    unittest.main()
