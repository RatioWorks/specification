"""The graph schema and the case.yml schema, and every fixture's case.yml."""

import copy
import os
import re
import unittest

from helpers import REPO_ROOT, SPEC_DIR, files_under, json_form, load_yaml, schema_validator

PROJECT = "7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13"
OTHER_PROJECT = "1d2e3f40-5a6b-4c7d-8e9f-0a1b2c3d4e5f"
UID_A = "3f0e9a54-6c1d-4b7e-8a25-91d4c7e0b362"
UID_B = "9d2e4c61-0b7a-4f3e-a1c5-7e8f9a0b1c2d"
UID_GONE = "5b6c7d8e-9f0a-4b1c-8d2e-3f4a5b6c7d8e"
PATH_C = "requirements/functional/FR-0007-export-the-ledger.md"
UID_E = "2a3b4c5d-6e7f-4a8b-9c0d-1e2f3a4b5c6d"


def artefact(key, path, **extra):
    node = {"key": key, "node": "artefact", "kind": "requirement", "project-id": PROJECT, "path": path,
            "front-matter": {"kind": "requirement"}, "body": {}, "derived": {}, "issues": []}
    node.update(extra)
    return node


def sample_graph():
    """A small graph with every kind of node and edge."""
    return {
        "spec-version": "2.0",
        "project-id": PROJECT,
        "nodes": [
            artefact(UID_A, "requirements/functional/FR-0042-approve.md", uid=UID_A, id="FR-0042",
                     category="active", body={"description": "A buyer submits a requisition."},
                     derived={"child-count": 1}),
            artefact(UID_B, "requirements/functional/FR-0043-reject.md", uid=UID_B, id="FR-0043"),
            {"key": "external:" + OTHER_PROJECT + "/adr/ADR-0007", "node": "external",
             "project-id": OTHER_PROJECT, "kind": "adr", "id": "ADR-0007"},
            {"key": "external:" + UID_GONE, "node": "external", "uid": UID_GONE},
            {"key": "missing:requirement/FR-0099", "node": "missing", "kind": "requirement", "id": "FR-0099"},
            artefact("path:" + PATH_C, PATH_C, id="FR-0007",
                     issues=[{"code": "missing-uid", "level": "error"}], **{"x-workbench": {"pinned": True}}),
            {"key": "pending:" + UID_A + "/stakeholders/Head of Procurement", "node": "placeholder",
             "kind": "stakeholder", "label": "Head of Procurement"},
            {"key": "request:working/risks/cerberus-CTL-0031-data-held-in-sweden.md", "node": "request",
             "path": "working/risks/cerberus-CTL-0031-data-held-in-sweden.md", "status": "open"},
            {"key": UID_E, "node": "element", "uid": UID_E, "fqn": "close.reconciler", "parent": "close",
             "c4-kind": "container", "title": "Reconciliation engine", "lifecycle": "current", "option": False},
            {"key": "deployment:prod.vm", "node": "deployment", "fqn": "prod.vm", "parent": "prod",
             "c4-kind": "vm", "title": "Managed VM", "option": False},
            {"key": "pending:" + UID_A + "/elements/Evidence archive", "node": "placeholder", "model": True,
             "label": "Evidence archive"},
            {"key": "missing:element/close.archive", "node": "missing", "kind": "element", "id": "close.archive"},
        ],
        "edges": [
            {"from": UID_A, "to": UID_B, "relationship": "parents", "origin": "declared", "layer": "artefact"},
            {"from": UID_B, "to": UID_A, "relationship": "children", "origin": "derived", "layer": "artefact"},
            {"from": UID_B, "to": "external:" + UID_GONE, "relationship": "derived-from",
             "origin": "declared", "layer": "lineage"},
            {"from": "request:working/risks/cerberus-CTL-0031-data-held-in-sweden.md", "to": UID_A,
             "relationship": "raised-for", "origin": "declared", "layer": "request"},
            {"from": UID_A, "to": UID_E, "relationship": "allocated-to", "origin": "declared", "layer": "artefact"},
            {"from": UID_E, "to": UID_A, "relationship": "allocated", "origin": "derived", "layer": "artefact"},
        ],
        "issues": [{"code": "duplicate-id", "level": "error",
                    "paths": ["requirements/functional/FR-0042-a.md", "requirements/functional/FR-0042-b.md"]},
                   {"code": "view-presented-twice", "level": "warning", "view": "close-platform",
                    "paths": ["solution-model/architecture-views/BBV-0001-a.md",
                              "solution-model/architecture-views/BBV-0002-b.md"]},
                   {"code": "view-without-artefact", "level": "info", "view": "context"}],
        "x-workbench": {"generated": "2026-12-04T10:00:00Z"},
    }


class GraphSchemaTest(unittest.TestCase):
    def setUp(self):
        self.v = schema_validator("graph.schema.json")

    def ok(self, doc):
        self.assertEqual([e.message for e in self.v.iter_errors(doc)], [])

    def bad(self, doc):
        self.assertFalse(self.v.is_valid(doc), "should be invalid")

    def changed(self, change):
        doc = copy.deepcopy(sample_graph())
        change(doc)
        return doc

    def test_the_sample_is_valid(self):
        self.ok(sample_graph())

    def test_an_artefact_is_keyed_by_uid_or_path_only(self):
        self.bad(self.changed(lambda d: d["nodes"][0].update(key="FR-0042")))
        self.bad(self.changed(lambda d: d["nodes"][0].update(key="path:/abs/path.md")))

    def test_each_kind_of_node_holds_only_its_own_keys(self):
        self.bad(self.changed(lambda d: d["nodes"][6].update(uid=UID_A)))            # placeholder
        self.bad(self.changed(lambda d: d["nodes"][3].update(kind="adr")))           # external by uid
        self.bad(self.changed(lambda d: d["nodes"][4].pop("id")))                    # missing
        self.bad(self.changed(lambda d: d["nodes"][7].pop("status")))                # request
        self.bad(self.changed(lambda d: d["nodes"][0].update(colour="blue")))        # artefact
        self.bad(self.changed(lambda d: d["nodes"][0].update(node="stub")))

    def test_model_nodes(self):
        self.bad(self.changed(lambda d: d["nodes"][8].pop("fqn")))
        self.bad(self.changed(lambda d: d["nodes"][8].update(kind="requirement")))      # not an artefact
        self.bad(self.changed(lambda d: d["nodes"][8].update(lifecycle="deprecated")))
        self.bad(self.changed(lambda d: d["nodes"][9].update(key="prod.vm")))           # keyed by uid or <node>:<fqn>
        self.bad(self.changed(lambda d: d["nodes"][9].update(key="path:prod.vm")))
        self.bad(self.changed(lambda d: d["nodes"][9].pop("option")))
        self.bad(self.changed(lambda d: d["nodes"][10].update(kind="element")))        # a model placeholder has no kind
        self.bad(self.changed(lambda d: d["nodes"][10].pop("model")))
        self.bad(self.changed(lambda d: d["issues"][2].update(view="")))

    def test_edges_name_their_layer_and_origin(self):
        self.bad(self.changed(lambda d: d["edges"][0].pop("origin")))
        self.bad(self.changed(lambda d: d["edges"][2].update(relationship="parents")))   # lineage
        self.bad(self.changed(lambda d: d["edges"][3].update(relationship="related")))   # request
        self.bad(self.changed(lambda d: d["edges"][0].update(note="why")))
        self.bad(self.changed(lambda d: d["edges"][0].update(**{"x-workbench": {}})))

    def test_issues_have_a_code_and_a_level(self):
        self.bad(self.changed(lambda d: d["issues"][0].update(level="fatal")))
        self.bad(self.changed(lambda d: d["issues"][0].update(message="words")))
        self.bad(self.changed(lambda d: d["nodes"][5]["issues"][0].pop("level")))

    def test_only_x_keys_are_extra(self):
        self.bad(self.changed(lambda d: d.update(generated="2026-12-04")))
        self.bad(self.changed(lambda d: d.pop("issues")))
        self.ok(self.changed(lambda d: d["nodes"][0].update(**{"x-exporter": {"jira": "ABC-1"}})))


CONFORMANCE_EXAMPLE_RE = re.compile(r"### `case.yml`.*?```yaml\n(.*?)```", re.S)


class CaseSchemaTest(unittest.TestCase):
    def setUp(self):
        self.v = schema_validator("case.schema.json")

    def errors(self, doc):
        return [e.message for e in self.v.iter_errors(json_form(doc))]

    def test_every_fixture_case_is_valid(self):
        cases = [p for p in files_under(os.path.join(REPO_ROOT, "fixtures"), "case.yml")]
        self.assertTrue(cases)
        for path in cases:
            with self.subTest(os.path.relpath(path, REPO_ROOT)):
                self.assertEqual(self.errors(load_yaml(path)), [])

    def test_every_definition_a_case_names_exists(self):
        for path in files_under(os.path.join(REPO_ROOT, "fixtures"), "case.yml"):
            for name in load_yaml(path).get("definitions", []):
                kind, version = name.split("@")
                with self.subTest(os.path.relpath(path, REPO_ROOT), definition=name):
                    self.assertTrue(any(os.path.isfile(os.path.join(root, "kinds", kind, f"{version}.yml"))
                                        for root in (os.path.dirname(path), REPO_ROOT)))

    def test_the_page_example_is_valid(self):
        with open(os.path.join(SPEC_DIR, "conformance.md"), encoding="utf-8") as f:
            import yaml
            example = yaml.safe_load(CONFORMANCE_EXAMPLE_RE.search(f.read()).group(1))
        self.assertEqual(self.errors(example), [])

    def test_operations_need_their_inputs_and_results(self):
        base = {"operation": "transition", "description": "x",
                "input": {"file": "a.md", "status": "approved"}, "expect": {"result": "ok", "issues": []}}
        self.assertEqual(self.errors(base), [])
        resolving = {**base, "operation": "link",                               # link may resolve a placeholder
                     "input": {"file": "a.md", "field": "stakeholders", "reference": "stakeholder/STK-0001", "pending": "x"}}
        self.assertEqual(self.errors(resolving), [])
        bad = [
            {**base, "operation": "rename"},
            {**base, "expect": {"issues": []}},                                   # a writer op needs result
            {**base, "input": {"file": "a.md"}},                                  # transition needs status
            {**base, "operation": "link", "input": {"file": "a.md", "field": "parents"}},
            {**base, "operation": "unlink",                                       # unlink takes one or the other
             "input": {"file": "a.md", "field": "parents", "reference": "requirement/FR-0001", "pending": "x"}},
            {**base, "input": {**base["input"], "colour": "blue"}},
            {**base, "expect": {"result": "ok"}},                                 # issues are always given
            {**base, "operation": "derive", "input": {"method": {"sum": ["a", "b"]}, "values": {}},
             "expect": {"issues": []}},                                           # derive needs a value
            {**base, "fixed": {"today": "5 Dec 2026"}},
            {**base, "definitions": ["requirement"]},
        ]
        for doc in bad:
            with self.subTest(doc=doc):
                self.assertNotEqual(self.errors(doc), [])


if __name__ == "__main__":
    unittest.main()
