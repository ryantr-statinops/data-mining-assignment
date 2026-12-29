# Dán đoạn này vào đầu main.py của buổi (thư viện chuẩn, ~20 dòng).
# Thứ tự: cache cạnh main.py -> tải từ GitHub (ghim commit SHA) -> lỗi rõ ràng.
import hashlib
import importlib.util
import urllib.request
from pathlib import Path

KIT_URL = "https://raw.githubusercontent.com/ryantr-statinops/data-mining-assignment/<COMMIT_SHA>/kit/dm_kit.py"
KIT_SHA256 = ""  # điền sha256 của kit/dm_kit.py (sha256sum kit/dm_kit.py); để trống = bỏ kiểm tra


def load_kit():
    p = Path(__file__).resolve().parent / ".cache" / "dm_kit.py"
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(urllib.request.urlopen(KIT_URL, timeout=30).read())
    if KIT_SHA256 and hashlib.sha256(p.read_bytes()).hexdigest() != KIT_SHA256:
        p.unlink()
        raise RuntimeError("dm_kit.py không khớp checksum")
    spec = importlib.util.spec_from_file_location("dm_kit", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


dm = load_kit()
# dùng: dm.fetch(url, dest), dm.save_fig(fig, path), dm.md_table(df), dm.make_dirs(...)
