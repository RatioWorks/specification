"""Every fixture's case.yml agrees with the rest of the spec: its codes, the definitions and schemes it names,
its inputs and its expected outputs. Pending outputs are reported, and so are codes no fixture expects yet."""

import json
import os
import re
import unittest

from definition_rules import check as check_definition, tightenings
from helpers import (REPO_ROOT, evaluate, files_under, front_matter, json_form, load_register, load_yaml,
                     schema_validator)
from scheme_rules import check as check_scheme

FIXTURES = os.path.join(REPO_ROOT, "fixtures")
ISSUES = load_yaml(os.path.join(REPO_ROOT, "issues.yml"))["issues"]

# Operations that work on a repository, so their input names one, repo/ by default.
REPO_OPERATIONS = {"create", "update", "transition", "link", "unlink", "migrate", "copy", "attach", "detach",
                   "check", "allocate-id", "resolve", "graph"}
# Input keys that name a file, relative to the case's directory.
FILE_INPUTS = ("definition", "scheme", "project-file", "request", "source")


def model_files(case):
    """conformance.md: input.model is one model-node document, or a list of them, one for each binding."""
    given = case.get("input", {}).get("model", [])
    return [given] if isinstance(given, str) else given


def load_models(folder, case):
    models = []
    for rel in model_files(case):
        with open(os.path.join(folder, rel), encoding="utf-8") as f:
            models.append(json.load(f))
    return models


def all_cases():
    """(the case's directory, relative to fixtures/; the case's directory; its case.yml loaded)."""
    for path in files_under(FIXTURES, "case.yml"):
        if os.path.basename(path) == "case.yml":
            folder = os.path.dirname(path)
            yield os.path.relpath(folder, FIXTURES), folder, load_yaml(path)


def own_files(folder, kind):
    """A case's own definitions (kind "kinds") or schemes: (name, version, path) for each <name>/<n>.yml."""
    root = os.path.join(folder, kind)
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        for filename in sorted(os.listdir(os.path.join(root, name))):
            yield name, filename.removesuffix(".yml"), os.path.join(root, name, filename)


def definition(folder, versioned):
    """A kind's definition at a version: the case's own if it has one, otherwise the spec's."""
    kind, version = versioned.split("@")
    own = os.path.join(folder, "kinds", kind, f"{version}.yml")
    return load_yaml(own if os.path.isfile(own) else os.path.join(REPO_ROOT, "kinds", kind, f"{version}.yml"))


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

    def test_each_definition_and_scheme_of_a_cases_own_is_valid(self):
        """A case's own kinds/ and schemes/ pass the meta-schemas and their rules, and are named for what they hold."""
        definitions = schema_validator("definition.schema.json")
        schemes = schema_validator("scheme.schema.json")
        relationships = load_yaml(os.path.join(REPO_ROOT, "relationships.yml"))["relationships"]
        for name, folder, case in all_cases():
            for kind, version, path in own_files(folder, "kinds"):
                with self.subTest(name, definition=f"{kind}@{version}"):
                    data = load_yaml(path)
                    self.assertEqual(definitions.is_valid(json_form(data)) and check_definition(data, relationships), [])
                    self.assertEqual((data["kind"], str(data["version"])), (kind, version))
                    self.assertIn(f"{kind}@{version}", case.get("definitions", []))
                    self.assertTrue(data["label"].endswith("(a fixture's own)"), "labelled as a case's own")
            for scheme, version, path in own_files(folder, "schemes"):
                with self.subTest(name, scheme=f"{scheme}@{version}"):
                    data = load_yaml(path)
                    self.assertEqual(schemes.is_valid(json_form(data)) and check_scheme(data), [])
                    self.assertEqual((data["scheme"], str(data["version"])), (scheme, version))
                    self.assertIn(f"{scheme}@{version}", case.get("schemes", []))

    def test_each_definition_of_a_cases_own_with_no_migration_only_loosens(self):
        """versions.md: a version with no migration only loosens the one before it, the case's own or the spec's."""
        for name, folder, case in all_cases():
            for kind, version, _path in own_files(folder, "kinds"):
                data = definition(folder, f"{kind}@{version}")
                if int(version) > 1 and "migration" not in data:
                    with self.subTest(name, definition=f"{kind}@{version}"):
                        self.assertIsNone(tightenings(definition(folder, f"{kind}@{int(version) - 1}"), data))

    def test_each_input_exists(self):
        for name, folder, case in all_cases():
            given = case.get("input", {})
            with self.subTest(name):
                for key in FILE_INPUTS:
                    if key in given:
                        self.assertTrue(os.path.isfile(os.path.join(folder, given[key])), key)
                for rel in model_files(case):
                    self.assertTrue(os.path.isfile(os.path.join(folder, rel)), f"model: {rel}")
                if case["operation"] in REPO_OPERATIONS or "repo" in given:
                    repo = os.path.join(folder, given.get("repo", "repo"))
                    self.assertTrue(os.path.isdir(repo), "the repository")
                    if "file" in given:
                        # A case about a missing artefact gives a file that mustn't exist.
                        missing = any(i["code"] == "missing-artefact" for i in case["expect"]["issues"])
                        self.assertEqual(os.path.isfile(os.path.join(repo, given["file"])), not missing, "file")
                    for path in case["expect"].get("removed", []):
                        self.assertTrue(os.path.isfile(os.path.join(repo, path)), f"removed: {path}")
                        if "files" in case["expect"]:
                            expected = os.path.join(folder, case["expect"]["files"], path)
                            self.assertFalse(os.path.exists(expected), f"both written and removed: {path}")
                if "destination" in given:
                    self.assertTrue(os.path.isdir(os.path.join(folder, given["destination"])), "destination")

    def test_each_model_matches_its_schema(self):
        """conformance.md: a case's model nodes are in the model-node format, each fqn and uid given once."""
        model_schema = schema_validator("model.schema.json")
        found = 0
        for name, folder, case in all_cases():
            if "model" not in case.get("input", {}):
                continue
            found += 1
            models = load_models(folder, case)
            with self.subTest(name):
                bindings = [m["binding"] for m in models]
                self.assertEqual(len(set(bindings)), len(bindings), "one document for each binding")
                self.assertFalse(set(bindings) & set(case["input"].get("unreadable-bindings", [])),
                                 "a binding given and unreadable")
                # Combined, every node's fqn stays unique within its node, and every view id unique, unless
                # the case is about duplicate-view-id (solution-model.md, combining the bindings).
                combined = [n for m in models for n in m["nodes"]]
                self.assertEqual(len({(n["node"], n["fqn"]) for n in combined}), len(combined), "an fqn twice")
                view_ids = [v["id"] for m in models for v in m["views"]]
                duplicate = any(i["code"] == "duplicate-view-id" for i in case["expect"]["issues"])
                self.assertEqual(len(set(view_ids)) < len(view_ids), duplicate, "a view id twice")
            for model in models:
                with self.subTest(name, binding=model["binding"]):
                    self.assertEqual([e.message for e in model_schema.iter_errors(model)], [])
                    nodes = model["nodes"]
                    self.assertEqual(nodes, sorted(nodes, key=lambda n: (n["node"], n["fqn"])), "sorted by node, then fqn")
                    self.assertEqual(len({(n["node"], n["fqn"]) for n in nodes}), len(nodes), "an fqn twice")
                    uids = [n["uid"] for n in nodes if "uid" in n]
                    self.assertEqual(len(set(uids)), len(uids), "a uid twice")
                    for n in nodes:
                        if "parent" in n:
                            self.assertIn((n["node"], n["parent"]), {(m["node"], m["fqn"]) for m in nodes}, n["fqn"])
                            self.assertTrue(n["fqn"].startswith(n["parent"] + "."), n["fqn"])
                        if "tags" in n:
                            self.assertEqual(n["tags"], sorted(n["tags"]))
                    ids = [v["id"] for v in model["views"]]
                    self.assertEqual(ids, sorted(set(ids)), "views sorted by id, each once")
        self.assertGreater(found, 0, "no case gives a model")

    def test_each_model_s_sources_name_what_its_nodes_hold(self):
        """conformance.md: a case's LikeC4 sources and its model nodes agree. No binding runs here, so only
        that each uid, title and view id is in the sources is checked; Eero's binding checks the rest."""
        found = 0
        for name, folder, case in all_cases():
            model = next((m for m in load_models(folder, case) if m["binding"] == "likec4"), None)
            root = os.path.join(folder, "repo", "solution-model")
            sources = [os.path.join(at, f) for at, _dirs, files in os.walk(root) for f in files if f.endswith(".c4")]
            if not model or not sources:
                continue
            found += 1
            text = ""
            for path in sources:
                with open(path, encoding="utf-8") as f:
                    text += f.read()
            with self.subTest(name):
                for node in model["nodes"]:
                    self.assertIn(f"'{node['title']}'", text)
                    if "uid" in node:
                        self.assertIn(f"uid '{node['uid']}'", text)
                self.assertEqual(sorted(re.findall(r"(?m)^\s*(?:dynamic |deployment )?view ([\w-]+)", text)),
                                 [v["id"] for v in model["views"]])
                for view in model["views"]:
                    self.assertIn(f"title '{view['title']}'", text)
        self.assertGreater(found, 0, "no case holds its model's sources")

    def test_each_workflow_s_sources_name_what_its_nodes_hold(self):
        """conformance.md: a case's BPMN files and its workflow nodes agree. No binding runs here, so only
        that each workflow's definitions id, each step's id and name, and each step's lanes are in the files
        is checked; Robinson's binding checks the rest (solution-model.md, workflows)."""
        found = 0
        for name, folder, case in all_cases():
            model = next((m for m in load_models(folder, case) if m["binding"] == "bpmn"), None)
            root = os.path.join(folder, "repo", "workflows")
            sources = [os.path.join(at, f) for at, _dirs, files in os.walk(root) for f in files if f.endswith(".bpmn")]
            if not model:
                continue
            found += 1
            files = {}
            for path in sources:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                files[re.search(r'<bpmn:definitions\b[^>]*\bid="([^"]+)"', text).group(1)] = text
            with self.subTest(name):
                workflows = [n for n in model["nodes"] if "parent" not in n]
                self.assertEqual(sorted(n["fqn"] for n in workflows), sorted(files), "one workflow for each file")
                self.assertEqual(sorted(v["id"] for v in model["views"]), sorted(files), "a view for each workflow")
                for node in model["nodes"]:
                    self.assertEqual(node["node"], "workflow")
                    if "parent" not in node:
                        self.assertEqual(node["workflow-kind"], "process")
                        continue
                    text = files[node["parent"]]
                    step = node["fqn"][len(node["parent"]) + 1:]
                    self.assertNotIn(".", step, "a step's fqn is <workflow id>.<step id>")
                    element = re.search(r'<bpmn:[A-Za-z]+\b[^>]*\bid="%s"[^>]*>' % re.escape(step), text)
                    self.assertIsNotNone(element, node["fqn"])
                    self.assertIn(f'name="{node["title"]}"', element.group(0), node["fqn"])
                    for reference in node.get("elements", []):
                        self.assertIn(f'ratio:element="{reference}"', text, node["fqn"])
        self.assertGreater(found, 0, "no case holds its workflows' sources")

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

    def test_each_format_is_generated_from_the_definition_it_names(self):
        """formats.md: _format.md is generated from the definition alone, so every writer gives the same bytes. Each
        one in a case, input or expected, is exactly the format of the version it records: the case's own, if it has
        one, otherwise the spec's."""
        found = 0
        for name, folder, _case in all_cases():
            for path in files_under(folder, "_format.md"):
                if os.path.basename(path) != "_format.md":
                    continue
                found += 1
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                versioned = re.search(r"^definition: (\S+)$", text, re.M).group(1)
                kind, version = versioned.split("@")
                own = os.path.join(folder, "kinds", kind, f"{version}.yml")
                source = own if os.path.isfile(own) else os.path.join(REPO_ROOT, "kinds", kind, f"{version}.yml")
                with open(source, encoding="utf-8") as f:
                    raw = f.read()
                d = load_yaml(source)
                expected = (f"---\nderived: true\nkind: {kind}\nowner: {d['owner']}\ndefinition: {versioned}\n---\n\n"
                            f"# Format: {d['label']}\n\n{d['description']}\n\n```yaml\n{raw}```\n")
                with self.subTest(os.path.relpath(path, FIXTURES)):
                    self.assertEqual(text, expected)
        self.assertGreater(found, 0)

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
                    fixed = case.get("fixed", {})
                    self.assertEqual(evaluate(case["input"]["method"], case["input"]["values"], fixed.get("today"),
                                              fixed.get("confirmed-by")),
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
                   "cerberus": ".cerberus.yml", "sullivan": ".sullivan.yml", "eero": ".eero.yml"}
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

    def test_each_list_of_fields_to_confirm(self):
        """versions.md: a definition's migration lists its manual-review fields, one version at a time. A scheme's
        lists every factor the artefact holds, at every stage, as re-rating always needs a person."""
        for name, folder, case in all_cases():
            if case["operation"] != "migrate" or "value" not in case["expect"]:
                continue
            target, to = case["input"]["to"].split("@")
            artefact = front_matter(os.path.join(folder, case["input"].get("repo", "repo"), case["input"]["file"]))
            with self.subTest(name):
                if target == artefact["kind"]:
                    start = int(artefact["provenance"]["definition"].split("@")[1])
                    expected = [field for n in range(start + 1, int(to) + 1)
                                for field in definition(folder, f"{target}@{n}").get("migration", {}).get("manual-review", [])]
                else:
                    scheme = load_yaml(os.path.join(folder, "schemes", target, f"{to}.yml"))
                    keys = [(stage["name"] + "-" if i else "") + factor
                            for i, stage in enumerate(scheme["stages"]) for factor in stage["assess"]]
                    expected = [key for key in keys if key in artefact]
                self.assertCountEqual(case["expect"]["value"], list(dict.fromkeys(expected)))


# Codes no fixture expects, and why. A guard has no fixture by design; a deferred code waits on a rule.
AWAITING_A_RULE = {
    "path-in-plugin-tree": "deferred to RAT-282: no page says what a plugin's own tree is",
}


class CoverageTest(unittest.TestCase):
    def test_every_issue_code_is_expected_by_some_fixture(self):
        expected = {issue["code"] for _name, _folder, case in all_cases() for issue in case["expect"]["issues"]}
        self.assertEqual(sorted(set(ISSUES) - expected - set(AWAITING_A_RULE)), [])

    def test_each_code_awaiting_a_rule_is_known_and_still_uncovered(self):
        expected = {issue["code"] for _name, _folder, case in all_cases() for issue in case["expect"]["issues"]}
        for code in AWAITING_A_RULE:
            with self.subTest(code):
                self.assertIn(code, ISSUES)
                self.assertNotIn(code, expected)


if __name__ == "__main__":
    unittest.main()
