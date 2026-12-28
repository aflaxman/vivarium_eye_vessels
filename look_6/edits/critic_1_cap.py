E = [
("""def _of_parameters(
    rule: Callable[..., _Rule], prefixes: tuple[str, ...], p: dict[str, Any]
) -> _Rule:
    \"\"\"The numbers of a rule that knows no parameters, a record whose every field is the
    parameter of its name behind the first of the ``prefixes`` with which there is one. A
    number that the rule refuses is refused by the name of its parameter, in the words of the
    rule.\"\"\"
""",
"""def _of_parameters(
    rule: Callable[..., _Rule],
    prefixes: tuple[str, ...],
    p: dict[str, Any],
    check: Callable[[_Rule], None] | None = None,
) -> _Rule:
    \"\"\"The numbers of a rule that knows no parameters, a record whose every field is the
    parameter of its name behind the first of the ``prefixes`` with which there is one. A
    number that the rule refuses, or a further ``check`` of the record, is refused by the name
    of its parameter, in the words of the rule.\"\"\"
"""),
("""    try:
        return rule(**{name: p[named] for name, named in of.items()})
    except ValueError as refusal:
""",
"""    try:
        made = rule(**{name: p[named] for name, named in of.items()})
        if check is not None:
            check(made)
        return made
    except ValueError as refusal:
"""),
("""def _way_rule(p: dict[str, Any]) -> downhill.Rule:
    \"\"\"The rule of the ways of the deep bed with the numbers of the parameters.\"\"\"
    return _of_parameters(downhill.Rule, _OF_THE_WAYS, p)
""",
"""def _way_rule(p: dict[str, Any]) -> downhill.Rule:
    \"\"\"The rule of the ways of the deep bed with the numbers of the parameters, on the lattice
    of the lines of that bed.\"\"\"
    side = _line_rule(p, _DEEP).cell
    return _of_parameters(
        downhill.Rule, _OF_THE_WAYS, p, lambda rule: rule.check_cells(side)
    )
"""),
]
