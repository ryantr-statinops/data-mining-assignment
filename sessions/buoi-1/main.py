"""Bài nộp buổi 1 — Khai thác dữ liệu.

Chạy (từ thư mục gốc repo):
    python3 sessions/buoi-1/main.py

File này tự chứa toàn bộ code:
- Tự tạo thư mục data/ và outputs/.
- Tự tải dữ liệu Heart Disease (Cleveland, UCI) và Titanic (Kaggle) nếu chưa có.
- Loader cho 2 bộ dữ liệu: Heart Disease (Cleveland, UCI) và Titanic (Kaggle).
- Phase A (Bài 4): khám phá Heart Disease — 14 thuộc tính, 4 nhóm thang đo,
  thống kê missing, vẽ phân bố tuổi theo tình trạng bệnh.
- Phase B (Bài 5): khám phá Titanic — missing Age/Cabin/Embarked, thuộc tính
  định danh, tỷ lệ sống sót theo Pclass.
- Phase C (Bài 6): cài đặt công thức Gower `mixed_dissimilarity(X)` và
  kiểm chứng lại kết quả Bài tập 3.

Kết quả (bảng CSV, hình PNG) được ghi vào `outputs/`.
"""

from __future__ import annotations

import csv
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Đường dẫn & hằng số
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
HEART_DIR = DATA_DIR / "heart_disease"
HEART_RAW_DIR = HEART_DIR / "raw"
TITANIC_DIR = DATA_DIR / "titanic"

OUT_DIR = BASE_DIR / "outputs"
FIG_DIR = OUT_DIR / "figures"
TABLE_DIR = OUT_DIR / "tables"

HEART_DISEASE_URL = "https://archive.ics.uci.edu/static/public/45/heart+disease.zip"
TITANIC_TRAIN_URL = "https://raw.githubusercontent.com/agconti/kaggle-titanic/master/data/train.csv"
TITANIC_TEST_URL = "https://raw.githubusercontent.com/agconti/kaggle-titanic/master/data/test.csv"

COLUMNS = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal", "num",
]

CATEGORICAL_COLUMNS = {"sex", "cp", "fbs", "restecg", "exang", "slope", "ca", "thal", "num"}

VALID_CATEGORIES = {
    "sex": {0.0, 1.0},
    "cp": {1.0, 2.0, 3.0, 4.0},
    "fbs": {0.0, 1.0},
    "restecg": {0.0, 1.0, 2.0},
    "exang": {0.0, 1.0},
    "slope": {1.0, 2.0, 3.0},
    "ca": {0.0, 1.0, 2.0, 3.0},
    "thal": {3.0, 6.0, 7.0},
    "num": {0.0, 1.0, 2.0, 3.0, 4.0},
}

MISSING_TOKEN = "?"

# Bảng phân loại 14 thuộc tính Heart Disease theo 4 nhóm thang đo
HEART_SCALE_TABLE: list[dict[str, str]] = [
    {"thuộc_tính": "age", "ý_nghĩa": "Tuổi (năm)", "nhóm_thang_đo": "Số (tỷ lệ)", "kiểu_gower": "numeric"},
    {"thuộc_tính": "sex", "ý_nghĩa": "Giới tính (1 = nam, 0 = nữ)", "nhóm_thang_đo": "Nhị phân đối xứng", "kiểu_gower": "binary"},
    {"thuộc_tính": "cp", "ý_nghĩa": "Loại đau ngực (1–4)", "nhóm_thang_đo": "Định danh", "kiểu_gower": "nominal"},
    {"thuộc_tính": "trestbps", "ý_nghĩa": "Huyết áp nghỉ (mm Hg)", "nhóm_thang_đo": "Số (tỷ lệ)", "kiểu_gower": "numeric"},
    {"thuộc_tính": "chol", "ý_nghĩa": "Cholesterol huyết thanh (mg/dl)", "nhóm_thang_đo": "Số (tỷ lệ)", "kiểu_gower": "numeric"},
    {"thuộc_tính": "fbs", "ý_nghĩa": "Đường huyết đói > 120 mg/dl (1 = có)", "nhóm_thang_đo": "Nhị phân đối xứng", "kiểu_gower": "binary"},
    {"thuộc_tính": "restecg", "ý_nghĩa": "Điện tâm đồ khi nghỉ (0, 1, 2)", "nhóm_thang_đo": "Định danh", "kiểu_gower": "nominal"},
    {"thuộc_tính": "thalach", "ý_nghĩa": "Nhịp tim tối đa đạt được", "nhóm_thang_đo": "Số (tỷ lệ)", "kiểu_gower": "numeric"},
    {"thuộc_tính": "exang", "ý_nghĩa": "Đau thắt ngực khi gắng sức (1 = có)", "nhóm_thang_đo": "Nhị phân đối xứng", "kiểu_gower": "binary"},
    {"thuộc_tính": "oldpeak", "ý_nghĩa": "Chênh lệch ST khi gắng sức so với nghỉ", "nhóm_thang_đo": "Số (tỷ lệ)", "kiểu_gower": "numeric"},
    {"thuộc_tính": "slope", "ý_nghĩa": "Độ dốc đoạn ST gắng sức (upsloping < flat < downsloping)", "nhóm_thang_đo": "Thứ bậc", "kiểu_gower": "ordinal"},
    {"thuộc_tính": "ca", "ý_nghĩa": "Số mạch máu chính bị hẹp (0–3)", "nhóm_thang_đo": "Số rời rạc (tỷ lệ)", "kiểu_gower": "numeric"},
    {"thuộc_tính": "thal", "ý_nghĩa": "Xạ hình thalium (3 bình thường, 6 cố định, 7 hồi phục)", "nhóm_thang_đo": "Định danh", "kiểu_gower": "nominal"},
    {"thuộc_tính": "num", "ý_nghĩa": "Chẩn đoán bệnh (0 = không bệnh, 1–4 = nặng dần)", "nhóm_thang_đo": "Thứ bậc (nhãn)", "kiểu_gower": "ordinal"},
]

TITANIC_IDENTIFIER_COLUMNS = ["PassengerId", "Name", "Ticket"]
TITANIC_MISSING_COLUMNS = ["Age", "Cabin", "Embarked"]


# ---------------------------------------------------------------------------
# Tiện ích chung
# ---------------------------------------------------------------------------

def test_env(x: int) -> list[int]:
    """Trả về danh sách các số nguyên từ 1 đến x - 1."""
    if isinstance(x, bool) or not isinstance(x, int):
        raise TypeError("x phải là số nguyên")
    if x < 0:
        raise ValueError("x phải là số không âm")
    return list(range(1, x))


test_env.__test__ = False


def ensure_directories() -> None:
    """Tạo các thư mục data/ và outputs/ nếu chưa có."""
    for directory in (DATA_DIR, HEART_DIR, HEART_RAW_DIR, TITANIC_DIR, OUT_DIR, FIG_DIR, TABLE_DIR):
        directory.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Tự tạo thư mục & tự tải dữ liệu
# ---------------------------------------------------------------------------

DATA_README_TEXT = """# Dữ liệu buổi 1

Thư mục này được tạo tự động bởi `main.py` và chứa 2 bộ dữ liệu:

```text
data/
├── heart_disease/
│   ├── cleveland.csv          # 303 dòng × 14 cột (sinh từ raw UCI)
│   ├── heart-disease.names    # mô tả thuộc tính
│   └── raw/                   # dữ liệu gốc UCI (zip + processed.cleveland.data...)
└── titanic/
    ├── train.csv              # 891 dòng × 12 cột
    └── test.csv               # 418 dòng × 11 cột
```

Nguồn:
- Heart Disease: https://archive.ics.uci.edu/dataset/45/heart+disease
- Titanic: https://www.kaggle.com/c/titanic (mirror công khai agconti/kaggle-titanic)
"""


def download_file(url: str, dest: Path, timeout: int = 60) -> Path:
    """Tải ``url`` về ``dest`` nếu file chưa tồn tại (hoặc rỗng)."""
    dest = Path(dest)
    if dest.is_file() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response, dest.open("wb") as f:
            while True:
                chunk = response.read(1 << 16)
                if not chunk:
                    break
                f.write(chunk)
    except Exception as exc:
        if dest.exists():
            dest.unlink(missing_ok=True)
        raise RuntimeError(
            f"Không tải được dữ liệu từ {url}. "
            f"Vui lòng kiểm tra mạng hoặc đặt file thủ công tại {dest}."
        ) from exc
    return dest


def ensure_heart_disease_data() -> Path:
    """Đảm bảo có ``data/heart_disease/cleveland.csv`` (tải UCI nếu cần)."""
    csv_path = HEART_DIR / "cleveland.csv"
    if csv_path.is_file() and csv_path.stat().st_size > 0:
        return csv_path

    zip_path = HEART_RAW_DIR / "heart_disease.zip"
    download_file(HEART_DISEASE_URL, zip_path)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(HEART_RAW_DIR)

    raw_csv = HEART_RAW_DIR / "processed.cleveland.data"
    if not raw_csv.is_file():
        raise RuntimeError(f"Không tìm thấy {raw_csv} sau khi giải nén {zip_path}")
    df = pd.read_csv(raw_csv, header=None, names=COLUMNS, na_values=[MISSING_TOKEN])
    df.to_csv(csv_path, index=False)
    return csv_path


def ensure_titanic_data() -> tuple[Path, Path]:
    """Đảm bảo có ``data/titanic/train.csv`` và ``test.csv`` (tải Kaggle mirror nếu cần)."""
    train_path = TITANIC_DIR / "train.csv"
    test_path = TITANIC_DIR / "test.csv"
    download_file(TITANIC_TRAIN_URL, train_path)
    download_file(TITANIC_TEST_URL, test_path)
    return train_path, test_path


def ensure_data() -> None:
    """Tạo data/ và tự tải 2 bộ dữ liệu nếu chưa có."""
    ensure_directories()
    ensure_heart_disease_data()
    ensure_titanic_data()
    (DATA_DIR / "README.md").write_text(DATA_README_TEXT, encoding="utf-8")


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------

def load_heart_disease(name: str = "cleveland") -> pd.DataFrame:
    """Đọc bộ Heart Disease (mặc định Cleveland) thành DataFrame 14 cột.

    Giá trị thiếu ``?`` được chuyển thành ``NaN``.
    """
    path = HEART_DIR / f"{name}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu: {path}")
    df = pd.read_csv(path, na_values=[MISSING_TOKEN])
    if list(df.columns) != COLUMNS:
        raise ValueError(f"Header không khớp mong đợi: {list(df.columns)}")
    return df


def load_titanic(split: str = "train") -> pd.DataFrame:
    """Đọc bộ Titanic (``split`` là 'train' hoặc 'test')."""
    path = TITANIC_DIR / f"{split}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu: {path}")
    return pd.read_csv(path)


def load_all() -> dict[str, Any]:
    """Load cả 2 bộ dữ liệu và trả về dict."""
    return {
        "heart_disease": load_heart_disease("cleveland"),
        "titanic": {
            "train": load_titanic("train"),
            "test": load_titanic("test"),
        },
    }


# Các loader/helper tương thích với bộ test cũ (dạng list[dict])

def load_dataset(name: str = "cleveland", data_dir: str | Path | None = None) -> list[dict[str, float | None]]:
    """Đọc CSV Heart Disease dạng list[dict], ép kiểu số, ``?`` -> ``None``."""
    path = Path(data_dir) / f"{name}.csv" if data_dir is not None else HEART_DIR / f"{name}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu: {path}")

    rows: list[dict[str, float | None]] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"Header không khớp mong đợi: {reader.fieldnames}")
        for record in reader:
            row: dict[str, float | None] = {}
            for col in COLUMNS:
                raw = record[col].strip()
                row[col] = None if raw in ("", MISSING_TOKEN) else float(raw)
            rows.append(row)
    return rows


def binary_target(rows: Iterable[Mapping[str, float | None]]) -> list[int]:
    """Chuyển nhãn ``num`` (0–4) thành nhãn nhị phân ``num > 0``."""
    target: list[int] = []
    for row in rows:
        num = row["num"]
        if num is None:
            raise ValueError("Nhãn 'num' bị thiếu")
        target.append(1 if num > 0 else 0)
    return target


def missing_counts(rows: Iterable[Mapping[str, float | None]]) -> dict[str, int]:
    """Đếm số giá trị thiếu (None) theo từng cột."""
    counts = {col: 0 for col in COLUMNS}
    for row in rows:
        for col in COLUMNS:
            if row[col] is None:
                counts[col] += 1
    return counts


def column_values(rows: Iterable[Mapping[str, float | None]], column: str) -> list[float]:
    """Lấy các giá trị không thiếu của một cột."""
    if column not in COLUMNS:
        raise KeyError(f"Không có cột '{column}'")
    return [row[column] for row in rows if row[column] is not None]


def column_mean(rows: Iterable[Mapping[str, float | None]], column: str) -> float:
    """Tính trung bình một cột, bỏ qua giá trị thiếu."""
    values = column_values(rows, column)
    if not values:
        raise ValueError(f"Cột '{column}' không có giá trị nào")
    return sum(values) / len(values)


def prevalence(rows: Iterable[Mapping[str, float | None]]) -> float:
    """Tỷ lệ mẫu có bệnh (num > 0)."""
    targets = binary_target(rows)
    if not targets:
        raise ValueError("Không có dòng dữ liệu nào")
    return sum(targets) / len(targets)


# ---------------------------------------------------------------------------
# Phase A — Khám phá Heart Disease (Bài 4)
# ---------------------------------------------------------------------------

def heart_scale_table() -> pd.DataFrame:
    """Bảng phân loại 14 thuộc tính theo 4 nhóm thang đo."""
    return pd.DataFrame(HEART_SCALE_TABLE)


def heart_missing_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Thống kê số lượng và tỷ lệ % giá trị thiếu theo cột."""
    counts = df.isna().sum()
    table = pd.DataFrame({
        "thuộc_tính": counts.index,
        "số_giá_trị_thiếu": counts.to_numpy(),
        "tỷ_lệ_thiếu_phần_trăm": (counts.to_numpy() / len(df) * 100).round(2),
    })
    return table


def impute_missing_by_median(df: pd.DataFrame) -> pd.DataFrame:
    """Điền giá trị thiếu của mọi cột bằng median của chính cột đó."""
    out = df.copy()
    for col in COLUMNS:
        if out[col].isna().any():
            out[col] = out[col].fillna(out[col].median())
    return out


def imputation_log(df_before: pd.DataFrame, df_after: pd.DataFrame) -> pd.DataFrame:
    """Bảng log các cột được điền missing bằng median."""
    records: list[dict[str, Any]] = []
    for col in COLUMNS:
        missing = int(df_before[col].isna().sum())
        if missing > 0:
            records.append({
                "thuộc_tính": col,
                "số_giá_trị_thiếu": missing,
                "giá_trị_median_dùng_để_điền": df_before[col].median(),
            })
    return pd.DataFrame(records)


def descriptive_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Tính các tham số đặc trưng cho đủ 14 cột của Heart Disease."""
    scale_group = {row["thuộc_tính"]: row["nhóm_thang_đo"] for row in HEART_SCALE_TABLE}
    records: list[dict[str, Any]] = []
    for col in COLUMNS:
        values = df[col]
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        modes = values.mode()
        records.append({
            "thuộc_tính": col,
            "nhóm_thang_đo": scale_group.get(col, ""),
            "số_quan_sát": int(values.notna().sum()),
            "trung_bình": values.mean(),
            "trung_vị": values.median(),
            "yếu_vị": modes.iloc[0] if not modes.empty else np.nan,
            "độ_lệch_chuẩn": values.std(),
            "phương_sai": values.var(),
            "nhỏ_nhất": values.min(),
            "tứ_phân_vị_1": q1,
            "tứ_phân_vị_3": q3,
            "lớn_nhất": values.max(),
            "khoảng_biến_thiên": values.max() - values.min(),
            "khoảng_tứ_phân_vị": q3 - q1,
            "độ_lệch": values.skew(),
            "độ_nhọn": values.kurt(),
        })
    return pd.DataFrame(records)


def plot_age_by_disease(df: pd.DataFrame, out_path: Path | None = None) -> Path:
    """Vẽ histogram phân bố tuổi theo tình trạng bệnh (num > 0)."""
    ensure_directories()
    out_path = out_path or (FIG_DIR / "heart_age_by_disease.png")

    target = (df["num"] > 0).astype(int)
    ages_no = df.loc[target == 0, "age"]
    ages_yes = df.loc[target == 1, "age"]

    fig, ax = plt.subplots(figsize=(8, 5))
    bins = np.histogram_bin_edges(df["age"].dropna(), bins=15)
    ax.hist(ages_no, bins=bins, alpha=0.65, label=f"Không bệnh (n={len(ages_no)})", color="#4C72B0", edgecolor="white")
    ax.hist(ages_yes, bins=bins, alpha=0.65, label=f"Có bệnh (n={len(ages_yes)})", color="#DD8452", edgecolor="white")
    ax.axvline(ages_no.mean(), color="#4C72B0", linestyle="--", linewidth=1.5)
    ax.axvline(ages_yes.mean(), color="#DD8452", linestyle="--", linewidth=1.5)
    ax.set_title("Phân bố tuổi theo tình trạng bệnh — Heart Disease (Cleveland)")
    ax.set_xlabel("Tuổi (age)")
    ax.set_ylabel("Số bệnh nhân")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def run_phase_a(df: pd.DataFrame) -> dict[str, Any]:
    """Chạy toàn bộ Phase A và lưu kết quả."""
    ensure_directories()

    scale_df = heart_scale_table()
    scale_df.to_csv(TABLE_DIR / "heart_scale_types.csv", index=False)

    missing_df = heart_missing_stats(df)
    missing_df.to_csv(TABLE_DIR / "heart_missing.csv", index=False)

    df_imputed = impute_missing_by_median(df)
    imp_log = imputation_log(df, df_imputed)
    imp_log.to_csv(TABLE_DIR / "heart_imputation.csv", index=False)
    imputed_path = TABLE_DIR / "heart_imputed.csv"
    df_imputed.to_csv(imputed_path, index=False)

    stats_df = descriptive_stats(df_imputed)
    stats_path = TABLE_DIR / "heart_descriptive_stats.csv"
    stats_df.to_csv(stats_path, index=False, float_format="%.4f")

    fig_path = plot_age_by_disease(df_imputed)

    target = (df_imputed["num"] > 0).astype(int)
    rows_with_missing = int(df.isna().any(axis=1).sum())

    print("\n=== PHASE A — HEART DISEASE (CLEVELAND) ===")
    print(f"Kích thước: {df.shape[0]} dòng × {df.shape[1]} cột")
    print("Phân loại 14 thuộc tính theo 4 nhóm thang đo:")
    print(scale_df.to_string(index=False))
    print("\nGiá trị thiếu (chỉ hiển thị cột có missing):")
    print(missing_df[missing_df["số_giá_trị_thiếu"] > 0].to_string(index=False))
    print(f"Tổng số dòng có ít nhất 1 giá trị thiếu: {rows_with_missing}")
    print("\nĐiền giá trị thiếu bằng median của cùng biến:")
    print(imp_log.to_string(index=False))
    print(f"Kiểm tra sau điền: còn {int(df_imputed.isna().sum().sum())} giá trị thiếu.")
    print("\nTham số đặc trưng của 14 biến:")
    print(stats_df.round(4).to_string(index=False))
    print(f"\nNhãn bệnh (num > 0): 0 = {(target == 0).sum()}, 1 = {(target == 1).sum()} "
          f"(tỷ lệ bệnh = {target.mean():.1%})")
    print(f"Đã lưu bảng: {TABLE_DIR / 'heart_scale_types.csv'}")
    print(f"Đã lưu bảng: {TABLE_DIR / 'heart_missing.csv'}")
    print(f"Đã lưu bảng: {TABLE_DIR / 'heart_imputation.csv'}")
    print(f"Đã lưu bảng: {imputed_path}")
    print(f"Đã lưu bảng: {stats_path}")
    print(f"Đã lưu hình: {fig_path}")

    return {
        "scale_table": scale_df,
        "missing": missing_df,
        "imputation_log": imp_log,
        "imputed_df": df_imputed,
        "stats_table": stats_df,
        "figure": fig_path,
        "rows_with_missing": rows_with_missing,
        "imputed_path": imputed_path,
        "imputation_path": TABLE_DIR / "heart_imputation.csv",
        "stats_path": stats_path,
    }


# ---------------------------------------------------------------------------
# Phase B — Khám phá Titanic (Bài 5)
# ---------------------------------------------------------------------------

def titanic_missing_stats(train: pd.DataFrame, test: pd.DataFrame | None = None) -> pd.DataFrame:
    """Tỷ lệ giá trị thiếu của Age, Cabin, Embarked (train và test nếu có)."""
    frames = [("train", train)]
    if test is not None:
        frames.append(("test", test))

    records: list[dict[str, Any]] = []
    for split, df in frames:
        for col in TITANIC_MISSING_COLUMNS:
            missing = int(df[col].isna().sum())
            records.append({
                "tập_dữ_liệu": split,
                "thuộc_tính": col,
                "số_giá_trị_thiếu": missing,
                "tổng_số_dòng": len(df),
                "tỷ_lệ_thiếu_phần_trăm": round(missing / len(df) * 100, 2),
            })
    return pd.DataFrame(records)


def survival_by_pclass(train: pd.DataFrame) -> pd.DataFrame:
    """Tỷ lệ sống sót theo hạng vé (Pclass)."""
    grouped = train.groupby("Pclass")["Survived"].agg(
        tổng_số_hành_khách="count", số_sống_sót="sum", tỷ_lệ_sống_sót="mean"
    ).reset_index()
    grouped = grouped.rename(columns={"Pclass": "hạng_vé"})
    grouped["tỷ_lệ_sống_sót_phần_trăm"] = (grouped["tỷ_lệ_sống_sót"] * 100).round(2)
    return grouped[["hạng_vé", "tổng_số_hành_khách", "số_sống_sót", "tỷ_lệ_sống_sót", "tỷ_lệ_sống_sót_phần_trăm"]]


def plot_survival_by_pclass(table: pd.DataFrame, out_path: Path | None = None) -> Path:
    """Vẽ biểu đồ cột tỷ lệ sống sót theo Pclass."""
    ensure_directories()
    out_path = out_path or (FIG_DIR / "titanic_survival_by_pclass.png")

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(
        table["hạng_vé"].astype(str),
        table["tỷ_lệ_sống_sót_phần_trăm"],
        color=["#C44E52", "#DD8452", "#55A868"],
        edgecolor="white",
    )
    for bar, rate in zip(bars, table["tỷ_lệ_sống_sót_phần_trăm"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.2,
                f"{rate:.1f}%", ha="center", va="bottom", fontsize=10)
    ax.set_title("Tỷ lệ sống sót theo hạng vé (Pclass) — Titanic")
    ax.set_xlabel("Hạng vé (Pclass)")
    ax.set_ylabel("Tỷ lệ sống sót (%)")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def run_phase_b(train: pd.DataFrame, test: pd.DataFrame | None = None) -> dict[str, Any]:
    """Chạy toàn bộ Phase B và lưu kết quả."""
    ensure_directories()

    missing_df = titanic_missing_stats(train, test)
    missing_df.to_csv(TABLE_DIR / "titanic_missing.csv", index=False)

    survival_df = survival_by_pclass(train)
    survival_df.to_csv(TABLE_DIR / "titanic_survival_by_pclass.csv", index=False)

    fig_path = plot_survival_by_pclass(survival_df)

    print("\n=== PHASE B — TITANIC ===")
    print(f"Kích thước train: {train.shape[0]} dòng × {train.shape[1]} cột"
          + (f"; test: {test.shape[0]} dòng × {test.shape[1]} cột" if test is not None else ""))
    print("Tỷ lệ giá trị thiếu ở Age, Cabin, Embarked:")
    print(missing_df.to_string(index=False))
    print("\nThuộc tính định danh không mang thông tin dự báo trực tiếp:")
    for col in TITANIC_IDENTIFIER_COLUMNS:
        print(f"  - {col}: "
              + {"PassengerId": "mã định danh duy nhất mỗi hành khách",
                 "Name": "tên riêng, chỉ là định danh",
                 "Ticket": "số vé, là định danh"}[col])
    print("\nTỷ lệ sống sót theo hạng vé (Pclass):")
    print(survival_df.to_string(index=False))
    print(f"Đã lưu bảng: {TABLE_DIR / 'titanic_missing.csv'}")
    print(f"Đã lưu bảng: {TABLE_DIR / 'titanic_survival_by_pclass.csv'}")
    print(f"Đã lưu hình: {fig_path}")

    return {
        "missing": missing_df,
        "survival_by_pclass": survival_df,
        "identifier_columns": TITANIC_IDENTIFIER_COLUMNS,
        "figure": fig_path,
    }


# ---------------------------------------------------------------------------
# Phase C — Công thức Gower (Bài 6)
# ---------------------------------------------------------------------------

NUMERIC_TYPES = {"numeric", "number", "ratio", "interval"}
NOMINAL_TYPES = {"nominal", "categorical", "category"}
BINARY_TYPES = {"binary", "symmetric_binary", "symmetric"}
ASYMMETRIC_BINARY_TYPES = {"asymmetric_binary", "asymmetric"}
ORDINAL_TYPES = {"ordinal"}


def _is_missing(value: Any) -> bool:
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _normalize_col_spec(name: str, spec: Any, series: pd.Series) -> dict[str, Any]:
    """Chuẩn hóa khai báo kiểu cho một cột."""
    if spec is None:
        # Tự suy luận từ dtype
        if isinstance(series.dtype, pd.CategoricalDtype):
            if series.dtype.ordered:
                return {"type": "ordinal", "order": list(series.cat.categories)}
            return {"type": "nominal"}
        if pd.api.types.is_bool_dtype(series.dtype):
            return {"type": "binary"}
        if pd.api.types.is_numeric_dtype(series.dtype):
            return {"type": "numeric"}
        return {"type": "nominal"}

    if isinstance(spec, str):
        t = spec.lower()
        if t in ORDINAL_TYPES:
            return {"type": "ordinal", "order": None}
        return {"type": t}

    if isinstance(spec, Mapping):
        info = dict(spec)
        info["type"] = str(info.get("type", "nominal")).lower()
        if info["type"] in ORDINAL_TYPES and info.get("order") is None:
            if isinstance(series.dtype, pd.CategoricalDtype):
                info["order"] = list(series.cat.categories)
        return info

    raise TypeError(f"Khai báo kiểu cho cột '{name}' không hợp lệ: {spec!r}")


def _ordinal_ranks(series: pd.Series, order: Sequence[Any] | None) -> tuple[np.ndarray, int]:
    """Đổi giá trị thứ bậc sang hạng r ∈ {1..M} và trả về M.

    Giá trị thiếu được giữ là NaN. ``M`` là số bậc trong ``order`` (nếu có)
    hoặc số giá trị khác nhau quan sát được.
    """
    if order is None:
        values = series.dropna().unique().tolist()
        try:
            order = sorted(values)
        except TypeError:
            order = list(values)
    mapping = {v: i + 1 for i, v in enumerate(order)}
    ranks = series.map(lambda v: mapping.get(v, np.nan) if not _is_missing(v) else np.nan)
    return ranks.to_numpy(dtype=float), len(order)


def mixed_dissimilarity(
    X: pd.DataFrame | Sequence[Sequence[Any]],
    col_types: Mapping[str, Any] | Sequence[Any] | None = None,
    columns: Sequence[str] | None = None,
) -> np.ndarray:
    """Tính ma trận độ khác biệt Gower theo công thức (1.1).

    Tham số
    -------
    X : DataFrame hoặc mảng 2 chiều (n × p).
    col_types : dict {tên cột: kiểu} hoặc list kiểu theo thứ tự cột.
        Kiểu hỗ trợ: ``numeric``, ``nominal``, ``binary`` (đối xứng),
        ``asymmetric_binary``, ``ordinal`` (có thể kèm ``order``).
        Nếu bỏ qua, với DataFrame sẽ tự suy luận từ dtype.
    columns : tên cột khi X là mảng (tùy chọn).

    Trả về
    ------
    Ma trận numpy (n × n), đối xứng, đường chéo 0, giá trị trong [0, 1].
    """
    if isinstance(X, pd.DataFrame):
        df = X.reset_index(drop=True)
        col_names = list(df.columns)
        series_list = [df[c] for c in col_names]
    else:
        array = np.asarray(X, dtype=object)
        if array.ndim != 2:
            raise ValueError("X phải là DataFrame hoặc mảng 2 chiều")
        col_names = list(columns) if columns is not None else [f"col_{i}" for i in range(array.shape[1])]
        if len(col_names) != array.shape[1]:
            raise ValueError("Số tên cột không khớp số cột của X")
        series_list = [pd.Series(array[:, j]) for j in range(array.shape[1])]

    n = len(series_list[0]) if series_list else 0
    p = len(series_list)

    # Chuẩn hóa khai báo kiểu
    specs: list[dict[str, Any]] = []
    for j, (name, series) in enumerate(zip(col_names, series_list)):
        if col_types is None:
            spec = None
        elif isinstance(col_types, Mapping):
            spec = col_types.get(name)
        else:
            spec = list(col_types)[j] if j < len(col_types) else None
        specs.append(_normalize_col_spec(name, spec, series))

    # Chuẩn bị giá trị cho từng cột
    values = [series.to_numpy(dtype=object) for series in series_list]

    dis_sum = np.zeros((n, n), dtype=float)
    weight_sum = np.zeros((n, n), dtype=float)

    for j, spec in enumerate(specs):
        t = spec["type"]
        raw = values[j]
        missing = np.array([_is_missing(v) for v in raw], dtype=bool)

        if t in NUMERIC_TYPES:
            col = np.array([np.nan if missing[i] else float(raw[i]) for i in range(n)], dtype=float)
            valid = col[~np.isnan(col)]
            if valid.size == 0:
                continue
            col_min, col_max = float(valid.min()), float(valid.max())
            rng = col_max - col_min
            for i in range(n):
                for k in range(i + 1, n):
                    if missing[i] or missing[k]:
                        continue
                    d = 0.0 if rng == 0 else abs(col[i] - col[k]) / rng
                    dis_sum[i, k] += d
                    dis_sum[k, i] += d
                    weight_sum[i, k] += 1.0
                    weight_sum[k, i] += 1.0

        elif t in NOMINAL_TYPES or t in BINARY_TYPES or t in ASYMMETRIC_BINARY_TYPES:
            asymmetric = t in ASYMMETRIC_BINARY_TYPES
            for i in range(n):
                for k in range(i + 1, n):
                    if missing[i] or missing[k]:
                        continue
                    xi, xk = raw[i], raw[k]
                    if asymmetric and xi == 0 and xk == 0:
                        continue  # δ = 0: bỏ thuộc tính khỏi cặp
                    d = 0.0 if xi == xk else 1.0
                    dis_sum[i, k] += d
                    dis_sum[k, i] += d
                    weight_sum[i, k] += 1.0
                    weight_sum[k, i] += 1.0

        elif t in ORDINAL_TYPES:
            ranks, m = _ordinal_ranks(series_list[j], spec.get("order"))
            valid = ranks[~np.isnan(ranks)]
            if valid.size == 0:
                continue
            for i in range(n):
                for k in range(i + 1, n):
                    if np.isnan(ranks[i]) or np.isnan(ranks[k]):
                        continue
                    if m <= 1:
                        d = 0.0
                    else:
                        z_i = (ranks[i] - 1) / (m - 1)
                        z_k = (ranks[k] - 1) / (m - 1)
                        d = abs(z_i - z_k)
                    dis_sum[i, k] += d
                    dis_sum[k, i] += d
                    weight_sum[i, k] += 1.0
                    weight_sum[k, i] += 1.0

        else:
            raise ValueError(f"Kiểu thuộc tính không hỗ trợ: {t!r}")

    D = np.zeros((n, n), dtype=float)
    nonzero = weight_sum > 0
    D[nonzero] = dis_sum[nonzero] / weight_sum[nonzero]
    np.fill_diagonal(D, 0.0)
    return D


def exercise3_data() -> tuple[pd.DataFrame, dict[str, Any], np.ndarray]:
    """Dữ liệu Bài tập 3 và ma trận kỳ vọng tính tay."""
    X = pd.DataFrame({
        "Màu": ["Đỏ", "Xanh", "Đỏ"],
        "Mức_độ": ["Thấp", "Cao", "Trung bình"],
        "Giá_trị": [10, 30, 50],
    }, index=["P1", "P2", "P3"])
    col_types = {
        "Màu": "nominal",
        "Mức_độ": {"type": "ordinal", "order": ["Thấp", "Trung bình", "Cao"]},
        "Giá_trị": "numeric",
    }
    expected = np.array([
        [0.0, 2.5 / 3, 0.5],
        [2.5 / 3, 0.0, 2.0 / 3],
        [0.5, 2.0 / 3, 0.0],
    ])
    return X, col_types, expected


def run_phase_c() -> dict[str, Any]:
    """Chạy Phase C: cài Gower và kiểm chứng Bài tập 3."""
    ensure_directories()

    X, col_types, expected = exercise3_data()
    D = mixed_dissimilarity(X, col_types)

    assert np.allclose(D, expected, atol=1e-12), (
        f"Kết quả Gower không khớp Bài tập 3:\n{D}\nKỳ vọng:\n{expected}"
    )

    matrix_df = pd.DataFrame(D, index=X.index, columns=X.index)
    matrix_df.to_csv(TABLE_DIR / "gower_bt3_matrix.csv")

    print("\n=== PHASE C — CÔNG THỨC GOWER ===")
    print("Dữ liệu Bài tập 3:")
    print(X.to_string())
    print("\nMa trận độ khác biệt Gower d(Pi, Pj):")
    print(matrix_df.round(4).to_string())
    print("\nKỳ vọng tính tay:")
    print(pd.DataFrame(expected, index=X.index, columns=X.index).round(4).to_string())
    print("Kiểm chứng: KHỚP (sai số < 1e-12)")
    print(f"Đã lưu bảng: {TABLE_DIR / 'gower_bt3_matrix.csv'}")

    return {"matrix": D, "expected": expected, "table": matrix_df}


# ---------------------------------------------------------------------------
# Xuất báo cáo README.md
# ---------------------------------------------------------------------------

def _df_to_markdown(df: pd.DataFrame) -> str:
    """Chuyển DataFrame thành bảng Markdown (không cần package tabulate)."""
    def fmt(v: Any) -> str:
        if v is None:
            return ""
        try:
            if bool(pd.isna(v)):
                return ""
        except (TypeError, ValueError):
            pass
        if isinstance(v, (float, np.floating)):
            return f"{float(v):.4f}".rstrip("0").rstrip(".")
        return str(v).replace("|", "\\|")

    columns = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(fmt(row[c]) for c in df.columns) + " |")
    return "\n".join(lines)


def export_readme(results: dict[str, Any]) -> Path:
    """Ghi báo cáo tóm tắt 3 phase ra ``outputs/README.md``."""
    ensure_directories()
    out_path = OUT_DIR / "README.md"

    p1 = results["phase_a"]
    p2 = results["phase_b"]
    p3 = results["phase_c"]

    scale_df = p1["scale_table"]
    heart_missing = p1["missing"]
    heart_missing_nonzero = heart_missing[heart_missing["số_giá_trị_thiếu"] > 0]
    heart_imputation = p1["imputation_log"]
    heart_stats = p1["stats_table"]
    titanic_missing = p2["missing"]
    survival_df = p2["survival_by_pclass"]
    gower_df = p3["table"]

    exercise_x, _, expected = exercise3_data()
    expected_df = pd.DataFrame(expected, index=exercise_x.index, columns=exercise_x.index)

    lines: list[str] = []
    lines.append("# Báo cáo buổi 1 — Khám phá dữ liệu & Công thức Gower")
    lines.append("")
    lines.append("Báo cáo được sinh tự động bởi `sessions/buoi-1/main.py` sau khi chạy 3 phase:")
    lines.append("")
    lines.append("- **Phase A (Bài 4):** Khám phá Heart Disease (Cleveland, UCI).")
    lines.append("- **Phase B (Bài 5):** Khám phá Titanic (Kaggle).")
    lines.append("- **Phase C (Bài 6):** Cài đặt công thức Gower và kiểm chứng Bài tập 3.")
    lines.append("")

    lines.append("## Cách chạy")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 sessions/buoi-1/main.py")
    lines.append("python3 -m pytest sessions/buoi-1/tests -v")
    lines.append("```")
    lines.append("")

    lines.append("## Dữ liệu đã nạp")
    lines.append("")
    lines.append(f"- Heart Disease (Cleveland): {results['heart_shape'][0]} dòng × {results['heart_shape'][1]} cột")
    lines.append(f"- Titanic train: {results['titanic_train_shape'][0]} dòng × {results['titanic_train_shape'][1]} cột")
    lines.append(f"- Titanic test: {results['titanic_test_shape'][0]} dòng × {results['titanic_test_shape'][1]} cột")
    lines.append("")

    lines.append("## Phase A — Heart Disease (Cleveland, UCI)")
    lines.append("")
    lines.append("### Phân loại 14 thuộc tính theo 4 nhóm thang đo")
    lines.append("")
    lines.append(_df_to_markdown(scale_df))
    lines.append("")
    lines.append("### Giá trị thiếu (`?`)")
    lines.append("")
    lines.append(_df_to_markdown(heart_missing_nonzero))
    lines.append("")
    lines.append(
        f"Tổng số dòng có ít nhất 1 giá trị thiếu: **{p1['rows_with_missing']}** / {results['heart_shape'][0]}."
    )
    lines.append("")
    lines.append("### Điền giá trị thiếu bằng median của cùng biến")
    lines.append("")
    lines.append(_df_to_markdown(heart_imputation))
    lines.append("")
    lines.append("Ghi chú: mọi cột có giá trị thiếu đều được điền bằng median của chính cột đó. "
                 "Cột `thal` là biến định danh được mã hóa số (3, 6, 7) nên median = mode = 3.0; "
                 "giá trị điền trùng với mode nên không làm lệch ngữ nghĩa.")
    lines.append("")
    lines.append("### Tham số đặc trưng của 14 biến")
    lines.append("")
    lines.append(_df_to_markdown(heart_stats))
    lines.append("")
    lines.append("Ghi chú: với các biến định danh/nhị phân/thứ bậc, các tham số trung bình, "
                 "độ lệch chuẩn... chỉ mang tính mô tả mã hóa số, không có ý nghĩa định lượng thực sự.")
    lines.append("")
    lines.append("### Phân bố tuổi theo tình trạng bệnh")
    lines.append("")
    lines.append("![Phân bố tuổi theo tình trạng bệnh](figures/heart_age_by_disease.png)")
    lines.append("")

    lines.append("## Phase B — Titanic (Kaggle)")
    lines.append("")
    lines.append("### Tỷ lệ giá trị thiếu ở Age, Cabin, Embarked")
    lines.append("")
    lines.append(_df_to_markdown(titanic_missing))
    lines.append("")
    lines.append("### Thuộc tính định danh không mang thông tin dự báo trực tiếp")
    lines.append("")
    identifier_reasons = {
        "PassengerId": "mã định danh duy nhất mỗi hành khách",
        "Name": "tên riêng, chỉ là định danh",
        "Ticket": "số vé, là định danh",
    }
    for col in p2["identifier_columns"]:
        lines.append(f"- `{col}`: {identifier_reasons.get(col, 'thuộc tính định danh')}")
    lines.append("")
    lines.append("### Tỷ lệ sống sót theo hạng vé (Pclass)")
    lines.append("")
    lines.append(_df_to_markdown(survival_df))
    lines.append("")
    lines.append("![Tỷ lệ sống sót theo Pclass](figures/titanic_survival_by_pclass.png)")
    lines.append("")

    lines.append("## Phase C — Công thức Gower (Bài 6)")
    lines.append("")
    lines.append("### Dữ liệu Bài tập 3")
    lines.append("")
    lines.append(_df_to_markdown(exercise_x))
    lines.append("")
    lines.append("### Ma trận độ khác biệt Gower")
    lines.append("")
    lines.append(_df_to_markdown(gower_df))
    lines.append("")
    lines.append("Ma trận kỳ vọng tính tay:")
    lines.append("")
    lines.append(_df_to_markdown(expected_df))
    lines.append("")
    lines.append("Kết quả kiểm chứng: **KHỚP** với tính tay (`d(P1,P2) ≈ 0.8333`, "
                 "`d(P1,P3) = 0.5`, `d(P2,P3) ≈ 0.6667`, sai số < 1e-12).")
    lines.append("")

    lines.append("## Danh sách outputs")
    lines.append("")
    lines.append("### Hình ảnh")
    lines.append("")
    lines.append("- [`figures/heart_age_by_disease.png`](figures/heart_age_by_disease.png)")
    lines.append("- [`figures/titanic_survival_by_pclass.png`](figures/titanic_survival_by_pclass.png)")
    lines.append("")
    lines.append("### Bảng dữ liệu")
    lines.append("")
    lines.append("- [`tables/heart_scale_types.csv`](tables/heart_scale_types.csv)")
    lines.append("- [`tables/heart_missing.csv`](tables/heart_missing.csv)")
    lines.append("- [`tables/heart_imputation.csv`](tables/heart_imputation.csv)")
    lines.append("- [`tables/heart_imputed.csv`](tables/heart_imputed.csv)")
    lines.append("- [`tables/heart_descriptive_stats.csv`](tables/heart_descriptive_stats.csv)")
    lines.append("- [`tables/titanic_missing.csv`](tables/titanic_missing.csv)")
    lines.append("- [`tables/titanic_survival_by_pclass.csv`](tables/titanic_survival_by_pclass.csv)")
    lines.append("- [`tables/gower_bt3_matrix.csv`](tables/gower_bt3_matrix.csv)")
    lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    ensure_directories()
    ensure_data()

    data = load_all()
    heart = data["heart_disease"]
    titanic_train = data["titanic"]["train"]
    titanic_test = data["titanic"]["test"]

    print("=== LOAD DỮ LIỆU ===")
    print(f"Heart Disease (Cleveland): {heart.shape[0]} dòng × {heart.shape[1]} cột")
    print(f"Titanic train: {titanic_train.shape[0]} dòng × {titanic_train.shape[1]} cột")
    print(f"Titanic test:  {titanic_test.shape[0]} dòng × {titanic_test.shape[1]} cột")

    r1 = run_phase_a(heart)
    r2 = run_phase_b(titanic_train, titanic_test)
    r3 = run_phase_c()

    readme_path = export_readme({
        "heart_shape": heart.shape,
        "titanic_train_shape": titanic_train.shape,
        "titanic_test_shape": titanic_test.shape,
        "phase_a": r1,
        "phase_b": r2,
        "phase_c": r3,
    })
    print(f"\nĐã lưu README: {readme_path}")

    print("\n=== HOÀN TẤT ===")
    print(f"Outputs: {OUT_DIR}")


if __name__ == "__main__":
    main()
