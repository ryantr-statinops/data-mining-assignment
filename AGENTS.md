# AGENTS.md — Working guide

Repo bài tập môn **Khai thác dữ liệu (C03022)**. Mỗi buổi học là một thư mục tự chứa
trong `sessions/buoi-N/`. Nội dung lý thuyết/bài tập bám theo `coursebook.pdf`.

## Stack

- Python 3 (đã chạy với 3.12), thư viện: `pandas`, `numpy`, `matplotlib`, `pytest`.
- Chưa có `pyproject.toml`/`requirements.txt`; chưa có `src/dm/` (SDK dùng chung để sau).

## Repository map

- `README.md` — tổng quan môn, tiến độ, cách chạy (human-facing).
- `sessions/README.md` — **index trung tâm** của mọi buổi: bảng tiến độ, quy ước, cách tạo buổi mới.
- `sessions/_template/` — khung mẫu để tạo `sessions/buoi-N/`.
- `sessions/buoi-N/main.py` — entrypoint duy nhất của buổi, sinh toàn bộ `outputs/`.
- `sessions/buoi-N/data/` — `raw/` bất biến; CSV đã xử lý sinh từ `main.py`; `README.md` ghi nguồn.
- `sessions/buoi-N/outputs/` — artifact sinh tự động: `figures/`, `tables/`, `README.md` (báo cáo buổi).
- `sessions/buoi-N/tests/` — test riêng của buổi (`test_buoiN.py`).
- `coursebook.pdf` — giáo trình môn học.
- `buoi-1-test/` — **scratch untracked**, tuyệt đối không commit, không thêm vào `.gitignore`.
- `.pytest_cache/`, `__pycache__/`, `.venv/` — đã ignore.

## Commands

```bash
# chạy 1 buổi (từ thư mục gốc repo)
python3 sessions/buoi-1/main.py

# test của 1 buổi
python3 -m pytest sessions/buoi-1/tests -v

# test SDK dùng chung (khi được thêm)
python3 -m pytest tests -v

# kiểm tra trạng thái trước khi commit
git status --short
```

## Thêm buổi mới (workflow)

1. `cp -r sessions/_template sessions/buoi-N` (thư mục rỗng, chưa có trong git).
2. Viết `data/README.md`: nguồn dữ liệu, cách tải, mô tả file. Dữ liệu gốc đặt trong `data/raw/`.
3. Viết `main.py`: các phase rõ ràng, deterministic (seed nếu có random), ghi outputs vào `outputs/`.
4. Chạy `python3 sessions/buoi-N/main.py`, kiểm tra outputs và `outputs/README.md`.
5. Viết `tests/test_buoiN.py` cho các helper quan trọng + smoke test entrypoint.
6. Cập nhật bảng tiến độ ở `sessions/README.md` và bảng tương ứng trong `README.md` root.
7. Commit theo quy tắc bên dưới (không `git add -A`).

## Code style

- Theo style `sessions/buoi-1/main.py`: type hints, docstring tiếng Việt, `from __future__ import annotations`,
  `pathlib.Path`, hằng số đường dẫn dẫn xuất từ `Path(__file__).resolve().parent`.
- `matplotlib.use("Agg")` trước khi import `pyplot`; luôn `plt.close(fig)` sau khi lưu hình.
- Tách hàm thuần (tính toán) khỏi I/O; không hard-code số dòng/số liệu trong text báo cáo —
  dùng shape/thống kê động.
- Điền missing: numeric → median, nominal → mode (ghi rõ trong báo cáo nếu khác).
  Ghi rõ thống kê mô tả tính trên dữ liệu gốc hay sau khi điền.
- Không sửa `sessions/buoi-1/main.py` ở các buổi khác; logic dùng chung để dành cho SDK sau.

## Git / commit rules

- Conventional Commits tiếng Anh: `type(scope): subject`, scope = `root`, `sessions`, `buoi-N`, `dm`.
  Ví dụ: `feat(buoi-2): add missing value handling`.
- Không dùng `git add -A` / `git add .`; add đúng file (`git add -- "<path>"`).
- Không commit secret, cache, `buoi-1-test/`, hay file > 5 MB khi chưa hỏi.
- Không sửa tay file trong `outputs/` hoặc `data/raw/`; sửa code rồi chạy lại.
- Trước khi push/PR: `git status --short` phải chỉ còn `?? buoi-1-test/` (nếu có).

## Boundaries — không làm khi chưa được yêu cầu

- Không xóa/commit `buoi-1-test/`; không đưa nó vào `.gitignore`.
- Không tạo `src/dm/` cho tới khi có ≥2 buổi lặp cùng helper (tránh trừu tượng hóa sớm).
- Không đổi logic tính toán của `buoi-1` khi chỉ được yêu cầu sửa tài liệu/cấu trúc.
- Không thêm dependency mới mà không ghi vào README/AGENTS.

## Definition of Done

- [ ] `python3 sessions/buoi-N/main.py` chạy exit 0 từ thư mục gốc repo.
- [ ] Outputs tái sinh deterministic (chạy lại không tạo diff mới).
- [ ] `python3 -m pytest sessions/buoi-N/tests -v` pass (nếu buổi có tests).
- [ ] `outputs/README.md` khớp kết quả vừa sinh (không sửa tay).
- [ ] Cập nhật bảng tiến độ ở `sessions/README.md` và `README.md` root.
- [ ] `git status --short` sạch (chỉ còn scratch `buoi-1-test/`); commit đúng scope.

## Đọc thêm

- Khi làm trong một buổi cụ thể, ưu tiên đọc `sessions/buoi-N/AGENTS.md` nếu file đó tồn tại.
- Kế hoạch dài hạn: tách helper lặp vào `src/dm/` + `pyproject.toml` + `tests/` sau buổi 2.
