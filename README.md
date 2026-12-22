# Khai thác dữ liệu (Data Mining) — C03022

Repo bài tập môn **Khai thác dữ liệu** — Trường Đại học Tôn Đức Thắng, Khoa Toán – Thống kê,
Bộ môn Thống kê.

- Mã học phần: **C03022** — 3 tín chỉ (45 tiết Lý thuyết/Bài tập, 90 giờ Tự học).
- Học phần trước: Cơ sở dữ liệu (C03030), Thống kê nhiều chiều (C03109).
- Tài liệu chính: [`coursebook.pdf`](coursebook.pdf) — Han, Pei & Tong (2022); Han, Kamber & Pei (2012).

## Cấu trúc repo

```text
.
├── README.md                 # file này
├── AGENTS.md                 # hướng dẫn làm việc cho agent / người đóng góp
├── coursebook.pdf            # giáo trình môn học
├── sessions/                 # ★ thư mục chung quản lý tất cả buổi học
│   ├── README.md             # bảng tiến độ + quy ước từng buổi
│   ├── _template/            # khung mẫu để tạo buổi mới
│   └── buoi-N/               # từng buổi: main.py, data/, outputs/, tests/
└── .gitignore
```

Xem chi tiết tiến độ và cấu trúc từng buổi tại [`sessions/README.md`](sessions/README.md).

## Tiến độ

| Buổi | Chủ đề | Trạng thái | Báo cáo |
| --- | --- | --- | --- |
| buoi-1 | Khám phá dữ liệu (Heart Disease, Titanic) & Công thức Gower | ✅ Hoàn thành | [`sessions/buoi-1/outputs/README.md`](sessions/buoi-1/outputs/README.md) |
| buoi-2 | Tiền xử lý dữ liệu | ⬜ Chưa làm | — |
| buoi-3 | Khai thác luật kết hợp (Apriori / FP-Growth) | ⬜ Chưa làm | — |
| buoi-4 | Phân loại 1: Cây quyết định, Bayes | ⬜ Chưa làm | — |
| buoi-5 | Phân loại 2: SVM, Ensemble, Đánh giá mô hình | ⬜ Chưa làm | — |
| buoi-6 | Phân cụm dữ liệu (K-means, DBSCAN, ...) | ⬜ Chưa làm | — |

## Cách chạy

Yêu cầu: Python 3 (đã kiểm tra với Python 3.12) cùng các thư viện `pandas`, `numpy`,
`matplotlib`, `pytest`.

```bash
# từ thư mục gốc repo
python3 sessions/buoi-1/main.py
python3 -m pytest sessions/buoi-1/tests -v
```

`main.py` của mỗi buổi tự tải dữ liệu nếu chưa có (cần mạng) và ghi kết quả vào
`sessions/buoi-N/outputs/` (bảng CSV, hình PNG, báo cáo `README.md`). Script có tính
deterministic: chạy lại cho cùng kết quả.

## Nguồn dữ liệu

- **Heart Disease (Cleveland)** — UCI Machine Learning Repository #45:
  <https://archive.ics.uci.edu/dataset/45/heart+disease>
- **Titanic** — Kaggle *Titanic: Machine Learning from Disaster*, mirror công khai
  `agconti/kaggle-titanic`: <https://github.com/agconti/kaggle-titanic/tree/master/data>

## Quy ước đóng góp

- Mỗi buổi nằm trong một thư mục `sessions/buoi-N/` theo khung của `sessions/_template/`.
- Dữ liệu gốc trong `data/raw/` là bất biến; kết quả trong `outputs/` được sinh tự động
  bởi `main.py`, không sửa tay.
- Commit message tiếng Anh theo Conventional Commits: `type(scope): subject`, scope là
  `root`, `sessions`, `buoi-N`, ...
- Không commit `buoi-1-test/` (scratch), cache (`.pytest_cache/`, `__pycache__/`), hay secret.
- Chi tiết workflow, code style và definition of done: xem [`AGENTS.md`](AGENTS.md).
