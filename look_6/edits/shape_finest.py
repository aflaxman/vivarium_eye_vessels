E = [
("""def along(sk, b, z):
""",
"""def finest(path):
    \"\"\"From the spectrum of the whole picture: what whole rows have of their own (power that does not change along the scan line, over that which changes slowly along it), and the log10 of the finest power along the line, from line to line, and both.\"\"\"
    a = np.asarray(Image.open(path).convert("L"), float); n = a.shape[0]; h = np.hanning(n); s = np.abs(np.fft.fft2((a - a.mean()) * h[:, None] * h[None])) ** 2; fy, fx = np.abs(np.fft.fftfreq(n))[:, None] * np.ones(n), np.ones((n, 1)) * np.abs(np.fft.fftfreq(n)); s /= s[np.hypot(fx, fy) > 0.02].sum(); m = lambda q: s[q].mean(); slow, next_ = fx < 0.01, (fx >= 0.02) & (fx < 0.06)
    return {"rows_low": m(slow & (fy >= 0.05) & (fy < 0.2)) / m(next_ & (fy >= 0.05) & (fy < 0.2)), "rows_high": m(slow & (fy >= 0.2)) / m(next_ & (fy >= 0.2)), "fine_x": np.log10(m((fx >= 0.35) & (fy < 0.2))), "fine_y": np.log10(m((fy >= 0.35) & (fx < 0.2) & (fx >= 0.02))), "fine_xy": np.log10(m((fx >= 0.3) & (fy >= 0.3)))}


def along(sk, b, z):
"""),
]
