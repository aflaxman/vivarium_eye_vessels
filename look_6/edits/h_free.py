E = [
("""        angle = angle + far * math.radians(ROUTE["far_deg"]) * _noise_over(
            key, "line_left_out", tuple(ROUTE.get("far_lengths", (0.12, 0.40))), fine
        )
""",
"""        angle = angle + far * math.radians(ROUTE["far_deg"]) * _noise_over(
            key, "line_left_out", tuple(ROUTE.get("far_lengths", (0.12, 0.40))), fine
        )
        if ROUTE.get("free"):  # beyond the reach a direction that knows nothing of the foot, turned downhill
            if ROUTE["free"] == "field":
                own_way = _angles(key, guides, coarse, fine, outside, edge, None, rule)
            else:
                spread, short, long_ = ROUTE["free"]
                own_way = math.radians(spread) * _noise_over(key, "line_left_out", (short, long_), fine)
            if ROUTE.get("free_deg"):
                own_way = own_way + math.radians(ROUTE["free_deg"]) * _noise_over(
                    key, "line_steer", tuple(ROUTE.get("free_lengths", (0.12, 0.40))), fine
                )
            with np.errstate(all="ignore"):
                down = np.cos(own_way - flow.angle)
                weigh = far * np.abs(down) ** ROUTE.get("free_power", 0.3)
                turned_x = weigh * np.sign(down) * np.cos(own_way) + (1.0 - weigh) * np.cos(angle)
                turned_y = weigh * np.sign(down) * np.sin(own_way) + (1.0 - weigh) * np.sin(angle)
                angle = np.where(flow.runs, np.arctan2(turned_y, turned_x), angle)
"""),
]
