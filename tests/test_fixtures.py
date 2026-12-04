"""Every fixture's case.yml agrees with the rest of the spec: its codes, the definitions and schemes it names,
its inputs and its expected outputs. Pending outputs are reported, and so are codes no fixture expects yet."""

import json
import os
import re
import unittest

from helpers import REPO_ROOT, evaluate, files_under, front_matter, load_register, load_yaml, schema_validator

FIXTURES = os.path.join(REPO_ROOT, "fixtures")
ISSUES = load_yaml(os.path.join(REPO_ROOT, "issues.yml"))["issues"]

# Operations that work on a repository, so their input names one, repo/ by default.
REPO_OPERATIONS = {"create", "update", "transition", "link", "unlink", "migrate", "copy", "check",
                   "allocate-id", "resolve", "graph"}
# Input keys that name a file, relative to the case's directory.
FILE_INPUTS = ("definition", "scheme", "project-file", "request")


def all_cases():
    """(the case's directory, relative to fixtures/; the case's directory; its case.yml loaded)."""
    for path in files_under(FIXTURES, "case.yml"):
        if os.path.basename(path) == "case.yml":
            folder = os.path.dirname(path)
            yield os.path.relpath(folder, FIXTURES), folder, load_yaml(path)


def parses(path):
    """Read a file as its extension says, so a file that doesn't parse raises."""
    if path.endswith(".json"):
        with open(path, encoding="utf-8") as f:
            json.load(f)
    elif path.endswith((".yml", ".yaml")):
        load_yaml(path)
    elif path.endswith(".md"):
        with open(path, encoding="utf-8") as f:
            starts_with_front_matter = f.read(4) == "---\n"
        if starts_with_front_matter:
            front_matter(path)


class EveryCaseTest(unittest.TestCase):
    def test_each_issue_is_a_known_code_at_its_level(self):
        for name, _folder, case in all_cases():
            for issue in case["expect"]["issues"]:
                with self.subTest(name, code=issue["code"]):
                    self.assertIn(issue["code"], ISSUES)
                    self.assertEqual(issue["level"], ISSUES[issue["code"]]["level"])

    def test_each_scheme_a_case_names_exists(self):
        for name, folder, case in all_cases():
            for versioned in case.get("schemes", []):
                scheme, version = versioned.split("@")
                with self.subTest(name, scheme=versioned):
                    self.assertTrue(any(os.path.isfile(os.path.join(root, scheme, f"{version}.yml"))
                                        for root in (os.path.join(folder, "schemes"),
                                                     os.path.join(REPO_ROOT, "schemes"))))

    def test_each_input_exists(self):
        for name, folder, case in all_cases():
            given = case.get("input", {})
            with self.subTest(name):
                for key in FILE_INPUTS:
                    if key in given:
                        self.assertTrue(os.path.isfile(os.path.join(folder, given[key])), key)
                if case["operation"] in REPO_OPERATIONS or "repo" in given:
                    repo = os.path.join(folder, given.get("repo", "repo"))
                    self.assertTrue(os.path.isdir(repo), "the repository")
                    if "file" in given:
                        self.assertTrue(os.path.isfile(os.path.join(repo, given["file"])), "file")
                if "destination" in given:
                    self.assertTrue(os.path.isdir(os.path.join(folder, given["destination"])), "destination")

    def test_each_expected_output_parses(self):
        graph_schema = schema_validator("graph.schema.json")
        for name, folder, case in all_cases():
            expect = case["expect"]
            with self.subTest(name):
                if "files" in expect:
                    files = os.path.join(folder, expect["files"])
                    self.assertTrue(os.path.isdir(files))
                    for dirpath, _dirs, filenames in os.walk(files):
                        for filename in filenames:
                            parses(os.path.join(dirpath, filename))
                if "graph" in expect:
                    with open(os.path.join(folder, expect["graph"]), encoding="utf-8") as f:
                        self.assertTrue(graph_schema.is_valid(json.load(f)))

    def test_pending_outputs_are_reported(self):
        """Each case whose output waits on the reference implementation shows as skipped. The release needs none."""
        for name, _folder, case in all_cases():
            if case["expect"].get("pending"):
                with self.subTest(name):
                    self.skipTest("pending: the expected output waits on the reference implementation (RAT-263)")



class AnswersTest(unittest.TestCase):
    """The values the fixtures expect, worked out again from the rules on the pages."""

    def test_each_derive_value(self):
        for name, folder, case in all_cases():
            if case["operation"] == "derive":
                with self.subTest(name):
                    today = case.get("fixed", {}).get("today")
                    self.assertEqual(evaluate(case["input"]["method"], case["input"]["values"], today),
                                     case["expect"]["value"])

    def test_each_derive_case_from_a_scheme_uses_its_method(self):
        for name, folder, case in all_cases():
            if case["operation"] == "derive" and case.get("schemes"):
                scheme, version = case["schemes"][0].split("@")
                with self.subTest(name):
                    library = load_yaml(os.path.join(REPO_ROOT, "schemes", scheme, f"{version}.yml"))
                    self.assertEqual(case["input"]["method"], library["output"]["method"])

    def test_each_allocated_id(self):
        """identity.md's algorithm: max(counter, highest matching filename in the code's folder) + 1."""
        register = load_register()
        configs = {"needs": ".needs.yml", "chesterton": ".chesterton.yml", "whiskey-tango": ".risks.yml",
                   "cerberus": ".cerberus.yml", "sullivan": ".sullivan.yml"}
        for name, folder, case in all_cases():
            if case["operation"] != "allocate-id":
                continue
            kind, code = case["input"]["kind"], case["input"]["code"]
            directory, entry = next((n, d) for n, d in register["directories"].items() if kind in d["kinds"])
            repo = os.path.join(folder, case["input"].get("repo", "repo"))
            path = os.path.join(repo, directory, entry["kinds"][kind]["subdirectory"],
                                entry["kinds"][kind].get("folders", {}).get(code, ""))
            counter = load_yaml(os.path.join(repo, configs[entry["owner"]]))["id-counters"].get(code, 0)
            with self.subTest(name):
                if os.path.exists(path) and not os.path.isdir(path):
                    self.assertIsNone(case["expect"]["value"])
                    self.assertEqual([i["code"] for i in case["expect"]["issues"]], ["not-a-folder"])
                    continue
                pattern = re.compile(rf"^{re.escape(code)}-(\d+)(-|\.md$)")
                on_disk = max([int(m.group(1)) for f in (os.listdir(path) if os.path.isdir(path) else [])
                               if (m := pattern.match(f))], default=0)
                self.assertEqual(case["expect"]["value"], f"{code}-{max(counter, on_disk) + 1:04d}")
                self.assertEqual([i["code"] for i in case["expect"]["issues"]],
                                 ["counter-behind"] if on_disk > counter else [])
                if "files" in case["expect"]:
                    saved = load_yaml(os.path.join(folder, case["expect"]["files"], configs[entry["owner"]]))
                    self.assertEqual(saved["id-counters"][code], max(counter, on_disk) + 1)

class CoverageTest(unittest.TestCase):
    def test_every_issue_code_is_expected_by_some_fixture(self):
        """Reported, not failing, until the fixtures are complete (RAT-255)."""
        expected = {issue["code"] for _name, _folder, case in all_cases() for issue in case["expect"]["issues"]}
        missing = sorted(set(ISSUES) - expected)
        if missing:
            self.skipTest(f"{len(missing)} of {len(ISSUES)} codes not yet expected by a fixture: {', '.join(missing)}")


if __name__ == "__main__":
    unittest.main()
