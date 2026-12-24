"""The workflow writer fixtures agree with the rest of the spec (conformance.md, writer fixtures).

Each case in fixtures/workflow-writer/ has a writer.yml and no case.yml, so a core's runner never finds it; an
after.bpmn, and a before.bpmn unless it's a new workflow; and only Robinson's codes, at the levels
solution-model.md's table gives them. Every one of those codes is expected by some case. Nothing here runs a
writer: Robinson and the Workbench do."""

import os
import re
import unittest
import xml.etree.ElementTree as ET

from helpers import REPO_ROOT, SPEC_DIR, load_yaml

WRITER_FIXTURES = os.path.join(REPO_ROOT, "fixtures", "workflow-writer")
BPMN_NS = "http://www.omg.org/spec/BPMN/20100524/MODEL"
REF = re.compile(r"^workflow/[A-Za-z0-9][A-Za-z0-9_-]*\.[A-Za-z0-9][A-Za-z0-9_-]*$")


def robinsons_codes():
    """{code: {levels}} from the table in solution-model.md's "Writing a workflow"."""
    with open(os.path.join(SPEC_DIR, "solution-model.md"), encoding="utf-8") as f:
        text = f.read()
    section = text.split("### Writing a workflow", 1)[1].split("\n## ", 1)[0]
    rows = re.findall(r"^\| `([a-z-]+)` \| (error|warning|error or warning) \|", section, re.M)
    return {code: set(levels.split(" or ")) for code, levels in rows}


CODES = robinsons_codes()


def writer_cases():
    for name in sorted(os.listdir(WRITER_FIXTURES)) if os.path.isdir(WRITER_FIXTURES) else []:
        folder = os.path.join(WRITER_FIXTURES, name)
        if os.path.isdir(folder):
            yield name, folder


def read(folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return f.read()


class WorkflowWriterFixturesTest(unittest.TestCase):
    def test_there_are_cases_and_codes(self):
        self.assertGreaterEqual(len(list(writer_cases())), 15)
        self.assertGreaterEqual(len(CODES), 7, "no codes found in solution-model.md's table: the pattern is stale")

    def test_no_case_is_a_core_case(self):
        for dirpath, _dirs, names in os.walk(WRITER_FIXTURES):
            with self.subTest(dirpath):
                self.assertNotIn("case.yml", names)

    def test_each_case_is_well_formed(self):
        for name, folder in writer_cases():
            with self.subTest(name):
                case = load_yaml(os.path.join(folder, "writer.yml"))
                self.assertEqual(case["operation"], "check-write")
                self.assertTrue(case.get("description"))
                self.assertLessEqual(set(case), {"operation", "description", "input", "expect"})
                self.assertLessEqual(set(case.get("input", {})), {"lanes"})
                for lane in case.get("input", {}).get("lanes", []):
                    self.assertIsInstance(lane, str)
                self.assertIsInstance(case["expect"]["issues"], list)
                self.assertLessEqual(set(os.listdir(folder)), {"writer.yml", "before.bpmn", "after.bpmn"})
                after = read(folder, "after.bpmn")
                self.assertIsNotNone(after, f"{name} has no after.bpmn")
                self.assertNotEqual(read(folder, "before.bpmn"), after, "the change changes nothing")

    def test_each_issue_is_one_of_robinsons_codes_at_its_level(self):
        for name, folder in writer_cases():
            case = load_yaml(os.path.join(folder, "writer.yml"))
            for issue in case["expect"]["issues"]:
                with self.subTest(name, code=issue["code"]):
                    self.assertIn(issue["code"], CODES)
                    self.assertIn(issue["level"], CODES[issue["code"]])
                    self.assertLessEqual(set(issue), {"code", "level", "id", "rule", "refs"})
                    for ref in issue.get("refs", []):
                        self.assertRegex(ref, REF)
                    if issue["code"] == "lint":
                        self.assertTrue(issue.get("rule"), "a lint finding names its rule")

    def test_each_file_is_bpmn_unless_it_says_otherwise(self):
        for name, folder in writer_cases():
            case = load_yaml(os.path.join(folder, "writer.yml"))
            invalid = any(issue["code"] == "workflow-invalid" for issue in case["expect"]["issues"])
            for file in ("before.bpmn", "after.bpmn"):
                data = read(folder, file)
                if data is None or (invalid and file == "after.bpmn"):
                    continue
                with self.subTest(name, file=file):
                    root = ET.fromstring(data)
                    self.assertEqual(root.tag, f"{{{BPMN_NS}}}definitions")

    def test_every_code_and_level_is_expected_by_some_case(self):
        expected = {(issue["code"], issue["level"]) for _name, folder in writer_cases()
                    for issue in load_yaml(os.path.join(folder, "writer.yml"))["expect"]["issues"]}
        wanted = {(code, level) for code, levels in CODES.items() for level in levels}
        self.assertEqual(sorted(wanted - expected), [])


if __name__ == "__main__":
    unittest.main()
