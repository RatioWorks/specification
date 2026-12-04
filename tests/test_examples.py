"""The examples are what the spec says they are."""

import os
import re
import unittest

import jsonschema

from helpers import (EXAMPLES_DIR, PROJECT_FILE, SPEC_DIR, files_under, front_matter, load_register,
                     load_schema, load_yaml)

PROJECT_SCHEMA = jsonschema.Draft202012Validator(load_schema("project-file.schema.json"))
REQUEST_SCHEMA = jsonschema.Draft202012Validator(load_schema("request-header.schema.json"))
LEGACY_CONFIGS = (".needs.yml", ".chesterton.yml", ".cerberus.yml", ".risks.yml")


def example(name, *parts):
    return os.path.join(EXAMPLES_DIR, name, *parts)


def errors(validator, doc):
    return [e.message for e in validator.iter_errors(doc)]


def kind_domains(register):
    """Every name a request's domain directory may take: kind names, singular or plural."""
    names = set()
    for directory in register["directories"].values():
        for kind in directory["kinds"]:
            names.update({kind, kind + "s"})
    return names


class ProjectFileExamplesTest(unittest.TestCase):
    def test_valid_examples(self):
        for name in ("minimal", "full", "overrides"):
            with self.subTest(name):
                doc = load_yaml(example(name, PROJECT_FILE))
                self.assertEqual(errors(PROJECT_SCHEMA, doc), [])

    def test_minimal_holds_only_the_version_and_project_id(self):
        self.assertEqual(list(load_yaml(example("minimal", PROJECT_FILE))), ["version", "project-id"])

    def test_full_writes_out_the_whole_register(self):
        register = load_register()
        doc = load_yaml(example("full", PROJECT_FILE))
        self.assertEqual(doc["version"], register["version"])
        self.assertEqual(set(doc["directories"]), set(register["directories"]))
        for name, entry in doc["directories"].items():
            default = register["directories"][name]
            with self.subTest(name):
                self.assertEqual(entry["path"], name)
                self.assertEqual(entry["owner"], default["owner"])
                self.assertEqual(entry["kinds"],
                                 {k: v["subdirectory"] for k, v in default["kinds"].items()})
                self.assertEqual(entry.get("materialisations", []), default.get("materialisations", []))

    def test_plugin_entries_agree_with_directories(self):
        for name in ("full", "overrides"):
            doc = load_yaml(example(name, PROJECT_FILE))
            where = {}
            for entry in doc["directories"].values():
                for kind, sub in entry["kinds"].items():
                    where[kind] = entry["path"] if sub == "." else f"{entry['path']}/{sub}"
            for plugin, entry in doc["plugins"].items():
                for kind, path in entry["kinds"].items():
                    with self.subTest(example=name, plugin=plugin, kind=kind):
                        self.assertEqual(where[kind], path)

    def test_overrides_example_maps_old_folders(self):
        doc = load_yaml(example("overrides", PROJECT_FILE))
        self.assertEqual(doc["base"], "docs")
        paths = {n: d["path"] for n, d in doc["directories"].items()}
        self.assertEqual(paths["assumptions-constraints-dependencies"], "acds")
        self.assertEqual(paths["architecture-decisions"], "adrs")
        self.assertEqual(paths["security"], "cerberus")
        self.assertNotIn("interface-specifications", load_register()["directories"])

    def test_migrated_configs_have_no_project_id_or_paths(self):
        for config in LEGACY_CONFIGS:
            with self.subTest(config):
                doc = load_yaml(example("overrides", config))
                for key in ("project-id", "output-dir", "acd-output-dir",
                            "project_id", "output_dir", "acd_output_dir"):
                    self.assertNotIn(key, doc)
                self.assertIn("id-counters", doc)
                for key in doc:
                    self.assertNotIn("_", key, "2.0 plugin configs use kebab-case keys (D24)")

    def test_no_example_project_file_reuses_another_projects_id(self):
        ids = [load_yaml(example(n, PROJECT_FILE))["project-id"] for n in ("minimal", "full", "overrides")]
        self.assertEqual(len(ids), len(set(ids)))

    def test_invalid_examples_fail(self):
        paths = files_under(os.path.join(EXAMPLES_DIR, "invalid", "project-files"), ".yml")
        self.assertGreaterEqual(len(paths), 8)
        for path in paths:
            with self.subTest(os.path.basename(path)):
                self.assertFalse(PROJECT_SCHEMA.is_valid(load_yaml(path)))


class DriftExampleTest(unittest.TestCase):
    def test_reproduces_the_drift(self):
        self.assertFalse(os.path.exists(example("drift", PROJECT_FILE)))
        found = {c: load_yaml(example("drift", c))["project_id"] for c in LEGACY_CONFIGS}
        self.assertEqual(len(set(found.values())), 2, "the drift case has two project IDs")

    def test_expected_outcome_matches_the_configs(self):
        expected = load_yaml(example("drift", "expected.yml"))
        found = {c: load_yaml(example("drift", c))["project_id"] for c in LEGACY_CONFIGS}
        self.assertEqual(expected["project-ids-found"], found)
        self.assertEqual(expected["project-file"], "absent")
        self.assertEqual(expected["sullivan-init"]["on-write"], "stop")
        self.assertFalse(expected["sullivan-init"]["creates-project-file"])

    def test_each_plugin_checks_only_its_own_config(self):
        plugins = load_yaml(example("drift", "expected.yml"))["plugins"]
        self.assertEqual(sorted(p["reads"] for p in plugins.values() if p["reads"]), sorted(LEGACY_CONFIGS))
        for name, plugin in plugins.items():
            with self.subTest(name):
                own = plugin["reads"] and load_yaml(example("drift", plugin["reads"])).get("project_id")
                self.assertEqual(plugin["finds"], own or None)
                self.assertEqual(plugin["on-write"], "stop" if own else "create")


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


class RequestExamplesTest(unittest.TestCase):
    def test_valid_requests(self):
        register = load_register()
        domains = kind_domains(register)
        project_id = load_yaml(example("full", PROJECT_FILE))["project-id"]
        paths = files_under(example("full", "working"), ".md")
        self.assertEqual(len(paths), 3)
        statuses = set()
        for path in paths:
            with self.subTest(os.path.relpath(path, EXAMPLES_DIR)):
                fm = front_matter(path)
                self.assertEqual(errors(REQUEST_SCHEMA, fm), [])
                self.assertEqual(fm["project-id"], project_id)
                self.assertIn(os.path.basename(os.path.dirname(path)), domains)
                statuses.add(fm["status"])
        self.assertEqual(statuses, {"open", "completed", "declined"})

    def test_invalid_requests_fail(self):
        paths = files_under(os.path.join(EXAMPLES_DIR, "invalid", "requests"), ".md")
        self.assertGreaterEqual(len(paths), 6)
        for path in paths:
            with self.subTest(os.path.basename(path)):
                self.assertFalse(REQUEST_SCHEMA.is_valid(front_matter(path)))


class ExamplesReadmeTest(unittest.TestCase):
    def test_every_example_is_described(self):
        with open(os.path.join(EXAMPLES_DIR, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        for entry in sorted(os.listdir(EXAMPLES_DIR)):
            if os.path.isdir(os.path.join(EXAMPLES_DIR, entry)):
                self.assertRegex(readme, re.escape(f"[{entry}/"), entry)


if __name__ == "__main__":
    unittest.main()
