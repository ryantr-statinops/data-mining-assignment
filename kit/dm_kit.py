"""dm_kit — bộ helper hạ tầng dùng chung cho các buổi (chỉ dùng thư viện chuẩn + pandas/matplotlib).

Chỉ chứa việc lặp lại ở mọi buổi: tải file, tạo thư mục, lưu hình, bảng Markdown.
KHÔNG chứa phần bài làm (Gower, phân tích...) — phần đó phải nằm trong main.py.
"""

from __future__ import annotations

import urllib.request
import zipfile
from pathlib import Path

__version__ = "0.1.0"


def fetch(url: str, dest, unzip: bool = False, timeout: int = 60) -> Path:
    """Tải ``url`` về ``dest`` nếu chưa có (hoặc rỗng). ``unzip=True`` giải nén cạnh file."""
    dest = Path(dest)
    if not (dest.is_file() and dest.stat().st_size > 0):
        dest.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r, dest.open("wb") as f:
                f.write(r.read())
        except Exception as exc:
            dest.unlink(missing_ok=True)
            raise RuntimeError(f"Không tải được {url}; hãy đặt file thủ công tại {dest}") from exc
    if unzip:
        with zipfile.ZipFile(dest) as zf:
            zf.extractall(dest.parent)
    return dest


def make_dirs(*dirs) -> None:
    """Tạo nhiều thư mục (kể cả thư mục cha)."""
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)


def save_fig(fig, path) -> Path:
    """Lưu hình (tight, dpi 150) rồi đóng figure."""
    import matplotlib.pyplot as plt

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def md_table(df, float_digits: int = 4) -> str:
    """DataFrame -> bảng Markdown (không cần package tabulate)."""
    import pandas as pd

    def fmt(v) -> str:
        if v is None or (not isinstance(v, str) and pd.isna(v)):
            return ""
        if isinstance(v, float):
            return f"{v:.{float_digits}f}".rstrip("0").rstrip(".")
        return str(v).replace("|", "\\|")

    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)
