import importlib.util
from pathlib import Path

import pandas as pd

_spec = importlib.util.spec_from_file_location(
    "dm_kit", Path(__file__).resolve().parents[1] / "kit" / "dm_kit.py"
)
dm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dm)


def test_md_table():
    df = pd.DataFrame({"a": [1.5, None], "b": ["x|y", "z"]})
    out = dm.md_table(df).splitlines()
    assert out[0] == "| a | b |"
    assert out[2] == "| 1.5 | x\\|y |"
    assert out[3] == "|  | z |"


def test_fetch_skips_existing(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("hi")
    assert dm.fetch("http://invalid.invalid/x", f) == f


def test_fetch_file_url(tmp_path):
    src = tmp_path / "s.txt"
    src.write_text("data")
    dest = dm.fetch(src.as_uri(), tmp_path / "sub" / "d.txt")
    assert dest.read_text() == "data"
