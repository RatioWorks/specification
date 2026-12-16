"""Shared helpers for the specification's consistency checks.

These check only that the spec agrees with itself. No implementation imports them.
"""

import calendar
import datetime
import json
import os
import re
import sys

import yaml

sys.dont_write_bytecode = True

REPO_ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), ".."))
SPEC_DIR = os.path.join(REPO_ROOT, "spec")
SCHEMAS_DIR = os.path.join(REPO_ROOT, "schemas")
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


INTERVAL = re.compile(r"^P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)W)?(?:(\d+)D)?$")


def add_interval(date, interval):
    """An ISO 8601 date plus an interval of whole years, months, weeks or days. Years and months first, and a
    month too short for the day gives its last day."""
    years, months, weeks, days = (int(n or 0) for n in INTERVAL.match(interval).groups())
    month = date.month - 1 + months + 12 * years
    year, month = date.year + month // 12, month % 12 + 1
    date = datetime.date(year, month, min(date.day, calendar.monthrange(year, month)[1]))
    return date + datetime.timedelta(weeks=weeks, days=days)


def evaluate(method, values, today=None, confirmed_by=None):
    """The value an operation gives, as definitions.md defines the catalogue: a check on the fixtures' answers.
    None when an input is missing."""
    if not isinstance(method, dict):
        return values.get(method) if isinstance(method, str) else method
    (name, arg), = method.items()
    if name == "person":
        return confirmed_by
    if name in ("product", "sum", "max"):
        operands = [evaluate(operand, values, today) for operand in arg]
        if None in operands:
            return None
        if name == "sum":
            return sum(operands)
        if name == "max":
            return max(operands)
        result = 1
        for operand in operands:
            result *= operand
        return result
    if name == "weighted":
        if any(field not in values for field in arg):
            return None
        return sum(values[field] * weight for field, weight in arg.items())
    if name == "thresholds":
        value, band = evaluate(arg["of"], values, today), None
        if value is None:
            return None
        for band_name, bound in arg["bands"].items():
            if value >= bound:
                band = band_name
        return band
    if name == "lookup":
        table = arg["table"]
        for key in arg["keys"]:
            if values.get(key) not in table:
                return None
            table = table[values[key]]
        return table
    if name == "date-offset":
        start = today if arg["from"] == "today" else values.get(arg["from"])
        interval = evaluate(arg["interval"], values, today) if isinstance(arg["interval"], dict) else arg["interval"]
        if start is None or interval is None:
            return None
        return add_interval(datetime.date.fromisoformat(start), interval).isoformat()
    raise ValueError(f"an operation these checks can't evaluate: {name}")
