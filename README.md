# 🩺 Hệ thống Gợi ý Bệnh lý Ban đầu

> **Clinical Decision Support System** — Hệ thống hỗ trợ gợi ý bệnh ban đầu dựa trên thuật toán Rule-Based Scoring, được xây dựng bằng **Python + Streamlit** với giao diện dark clinical hiện đại.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?style=flat&logo=pandas&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

---

## 📸 UI Preview

### Page 1 — Nhập thông tin bệnh nhân
> Trang nhập liệu ban đầu với giao diện dark clinical, form nhập tuổi, giới tính, thời gian triệu chứng và multiselect triệu chứng.

![Patient Intake Page](screenshots/intake_page.png)

---

### Page 2 — Dashboard phân tích (Tab: Chẩn đoán ban đầu)
> Sau khi submit, hệ thống chuyển sang dashboard hiển thị Top 3 bệnh gợi ý với progress bar, badge màu sắc theo rank, hồ sơ bệnh nhân và bảng kết quả đầy đủ.

![Analysis Dashboard](screenshots/dashboard_analysis.png)

---

### Page 2 — Dashboard (Tab: Tổng quan dữ liệu)
> 4 KPI cards với icon chuyên khoa SVG, 2 biểu đồ thống kê và danh sách dấu hiệu cảnh báo.

![Data Overview Dashboard](screenshots/dashboard_overview.png)

---

## ✨ Tính năng

| Tính năng | Mô tả |
|---|---|
| 🔀 Multi-page flow | Trang nhập thông tin → Dashboard phân tích |
| 🔍 Rule-Based Scoring | Tính điểm phù hợp theo công thức tỉ lệ triệu chứng trùng khớp |
| 🏥 Top 3 bệnh gợi ý | Hiển thị card kết quả với progress bar, badge rank, chuyên khoa |
| ⚠️ Phân loại nguy cơ | 3 mức: Thấp 🟢 / Trung bình 🟡 / Cao 🔴 dựa trên dấu hiệu cảnh báo |
| 📊 KPI Dashboard | 4 metric cards + 2 biểu đồ tần suất |
| 🌙 Dark theme | Giao diện tối chuyên nghiệp với bảng màu tương phản cao |
| 🔙 Navigation | Nút "Nhập lại thông tin" để quay về form |

---

## 🎨 Design System

```
Background:  #0A0F1E  (Deep Navy)
Cards:       #141B2D  (Dark Slate)
Accent 1:    #38BDF8  (Sky Blue  — primary)
Accent 2:    #818CF8  (Indigo    — secondary)
Accent 3:    #34D399  (Emerald   — success)
Warning:     #FB923C  (Orange    — alert)
Danger:      #EF4444  (Red       — high risk)
Font:        Inter (Google Fonts)
```

---

## 🧠 Thuật toán

Hệ thống sử dụng **Rule-Based Scoring Engine**:

```
Điểm phù hợp (%) = (Số triệu chứng trùng khớp / Tổng triệu chứng của bệnh) × 100
```

**Phân loại nguy cơ:**
- 🟢 **Thấp** — 0 dấu hiệu cảnh báo
- 🟡 **Trung bình** — 1 dấu hiệu cảnh báo
- 🔴 **Cao** — ≥2 dấu hiệu cảnh báo (khuyến nghị cấp cứu)

**Cơ sở dữ liệu bệnh mẫu:**
Cảm cúm · Viêm họng · Viêm phế quản · Rối loạn tiêu hóa · Đau dạ dày · Sốt xuất huyết · Dị ứng

---

## 🚀 Cài đặt và chạy

### Yêu cầu
- Python 3.9+
- pip

### Cài đặt

```bash
# Clone repo
git clone https://github.com/LeoPham20303/ESC_2025.git
cd ESC_2025

# Tạo virtual environment
python3 -m venv .venv
source .venv/bin/activate      # macOS / Linux
# .venv\Scripts\activate       # Windows

# Cài dependencies
pip install -r requirements.txt
```

### Chạy ứng dụng

```bash
streamlit run app.py
```

Mở trình duyệt tại: [http://localhost:8501](http://localhost:8501)

---

## 📁 Cấu trúc dự án

```
ESC_2025/
├── app.py                  # Ứng dụng chính Streamlit
├── requirements.txt        # Dependencies
├── screenshots/            # Ảnh chụp màn hình giao diện
│   ├── intake_page.png
│   ├── dashboard_analysis.png
│   └── dashboard_overview.png
└── README.md
```

---

## 📦 Dependencies

```
streamlit>=1.50
pandas>=2.0
```

---

## ⚠️ Lưu ý

> Hệ thống chỉ phục vụ **mục đích học tập và demo đồ án**. Không thay thế chẩn đoán, xét nghiệm hoặc tư vấn trực tiếp từ bác sĩ.

---

## 👤 Tác giả

**Phạm Nhật Linh** — Đồ án môn học  
📧 Liên hệ qua GitHub: [@LeoPham20303](https://github.com/LeoPham20303)
