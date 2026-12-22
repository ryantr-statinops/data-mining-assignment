# Báo cáo buổi 1 — Khám phá dữ liệu & Công thức Gower

Báo cáo được sinh tự động bởi `sessions/buoi-1/main.py` sau khi chạy 3 phase:

- **Phase A (Bài 4):** Khám phá Heart Disease (Cleveland, UCI).
- **Phase B (Bài 5):** Khám phá Titanic (Kaggle).
- **Phase C (Bài 6):** Cài đặt công thức Gower và kiểm chứng Bài tập 3.

## Cách chạy

```bash
python3 sessions/buoi-1/main.py
python3 -m pytest sessions/buoi-1/tests -v
```

## Dữ liệu đã nạp

- Heart Disease (Cleveland): 303 dòng × 14 cột
- Titanic train: 891 dòng × 12 cột
- Titanic test: 418 dòng × 11 cột

## Phase A — Heart Disease (Cleveland, UCI)

### Phân loại 14 thuộc tính theo 4 nhóm thang đo

| thuộc_tính | ý_nghĩa | nhóm_thang_đo | kiểu_gower |
| --- | --- | --- | --- |
| age | Tuổi (năm) | Số (tỷ lệ) | numeric |
| sex | Giới tính (1 = nam, 0 = nữ) | Nhị phân đối xứng | binary |
| cp | Loại đau ngực (1–4) | Định danh | nominal |
| trestbps | Huyết áp nghỉ (mm Hg) | Số (tỷ lệ) | numeric |
| chol | Cholesterol huyết thanh (mg/dl) | Số (tỷ lệ) | numeric |
| fbs | Đường huyết đói > 120 mg/dl (1 = có) | Nhị phân đối xứng | binary |
| restecg | Điện tâm đồ khi nghỉ (0, 1, 2) | Định danh | nominal |
| thalach | Nhịp tim tối đa đạt được | Số (tỷ lệ) | numeric |
| exang | Đau thắt ngực khi gắng sức (1 = có) | Nhị phân đối xứng | binary |
| oldpeak | Chênh lệch ST khi gắng sức so với nghỉ | Số (tỷ lệ) | numeric |
| slope | Độ dốc đoạn ST gắng sức (upsloping < flat < downsloping) | Thứ bậc | ordinal |
| ca | Số mạch máu chính bị hẹp (0–3) | Số rời rạc (tỷ lệ) | numeric |
| thal | Xạ hình thalium (3 bình thường, 6 cố định, 7 hồi phục) | Định danh | nominal |
| num | Chẩn đoán bệnh (0 = không bệnh, 1–4 = nặng dần) | Thứ bậc (nhãn) | ordinal |

### Giá trị thiếu (`?`)

| thuộc_tính | số_giá_trị_thiếu | tỷ_lệ_thiếu_phần_trăm |
| --- | --- | --- |
| ca | 4 | 1.32 |
| thal | 2 | 0.66 |

Tổng số dòng có ít nhất 1 giá trị thiếu: **6** / 303.

### Điền giá trị thiếu bằng median của cùng biến

| thuộc_tính | số_giá_trị_thiếu | giá_trị_median_dùng_để_điền |
| --- | --- | --- |
| ca | 4 | 0 |
| thal | 2 | 3 |

Ghi chú: mọi cột có giá trị thiếu đều được điền bằng median của chính cột đó. Cột `thal` là biến định danh được mã hóa số (3, 6, 7) nên median = mode = 3.0; giá trị điền trùng với mode nên không làm lệch ngữ nghĩa.

### Tham số đặc trưng của 14 biến

| thuộc_tính | nhóm_thang_đo | số_quan_sát | trung_bình | trung_vị | yếu_vị | độ_lệch_chuẩn | phương_sai | nhỏ_nhất | tứ_phân_vị_1 | tứ_phân_vị_3 | lớn_nhất | khoảng_biến_thiên | khoảng_tứ_phân_vị | độ_lệch | độ_nhọn |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| age | Số (tỷ lệ) | 303 | 54.4389 | 56 | 58 | 9.0387 | 81.6974 | 29 | 48 | 61 | 77 | 48 | 13 | -0.2091 | -0.5234 |
| sex | Nhị phân đối xứng | 303 | 0.6799 | 1 | 1 | 0.4673 | 0.2184 | 0 | 0 | 1 | 1 | 1 | 1 | -0.7749 | -1.4088 |
| cp | Định danh | 303 | 3.1584 | 3 | 4 | 0.9601 | 0.9218 | 1 | 3 | 4 | 4 | 3 | 1 | -0.8418 | -0.4007 |
| trestbps | Số (tỷ lệ) | 303 | 131.6898 | 130 | 120 | 17.5997 | 309.7511 | 94 | 120 | 140 | 200 | 106 | 20 | 0.706 | 0.8801 |
| chol | Số (tỷ lệ) | 303 | 246.6931 | 241 | 197 | 51.7769 | 2680.8492 | 126 | 211 | 275 | 564 | 438 | 64 | 1.1355 | 4.4917 |
| fbs | Nhị phân đối xứng | 303 | 0.1485 | 0 | 0 | 0.3562 | 0.1269 | 0 | 0 | 0 | 1 | 1 | 0 | 1.9867 | 1.9597 |
| restecg | Định danh | 303 | 0.9901 | 1 | 0 | 0.995 | 0.99 | 0 | 0 | 2 | 2 | 2 | 2 | 0.0199 | -1.9993 |
| thalach | Số (tỷ lệ) | 303 | 149.6073 | 153 | 162 | 22.875 | 523.2658 | 71 | 133.5 | 166 | 202 | 131 | 32.5 | -0.5374 | -0.0535 |
| exang | Nhị phân đối xứng | 303 | 0.3267 | 0 | 0 | 0.4698 | 0.2207 | 0 | 0 | 1 | 1 | 1 | 1 | 0.7425 | -1.4583 |
| oldpeak | Số (tỷ lệ) | 303 | 1.0396 | 0.8 | 0 | 1.1611 | 1.3481 | 0 | 0 | 1.6 | 6.2 | 6.2 | 1.6 | 1.2697 | 1.5758 |
| slope | Thứ bậc | 303 | 1.6007 | 2 | 1 | 0.6162 | 0.3797 | 1 | 1 | 2 | 3 | 2 | 1 | 0.5083 | -0.6275 |
| ca | Số rời rạc (tỷ lệ) | 303 | 0.6634 | 0 | 0 | 0.9344 | 0.8731 | 0 | 0 | 1 | 3 | 3 | 1 | 1.2088 | 0.3076 |
| thal | Định danh | 303 | 4.7228 | 3 | 3 | 1.9384 | 3.7573 | 3 | 3 | 7 | 7 | 4 | 4 | 0.2564 | -1.9117 |
| num | Thứ bậc (nhãn) | 303 | 0.9373 | 0 | 0 | 1.2285 | 1.5093 | 0 | 0 | 2 | 4 | 4 | 2 | 1.0585 | -0.1388 |

Ghi chú: với các biến định danh/nhị phân/thứ bậc, các tham số trung bình, độ lệch chuẩn... chỉ mang tính mô tả mã hóa số, không có ý nghĩa định lượng thực sự.

### Phân bố tuổi theo tình trạng bệnh

![Phân bố tuổi theo tình trạng bệnh](figures/heart_age_by_disease.png)

## Phase B — Titanic (Kaggle)

### Tỷ lệ giá trị thiếu ở Age, Cabin, Embarked

| tập_dữ_liệu | thuộc_tính | số_giá_trị_thiếu | tổng_số_dòng | tỷ_lệ_thiếu_phần_trăm |
| --- | --- | --- | --- | --- |
| train | Age | 177 | 891 | 19.87 |
| train | Cabin | 687 | 891 | 77.1 |
| train | Embarked | 2 | 891 | 0.22 |
| test | Age | 86 | 418 | 20.57 |
| test | Cabin | 327 | 418 | 78.23 |
| test | Embarked | 0 | 418 | 0 |

### Thuộc tính định danh không mang thông tin dự báo trực tiếp

- `PassengerId`: mã định danh duy nhất mỗi hành khách
- `Name`: tên riêng, chỉ là định danh
- `Ticket`: số vé, là định danh

### Tỷ lệ sống sót theo hạng vé (Pclass)

| hạng_vé | tổng_số_hành_khách | số_sống_sót | tỷ_lệ_sống_sót | tỷ_lệ_sống_sót_phần_trăm |
| --- | --- | --- | --- | --- |
| 1 | 216 | 136 | 0.6296 | 62.96 |
| 2 | 184 | 87 | 0.4728 | 47.28 |
| 3 | 491 | 119 | 0.2424 | 24.24 |

![Tỷ lệ sống sót theo Pclass](figures/titanic_survival_by_pclass.png)

## Phase C — Công thức Gower (Bài 6)

### Dữ liệu Bài tập 3

| Màu | Mức_độ | Giá_trị |
| --- | --- | --- |
| Đỏ | Thấp | 10 |
| Xanh | Cao | 30 |
| Đỏ | Trung bình | 50 |

### Ma trận độ khác biệt Gower

| P1 | P2 | P3 |
| --- | --- | --- |
| 0 | 0.8333 | 0.5 |
| 0.8333 | 0 | 0.6667 |
| 0.5 | 0.6667 | 0 |

Ma trận kỳ vọng tính tay:

| P1 | P2 | P3 |
| --- | --- | --- |
| 0 | 0.8333 | 0.5 |
| 0.8333 | 0 | 0.6667 |
| 0.5 | 0.6667 | 0 |

Kết quả kiểm chứng: **KHỚP** với tính tay (`d(P1,P2) ≈ 0.8333`, `d(P1,P3) = 0.5`, `d(P2,P3) ≈ 0.6667`, sai số < 1e-12).

## Danh sách outputs

### Hình ảnh

- [`figures/heart_age_by_disease.png`](figures/heart_age_by_disease.png)
- [`figures/titanic_survival_by_pclass.png`](figures/titanic_survival_by_pclass.png)

### Bảng dữ liệu

- [`tables/heart_scale_types.csv`](tables/heart_scale_types.csv)
- [`tables/heart_missing.csv`](tables/heart_missing.csv)
- [`tables/heart_imputation.csv`](tables/heart_imputation.csv)
- [`tables/heart_imputed.csv`](tables/heart_imputed.csv)
- [`tables/heart_descriptive_stats.csv`](tables/heart_descriptive_stats.csv)
- [`tables/titanic_missing.csv`](tables/titanic_missing.csv)
- [`tables/titanic_survival_by_pclass.csv`](tables/titanic_survival_by_pclass.csv)
- [`tables/gower_bt3_matrix.csv`](tables/gower_bt3_matrix.csv)
