E = [
("""    angle = _angles(key, guides, coarse, fine, outside, edge, flow, rule)
    between = _distances(key, fine, length, edge, rule)
""",
"""    angle = _angles(key, guides, coarse, fine, outside, edge, flow, rule)
    far = None  # TRIAL: 0 near the foot of a venule, 1 far from it, by a reach that every foot has of its own
    if flow is not None and ROUTE is not None and ROUTE.get("reach"):
        feet = np.flatnonzero(veins.parent < 0)
        at_x, at_y = fine.centres()
        away, which = cKDTree(np.column_stack([veins.x[feet], veins.y[feet]])).query(
            np.column_stack([at_x.ravel(), at_y.ravel()])
        )
        least, most, power, soft = ROUTE["reach"]  # mm, mm, power of the uniform number, mm over which it goes over
        own = tissue.hash01(
            key, 9101, *(np.floor(1000.0 * v[feet]).astype(np.int64) for v in (veins.x, veins.y)), any_stream=True
        )
        near = (least + (most - least) * own**power)[which]
        far = np.clip((away - near) / soft, 0.0, 1.0).reshape(fine.shape)
        far = far * far * (3.0 - 2.0 * far)
        angle = angle + far * math.radians(ROUTE["far_deg"]) * _noise_over(
            key, "line_left_out", tuple(ROUTE.get("far_lengths", (0.12, 0.40))), fine
        )
    between = _distances(key, fine, length, edge, rule)
"""),
("""    if flow is not None:
        steer = np.where(flow.runs, rule.steer, steer)
    height = _heights(key, fine, angle, between, steer, rule)
""",
"""    if flow is not None:
        steer = np.where(flow.runs, rule.steer, steer)
        if far is not None and ROUTE.get("far_steer"):
            steer = np.where(flow.runs, rule.steer + far * (ROUTE["far_steer"] - rule.steer), steer)
    height = _heights(key, fine, angle, between, steer, rule)
"""),
("""def _everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
""",
"""ROUTE: dict | None = None  # TRIAL: numbers of the trial, set by who runs it


def _everywhere(x: np.ndarray, y: np.ndarray) -> np.ndarray:
"""),
]
