"""The writer fixtures agree with the rest of the spec (conformance.md, writer fixtures).

Each case in fixtures/model-writer/ has a writer.yml and no case.yml, so a core's runner never finds it; its
before/ and after/; and only Eero's codes, at the levels solution-model.md's table gives them. Every one of those
codes is expected by some case. Nothing here runs a writer: Eero and the Workbench do."""

import json
import os
import re
import unittest

from helpers import REPO_ROOT, SPEC_DIR, load_yaml

WRITER_FIXTURES = os.path.join(REPO_ROOT, "fixtures", "model-writer")
OPERATIONS = {"check-write", "ensure-uid"}
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
REF = re.compile(r"^(element|deployment)/[A-Za-z0-9][A-Za-z0-9_-]*(\.[A-Za-z0-9_][A-Za-z0-9_-]*)*$")


def eeros_codes():
    """{code: level} from the table in solution-model.md's "Writing the C4 model"."""
    with open(os.path.join(SPEC_DIR, "solution-model.md"), encoding="utf-8") as f:
        text = f.read()
    section = text.split("## Writing the C4 model", 1)[1].split("\n## ", 1)[0]
    return dict(re.findall(r"^\| `([a-z-]+)` \| (error|warning|info) \|", section, re.M))


CODES = eeros_codes()


def files_in(folder):
    """{path relative to the folder, with '/': bytes} for every file under it."""
    found = {}
    for dirpath, _dirs, names in os.walk(folder):
        for name in names:
            path = os.path.join(dirpath, name)
            with open(path, "rb") as f:
                found[os.path.relpath(path, folder).replace(os.sep, "/")] = f.read()
    return found


def writer_cases():
    for name in sorted(os.listdir(WRITER_FIXTURES)) if os.path.isdir(WRITER_FIXTURES) else []:
        folder = os.path.join(WRITER_FIXTURES, name)
        if os.path.isdir(folder):
            yield name, folder


class WriterFixturesTest(unittest.TestCase):
    def test_there_are_cases_and_codes(self):
        self.assertGreater(len(list(writer_cases())), 20)
        self.assertGreater(len(CODES), 10, "no codes found in solution-model.md's table: the pattern is stale")

    def test_no_case_is_a_core_case(self):
        for dirpath, _dirs, names in os.walk(WRITER_FIXTURES):
            with self.subTest(dirpath):
                self.assertNotIn("case.yml", names)

    def test_each_case_is_well_formed(self):
        for name, folder in writer_cases():
            with self.subTest(name):
                case = load_yaml(os.path.join(folder, "writer.yml"))
                self.assertIn(case["operation"], OPERATIONS)
                self.assertTrue(case.get("description"))
                self.assertIsInstance(case["expect"]["issues"], list)
                for sub in ("before", "after"):
                    self.assertTrue(os.path.isdir(os.path.join(folder, sub)), f"{name} has no {sub}/")
                self.assertTrue(any(p.endswith(".c4") for p in files_in(os.path.join(folder, "before"))))
                if case["operation"] == "check-write":
                    self.assertIn(case["as"], ("writer", "owner"))
                    self.assertNotEqual(files_in(os.path.join(folder, "before")),
                                        files_in(os.path.join(folder, "after")), "the change changes nothing")
                else:
                    refs = case["input"]["refs"]
                    self.assertTrue(refs)
                    for ref in refs:
                        self.assertRegex(ref, REF)
                    for uid in case["fixed"]["uids"]:
                        self.assertRegex(uid, UUID)

    def test_each_uid_edit_writes_only_its_uids_into_c4_files(self):
        for name, folder in writer_cases():
            case = load_yaml(os.path.join(folder, "writer.yml"))
            if case["operation"] != "ensure-uid":
                continue
            with self.subTest(name):
                before = files_in(os.path.join(folder, "before"))
                after = files_in(os.path.join(folder, "after"))
                self.assertEqual(sorted(before), sorted(after))
                changed = [p for p in before if before[p] != after[p]]
                for path in changed:
                    self.assertTrue(path.endswith(".c4"), path)
                written = b"".join(after[p] for p in changed).decode()
                for uid in case["fixed"]["uids"]:
                    self.assertIn(f"uid '{uid}'", written)
                    self.assertNotIn(uid, b"".join(before.values()).decode())
                if not changed:
                    self.assertEqual(case["fixed"]["uids"], [])

    def test_each_issue_is_one_of_eeros_codes_at_its_level(self):
        for name, folder in writer_cases():
            case = load_yaml(os.path.join(folder, "writer.yml"))
            for issue in case["expect"]["issues"]:
                with self.subTest(name, code=issue["code"]):
                    self.assertIn(issue["code"], CODES)
                    self.assertEqual(issue["level"], CODES[issue["code"]])
                    self.assertLessEqual(set(issue), {"code", "level", "node", "refs", "path"})

    def test_each_file_parses(self):
        for name, folder in writer_cases():
            for path, data in files_in(folder).items():
                with self.subTest(name, path=path):
                    if path.endswith(".json"):
                        json.loads(data)
                    elif path.endswith(".yml"):
                        load_yaml(os.path.join(folder, path))

    def test_every_code_is_expected_by_some_case(self):
        expected = {issue["code"] for _name, folder in writer_cases()
                    for issue in load_yaml(os.path.join(folder, "writer.yml"))["expect"]["issues"]}
        self.assertEqual(sorted(set(CODES) - expected), [])


if __name__ == "__main__":
    unittest.main()
