"""The two faults of checks/mutants_refill.py that the tests had not caught."""
LINES = "retina/lines.py"
MUTANTS = [
    ("a bank that bears no line counts", LINES, "bears = self.bears & np.asarray(stands, dtype=bool)", "bears = np.asarray(stands, dtype=bool)", "test_retina_lines.py", ["-k", "opened or hands_on_once"]),
    ("the vessels beside the bed do not count", LINES, "_Standing(np.vstack([nodes[a], begin]), np.vstack([nodes[b], end])),", "_Standing(nodes[a], nodes[b]),", "test_retina_lines.py", ["-k", "opened or hands_on_once"]),
]
