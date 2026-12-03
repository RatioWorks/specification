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
