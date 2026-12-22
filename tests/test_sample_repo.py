"""The sample repository has no errors, and covers what conformance.md says it covers.

These checks read the sample as the spec describes it: the project file, each kind's definition, the scheme the
project chose and the request header. They're checks that the spec agrees with itself, not an implementation.
"""

import datetime
import os
import re
import unittest

from helpers import PROJECT_FILE, REPO_ROOT, evaluate, front_matter, load_json, load_yaml, schema_validator

REPO = os.path.join(REPO_ROOT, "fixtures", "sample-repo", "repo")
# The model's nodes, one document for each binding (solution-model.md): the C4 model and the workflows.
MODELS = [os.path.join(REPO_ROOT, "fixtures", "sample-repo", name) for name in ("model.json", "workflows.json")]
MODEL_NODES = {"element", "deployment", "workflow"}
KINDS = os.path.join(REPO_ROOT, "kinds")
ENVELOPE = ["provenance", "id", "uid", "project-id", "derived-from", "kind", "created", "updated", "updated-by",
            "schemes"]
UID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\Z")
REFERENCE = re.compile(r"(?:(?P<project>[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/)?"
                       r"(?P<kind>[a-z][a-z0-9]*(?:-[a-z0-9]+)*)/(?P<id>[A-Za-z0-9][A-Za-z0-9._-]*)\Z")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
TYPES = {"string": str, "integer": int, "array": list, "object": dict, "boolean": bool}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def body_of(path):
    text = read(path)
    return text[text.index("\n---\n", 4) + 5:]


def sections(body):
    """Each level-2 heading's text, mapped to its content, trimmed."""
    found = {}
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    for heading, content in zip(parts[1::2], parts[2::2]):
        found[heading] = content.split("\n# ")[0].strip()
    return found


def any_front_matter(path):
    """A markdown file's front matter, or {} for one without: a person's note may have none."""
    return front_matter(path) if read(path).startswith("---\n") else {}


def definitions():
    """Each kind's newest definition."""
    found = {}
    for kind in sorted(os.listdir(KINDS)):
        versions = sorted(os.listdir(os.path.join(KINDS, kind)), key=lambda name: int(name.removesuffix(".yml")))
        found[kind] = load_yaml(os.path.join(KINDS, kind, versions[-1]))
    return found


def definition_of(fm):
    """The definition an artefact is checked against: the version it records (versions.md)."""
    recorded = (fm.get("updated-by") or {}).get("definition") or fm["provenance"]["definition"]
    kind, version = recorded.split("@")
    return load_yaml(os.path.join(KINDS, kind, f"{version}.yml"))


class Sample:
    """The sample repository, read once."""

    def __init__(self):
        self.project = load_yaml(os.path.join(REPO, PROJECT_FILE))
        self.models = [load_json(path) for path in MODELS]
        self.model_nodes = {(n["node"], n["fqn"]): n for m in self.models for n in m["nodes"]}
        self.views = [v for m in self.models for v in m["views"]]
        self.definitions = definitions()
        self.schemes = {f"{s['scheme']}@{s['version']}": s for s in load_yaml(os.path.join(REPO, ".schemes.yml"))["schemes"]}
        base = self.project.get("base", ".")
        self.folders = {}
        for entry in self.project["directories"].values():
            for kind, sub in entry["kinds"].items():
                self.folders[kind] = os.path.normpath(os.path.join(base, entry["path"], sub))
        self.locations = self.kind_locations()
        self.artefacts, self.formats, self.identified = {}, [], []
        for dirpath, dirnames, filenames in os.walk(REPO):
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]  # repository.md: at every level
            rel_dir = os.path.normpath(os.path.relpath(dirpath, REPO))
            if rel_dir.split(os.sep)[0] == "working":
                continue
            for filename in filenames:
                if not filename.endswith(".md"):
                    continue
                rel = os.path.normpath(os.path.join(rel_dir, filename))
                fm = any_front_matter(os.path.join(REPO, rel))
                if filename == "_format.md":
                    self.formats.append(rel)
                if "id" in fm or "uid" in fm:
                    self.identified.append(rel)
                if self.is_artefact(rel_dir, filename, fm):
                    self.artefacts[rel] = fm
        self.requests = {os.path.relpath(p, REPO): front_matter(p)
                         for p in sorted(self.walk(os.path.join(REPO, "working")))}

    def kind_locations(self):
        """Each kind's location, as the path rule gives it, mapped to the codes that belong there (repository.md)."""
        locations = {}
        for kind, folder in self.folders.items():
            d = self.definitions.get(kind, {})  # a kind with no definition yet has no codes to match
            if "folders" in d:
                for code, sub in d["folders"].items():
                    locations.setdefault(os.path.normpath(os.path.join(folder, sub)), set()).add(code)
            else:
                locations.setdefault(folder, set()).update(d.get("codes") or d.get("types", {}))
        return locations

    def is_artefact(self, rel_dir, filename, fm):
        """repository.md, which files are artefacts: a candidate named as one, or carrying an id or uid."""
        if rel_dir not in self.locations:
            return False
        named = any(re.match(rf"{re.escape(code)}-[0-9]{{4,}}-.+\.md\Z", filename) for code in self.locations[rel_dir])
        return named or "id" in fm or "uid" in fm

    @staticmethod
    def walk(top):
        for dirpath, _dirs, filenames in os.walk(top):
            yield from (os.path.join(dirpath, f) for f in filenames if f.endswith(".md"))

    def code_of(self, fm):
        return fm["id"].rsplit("-", 1)[0]

    def expected_path(self, fm):
        d = self.definitions[fm["kind"]]
        folder = self.folders[fm["kind"]]
        if "folders" in d:
            folder = os.path.join(folder, d["folders"][self.code_of(fm)])
        return folder

    def resolve(self, reference):
        """The artefact a reference names in this project, or None. A reference to another project gives 'other'."""
        match = REFERENCE.match(reference)
        if not match:
            return None
        if match["kind"] in MODEL_NODES:  # identity.md, model references: never qualified
            node = self.model_nodes.get((match["kind"], match["id"]))
            return None if match["project"] or node is None else node
        if match["project"] and match["project"] != self.project["project-id"]:
            return "other"
        found = [rel for rel, fm in self.artefacts.items() if fm["kind"] == match["kind"] and fm["id"] == match["id"]]
        return found[0] if len(found) == 1 else None

    def assessment_fields(self, fm):
        """Every key the artefact's recorded schemes add, with the values the scheme computes for its outputs."""
        keys, computed = set(), {}
        for _assessment, versioned in (fm.get("schemes") or {}).items():
            scheme = self.schemes[versioned]
            values = {}
            for i, stage in enumerate(scheme["stages"]):
                prefix = "" if i == 0 else stage["name"] + "-"
                for factor in stage["assess"]:
                    keys.add(prefix + factor)
                    if prefix + factor in fm:
                        values[factor] = fm[prefix + factor]
                out, tier = prefix + scheme["output"]["field"], prefix + "tier"
                keys.update({out, tier})
                if stage.get("optional") and not any(prefix + f in fm for f in stage["assess"]):
                    continue
                rating = evaluate(scheme["output"]["method"], values)
                computed[out] = rating
                levels = {lv["value"]: lv for lv in scheme["scales"][scheme["output"]["scale"]]["levels"]}
                computed[tier] = levels[rating]["tier"]
        return keys, computed


SAMPLE = Sample()


class ArtefactTest(unittest.TestCase):
    def each(self):
        for rel, fm in sorted(SAMPLE.artefacts.items()):
            with self.subTest(rel):
                yield rel, fm, definition_of(fm)

    def test_identity(self):
        uids, ids = set(), set()
        for rel, fm, d in self.each():
            for key in ("id", "uid", "project-id", "kind"):
                self.assertIn(key, fm)
            self.assertRegex(fm["uid"], UID)
            self.assertEqual(fm["project-id"], SAMPLE.project["project-id"])
            codes = d.get("types") or {c: None for c in d["codes"]}
            self.assertIn(SAMPLE.code_of(fm), codes)
            self.assertRegex(fm["id"], r"^[A-Z]+-[0-9]{4,}$")
            if "type-field" in d:
                type_value = fm[d["type-field"]]
                self.assertIn(type_value, (SAMPLE.code_of(fm), d["types"][SAMPLE.code_of(fm)]))
            self.assertNotIn(fm["uid"], uids)
            self.assertNotIn((fm["kind"], fm["id"]), ids)
            uids.add(fm["uid"])
            ids.add((fm["kind"], fm["id"]))

    def test_every_file_with_an_identity_is_an_artefact_where_it_should_be(self):
        """Readers ignore a file with an identity outside a kind's location, so the sample mustn't have one."""
        self.assertEqual(sorted(SAMPLE.identified), sorted(SAMPLE.artefacts))

    def test_each_artefact_is_where_the_path_rule_puts_it(self):
        for rel, fm, _d in self.each():
            self.assertEqual(os.path.dirname(rel), SAMPLE.expected_path(fm))
            self.assertTrue(os.path.basename(rel).startswith(fm["id"] + "-"))

    def test_the_envelope_comes_first_in_order_and_provenance_names_the_definition(self):
        for rel, fm, d in self.each():
            keys = [k for k in fm if k in ENVELOPE]
            self.assertEqual(keys, [k for k in ENVELOPE if k in fm])
            self.assertEqual(list(fm)[:len(keys)], keys)
            self.assertRegex(fm["provenance"]["definition"], rf"^{re.escape(fm['kind'])}@[1-9][0-9]*$")
            if "writer" in fm["provenance"]:  # provenance.md: another writer gives the owner's name alone
                self.assertEqual(fm["provenance"]["plugin"], d["owner"])
                self.assertRegex(fm["provenance"]["writer"], r"^[a-z][a-z0-9-]* [0-9]")
            else:
                self.assertRegex(fm["provenance"]["plugin"], rf"^{re.escape(d['owner'])} v[0-9]")
            for key in ("created", "updated"):
                if key in fm:
                    self.assertIsInstance(fm[key], str, "dates are quoted")
                    self.assertRegex(fm[key], DATE)
            if "updated-by" in fm:
                self.assertIn("updated", fm)
                self.assertEqual(fm["updated-by"]["plugin"], d["owner"])
                self.assertEqual(fm["updated-by"]["definition"], f"{fm['kind']}@{d['version']}")

    def test_the_kinds_fields_follow_the_envelope_in_the_definitions_order(self):
        for rel, fm, d in self.each():
            assessment, _ = SAMPLE.assessment_fields(fm)
            order = []
            for name in d["fields"]:
                order += [name, name + "-pending"]
            own = [k for k in fm if k not in ENVELOPE and k not in assessment]
            self.assertEqual(own, sorted(own, key=order.index))

    def test_each_field_is_declared_and_valid(self):
        for rel, fm, d in self.each():
            assessment, _ = SAMPLE.assessment_fields(fm)
            body = sections(body_of(os.path.join(REPO, rel)))
            links = d.get("links", {})
            for key, value in fm.items():
                if key in ENVELOPE or key in assessment:
                    continue
                if key.endswith("-pending"):
                    self.assertTrue(links.get(key[:-8], {}).get("placeholders"), key)
                    continue
                self.assertIn(key, d["fields"])
                field = d["fields"][key]
                self.assertNotIn("body", field, f"{key} is a body field")
                self.assertIsInstance(value, TYPES[field["type"]], key)
                if "enum" in field:
                    self.assertIn(value, field["enum"], key)
                if field.get("format") == "date":
                    self.assertRegex(value, DATE)
                    datetime.date.fromisoformat(value)
            for name in d["required"]:
                field = d["fields"].get(name, {})
                if "body" in field:
                    self.assertTrue(body.get(field["body"]), f"required body field {name}")
                elif name not in assessment:
                    self.assertIn(name, fm, name)

    def test_the_body(self):
        for rel, fm, d in self.each():
            body = body_of(os.path.join(REPO, rel))
            self.assertTrue(body.startswith("\n# "), "one blank line, then the top heading")
            title = fm[d.get("title-field", "title")]
            self.assertEqual(body.splitlines()[1], f"# {fm['id']} — {title}")
            declared = {f["body"] for f in d["fields"].values() if "body" in f}
            found = sections(body)
            for heading in found:
                if heading != "Change log":
                    self.assertIn(heading, declared)
            self.assertEqual(list(found)[-1] == "Change log", bool(d.get("change-log")), "the change log comes last")
            if d.get("change-log"):
                rows = [r for r in found["Change log"].splitlines()[2:]]
                self.assertTrue(rows)
                self.assertEqual(rows[0].split(" | ")[:2], [f"| {fm['created']}", "Created"])
                dates = [r.split(" | ")[0][2:] for r in rows]
                self.assertEqual(dates, sorted(dates))
                self.assertEqual(dates[-1], fm.get("updated", fm["created"]))
            self.assertTrue(read(os.path.join(REPO, rel)).endswith("\n"))

    def test_each_reference_resolves_to_a_kind_its_field_allows(self):
        for rel, fm, d in self.each():
            for field, link in d.get("links", {}).items():
                value = fm.get(field, [])
                for reference in [value] if isinstance(value, str) else value:
                    target = SAMPLE.resolve(reference)
                    self.assertIsNotNone(target, reference)
                    if target == "other":
                        continue
                    if isinstance(target, dict):  # a model node: only a field that names its node allows it
                        self.assertIn(target["node"], link["targets"], reference)
                        self.assertNotEqual(target.get("lifecycle"), "retired", reference)
                    elif link["targets"] != "any":
                        self.assertIn(SAMPLE.artefacts[target]["kind"], link["targets"], reference)

    def test_stored_outputs_are_what_the_recorded_scheme_computes(self):
        for rel, fm, _d in self.each():
            _keys, computed = SAMPLE.assessment_fields(fm)
            for key, value in computed.items():
                self.assertEqual(fm.get(key), value, key)
            for versioned in (fm.get("schemes") or {}).values():
                self.assertIn(versioned, SAMPLE.schemes)

    def test_review_date_is_the_default_from_the_rating_at_creation(self):
        for rel, fm, _d in self.each():
            if fm["kind"] != "risk":
                continue
            scheme = SAMPLE.schemes[fm["schemes"]["risk"]]
            months = int(scheme["tables"]["review-interval"][fm["rating"]][1:-1])
            created = datetime.date.fromisoformat(fm["created"])
            month = created.month - 1 + months
            due = created.replace(year=created.year + month // 12, month=month % 12 + 1)
            self.assertEqual(fm["review-date"], due.isoformat())


class ProjectTest(unittest.TestCase):
    def test_the_project_file_is_valid(self):
        self.assertEqual(list(schema_validator("project-file.schema.json").iter_errors(SAMPLE.project)), [])

    def test_the_schemes_file_holds_the_chosen_scheme_as_the_library_has_it(self):
        from helpers import json_form
        doc = load_yaml(os.path.join(REPO, ".schemes.yml"))
        self.assertEqual(list(schema_validator("schemes-file.schema.json").iter_errors(json_form(doc))), [])
        for assessment, scheme in SAMPLE.project["assessments"].items():
            versions = [v for v in SAMPLE.schemes if v.split("@")[0] == scheme]
            self.assertTrue(versions, assessment)
            for versioned in versions:
                name, n = versioned.split("@")
                self.assertEqual(SAMPLE.schemes[versioned], load_yaml(os.path.join(REPO_ROOT, "schemes", name, f"{n}.yml")))

    def test_each_plugin_is_recorded_where_its_kinds_live(self):
        for plugin, entry in SAMPLE.project["plugins"].items():
            for kind, path in entry["kinds"].items():
                with self.subTest(plugin=plugin, kind=kind):
                    self.assertEqual(SAMPLE.definitions[kind]["owner"], plugin)
                    self.assertEqual(os.path.normpath(path), SAMPLE.folders[kind])

    def test_no_counter_is_behind_the_files(self):
        configs = {"needs": ".needs.yml", "chesterton": ".chesterton.yml", "whiskey-tango": ".risks.yml",
                   "cerberus": ".cerberus.yml", "sullivan": ".sullivan.yml", "eero": ".eero.yml"}
        highest = {}
        for fm in SAMPLE.artefacts.values():
            owner = SAMPLE.definitions[fm["kind"]]["owner"]
            key = (owner, SAMPLE.code_of(fm))
            highest[key] = max(highest.get(key, 0), int(fm["id"].rsplit("-", 1)[1]))
        for (owner, code), number in highest.items():
            with self.subTest(owner=owner, code=code):
                counters = load_yaml(os.path.join(REPO, configs[owner]))["id-counters"]
                self.assertGreaterEqual(counters[code], number)

    def test_each_format_is_generated_from_its_definition(self):
        kinds_present = {fm["kind"] for fm in SAMPLE.artefacts.values()}
        self.assertEqual(sorted(os.path.dirname(p) for p in SAMPLE.formats),
                         sorted(SAMPLE.folders[k] for k in kinds_present))
        for rel in SAMPLE.formats:
            kind = next(k for k in kinds_present if SAMPLE.folders[k] == os.path.dirname(rel))
            d = SAMPLE.definitions[kind]
            raw = read(os.path.join(KINDS, kind, f"{d['version']}.yml"))
            expected = (f"---\nderived: true\nkind: {kind}\nowner: {d['owner']}\ndefinition: {kind}@{d['version']}\n---\n\n"
                        f"# Format: {d['label']}\n\n{d['description']}\n\n```yaml\n{raw}```\n")
            with self.subTest(rel):
                self.assertEqual(read(os.path.join(REPO, rel)), expected)


class RequestTest(unittest.TestCase):
    def test_each_request_is_valid_and_points_at_what_exists(self):
        validator = schema_validator("request-header.schema.json")
        for rel, fm in SAMPLE.requests.items():
            with self.subTest(rel):
                self.assertEqual(list(validator.iter_errors(fm)), [])
                self.assertEqual(fm["project-id"], SAMPLE.project["project-id"])
                for reference in fm["raised-for"]:
                    self.assertIsNotNone(SAMPLE.resolve(reference), reference)
                if fm["status"] == "completed":
                    made = SAMPLE.artefacts[SAMPLE.resolve(fm["completed-artefact"])]
                    cited = {r for v in made.values() if isinstance(v, list) for r in v if isinstance(r, str)}
                    self.assertLessEqual(set(fm["raised-for"]), cited, "the artefact cites every raised-for record")


class CoverageTest(unittest.TestCase):
    """What conformance.md says the sample covers."""

    def links_used(self):
        used = set()
        for fm in SAMPLE.artefacts.values():
            d = definition_of(fm)
            for field, link in d.get("links", {}).items():
                if fm.get(field):
                    used.add(link.get("relationship", field))
        return used

    def test_every_core_relationship_is_used(self):
        relationships = load_yaml(os.path.join(REPO_ROOT, "relationships.yml"))["relationships"]
        core = {name for name, r in relationships.items() if "owner" not in r}
        self.assertLessEqual(core, self.links_used())

    def test_a_placeholder(self):
        self.assertTrue(any(k.endswith("-pending") for fm in SAMPLE.artefacts.values() for k in fm))

    def test_every_lifecycle_category(self):
        seen = set()
        for fm in SAMPLE.artefacts.values():
            d = definition_of(fm)
            seen.add(d["lifecycle"]["categories"].get(fm.get("status")))
        self.assertLessEqual({"proposed", "active", "done", "retired"}, seen)

    def test_stored_derived_values(self):
        self.assertTrue(any(SAMPLE.assessment_fields(fm)[1] for fm in SAMPLE.artefacts.values()))

    def test_a_reference_to_another_project(self):
        refs = [r for fm in SAMPLE.artefacts.values() for v in fm.values() if isinstance(v, list)
                for r in v if isinstance(r, str) and SAMPLE.resolve(r) == "other"]
        self.assertTrue(refs)

    def test_requests_of_every_status(self):
        self.assertEqual({fm["status"] for fm in SAMPLE.requests.values()}, {"open", "completed", "declined"})

    def test_every_agreed_kind_with_a_definition(self):
        self.assertEqual({fm["kind"] for fm in SAMPLE.artefacts.values()}, set(SAMPLE.definitions))

    def test_the_model(self):
        """solution-model.md: the sample's model nodes are valid, linked to, and each view presented once."""
        for model in SAMPLE.models:
            self.assertEqual(list(schema_validator("model.schema.json").iter_errors(model)), [])
        self.assertEqual(sorted(m["binding"] for m in SAMPLE.models), ["bpmn", "likec4"])
        linked = {SAMPLE.resolve(r)["fqn"] for fm in SAMPLE.artefacts.values() for v in fm.values()
                  for r in ([v] if isinstance(v, str) else v if isinstance(v, list) else [])
                  if isinstance(r, str) and r.split("/")[0] in MODEL_NODES}
        self.assertTrue(linked)
        self.assertTrue(any(r.startswith("deployment/") for fm in SAMPLE.artefacts.values()
                            for r in fm.get("elements", [])), "a link to a deployment node")
        presented = [entry["view"] for fm in SAMPLE.artefacts.values() if fm["kind"] == "architecture-view"
                     for entry in fm.get("diagrams", []) if "view" in entry]
        self.assertEqual(sorted(presented), sorted(v["id"] for v in SAMPLE.views))

    def test_the_workflow(self):
        """solution-model.md, workflows: a step is linked to, its lanes point at elements the C4 model has, and
        the view that presents it is a runtime view, written by Robinson in Eero's kind, with no scope, because
        no one element contains every lane's."""
        self.assertTrue(any(r.startswith("workflow/") for fm in SAMPLE.artefacts.values()
                            for r in fm.get("elements", [])), "a link to a workflow step")
        for node in SAMPLE.model_nodes.values():
            for reference in node.get("elements", []):
                self.assertIn(tuple(reference.split("/", 1)), SAMPLE.model_nodes, reference)
        workflows = {v["id"] for v in SAMPLE.views if v["view-kind"] == "workflow"}
        views = [fm for fm in SAMPLE.artefacts.values() if fm["kind"] == "architecture-view"
                 and any(entry.get("view") in workflows for entry in fm.get("diagrams", []))]
        self.assertTrue(views)
        for fm in views:
            self.assertEqual(fm["type"], "runtime")
            self.assertEqual(fm["provenance"]["plugin"], "eero")
            self.assertTrue(fm["provenance"]["writer"].startswith("robinson "))
            self.assertNotIn("scope", fm)
            self.assertNotIn("level", fm)


if __name__ == "__main__":
    unittest.main()
