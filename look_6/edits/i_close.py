E = [
("""        way = downhill.streams(flow, angle, height, allowed, fine.side, ways, off)
""",
"""        way = downhill.streams(flow, angle, height, allowed, fine.side, ways, off)
        if ROUTE is not None and ROUTE.get("close"):  # TRIAL: ways that lie beside each other are one line
            r = int(ROUTE["close"])
            i, j = np.mgrid[-r : r + 1, -r : r + 1]
            way = (way | ndimage.binary_closing(way, i * i + j * j <= r * r + 0.5)) & allowed
"""),
]
