"""The project-file, request and drift fixtures are what the spec says they are."""

import os
import re
import unittest

import jsonschema

from helpers import (PROJECT_FILE, REPO_ROOT, SPEC_DIR, front_matter, load_register, load_schema,
                     load_yaml)

PROJECT_SCHEMA = jsonschema.Draft202012Validator(load_schema("project-file.schema.json"))
REQUEST_SCHEMA = jsonschema.Draft202012Validator(load_schema("request-header.schema.json"))
LEGACY_CONFIGS = (".needs.yml", ".chesterton.yml", ".cerberus.yml", ".risks.yml")


FIXTURES = os.path.join(REPO_ROOT, "fixtures")


def fixture(category, name, *parts):
    return os.path.join(FIXTURES, category, name, *parts)


def cases(category):
    """Each case in a category, with its case.yml loaded."""
    folder = os.path.join(FIXTURES, category)
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name, "case.yml")
        if os.path.isfile(path):
            yield name, load_yaml(path)


def codes(case):
    return {issue["code"] for issue in case["expect"]["issues"]}


def errors(validator, doc):
    return [e.message for e in validator.iter_errors(doc)]


def kind_domains(register):
    """Every name a request's domain directory may take: kind names, singular or plural."""
    names = set()
    for directory in register["directories"].values():
        for kind in directory["kinds"]:
            names.update({kind, kind + "s"})
    return names


class ProjectFileFixturesTest(unittest.TestCase):
    def project_file(self, name):
        return load_yaml(fixture("project-files", name, PROJECT_FILE))

    # Invalid for a rule a schema can't check: each binding names one directory (solution-model.md, D47).
    BEYOND_THE_SCHEMA = {"two-directories-share-a-binding"}

    def test_the_schema_agrees_with_each_case(self):
        """A case expecting invalid-project-file fails the schema; a 2.x case expecting no error passes it."""
        seen = 0
        for name, case in cases("project-files"):
            doc = load_yaml(fixture("project-files", name, case["input"]["project-file"]))
            with self.subTest(name):
                if name in self.BEYOND_THE_SCHEMA:
                    self.assertEqual(errors(PROJECT_SCHEMA, doc), [])
                    self.assertIn("invalid-project-file", codes(case))
                elif "invalid-project-file" in codes(case):
                    self.assertFalse(PROJECT_SCHEMA.is_valid(doc))
                    seen += 1
                elif "older-project-file" not in codes(case):
                    self.assertEqual(errors(PROJECT_SCHEMA, doc), [])
        self.assertGreaterEqual(seen, 8)

    def test_each_binding_names_one_directory(self):
        """solution-model.md: two directories with the same model.binding are invalid-project-file."""
        for name, case in cases("project-files"):
            doc = load_yaml(fixture("project-files", name, case["input"]["project-file"]))
            bindings = [d["model"]["binding"] for d in (doc.get("directories") or {}).values()
                        if isinstance(d, dict) and "model" in d]
            with self.subTest(name):
                if len(bindings) != len(set(bindings)):
                    self.assertIn("invalid-project-file", codes(case))

    def test_older_cases_are_1x_project_files(self):
        for name in ("older-without-version", "older-version-1-1"):
            with self.subTest(name):
                doc = self.project_file(name)
                self.assertIn("project_id", doc)
                self.assertNotEqual(str(doc.get("version", "1.0"))[:2], "2.")

    def test_minimal_holds_only_the_version_and_project_id(self):
        self.assertEqual(list(self.project_file("valid-minimal")), ["version", "project-id"])

    def test_full_writes_out_the_whole_register(self):
        register = load_register()
        doc = self.project_file("valid-full")
        self.assertEqual(doc["version"], register["version"])
        self.assertEqual(set(doc["directories"]), set(register["directories"]))
        for name, entry in doc["directories"].items():
            default = register["directories"][name]
            with self.subTest(name):
                self.assertEqual(entry["path"], name)
                self.assertEqual(entry["owner"], default["owner"])
                self.assertEqual(entry["kinds"],
                                 {k: v["subdirectory"] for k, v in default["kinds"].items()})
                self.assertEqual(entry.get("model"), default.get("model"))
                self.assertEqual(entry.get("data-files"), default.get("data-files"))
                self.assertNotIn("materialisations", entry, "deprecated (D42): sullivan init doesn't write it")

    def test_plugin_entries_agree_with_directories(self):
        for name in ("valid-full", "valid-overrides"):
            doc = self.project_file(name)
            where = {}
            for entry in doc["directories"].values():
                for kind, sub in entry["kinds"].items():
                    where[kind] = entry["path"] if sub == "." else f"{entry['path']}/{sub}"
            for plugin, entry in doc["plugins"].items():
                for kind, path in entry["kinds"].items():
                    with self.subTest(case=name, plugin=plugin, kind=kind):
                        self.assertEqual(where[kind], path)

    def test_overrides_maps_old_folders(self):
        doc = self.project_file("valid-overrides")
        self.assertEqual(doc["base"], "docs")
        paths = {n: d["path"] for n, d in doc["directories"].items()}
        self.assertEqual(paths["assumptions-constraints-dependencies"], "acds")
        self.assertEqual(paths["architecture-decisions"], "adrs")
        self.assertEqual(paths["security"], "cerberus")
        self.assertNotIn("interface-specifications", load_register()["directories"])

    def test_migrated_configs_have_no_project_id_or_paths(self):
        for config in LEGACY_CONFIGS:
            with self.subTest(config):
                doc = load_yaml(fixture("project-files", "valid-overrides", config))
                for key in ("project-id", "output-dir", "acd-output-dir",
                            "project_id", "output_dir", "acd_output_dir"):
                    self.assertNotIn(key, doc)
                self.assertIn("id-counters", doc)
                for key in doc:
                    self.assertNotIn("_", key, "2.0 plugin configs use kebab-case keys (D24)")

    def test_no_valid_project_file_reuses_another_projects_id(self):
        ids = [self.project_file(n)["project-id"] for n in ("valid-minimal", "valid-full", "valid-overrides")]
        self.assertEqual(len(ids), len(set(ids)))


class DriftFixturesTest(unittest.TestCase):
    def test_each_repo_without_a_project_file_reproduces_the_drift(self):
        for name, case in cases("drift"):
            repo = fixture("drift", name, case["input"].get("repo", "repo"))
            if os.path.exists(os.path.join(repo, PROJECT_FILE)):
                continue
            with self.subTest(name):
                found = {c: load_yaml(os.path.join(repo, c))["project_id"] for c in LEGACY_CONFIGS}
                self.assertEqual(len(set(found.values())), 2, "the drift case has two project IDs")

    def test_a_plugin_is_refused_for_its_own_id_and_a_writer_for_no_project_file(self):
        # Each peer checks only its own config; Sullivan checks every older one (D39).
        owners = {"needs": [".needs.yml"], "chesterton": [".chesterton.yml"],
                  "whiskey-tango": [".risks.yml"], "cerberus": [".cerberus.yml"],
                  "sullivan": list(LEGACY_CONFIGS)}
        for name, case in cases("drift"):
            repo = fixture("drift", name, case["input"].get("repo", "repo"))
            if os.path.exists(os.path.join(repo, PROJECT_FILE)):
                continue
            provenance = case["fixed"]["provenance"]
            with self.subTest(name):
                self.assertEqual(case["expect"]["result"], "refused")
                if "writer" in provenance:
                    self.assertEqual(codes(case), {"no-project-file"})
                else:
                    plugin = provenance["plugin"].split()[0]
                    checked = [load_yaml(os.path.join(repo, c)) for c in owners[plugin]]
                    self.assertTrue(any("project_id" in c for c in checked))
                    self.assertEqual(codes(case), {"project-id-in-config"})

    def test_a_project_file_beside_an_older_config(self):
        for name, case in cases("drift"):
            repo = fixture("drift", name, case["input"].get("repo", "repo"))
            if not os.path.exists(os.path.join(repo, PROJECT_FILE)):
                continue
            with self.subTest(name):
                same = load_yaml(os.path.join(repo, PROJECT_FILE))["project-id"] == \
                    load_yaml(os.path.join(repo, ".needs.yml"))["project_id"]
                self.assertEqual(codes(case), {"stale-config-key"} if same else {"project-id-mismatch"})


class RequestFixturesTest(unittest.TestCase):
    def request(self, name, case):
        return fixture("requests", name, case["input"]["request"])

    def test_the_schema_agrees_with_each_case(self):
        domains = kind_domains(load_register())
        statuses, invalid = set(), 0
        for name, case in cases("requests"):
            path = self.request(name, case)
            fm = front_matter(path)
            with self.subTest(name):
                self.assertIn(os.path.basename(os.path.dirname(path)), domains)
                if "invalid-request" in codes(case):
                    self.assertFalse(REQUEST_SCHEMA.is_valid(fm))
                    invalid += 1
                else:
                    self.assertEqual(errors(REQUEST_SCHEMA, fm), [])
                    repo = fixture("requests", name, case["input"]["repo"])
                    self.assertEqual(fm["project-id"], load_yaml(os.path.join(repo, PROJECT_FILE))["project-id"])
                    statuses.add(fm["status"])
        self.assertEqual(statuses, {"open", "completed", "declined"})
        self.assertGreaterEqual(invalid, 6)


class OnlySullivanReadsOlderConfigsTest(unittest.TestCase):
    """RAT-218: a peer checks only its own config; only Sullivan reads the older ones."""

    def section(self, page, heading):
        with open(os.path.join(SPEC_DIR, page), encoding="utf-8") as f:
            text = f.read()
        match = re.search(rf"^(#+) {re.escape(heading)}\n(.*?)(?=^#{{1,3}} |\Z)", text, re.M | re.S)
        self.assertIsNotNone(match, heading)
        return match.group(2)

    def test_creating_the_project_file_names_no_other_plugins_config(self):
        steps = self.section("project-file.md", "Creating the project file").split("### ")[0]
        for config in LEGACY_CONFIGS:
            self.assertNotIn(config, steps)
        self.assertIn("never reads another plugin's config", steps)

    def test_only_sullivan_reads_the_older_configs(self):
        text = self.section("project-file.md", "Only Sullivan reads older plugin configs")
        for config in LEGACY_CONFIGS:
            self.assertIn(config, text)
        self.assertIn("trade-off", text)

    def test_identity_agrees(self):
        text = self.section("identity.md", "`project-id`")
        self.assertIn("never another plugin's", text)
        self.assertNotIn("legacy", text)


if __name__ == "__main__":
    unittest.main()
