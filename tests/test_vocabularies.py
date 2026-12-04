"""issues.yml and relationships.yml match their schemas, and agree with the pages."""

import os
import re
import unittest

import jsonschema

from helpers import REPO_ROOT, SPEC_DIR, load_schema, load_yaml

FENCE_RE = re.compile(r"^```.*?^```", re.M | re.S)
LEVELS = "error|warning|info"
# `code` (level), as in "It reports `newer-definition` (warning)."
INLINE_LEVEL_RE = re.compile(rf"`([a-z][a-z0-9-]*)` \(({LEVELS})\)")
# A table row that names one code and ends with its level, as in identity.md's resolving table.
ROW_LEVEL_RE = re.compile(rf"^\|[^\n]*?`([a-z][a-z0-9-]*)`[^\n`]*\| ({LEVELS}) \|$", re.M)

# The envelope keys (spec/definitions.md, "The envelope"): no relationship may take their names.
ENVELOPE = {
    "provenance", "id", "uid", "project-id", "derived-from", "kind",
    "created", "updated", "updated-by", "schemes", "derived",
}
CORE_RELATIONSHIPS = {"parents", "related", "supersedes", "stakeholders"}


def validate(data, schema_name):
    schema = load_schema(schema_name)
    jsonschema.Draft202012Validator.check_schema(schema)
    return sorted(e.message for e in jsonschema.Draft202012Validator(schema).iter_errors(data))


def page_text(name):
    with open(os.path.join(SPEC_DIR, name), encoding="utf-8") as f:
        return FENCE_RE.sub("", f.read())


class IssuesTest(unittest.TestCase):
    def setUp(self):
        self.data = load_yaml(os.path.join(REPO_ROOT, "issues.yml"))
        self.issues = self.data["issues"]

    def test_matches_schema(self):
        self.assertEqual(validate(self.data, "issues.schema.json"), [])

    def test_version(self):
        self.assertEqual(self.data["version"], "2.0")

    def test_every_code_is_named_on_its_page(self):
        for code, entry in self.issues.items():
            with self.subTest(code):
                path = os.path.join(SPEC_DIR, entry["page"])
                self.assertTrue(os.path.isfile(path), f"{entry['page']} doesn't exist")
                self.assertIn(f"`{code}`", page_text(entry["page"]))

    def test_levels_given_on_pages_agree(self):
        checked = 0
        for name in sorted(os.listdir(SPEC_DIR)):
            if not name.endswith(".md"):
                continue
            text = page_text(name)
            for regex in (INLINE_LEVEL_RE, ROW_LEVEL_RE):
                for code, level in regex.findall(text):
                    if code not in self.issues:
                        continue
                    checked += 1
                    with self.subTest(page=name, code=code):
                        self.assertEqual(level, self.issues[code]["level"])
        self.assertGreater(checked, 0, "no level found on any page: the patterns are stale")

    def test_schema_refuses_a_bad_level_and_a_missing_page(self):
        good = {"level": "error", "page": "identity.md", "summary": "x"}
        self.assertEqual(validate({"version": "2.0", "issues": {"a-code": good}}, "issues.schema.json"), [])
        for bad in (
            {**good, "level": "fatal"},
            {k: v for k, v in good.items() if k != "page"},
            {**good, "message": "words"},
        ):
            with self.subTest(bad=bad):
                self.assertNotEqual(validate({"version": "2.0", "issues": {"a-code": bad}}, "issues.schema.json"), [])
        self.assertNotEqual(validate({"version": "2.0", "issues": {"A_Code": good}}, "issues.schema.json"), [])


class RelationshipsTest(unittest.TestCase):
    def setUp(self):
        self.data = load_yaml(os.path.join(REPO_ROOT, "relationships.yml"))
        self.rels = self.data["relationships"]

    def test_matches_schema(self):
        self.assertEqual(validate(self.data, "relationships.schema.json"), [])

    def test_version(self):
        self.assertEqual(self.data["version"], "2.0")

    def test_core_entries_are_present_and_have_no_owner(self):
        self.assertLessEqual(CORE_RELATIONSHIPS, set(self.rels))
        for name in CORE_RELATIONSHIPS:
            self.assertNotIn("owner", self.rels[name])

    def test_only_core_entries_lack_an_owner(self):
        for name, entry in self.rels.items():
            if name not in CORE_RELATIONSHIPS:
                with self.subTest(name):
                    self.assertIn("owner", entry, "an entry that only one plugin uses names its owner")

    def test_names_and_inverses_are_unique_and_not_envelope_keys(self):
        names = list(self.rels) + [e["inverse"] for e in self.rels.values() if "inverse" in e]
        self.assertEqual(len(names), len(set(names)), "a name or inverse is used twice")
        self.assertFalse(set(names) & ENVELOPE)

    def test_schema_refuses_contradictions(self):
        def check(entry):
            return validate({"version": "2.0", "relationships": {"rel": entry}}, "relationships.schema.json")

        self.assertEqual(check({"inverse": "rel-of", "description": "x"}), [])
        self.assertEqual(check({"symmetric": True, "description": "x"}), [])
        for bad in (
            {"description": "x"},                                         # neither
            {"inverse": "rel-of", "symmetric": True, "description": "x"},  # both
            {"symmetric": True, "acyclic": True, "description": "x"},     # a symmetric relationship loops
            {"inverse": "rel-of"},                                        # no description
            {"inverse": "rel-pending", "description": "x"},               # reserved suffix
        ):
            with self.subTest(bad=bad):
                self.assertNotEqual(check(bad), [])
        self.assertNotEqual(
            validate({"version": "2.0", "relationships": {"x-pending": {"symmetric": True, "description": "x"}}},
                     "relationships.schema.json"), [])


if __name__ == "__main__":
    unittest.main()
