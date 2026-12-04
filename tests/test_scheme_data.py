"""The scheme meta-schema, the schemes/ fixtures, the library in schemes/, and .schemes.yml's schema."""

import glob
import os
import re
import unittest

from helpers import REPO_ROOT, json_form, load_yaml, schema_validator
from scheme_rules import check

FIXTURES = os.path.join(REPO_ROOT, "fixtures", "schemes")
LIBRARY = os.path.join(REPO_ROOT, "schemes")
SCHEMA_CODE = "scheme-schema"


def issues_for(validator, scheme):
    """The codes a scheme breaks: the meta-schema's first, as only a valid shape can be checked further."""
    if not validator.is_valid(json_form(scheme)):
        return [SCHEMA_CODE]
    return check(scheme)

NEUTRAL = ("A neutral example, not any organisation's policy: "
           "set its bands and intervals to your own appetite before you use it.")


def fits(scheme, requires):
    """Whether a scheme provides what an assessment requires: its factors, its output and its first stage."""
    return (set(requires["factors"]) <= set(scheme["factors"])
            and scheme["output"]["field"] == requires["output"]
            and requires.get("first-stage", scheme["stages"][0]["name"]) == scheme["stages"][0]["name"])


def library_files():
    found = []
    if os.path.isdir(LIBRARY):
        for name in sorted(os.listdir(LIBRARY)):
            folder = os.path.join(LIBRARY, name)
            if os.path.isdir(folder):
                found.extend(os.path.join(folder, f) for f in sorted(os.listdir(folder)))
    return found


def fixture(name):
    return load_yaml(os.path.join(FIXTURES, name, "scheme.yml"))


class SchemeFixturesTest(unittest.TestCase):
    def setUp(self):
        self.validator = schema_validator("scheme.schema.json")
        self.codes = load_yaml(os.path.join(REPO_ROOT, "issues.yml"))["issues"]

    def cases(self):
        names = sorted(os.listdir(FIXTURES))
        self.assertTrue(names)
        for name in names:
            case = load_yaml(os.path.join(FIXTURES, name, "case.yml"))
            yield name, case, load_yaml(os.path.join(FIXTURES, name, case["input"]["scheme"]))

    def test_expected_issues_are_known_codes_at_their_levels(self):
        for name, case, _scheme in self.cases():
            for issue in case["expect"]["issues"]:
                with self.subTest(name, code=issue["code"]):
                    self.assertIn(issue["code"], self.codes)
                    self.assertEqual(issue["level"], self.codes[issue["code"]]["level"])

    def test_each_fixture_gives_exactly_its_expected_issues(self):
        for name, case, scheme in self.cases():
            with self.subTest(name):
                self.assertEqual(case["operation"], "check-scheme")
                expected = sorted(i["code"] for i in case["expect"]["issues"])
                self.assertEqual(issues_for(self.validator, scheme), expected)

    def test_every_scheme_rule_has_a_fixture(self):
        rules = {c for c, e in self.codes.items()
                 if e["page"] == "assessment-schemes.md" and e["level"] == "error"}
        not_scheme_rules = {"unknown-scheme", "invalid-schemes-file"}
        covered = {i["code"] for _n, case, _s in self.cases() for i in case["expect"]["issues"]}
        self.assertEqual(rules - not_scheme_rules - covered, set())


class LibraryTest(unittest.TestCase):
    """The neutral schemes in schemes/."""

    def setUp(self):
        self.validator = schema_validator("scheme.schema.json")

    def test_each_scheme_is_valid(self):
        for path in library_files():
            with self.subTest(os.path.relpath(path, REPO_ROOT)):
                self.assertEqual(issues_for(self.validator, load_yaml(path)), [])

    def test_each_file_is_named_for_its_scheme_and_version(self):
        by_scheme = {}
        for path in library_files():
            with self.subTest(os.path.relpath(path, REPO_ROOT)):
                self.assertRegex(os.path.basename(path), r"^[1-9][0-9]*\.yml\Z")
                scheme = load_yaml(path)
                self.assertEqual(scheme["scheme"], os.path.basename(os.path.dirname(path)))
                self.assertEqual(f"{scheme['version']}.yml", os.path.basename(path))
                by_scheme.setdefault(scheme["scheme"], []).append(scheme["version"])
        for name, versions in by_scheme.items():
            with self.subTest(name):
                self.assertEqual(sorted(versions), list(range(1, len(versions) + 1)))

    def test_each_scheme_says_it_is_no_organisations_policy(self):
        for path in library_files():
            with self.subTest(os.path.relpath(path, REPO_ROOT)):
                self.assertIn(NEUTRAL, " ".join(load_yaml(path)["description"].split()))

    def test_each_scheme_fits_an_assessment_some_kind_declares(self):
        assessments = []
        for path in glob.glob(os.path.join(REPO_ROOT, "kinds", "*", "*.yml")):
            definition = load_yaml(path)
            for name, assessment in (definition.get("assessments") or {}).items():
                assessments.append((f"{definition['kind']}/{name}", assessment["requires"]))
        self.assertTrue(assessments)
        for path in library_files():
            scheme = load_yaml(path)
            with self.subTest(os.path.relpath(path, REPO_ROOT)):
                self.assertTrue([name for name, requires in assessments if fits(scheme, requires)])

    def test_the_fixture_copy_of_generic_5x5_is_the_library_file(self):
        with open(os.path.join(LIBRARY, "generic-5x5", "1.yml"), "rb") as library, \
                open(os.path.join(FIXTURES, "valid-generic-5x5", "scheme.yml"), "rb") as fixture_copy:
            self.assertEqual(library.read(), fixture_copy.read())


class SchemesFileSchemaTest(unittest.TestCase):
    def setUp(self):
        self.v = schema_validator("schemes-file.schema.json")
        self.scheme = fixture("valid-generic-5x5")

    def ok(self, doc):
        self.assertEqual([e.message for e in self.v.iter_errors(json_form(doc))], [])

    def bad(self, doc):
        self.assertFalse(self.v.is_valid(json_form(doc)))

    def test_schemes_alone_and_with_tier_labels(self):
        self.ok({"schemes": [self.scheme]})
        self.ok({"schemes": []})
        self.ok({"tier-labels": {1: "Low", 2: "Moderate", 3: "Significant", 4: "High", 5: "Critical"},
                 "schemes": [self.scheme, fixture("valid-simple")]})

    def test_tier_labels_are_for_tiers_one_to_five(self):
        self.bad({"tier-labels": {6: "Off the scale"}, "schemes": []})
        self.bad({"tier-labels": {1: ""}, "schemes": []})

    def test_each_scheme_must_match_the_meta_schema(self):
        broken = {k: v for k, v in self.scheme.items() if k != "output"}
        self.bad({"schemes": [broken]})

    def test_schemes_is_required_and_nothing_else_is_allowed(self):
        self.bad({})
        self.bad({"schemes": [], "assessments": {}})


if __name__ == "__main__":
    unittest.main()
