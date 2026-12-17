"""The JSON Schemas are valid, and accept and refuse what the spec says."""

import unittest

import jsonschema

from helpers import load_schema

UUID = "7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13"
BASE = {"version": "2.0", "project-id": UUID}


def validator(name):
    schema = load_schema(name)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


class ProjectFileSchemaTest(unittest.TestCase):
    def setUp(self):
        self.v = validator("project-file.schema.json")

    def ok(self, doc):
        errors = list(self.v.iter_errors(doc))
        self.assertEqual(errors, [], f"{doc!r} should be valid")

    def bad(self, doc):
        self.assertFalse(self.v.is_valid(doc), f"{doc!r} should be invalid")

    def test_version_and_project_id_alone_are_valid(self):
        self.ok(BASE)
        self.ok({**BASE, "project-id": UUID.upper()})

    def test_project_id_is_required_and_canonical(self):
        self.bad({"version": "2.0"})
        self.bad({**BASE, "project-id": UUID[:-1]})
        self.bad({**BASE, "project-id": UUID + "\n"})
        self.bad({**BASE, "project-id": " " + UUID})
        self.bad({**BASE, "project-id": UUID.replace("-", "")})

    def test_the_1x_key_is_not_the_2x_key(self):
        self.bad({"version": "2.0", "project_id": UUID})

    def test_unknown_keys_are_allowed(self):
        self.ok({**BASE, "added-in-2-1": {"anything": True}})
        self.ok({**BASE, "directories": {"requirements": {"path": "reqs", "colour": "blue"}}})

    def test_version(self):
        self.ok({**BASE, "version": "2.13"})
        self.bad({"project-id": UUID})
        for bad in (2.0, "2", "2.0.0", "1.1", "1.0", "3.0"):
            self.bad({**BASE, "version": bad})

    def test_assessments(self):
        self.ok({**BASE, "assessments": {"risk/risk": "generic-5x5"}})
        self.bad({**BASE, "assessments": {"risk": "generic-5x5"}})
        self.bad({**BASE, "assessments": {"risk/risk": "Generic 5x5"}})

    def test_data_files(self):
        for good in ("*.facts.json", "overview.md", "facts/*.json", "model/**/*.c4", "**/*.c4"):
            self.ok({**BASE, "directories": {"security": {"data-files": [good]}}})
        for bad in ("", "/facts/*.json", "../x.json", "model/../x.json", "./x.json", "model//x.c4", "model/", "a\\b"):
            self.bad({**BASE, "directories": {"security": {"data-files": [bad]}}})
        self.bad({**BASE, "directories": {"security": {"data-files": "*.facts.json"}}})

    def test_materialisations_is_deprecated_and_still_valid(self):
        self.ok({**BASE, "directories": {"security": {"materialisations": ["register.md"]}}})
        prop = self.v.schema["$defs"]["directory"]["properties"]["materialisations"]
        self.assertIs(prop.get("deprecated"), True)

    def test_paths(self):
        for good in (".", "docs", "docs/architecture", "a.b", "..x"):
            self.ok({**BASE, "base": good})
        for bad in ("", "/srv", "../x", "docs/..", "a/../b", "docs/", "C:/x", "a\\b", "a\nb", "docs\n"):
            self.bad({**BASE, "base": bad})

    def test_names(self):
        self.ok({**BASE, "directories": {"interface-specifications": {}}})
        for bad in ("Requirements", "architecture_decisions", "-x", "x-", "x--y", "1x", "x\n"):
            self.bad({**BASE, "directories": {bad: {}}})

    def test_directory_kinds(self):
        self.ok({**BASE, "directories": {"security": {
            "owner": "cerberus", "kinds": {"control": "controls", "threat": "threats"}}}})
        self.ok({**BASE, "directories": {"costs": {"owner": None, "kinds": {}}}})
        self.bad({**BASE, "directories": {"security": {"kinds": {"control": "a/b"}}}})
        self.bad({**BASE, "directories": {"security": {"kinds": {"control": ".."}}}})

    def test_overrides_cannot_set_paths_counters_or_id(self):
        self.ok({**BASE, "overrides": {"chesterton": {"architect": "J"}}})
        for key in ("project-id", "id-counters", "output-dir", "acd-output-dir"):
            self.bad({**BASE, "overrides": {"needs": {key: "x"}}})

    def test_plugin_kinds_are_paths(self):
        self.ok({**BASE, "plugins": {"cerberus": {
            "version": "0.3.0", "kinds": {"control": "security/controls"}}}})
        self.bad({**BASE, "plugins": {"cerberus": {"kinds": {"control": "/security"}}}})


class RequestHeaderSchemaTest(unittest.TestCase):
    def setUp(self):
        self.v = validator("request-header.schema.json")

    def header(self, **changes):
        doc = {"raised-for": ["control/CTL-0031"], "project-id": UUID, "status": "open",
               "completed-artefact": None, "declined-by": None, "declined-reason": None}
        doc.update(changes)
        return doc

    def test_open(self):
        self.assertTrue(self.v.is_valid(self.header()))
        self.assertTrue(self.v.is_valid(self.header(**{"raised-for": []})))
        self.assertTrue(self.v.is_valid(self.header(title="free", anything={"x": 1})))

    def test_completed(self):
        self.assertTrue(self.v.is_valid(self.header(status="completed", **{"completed-artefact": "risk/SEC-0002"})))
        self.assertFalse(self.v.is_valid(self.header(status="completed")))
        self.assertFalse(self.v.is_valid(self.header(status="completed", **{"completed-artefact": "SEC-0002"})))

    def test_declined(self):
        self.assertTrue(self.v.is_valid(self.header(status="declined", **{
            "declined-by": "Jane", "declined-reason": "Covered by SEC-0003"})))
        self.assertFalse(self.v.is_valid(self.header(status="declined", **{"declined-by": "Jane"})))
        self.assertFalse(self.v.is_valid(self.header(status="declined", **{
            "declined-by": "Jane", "declined-reason": "x", "completed-artefact": "risk/SEC-0002"})))

    def test_open_has_no_completion(self):
        self.assertFalse(self.v.is_valid(self.header(**{"completed-artefact": "risk/SEC-0002"})))

    def test_required_fields(self):
        for key in ("raised-for", "project-id", "status", "completed-artefact", "declined-by", "declined-reason"):
            doc = self.header()
            del doc[key]
            self.assertFalse(self.v.is_valid(doc), key)

    def test_references(self):
        for good in ("control/CTL-0031", "adr/ADR-0007", "technical-debt/TD-0001",
                     "requirement/FR-0042.1", f"{UUID}/requirement/SEC-0001"):
            self.assertTrue(self.v.is_valid(self.header(**{"raised-for": [good]})), good)
        for bad in ("CTL-0031", "Control/CTL-0031", f"{UUID}/CTL-0031", "control/", "control/CTL 0031",
                    "control/CTL-0031\n", "a/b/c/d", "control/-x"):
            self.assertFalse(self.v.is_valid(self.header(**{"raised-for": [bad]})), bad)


if __name__ == "__main__":
    unittest.main()
