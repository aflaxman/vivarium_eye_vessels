"""The stand-in networks, read without the kit's renderer (pandas only)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

STANDIN = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/standin")
NAMES = ("eye2001_3mm", "eye2003_3mm", "eye2001_6mm")


def load(name: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    prefix = STANDIN / name
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    return nodes, segments, json.loads(Path(f"{prefix}.json").read_text())
