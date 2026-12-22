# Heart Disease (UCI #45) — Cleveland

- `cleveland.csv`: bộ Cleveland 303 mẫu × 14 thuộc tính (đã gán header).
- `raw/`: dữ liệu gốc giải nén từ `heart_disease.zip` (UCI), trong đó `processed.cleveland.data` là bản gốc không header của `cleveland.csv`, `heart-disease.names` mô tả các thuộc tính.

Cột: `age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, num`.

Giá trị thiếu được đánh dấu `?` (trong `cleveland.csv`: `ca` thiếu 4, `thal` thiếu 2).
`num` là chẩn đoán bệnh (0 = không bệnh, 1–4 = mức độ nặng dần).
