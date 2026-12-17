"""The rules that make a definition invalid beyond its meta-schema (spec/definitions.md).

CI uses these to check the definitions in kinds/, and to check that each
definitions/ fixture breaks the rule it says it breaks. No implementation
imports this: each one implements the rules from the page.
"""

ENVELOPE = {
    "provenance", "id", "uid", "project-id", "derived-from", "kind",
    "created", "updated", "updated-by", "schemes", "derived",
}
# What a date-offset may start from besides a declared date field: the clock, and the envelope's dates.
DATE_STARTS = {"today", "created", "updated"}
OPERATIONS = {"lookup", "count", "date-offset", "via", "product", "sum", "weighted", "max", "thresholds", "person"}


def enum_of(field):
    """The values of an enumerated field, or of a list whose items are an enum."""
    if "enum" in field:
        return field["enum"]
    items = field.get("items")
    if isinstance(items, dict) and "enum" in items:
        return items["enum"]
    return None


def is_operation(value):
    return isinstance(value, dict) and len(value) == 1 and next(iter(value)) in OPERATIONS


def walk(op):
    """Yield (operation name, its arguments) for op and every operation nested in it."""
    if not is_operation(op):
        return
    name, args = next(iter(op.items()))
    yield name, args
    children = []
    if name in ("product", "sum", "max"):
        children = args
    elif name == "thresholds":
        children = [args["of"]]
    elif name == "date-offset":
        children = [args["from"], args["interval"]]
    for child in children:
        yield from walk(child)


def field_names_in(op):
    """Every field an operation reads."""
    names = set()
    for name, args in walk(op):
        if name == "lookup":
            names.update(args["keys"])
        elif name == "via":
            names.add(args["link"])
        elif name == "weighted":
            names.update(args)
        elif name in ("product", "sum", "max"):
            names.update(a for a in args if isinstance(a, str))
        elif name == "thresholds" and isinstance(args["of"], str):
            names.add(args["of"])
        elif name == "date-offset" and isinstance(args["from"], str) and args["from"] not in DATE_STARTS:
            names.add(args["from"])
    return names


def table_is_complete(table, levels):
    if not levels:
        return True
    if not isinstance(table, dict):
        return False
    keys = {str(k) for k in table}
    if keys != {str(v) for v in levels[0]}:
        return False
    return all(table_is_complete(v, levels[1:]) for v in table.values())


def has_cycle(graph):
    state = {}

    def visit(node):
        state[node] = "open"
        for nxt in graph.get(node, ()):
            if state.get(nxt) == "open" or (nxt not in state and visit(nxt)):
                return True
        state[node] = "done"
        return False

    return any(node not in state and visit(node) for node in graph)


def check(defn, relationships):
    """The codes a definition breaks, beyond its meta-schema, sorted."""
    issues = set()
    fields = defn["fields"]
    links = defn.get("links", {})
    assessments = defn.get("assessments", {})

    assessed = []
    for a in assessments.values():
        assessed.extend(a["requires"]["factors"])
        assessed.append(a["requires"]["output"])
    known = set(fields) | set(assessed)

    def need(name, among=known):
        if name not in among:
            issues.add("undeclared-field-reference")

    # Names that must be declared fields
    need(defn.get("title-field", "title"), fields)
    if "type-field" in defn:
        need(defn["type-field"], fields)
    for name in defn.get("required", []) + defn.get("summary-fields", []):
        need(name)
    for names in list(defn.get("expected", {}).values()) + list(defn.get("gates", {}).values()):
        for name in names:
            need(name)
    for name in links:
        need(name, fields)
    lifecycle = defn.get("lifecycle")
    status_field = lifecycle.get("field", "status") if lifecycle else None
    if lifecycle:
        need(status_field, fields)
        for moves in lifecycle.get("transitions", {}).values():
            for move in moves:
                for name in move.get("requires", []):
                    need(name)
    migration = defn.get("migration", {})
    for name in (list(migration.get("rename", {}).values()) + migration.get("manual-review", [])
                 + list(migration.get("map", {})) + list(migration.get("set", {}))):
        need(name)

    operations = []
    for fname, field in fields.items():
        for key in ("derived", "default"):
            if is_operation(field.get(key)):
                operations.append((fname, key, field, field[key]))
    for fname, value in migration.get("set", {}).items():
        if is_operation(value):
            operations.append((fname, "set", fields.get(fname, {}), value))
    for _fname, _key, _field, op in operations:
        for name in field_names_in(op):
            need(name)

    # Values that must be declared
    for field in fields.values():
        if "labels" in field:
            values = enum_of(field)
            if values is None or not {str(k) for k in field["labels"]} <= {str(v) for v in values}:
                issues.add("undeclared-value")
    if "folders" in defn and not set(defn["folders"]) <= set(defn.get("types", {})):
        issues.add("undeclared-value")
    if "types" in defn and defn.get("type-field") in fields:
        values = enum_of(fields[defn["type-field"]])
        types = defn["types"]
        if values is None or set(values) not in (set(types), set(types.values())):
            issues.add("undeclared-value")

    # The lifecycle
    if "gates" in defn and not lifecycle:
        issues.add("invalid-lifecycle")
    if "expected" in defn and not (lifecycle and "categories" in lifecycle):
        issues.add("invalid-lifecycle")
    if lifecycle and status_field in fields:
        field = fields[status_field]
        statuses = field.get("enum")
        if statuses is None or field.get("type") != "string":
            issues.add("invalid-lifecycle")
        else:
            named = [lifecycle["starting-status"]] + lifecycle.get("create-statuses", [])
            named += list(lifecycle.get("categories", {}))
            named += list(defn.get("gates", {}))
            for frm, moves in lifecycle.get("transitions", {}).items():
                named.append(frm)
                named.extend(m["to"] for m in moves)
            if not set(named) <= set(statuses):
                issues.add("invalid-lifecycle")
            if "categories" in lifecycle and set(lifecycle["categories"]) != set(statuses):
                issues.add("invalid-lifecycle")

    # Link fields
    vocabulary = set(relationships)
    inverses = {r["inverse"] for r in relationships.values() if "inverse" in r}
    for name, link in links.items():
        if link.get("relationship", name) not in vocabulary:
            issues.add("unknown-relationship")
        field = fields.get(name)
        if field is None:
            continue
        single = field.get("type") == "string"
        many = field.get("type") == "array" and isinstance(field.get("items"), dict) \
            and field["items"].get("type") == "string"
        if not (single or many):
            issues.add("invalid-link-field")

    # Operations
    graph = {}
    for fname, key, field, op in operations:
        nested = [name for name, _args in walk(op)][1:]
        if "person" in nested or (key != "default" and "person" in op):
            issues.add("invalid-operation")
        if key == "derived":
            graph[fname] = {n for n in field_names_in(op) if n in fields}
        for name, args in walk(op):
            if name == "count":
                if args["relationship"] not in vocabulary | inverses:
                    issues.add("unknown-relationship")
                if key == "derived" and field.get("stored"):
                    issues.add("invalid-operation")
            elif name == "via":
                target = fields.get(args["link"])
                if args["link"] not in links or (target and target.get("type") != "string"):
                    issues.add("invalid-operation")
                if key == "derived" and field.get("stored"):
                    issues.add("invalid-operation")
            elif name == "thresholds":
                bounds = list(args["bands"].values())
                if bounds != sorted(bounds) or len(set(bounds)) != len(bounds):
                    issues.add("invalid-operation")
            elif name == "date-offset":
                frm = args["from"]
                if isinstance(frm, str) and frm not in DATE_STARTS and frm in fields \
                        and fields[frm].get("format") != "date":
                    issues.add("invalid-operation")
            elif name == "lookup":
                if "scheme-table" in args:
                    if args["scheme-table"]["assessment"] not in assessments:
                        issues.add("invalid-operation")
                    continue
                levels = []
                for k in args["keys"]:
                    if k in assessed:
                        levels = None  # the scheme gives these levels; checked with the scheme
                        break
                    values = enum_of(fields.get(k, {}))
                    if values is None or "enum" not in fields.get(k, {}):
                        issues.add("invalid-operation")
                        levels = None
                        break
                    levels.append(values)
                if levels is not None and not table_is_complete(args["table"], levels):
                    issues.add("incomplete-table")
    if has_cycle(graph):
        issues.add("derived-loop")

    # Assessments
    seen = set()
    for a in assessments.values():
        keys = a["requires"]["factors"] + [a["requires"]["output"]]
        for k in keys:
            if k in fields or k in ENVELOPE or k in seen:
                issues.add("key-clash")
            seen.add(k)

    return sorted(issues)


# A version that only loosens (spec/versions.md): what must stay as it was, so every valid artefact stays valid.
UNCHANGED_KEYS = ("title-field", "type-field", "types", "codes", "folders", "assessments")
UPPER_BOUNDS = ("maxItems", "maxLength", "maximum")
LOWER_BOUNDS = ("minItems", "minLength", "minimum")


def schema_tightenings(old, new, where):
    """How a field's schema, or its items' or a property's, accepts less than before (versions.md's table)."""
    reasons = set()
    for keyword in ("type", "pattern", "body"):
        if old.get(keyword) != new.get(keyword):
            reasons.add(f"{where}: {keyword} changed")
    if "attachment" in new and new["attachment"] != old.get("attachment"):
        reasons.add(f"{where}: attachment added or changed")
    if "enum" in new and ("enum" not in old or not set(old["enum"]) <= set(new["enum"])):
        reasons.add(f"{where}: enum narrowed")
    for keyword in UPPER_BOUNDS:
        if keyword in new and (keyword not in old or new[keyword] < old[keyword]):
            reasons.add(f"{where}: {keyword} lowered")
    for keyword in LOWER_BOUNDS:
        if keyword in new and (keyword not in old or new[keyword] > old[keyword]):
            reasons.add(f"{where}: {keyword} raised")
    if new.get("uniqueItems") and not old.get("uniqueItems"):
        reasons.add(f"{where}: uniqueItems added")
    if "format" in new and new["format"] != old.get("format"):
        reasons.add(f"{where}: format changed")
    if set(new.get("required", [])) - set(old.get("required", [])):
        reasons.add(f"{where}: required adds entries")
    if new.get("additionalProperties") is False and old.get("additionalProperties") is not False:
        reasons.add(f"{where}: additionalProperties closed")
    if isinstance(new.get("items"), dict):
        if not isinstance(old.get("items"), dict):
            reasons.add(f"{where}: items added")
        else:
            reasons |= schema_tightenings(old["items"], new["items"], f"{where}.items")
    old_properties, new_properties = old.get("properties", {}), new.get("properties", {})
    for name, prop in old_properties.items():
        if name not in new_properties:
            if new.get("additionalProperties") is False:
                reasons.add(f"{where}.{name} removed")
            continue
        reasons |= schema_tightenings(prop, new_properties[name], f"{where}.{name}")
    if set(new_properties) - set(old_properties) and old.get("additionalProperties") is not False:
        reasons.add(f"{where}: a new property where other keys were allowed")
    return reasons


def tightenings(old, new):
    """How a definition version tightens the one before it, as sorted reasons. None means it only loosens."""
    reasons = set()
    for key in UNCHANGED_KEYS:
        if old.get(key) != new.get(key):
            reasons.add(f"{key} changed")
    if (old.get("lifecycle") or {}).get("field", "status") != (new.get("lifecycle") or {}).get("field", "status") \
            or bool(old.get("lifecycle")) != bool(new.get("lifecycle")):
        reasons.add("the lifecycle field changed")
    for name in set(new.get("required", [])) - set(old.get("required", [])):
        reasons.add(f"required adds {name}")
    for name, field in old["fields"].items():
        if name not in new["fields"]:
            reasons.add(f"{name} removed")
            continue
        now = new["fields"][name]
        reasons |= schema_tightenings(field, now, name)
        if field.get("derived") != now.get("derived") or field.get("stored") != now.get("stored"):
            reasons.add(f"{name}: derived value changed")
    for name, field in new["fields"].items():
        if name not in old["fields"] and field.get("stored"):
            reasons.add(f"{name}: a new stored derived value")
    for name, link in old.get("links", {}).items():
        now = new.get("links", {}).get(name)
        if now is None:
            reasons.add(f"{name}: no longer a link field")
            continue
        if link.get("relationship", name) != now.get("relationship", name):
            reasons.add(f"{name}: relationship changed")
        if now["targets"] != "any" and (link["targets"] == "any" or not set(link["targets"]) <= set(now["targets"])):
            reasons.add(f"{name}: targets narrowed")
        if link.get("placeholders") and not now.get("placeholders"):
            reasons.add(f"{name}: placeholders withdrawn")
    return sorted(reasons) or None
