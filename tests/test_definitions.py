"""The definition meta-schema, the definitions/ fixtures, and every definition in kinds/."""

import os
import re
import unittest

import jsonschema

from definition_rules import check, tightenings
from helpers import REPO_ROOT, load_register, load_schema, load_yaml

FIXTURES = os.path.join(REPO_ROOT, "fixtures", "definitions")
KINDS = os.path.join(REPO_ROOT, "kinds")
SCHEMA_CODE = "definition-schema"


def meta_schema():
    schema = load_schema("definition.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def relationships():
    return load_yaml(os.path.join(REPO_ROOT, "relationships.yml"))["relationships"]


def issues_for(validator, definition):
    """The codes a definition breaks: the meta-schema's first, as only a valid shape can be checked further."""
    if not validator.is_valid(definition):
        return [SCHEMA_CODE]
    return check(definition, relationships())


def register_kinds():
    kinds = {}
    for directory in load_register()["directories"].values():
        for name, kind in directory["kinds"].items():
            kinds[name] = {**kind, "owner": kind.get("owner", directory["owner"])}
    return kinds


def definition_files():
    found = []
    if os.path.isdir(KINDS):
        for kind in sorted(os.listdir(KINDS)):
            folder = os.path.join(KINDS, kind)
            for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
                found.append(os.path.join(folder, name))
    return found


class DefinitionFixturesTest(unittest.TestCase):
    def setUp(self):
        self.validator = meta_schema()
        self.codes = load_yaml(os.path.join(REPO_ROOT, "issues.yml"))["issues"]

    def cases(self):
        names = sorted(os.listdir(FIXTURES))
        self.assertTrue(names)
        for name in names:
            case = load_yaml(os.path.join(FIXTURES, name, "case.yml"))
            definition = load_yaml(os.path.join(FIXTURES, name, case["input"]["definition"]))
            yield name, case, definition

    def test_expected_issues_are_known_codes_at_their_levels(self):
        for name, case, _definition in self.cases():
            for issue in case["expect"]["issues"]:
                with self.subTest(name, code=issue["code"]):
                    self.assertIn(issue["code"], self.codes)
                    self.assertEqual(issue["level"], self.codes[issue["code"]]["level"])

    def test_each_fixture_gives_exactly_its_expected_issues(self):
        for name, case, definition in self.cases():
            with self.subTest(name):
                self.assertEqual(case["operation"], "check-definition")
                expected = sorted(i["code"] for i in case["expect"]["issues"])
                self.assertEqual(issues_for(self.validator, definition), expected)

    def test_every_rule_has_a_fixture(self):
        rules = {c for c, e in self.codes.items() if e["page"] == "definitions.md" and e["level"] == "error"}
        artefact_codes = {"invalid-field", "missing-field", "undeclared-status", "placeholder-not-allowed"}
        covered = {i["code"] for _n, case, _d in self.cases() for i in case["expect"]["issues"]}
        self.assertEqual(rules - artefact_codes - covered, set())

    def test_there_are_valid_fixtures(self):
        valid = [n for n, case, _d in self.cases() if not case["expect"]["issues"]]
        self.assertGreaterEqual(len(valid), 3)


class KindsTest(unittest.TestCase):
    """Every definition in kinds/, and the register and CODEOWNERS beside them."""

    def setUp(self):
        self.validator = meta_schema()
        self.register = register_kinds()

    def test_each_definition_is_valid(self):
        for path in definition_files():
            with self.subTest(os.path.relpath(path, REPO_ROOT)):
                self.assertEqual(issues_for(self.validator, load_yaml(path)), [])

    def test_each_file_is_named_for_its_kind_and_version(self):
        for path in definition_files():
            with self.subTest(os.path.relpath(path, REPO_ROOT)):
                self.assertRegex(os.path.basename(path), r"^[1-9][0-9]*\.yml\Z")
                definition = load_yaml(path)
                self.assertEqual(definition["kind"], os.path.basename(os.path.dirname(path)))
                self.assertEqual(str(definition["version"]) + ".yml", os.path.basename(path))

    def test_versions_run_from_one_without_gaps(self):
        by_kind = {}
        for path in definition_files():
            by_kind.setdefault(os.path.basename(os.path.dirname(path)), []).append(
                int(re.match(r"(\d+)", os.path.basename(path)).group(1)))
        for kind, versions in by_kind.items():
            with self.subTest(kind):
                self.assertEqual(sorted(versions), list(range(1, len(versions) + 1)))

    def test_the_newest_definition_agrees_with_the_register(self):
        newest = {}
        for path in definition_files():
            d = load_yaml(path)
            if d["version"] >= newest.get(d["kind"], {}).get("version", 0):
                newest[d["kind"]] = d
        for kind, d in newest.items():
            with self.subTest(kind):
                self.assertIn(kind, self.register, "every kind with a definition is in the register")
                entry = self.register[kind]
                self.assertEqual(d["owner"], entry["owner"])
                codes = set(d["types"]) if "types" in d else set(d["codes"])
                self.assertEqual(codes, set(entry.get("types", {})))
                self.assertEqual(d.get("type-field"), entry.get("type-field"))
                self.assertEqual(d.get("folders"), entry.get("folders"))

    def test_every_kind_declares_source(self):
        """definitions.md, common fields: a writer answers a request by citing its raised-for records in source."""
        newest = {}
        for path in definition_files():
            d = load_yaml(path)
            if d["version"] >= newest.get(d["kind"], {}).get("version", 0):
                newest[d["kind"]] = d
        for kind, d in sorted(newest.items()):
            with self.subTest(kind):
                self.assertEqual(d["fields"].get("source", {}).get("type"), "string")

    def test_a_version_with_no_migration_only_loosens(self):
        """versions.md: a version with no migration leaves every valid artefact valid, so the next write reaches it."""
        by_kind = {}
        for path in definition_files():
            d = load_yaml(path)
            by_kind.setdefault(d["kind"], {})[d["version"]] = d
        for kind, versions in by_kind.items():
            for n, d in sorted(versions.items()):
                if n > 1 and "migration" not in d:
                    with self.subTest(f"{kind}@{n}"):
                        self.assertIsNone(tightenings(versions[n - 1], d))

    def test_every_agreed_kind_with_codes_has_a_definition(self):
        defined = {os.path.basename(os.path.dirname(path)) for path in definition_files()}
        for kind, entry in self.register.items():
            if entry.get("status") == "agreed" and entry.get("types"):
                with self.subTest(kind):
                    self.assertIn(kind, defined)

    def test_codeowners_names_every_kind(self):
        with open(os.path.join(REPO_ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as f:
            lines = [line.split("#")[0].split() for line in f]
        owned = {line[0] for line in lines if line}
        for kind in sorted({os.path.basename(os.path.dirname(path)) for path in definition_files()}):
            with self.subTest(kind):
                self.assertIn(f"/kinds/{kind}/", owned)


class TestOnlyLoosens(unittest.TestCase):
    """versions.md: each row of the table of allowed changes, so a fault in the comparison can't pass a fixture."""

    LIST = {"type": "array", "items": {"type": "string"}}
    MAP = {"type": "object", "properties": {"a": {"type": "string"}}, "required": ["a"],
           "additionalProperties": False}

    def changes(self, old, new):
        """Whether a field changing from old to new tightens the version."""
        def version(field):
            return {"fields": {"f": field}}
        return tightenings(version(old), version(new)) is not None

    def test_what_loosens(self):
        loosening = [
            ({**self.LIST, "maxItems": 1}, {**self.LIST, "maxItems": 3}),
            ({**self.LIST, "maxItems": 1}, self.LIST),
            ({**self.LIST, "minItems": 2}, {**self.LIST, "minItems": 1}),
            ({**self.LIST, "minItems": 2}, self.LIST),
            ({"type": "string", "maxLength": 10}, {"type": "string", "maxLength": 20}),
            ({"type": "string", "minLength": 2}, {"type": "string"}),
            ({"type": "integer", "maximum": 5}, {"type": "integer", "maximum": 10}),
            ({"type": "integer", "minimum": 1}, {"type": "integer", "minimum": 0}),
            ({**self.LIST, "uniqueItems": True}, {**self.LIST, "uniqueItems": False}),
            ({**self.LIST, "uniqueItems": True}, self.LIST),
            ({"type": "string", "format": "date"}, {"type": "string"}),
            ({"type": "string", "enum": ["a"]}, {"type": "string", "enum": ["a", "b"]}),
            (self.MAP, {**self.MAP, "required": []}),
            (self.MAP, {**self.MAP, "properties": {"a": {"type": "string"}, "b": {"type": "string"}}}),
            (self.MAP, {**self.MAP, "additionalProperties": True}),
            (self.MAP, {k: v for k, v in self.MAP.items() if k != "additionalProperties"}),
            ({"type": "array", "items": {**self.MAP}}, {"type": "array", "items": {**self.MAP, "required": []}}),
            ({"type": "array", "items": {"type": "string", "maxLength": 5}}, {"type": "array"}),
            ({"type": "string", "title": "Old"}, {"type": "string", "title": "New", "description": "Any"}),
            ({"type": "string", "attachment": "image"}, {"type": "string"}),
            ({"type": "array", "items": {"type": "string", "attachment": "image"}}, self.LIST),
        ]
        for old, new in loosening:
            with self.subTest(old=old, new=new):
                self.assertFalse(self.changes(old, new))

    def test_what_tightens(self):
        open_map = {k: v for k, v in self.MAP.items() if k != "additionalProperties"}
        tightening = [
            ({**self.LIST, "maxItems": 3}, {**self.LIST, "maxItems": 1}),
            (self.LIST, {**self.LIST, "maxItems": 3}),
            ({**self.LIST, "minItems": 1}, {**self.LIST, "minItems": 2}),
            (self.LIST, {**self.LIST, "minItems": 1}),
            ({"type": "string", "maxLength": 20}, {"type": "string", "maxLength": 10}),
            ({"type": "integer", "maximum": 10}, {"type": "integer", "maximum": 5}),
            ({"type": "integer", "minimum": 0}, {"type": "integer", "minimum": 1}),
            (self.LIST, {**self.LIST, "uniqueItems": True}),
            ({"type": "string"}, {"type": "string", "format": "date"}),
            ({"type": "string", "pattern": "^a"}, {"type": "string", "pattern": "^[ab]"}),
            ({"type": "string"}, {"type": "string", "pattern": "^a"}),
            ({"type": "string"}, {"type": "integer"}),
            ({"type": "string", "enum": ["a", "b"]}, {"type": "string", "enum": ["a"]}),
            ({"type": "string"}, {"type": "string", "enum": ["a"]}),
            ({**self.MAP, "required": []}, self.MAP),
            (open_map, {**open_map, "properties": {"a": {"type": "string"}, "b": {"type": "string"}}}),
            (open_map, self.MAP),
            (self.MAP, {**self.MAP, "properties": {}, "required": []}),
            (self.MAP, {**self.MAP, "properties": {"a": {"type": "string", "maxLength": 5}}}),
            ({"type": "array"}, self.LIST),
            ({"type": "array", "items": {"type": "string", "maxLength": 10}},
             {"type": "array", "items": {"type": "string", "maxLength": 5}}),
            ({"type": "string", "body": "Statement"}, {"type": "string", "body": "Summary"}),
            ({"type": "string"}, {"type": "string", "attachment": "image"}),
            (self.LIST, {"type": "array", "items": {"type": "string", "attachment": "image"}}),
            (self.MAP, {**self.MAP, "properties": {"a": {"type": "string", "attachment": "image"}}}),
        ]
        for old, new in tightening:
            with self.subTest(old=old, new=new):
                self.assertTrue(self.changes(old, new))


if __name__ == "__main__":
    unittest.main()
