"""Shared helpers for the specification's consistency checks.

These check only that the spec agrees with itself. No implementation imports them.
"""

import json
import os
import sys

import yaml

sys.dont_write_bytecode = True

REPO_ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), ".."))
SPEC_DIR = os.path.join(REPO_ROOT, "spec")
SCHEMAS_DIR = os.path.join(REPO_ROOT, "schemas")
EXAMPLES_DIR = os.path.join(REPO_ROOT, "examples")
PROJECT_FILE = ".project.yml"


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_schema(name):
    return load_json(os.path.join(SCHEMAS_DIR, name))


def load_register():
    return load_yaml(os.path.join(REPO_ROOT, "register.yml"))


def front_matter(path):
    """The YAML front matter of a markdown file, as a dict."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not text.startswith("---\n"):
        raise ValueError(f"{path} has no front matter")
    end = text.index("\n---\n", 4)
    return yaml.safe_load(text[4:end])


def files_under(directory, suffix):
    found = []
    for dirpath, _dirnames, filenames in os.walk(directory):
        found.extend(os.path.join(dirpath, n) for n in filenames if n.endswith(suffix))
    return sorted(found)


def json_form(data):
    """Data as JSON sees it: map keys become strings, as YAML's integer keys must before validating."""
    return json.loads(json.dumps(data))


def schema_validator(name):
    """A validator for one of the schemas, with every schema in schemas/ registered by its $id."""
    import jsonschema
    from referencing import Registry, Resource

    resources = []
    for filename in sorted(os.listdir(SCHEMAS_DIR)):
        if filename.endswith(".schema.json"):
            schema = load_schema(filename)
            resources.append((schema["$id"], Resource.from_contents(schema)))
    registry = Registry().with_resources(resources)
    schema = load_schema(name)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema, registry=registry)
