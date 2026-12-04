"""The rules that make a scheme invalid beyond its meta-schema (spec/assessment-schemes.md).

CI uses these to check the schemes in schemes/, and to check that each
schemes/ fixture breaks the rule it says it breaks. No implementation imports
this: each one implements the rules from the page.
"""

from definition_rules import field_names_in, table_is_complete, walk

SCHEME_OPERATIONS = {"lookup", "product", "sum", "weighted", "max", "thresholds"}


def values(scale):
    return [level["value"] for level in scale["levels"]]


def check(scheme):
    """The codes a scheme breaks, beyond its meta-schema, sorted."""
    issues = set()
    scales = scheme["scales"]
    factors = scheme["factors"]
    stages = scheme["stages"]
    output = scheme["output"]

    def need(name, among, code="undeclared-scheme-reference"):
        if name not in among:
            issues.add(code)

    # References
    for factor in factors.values():
        need(factor["scale"], scales)
    need(output["scale"], scales)
    for stage in stages:
        for name in stage["assess"]:
            need(name, factors)
    methods = [output["method"]] + [s["method"] for s in stages if "method" in s]
    for method in methods:
        for name in field_names_in(method):
            need(name, factors)
    for name in scheme.get("migration", {}).get("map", {}):
        need(name, set(factors) | {output["field"]})

    out_values = values(scales[output["scale"]]) if output["scale"] in scales else None

    # Scales and tiers
    for sname, scale in scales.items():
        vals = [str(v) for v in values(scale)]
        if len(vals) != len(set(vals)):
            issues.add("invalid-scale")
        for level in scale["levels"]:
            is_output = sname == output["scale"]
            if is_output and "tier" not in level:
                issues.add("invalid-scale")
            if not is_output and ("tier" in level or "guidance" in level):
                issues.add("invalid-scale")

    # Methods
    for method in methods:
        for name, args in walk(method):
            if name not in SCHEME_OPERATIONS or (name == "lookup" and "scheme-table" in args):
                issues.add("invalid-operation")
                continue
            if name == "thresholds":
                bounds = list(args["bands"].values())
                if bounds != sorted(bounds) or len(set(bounds)) != len(bounds):
                    issues.add("invalid-operation")
                if out_values is not None and not {str(b) for b in args["bands"]} <= {str(v) for v in out_values}:
                    issues.add("undeclared-value")
            elif name == "lookup":
                levels = []
                for key in args["keys"]:
                    factor = factors.get(key)
                    if factor is None or factor["scale"] not in scales:
                        levels = None
                        break
                    levels.append(values(scales[factor["scale"]]))
                if levels is not None and not table_is_complete(args["table"], levels):
                    issues.add("incomplete-table")
                if out_values is not None:
                    leaves = args["table"]
                    for _ in args["keys"]:
                        leaves = [v for t in (leaves if isinstance(leaves, list) else [leaves])
                                  for v in (t.values() if isinstance(t, dict) else [t])]
                    if not {str(v) for v in leaves} <= {str(v) for v in out_values}:
                        issues.add("undeclared-value")
        for name in field_names_in(method):
            if factors.get(name, {}).get("role") == "annotation":
                issues.add("annotation-in-method")

    # Tables a kind's defaults may read, keyed by the output's levels
    if out_values is not None:
        for table in scheme.get("tables", {}).values():
            if not table_is_complete(table, [out_values]):
                issues.add("incomplete-table")

    # Stages
    names = [s["name"] for s in stages]
    if len(names) != len(set(names)) or stages[0].get("optional"):
        issues.add("invalid-stage")
    assessed_so_far = set()
    for i, stage in enumerate(stages):
        if i == 0 and any(factors.get(n, {}).get("role") == "modifier" for n in stage["assess"]):
            issues.add("invalid-stage")
        assessed_so_far.update(stage["assess"])
        method = stage.get("method", output["method"])
        if not {n for n in field_names_in(method) if n in factors} <= assessed_so_far:
            issues.add("invalid-stage")
    if not set(factors) <= assessed_so_far:
        issues.add("invalid-stage")

    # Migration: mapped values are on the factor's scale, or the output's
    for name, mapping in scheme.get("migration", {}).get("map", {}).items():
        scale = factors[name]["scale"] if name in factors else output["scale"]
        if scale in scales and not {str(v) for v in mapping.values()} <= {str(v) for v in values(scales[scale])}:
            issues.add("undeclared-value")

    return sorted(issues)
