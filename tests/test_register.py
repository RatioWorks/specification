"""The default register is consistent with the spec's rules, and its page lists it."""

import os
import re
import unittest

import jsonschema

from helpers import REPO_ROOT, load_register, load_schema

NAME_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*\Z")
CODE_RE = re.compile(r"^[A-Z]+\Z")
STATUSES = {"agreed", "proposed", "undecided"}

# The 14 directory names fixed on RAT-188 (comment of 29 Nov 2026), with solution-model in place of
# context-scope, building-block-view, runtime-view and deployment-view (D45).
AGREED_NAMES = {
    "architecture-decisions", "assumptions-constraints-dependencies", "glossary", "introduction-goals",
    "principles-concepts", "quality-requirements", "requirements", "risks", "solution-model",
    "solution-strategy", "technical-debt",
}
RETIRED_NAMES = {"context-scope", "building-block-view", "runtime-view", "deployment-view"}
# Names that model references use in place of a kind (identity.md, "Model references").
RESERVED_KINDS = {"element", "deployment", "workflow"}


def all_kinds(register):
    for dname, directory in register["directories"].items():
        for kname, kind in directory["kinds"].items():
            yield dname, directory, kname, kind


class RegisterTest(unittest.TestCase):
    def setUp(self):
        self.register = load_register()

    def test_version(self):
        self.assertEqual(self.register["version"], "2.0")
        with open(os.path.join(REPO_ROOT, "README.md"), encoding="utf-8") as f:
            self.assertIn("**Version 2.2, in force", f.read())

    def test_data_files_are_patterns_in_owned_directories(self):
        found = False
        for dname, directory in self.register["directories"].items():
            patterns = directory.get("data-files")
            if patterns is None:
                continue
            found = True
            with self.subTest(dname):
                self.assertIsNotNone(directory["owner"], "a data file needs the directory's owner")
                self.assertEqual(len(patterns), len(set(patterns)))
                for pattern in patterns:  # spec/repository.md: relative to the directory, never leaving it
                    self.assertFalse(pattern.startswith("/"))
                    self.assertNotIn("..", pattern.split("/"))
        self.assertTrue(found)

    def test_cerberus_kinds(self):
        self.assertEqual(set(self.register["directories"]["security"]["kinds"]), {"control", "threat"})

    def test_agreed_names_are_all_present(self):
        self.assertLessEqual(AGREED_NAMES, set(self.register["directories"]))
        self.assertFalse(RETIRED_NAMES & set(self.register["directories"]))

    def test_no_kind_takes_a_reserved_name(self):
        for _, _, kname, _ in all_kinds(self.register):
            self.assertNotIn(kname, RESERVED_KINDS)

    def test_each_binding_names_one_directory(self):
        """solution-model.md: the model is read from every directory whose entry has `model`, and each
        binding names one directory (D47): the C4 model in solution-model/, the workflows in workflows/."""
        holding = {n: d for n, d in self.register["directories"].items() if "model" in d}
        self.assertEqual({n: (d["owner"], d["model"]["binding"]) for n, d in holding.items()},
                         {"solution-model": ("eero", "likec4"), "workflows": ("robinson", "bpmn")})
        for directory in holding.values():
            self.assertEqual(set(directory["model"]), {"root", "binding"})
            self.assertRegex(directory["model"]["binding"], NAME_RE)
        bindings = [d["model"]["binding"] for d in holding.values()]
        self.assertEqual(len(bindings), len(set(bindings)))

    def test_workflows_hold_only_data_files(self):
        """repository.md, data files: a directory whose owner owns no kind there may hold its data files."""
        workflows = self.register["directories"]["workflows"]
        self.assertEqual(workflows["kinds"], {})
        self.assertEqual(workflows["data-files"], ["**/*.bpmn"])
        self.assertIn("robinson", self.register["plugins"])

    def test_keys_are_kebab_case(self):
        """D11, D24: every key the spec defines is kebab-case. ID codes are values used as keys."""
        def keys(node, path):
            if isinstance(node, dict):
                for key, value in node.items():
                    if path[-1:] not in (["types"], ["folders"], ["shared-codes"]):
                        yield path + [key]
                    yield from keys(value, path + [str(key)])
            elif isinstance(node, list):
                for item in node:
                    yield from keys(item, path)
        for path in keys(self.register, []):
            self.assertRegex(str(path[-1]), NAME_RE, "/".join(map(str, path)))

    def test_names(self):
        names = list(self.register["directories"]) + list(self.register["plugins"])
        names += [k for _, _, k, _ in all_kinds(self.register)]
        for name in names:
            self.assertRegex(name, NAME_RE)

    def test_owners_are_plugins(self):
        plugins = set(self.register["plugins"])
        for dname, directory in self.register["directories"].items():
            self.assertIn(directory["status"], STATUSES, dname)
            if directory["owner"] is not None:
                self.assertIn(directory["owner"], plugins, dname)
        for dname, _, kname, kind in all_kinds(self.register):
            self.assertIn(kind["status"], STATUSES, kname)
            if kind.get("owner") is not None:
                self.assertIn(kind["owner"], plugins, kname)

    def test_kinds_are_unique_and_never_plugin_names(self):
        kinds = [k for _, _, k, _ in all_kinds(self.register)]
        self.assertEqual(len(kinds), len(set(kinds)))
        plugins = set(self.register["plugins"])
        for kind in kinds:
            self.assertNotIn(kind, plugins)
            self.assertNotIn(kind + "s", plugins)

    def test_one_kind_per_directory_or_one_subdirectory_per_kind(self):
        for dname, directory in self.register["directories"].items():
            subs = [k["subdirectory"] for k in directory["kinds"].values()]
            with self.subTest(dname):
                if "." in subs:
                    self.assertEqual(subs, ["."], "a directory holding its kind directly holds only that kind")
                self.assertEqual(len(subs), len(set(subs)))
                for sub in subs:
                    if sub != ".":
                        self.assertRegex(sub, NAME_RE)

    def test_kind_in_a_shared_directory_has_no_type_folders(self):
        for dname, _, kname, kind in all_kinds(self.register):
            if kind["subdirectory"] != ".":
                self.assertNotIn("folders", kind, f"{dname}/{kname}")

    def test_codes(self):
        owner_codes = {}
        code_kinds = {}
        for _, directory, kname, kind in all_kinds(self.register):
            owner = kind.get("owner", directory["owner"])
            types = kind.get("types") or {}
            for code, type_name in types.items():
                self.assertRegex(code, CODE_RE)
                self.assertRegex(type_name, NAME_RE)
                self.assertNotIn(code, owner_codes.setdefault(owner, set()),
                                 f"{code} is used twice by {owner}")
                owner_codes[owner].add(code)
                code_kinds.setdefault(code, []).append(kname)
            if "folders" in kind:
                self.assertEqual(set(kind["folders"]), set(types), kname)
                self.assertIn("type-field", kind, kname)
        shared = {c: sorted(k) for c, k in code_kinds.items() if len(k) > 1}
        self.assertEqual(shared, {c: sorted(k) for c, k in self.register["shared-codes"].items()})
        self.assertNotIn("REQ", code_kinds)

    def test_not_committed_directories_are_not_registered(self):
        for name in self.register["not-committed"]:
            self.assertNotIn(name, self.register["directories"])

    def test_register_page_lists_every_directory(self):
        with open(os.path.join(REPO_ROOT, "register.md"), encoding="utf-8") as f:
            page = f.read()
        for name in self.register["directories"]:
            self.assertIn(f"`{name}/`", page)
        for _, _, kname, _ in all_kinds(self.register):
            self.assertIn(f"`{kname}`", page)

    def test_register_as_a_project_file_is_valid(self):
        """What init would write from the register passes the project-file schema."""
        doc = {"version": self.register["version"], "project-id": "7c1b8a52-3d4e-4f6a-9b01-2e5d8c9a0f13",
               "directories": {n: {"path": n, "owner": d["owner"],
                                   "kinds": {k: v["subdirectory"] for k, v in d["kinds"].items()},
                                   **({"model": d["model"]} if "model" in d else {}),
                                   **({"data-files": d["data-files"]} if "data-files" in d else {})}
                               for n, d in self.register["directories"].items()}}
        jsonschema.validate(doc, load_schema("project-file.schema.json"),
                            cls=jsonschema.Draft202012Validator)


if __name__ == "__main__":
    unittest.main()
