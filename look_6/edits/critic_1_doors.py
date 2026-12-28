E = [
("""    ``of`` says whose rule it is, as a refusal names it. ``whole`` are the whole numbers,
    each with the least and the greatest that it may be; ``above_0`` the numbers that are
    above 0; ``any_sign`` those that may be below 0, as no other may; and ``within`` those
    that have bounds: the least, the greatest and what that is called. A number whose
    default is a pair is a pair, two numbers above 0 of which the first is not above the
    second.
    \"\"\"
""",
"""    ``of`` says whose rule it is, as a refusal names it. ``whole`` are the whole numbers,
    each with the least and the greatest that it may be; ``above_0`` the numbers that are
    above 0; ``any_sign`` those that may be below 0, as no other may; and ``within`` those
    that have bounds: the least, the greatest and what that is called. A number whose
    default is a pair is a pair, two numbers above 0 of which the first is not above the
    second; its bounds are those of both.
    \"\"\"
"""),
("""                    f"{default!r}",
                    value,
                )
            return
        number = as_float(value)
""",
"""                    f"{default!r}",
                    value,
                )
            if name in self.within:
                least, most, called = self.within[name]
                if not least <= low <= high <= most:
                    raise self.refused(name, called, value)
            return
        number = as_float(value)
"""),
]
