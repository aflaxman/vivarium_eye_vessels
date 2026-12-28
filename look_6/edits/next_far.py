E = [
("""    angle = _angles(key, guides, coarse, fine, outside, edge, flow, rule)
    between = _distances(key, fine, length, edge, rule)
""",
"""    angle = _angles(key, guides, coarse, fine, outside, edge, flow, rule)
    far = None  # TRIAL: how far from every foot a cell lies, 0 near one, 1 far from all
    if flow is not None and ROUTE is not None and ROUTE.get("far_from"):
        feet = np.flatnonzero(veins.parent < 0)
        at_x, at_y = fine.centres()
        away = cKDTree(np.column_stack([veins.x[feet], veins.y[feet]])).query(
            np.column_stack([at_x.ravel(), at_y.ravel()])
        )[0]
        low, high = ROUTE["far_from"]
        far = np.clip((away.reshape(fine.shape) - low) / (high - low), 0.0, 1.0)
        far = far * far * (3.0 - 2.0 * far)
        if ROUTE.get("far_wander_deg"):
            angle = angle + far * math.radians(ROUTE["far_wander_deg"]) * _noise_over(
                key, "line_left_out", tuple(ROUTE.get("far_lengths", (0.08, 0.3))), fine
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
]
