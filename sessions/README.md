# Các buổi học — Khai thác dữ liệu (C03022)

Thư mục này quản lý trung tâm tất cả các buổi học của môn. Mỗi buổi là một thư mục
riêng `buoi-N/` theo cùng một khung: `main.py`, `data/`, `outputs/`, `tests/`.

## Bảng tiến độ

| Buổi | Chủ đề (theo coursebook) | Trạng thái | Entrypoint | Báo cáo |
| --- | --- | --- | --- | --- |
| buoi-1 | Khám phá dữ liệu & Công thức Gower (Bài 4–6) | ✅ Hoàn thành | `sessions/buoi-1/main.py` | [`buoi-1/outputs/README.md`](buoi-1/outputs/README.md) |
| buoi-2 | Tiền xử lý dữ liệu | ⬜ Chưa làm | `sessions/buoi-2/main.py` | — |
| buoi-3 | Khai thác luật kết hợp (Apriori / FP-Growth) | ⬜ Chưa làm | `sessions/buoi-3/main.py` | — |
| buoi-4 | Phân loại 1: Cây quyết định và Phân loại Bayes | ⬜ Chưa làm | `sessions/buoi-4/main.py` | — |
| buoi-5 | Phân loại 2: SVM, Học tổ hợp và Đánh giá mô hình | ⬜ Chưa làm | `sessions/buoi-5/main.py` | — |
| buoi-6 | Phân cụm dữ liệu (K-means, DBSCAN, ...) | ⬜ Chưa làm | `sessions/buoi-6/main.py` | — |

## Cấu trúc một buổi

```text
sessions/buoi-N/
├── main.py                # entrypoint, sinh toàn bộ outputs
├── data/
│   ├── README.md          # nguồn dữ liệu, mô tả
│   ├── raw/               # dữ liệu gốc — BẤT BIẾN
│   └── *.csv              # dữ liệu đã xử lý (sinh từ main.py)
├── outputs/
│   ├── README.md          # báo cáo buổi (sinh tự động)
│   ├── figures/*.png
│   └── tables/*.csv
└── tests/
    └── test_buoiN.py
```

## Tạo buổi mới

```bash
# từ thư mục gốc repo
cp -r sessions/_template sessions/buoi-N
# điền nội dung main.py, data/README.md, tests/test_buoiN.py
python3 sessions/buoi-N/main.py
python3 -m pytest sessions/buoi-N/tests -v
```

Sau đó cập nhật bảng tiến độ ở trên và mục lục trong `README.md` ở root.

## Quy tắc chung

- `data/raw/` và `*_raw` là dữ liệu gốc, không sửa tay; mọi biến đổi bằng code.
- `outputs/` là artifact sinh tự động, không sửa tay; tái sinh bằng `python3 sessions/buoi-N/main.py`.
- Không commit file scratch (`buoi-1-test/`), cache (`.pytest_cache/`, `__pycache__/`), secret.
- Commit message theo Conventional Commits, scope `buoi-N` (xem `AGENTS.md` ở root).
- Từ buổi 2 trở đi, nếu một helper lặp lại ở ≥2 buổi thì mới cân nhắc tách vào `src/dm/`.
