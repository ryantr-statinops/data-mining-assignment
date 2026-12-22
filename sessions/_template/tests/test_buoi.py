"""Test mẫu cho một buổi học. Đổi tên thành test_buoiN.py khi dùng."""

from pathlib import Path

SESSION_DIR = Path(__file__).resolve().parent.parent


def test_session_structure() -> None:
    assert (SESSION_DIR / "main.py").is_file()
    assert (SESSION_DIR / "data").is_dir()
    assert (SESSION_DIR / "outputs").is_dir()
