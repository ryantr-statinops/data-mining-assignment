# Dữ liệu buổi N

Mô tả ngắn gọn các bộ dữ liệu sử dụng trong buổi học.

## Cấu trúc

```text
data/
├── README.md
├── <ten_dataset>/
│   ├── README.md          # nguồn, mô tả cột, cách sinh file
│   ├── raw/               # dữ liệu gốc — BẤT BIẾN, không sửa tay
│   └── <processed>.csv    # dữ liệu đã xử lý, sinh lại từ main.py
```

## Nguồn dữ liệu

- <Tên dataset>: <URL nguồn> — <mô tả / license>

## Quy tắc

- Không sửa hoặc ghi đè file trong `raw/`.
- Mọi biến đổi dữ liệu phải thực hiện bằng code trong `main.py` để tái sinh được.
- Ghi rõ lệnh/cách tải dữ liệu (tự động hoặc thủ công) vào file này.
