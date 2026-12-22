"""Template cho một buổi học mới trong sessions/buoi-N/.

Cách dùng (từ thư mục gốc repo):
    cp -r sessions/_template sessions/buoi-N
    # sửa docstring, cài đặt các phase trong run()
    python3 sessions/buoi-N/main.py
    python3 -m pytest sessions/buoi-N/tests -v

Quy ước:
- Dữ liệu gốc (bất biến) đặt trong data/raw/, mô tả nguồn ở data/README.md.
- Kết quả sinh tự động ghi vào outputs/{figures,tables}/, báo cáo ở outputs/README.md.
- Không sửa tay outputs; mọi thay đổi phải tái sinh được bằng cách chạy file này.
"""

from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "outputs"
FIG_DIR = OUT_DIR / "figures"
TABLE_DIR = OUT_DIR / "tables"


def ensure_directories() -> None:
    """Tạo các thư mục data/ và outputs/ nếu chưa có."""
    for directory in (DATA_DIR, OUT_DIR, FIG_DIR, TABLE_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def run() -> None:
    """Triển khai các phase của buổi học tại đây."""
    ensure_directories()
    print("Chưa cài đặt nội dung cho buổi này.")


def main() -> None:
    run()


if __name__ == "__main__":
    main()
