import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Hệ thống Gợi ý Bệnh lý Ban đầu",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Session State Init ────────────────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "intake"
if "patient" not in st.session_state:
    st.session_state.patient = {}

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

DARK_CSS = """
<style>
/* ── Base ── */
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
.stApp { background-color: #0A0F1E; }
.block-container { padding: 0 !important; max-width: 100% !important; }
#MainMenu, footer, header { visibility: hidden; }
div[data-testid="stSidebar"] { display: none !important; }
div[data-testid="collapsedControl"] { display: none !important; }

/* ── Inputs (dark) ── */
input, textarea, select,
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
div[data-testid="stNumberInput"] input {
    background-color: #141B2D !important;
    border: 1px solid #2D3748 !important;
    border-radius: 10px !important;
    color: #E2E8F0 !important;
    font-size: 15px !important;
    font-family: 'Inter', sans-serif !important;
}
div[data-baseweb="select"] > div:focus-within,
div[data-baseweb="input"] > div:focus-within { border-color: #38BDF8 !important; }

/* ── Labels ── */
label { color: #94A3B8 !important; font-size: 12px !important; font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: .06em !important; }

/* ── Dropdown menu ── */
ul[data-baseweb="menu"] { background-color: #1E293B !important; border: 1px solid #334155 !important; border-radius: 12px !important; }
li[role="option"] { color: #E2E8F0 !important; }
li[role="option"]:hover { background-color: #334155 !important; }

/* ── Multiselect tags ── */
span[data-baseweb="tag"] {
    background-color: #1D4ED820 !important;
    color: #38BDF8 !important;
    border: 1px solid #38BDF840 !important;
    border-radius: 999px !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    padding: 2px 10px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: #141B2D;
    padding: 6px;
    border-radius: 14px;
    border: 1px solid #1E293B;
    margin-bottom: 1.5rem !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px !important;
    padding: 9px 22px !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #64748B !important;
    background: transparent !important;
    border: none !important;
    transition: all .2s ease;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #38BDF8, #818CF8) !important;
    color: #0A0F1E !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 16px rgba(56,189,248,.3) !important;
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] { display: none !important; }

/* ── DataFrames ── */
.stDataFrame { border-radius: 14px !important; overflow: hidden !important; }
div[data-testid="stDataFrame"] table { background-color: #141B2D !important; color: #E2E8F0 !important; }
div[data-testid="stDataFrame"] th { background-color: #1E293B !important; color: #94A3B8 !important; border-bottom: 1px solid #334155 !important; }
div[data-testid="stDataFrame"] td { border-bottom: 1px solid #1E293B !important; }

/* ── Charts ── */
.stVegaLiteChart, .js-plotly-plot { border-radius: 14px !important; }
</style>
"""
st.markdown(DARK_CSS, unsafe_allow_html=True)

# ── Data ─────────────────────────────────────────────────────────────────────
DISEASE_RULES = {
    "Cảm cúm":           {"symptoms": ["Sốt", "Ho", "Đau họng", "Sổ mũi", "Mệt mỏi", "Đau đầu"],            "advice": "Nghỉ ngơi, uống đủ nước, theo dõi nhiệt độ. Nếu sốt cao kéo dài hoặc khó thở cần đi khám.",             "department": "Nội tổng quát / Tai Mũi Họng",  "icon": "🤧"},
    "Viêm họng":          {"symptoms": ["Đau họng", "Ho", "Sốt", "Khàn tiếng", "Nuốt đau"],                   "advice": "Giữ ấm cổ, uống nước ấm. Nếu đau họng nặng, sốt cao hoặc có mủ họng cần đi khám.",                   "department": "Tai Mũi Họng",                   "icon": "🗣️"},
    "Viêm phế quản":      {"symptoms": ["Ho", "Khó thở", "Đau ngực", "Sốt", "Mệt mỏi", "Khò khè"],           "advice": "Theo dõi tình trạng hô hấp. Nếu khó thở, đau ngực hoặc ho kéo dài cần đi khám sớm.",                  "department": "Hô hấp",                         "icon": "🫁"},
    "Rối loạn tiêu hóa":  {"symptoms": ["Đau bụng", "Buồn nôn", "Tiêu chảy", "Đầy bụng", "Mệt mỏi"],         "advice": "Bù nước, ăn nhẹ, theo dõi số lần đi ngoài. Nếu mất nước, đau bụng dữ dội hoặc sốt cao cần đi khám.",   "department": "Tiêu hóa",                       "icon": "🤢"},
    "Đau dạ dày":         {"symptoms": ["Đau bụng", "Buồn nôn", "Ợ chua", "Đầy bụng", "Chán ăn"],             "advice": "Ăn uống điều độ, tránh thức ăn cay nóng. Nếu đau nhiều, nôn ói hoặc sụt cân cần đi khám.",             "department": "Tiêu hóa",                       "icon": "🍽️"},
    "Sốt xuất huyết":     {"symptoms": ["Sốt", "Đau đầu", "Đau cơ", "Mệt mỏi", "Phát ban", "Chảy máu cam"],  "advice": "Cần đi khám để xét nghiệm và theo dõi tiểu cầu, đặc biệt nếu sốt cao hoặc có dấu hiệu xuất huyết.",    "department": "Truyền nhiễm / Nội tổng quát",  "icon": "🦟"},
    "Dị ứng":             {"symptoms": ["Phát ban", "Ngứa", "Sổ mũi", "Khó thở", "Sưng môi/mặt"],             "advice": "Tránh tác nhân nghi ngờ gây dị ứng. Nếu khó thở hoặc sưng mặt/môi cần đi cấp cứu.",                   "department": "Dị ứng - Miễn dịch / Da liễu",  "icon": "🌿"},
}
DANGER_SIGNS = ["Khó thở", "Đau ngực", "Sốt cao trên 39°C", "Lơ mơ", "Co giật", "Chảy máu cam", "Sưng môi/mặt"]
ALL_SYMPTOMS = sorted(set(s for d in DISEASE_RULES.values() for s in d["symptoms"]) | set(DANGER_SIGNS))

def calculate_score(selected, disease_symptoms):
    matched = set(selected) & set(disease_symptoms)
    score   = len(matched) / len(disease_symptoms) * 100 if disease_symptoms else 0
    return round(score, 1), sorted(matched)

def get_risk(selected):
    n = len(set(selected) & set(DANGER_SIGNS))
    if n >= 2: return "Cao",        "Có nhiều dấu hiệu cảnh báo — đề nghị đi khám hoặc cấp cứu ngay.",       "#450A0A", "#EF4444", "#FCA5A5"
    if n == 1: return "Trung bình", "Có dấu hiệu cần theo dõi — nên đi khám nếu triệu chứng nặng hơn.",       "#451A03", "#F59E0B", "#FCD34D"
    return         "Thấp",          "Chưa ghi nhận dấu hiệu cảnh báo nghiêm trọng.",                           "#052E16", "#10B981", "#6EE7B7"

# ── SVG Icons ─────────────────────────────────────────────────────────────────
ICON_STETHOSCOPE = '<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>'
ICON_ACTIVITY    = '<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#818CF8" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>'
ICON_CLIPBOARD   = '<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#34D399" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect width="8" height="4" x="8" y="2" rx="1" ry="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M12 11h4"/><path d="M12 16h4"/><path d="M8 11h.01"/><path d="M8 16h.01"/></svg>'
ICON_SHIELD      = '<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FB923C" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M12 8v4"/><path d="M12 16h.01"/></svg>'

# Card helper
def dark_card(content, border_color="#2D3748", glow=False):
    glow_css = f"box-shadow:0 0 24px {border_color}40;" if glow else "box-shadow:0 4px 24px rgba(0,0,0,.4);"
    return (
        f'<div style="background:#141B2D;border:1px solid {border_color};border-radius:16px;padding:22px 24px;{glow_css}">'
        f'{content}</div>'
    )

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — PATIENT INTAKE
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.page == "intake":

    # Full-page centered layout
    st.markdown(
        '<div style="min-height:100vh;background:#0A0F1E;display:flex;align-items:center;justify-content:center;padding:40px 20px;">'
        # Header
        '<div style="width:100%;max-width:560px;">'
        # Logo + Title
        '<div style="text-align:center;margin-bottom:40px;">'
        '<div style="display:inline-flex;align-items:center;justify-content:center;width:64px;height:64px;'
        'background:linear-gradient(135deg,#38BDF8,#818CF8);border-radius:18px;margin-bottom:16px;'
        'box-shadow:0 0 32px rgba(56,189,248,.35);">'
        '<span style="font-size:30px;">🩺</span></div>'
        '<div style="font-size:26px;font-weight:800;color:#F1F5F9;letter-spacing:-0.03em;line-height:1.2;">Hệ thống Gợi ý Bệnh lý</div>'
        '<div style="font-size:13px;color:#475569;margin-top:6px;font-weight:500;">Clinical Decision Support · Rule-Based Engine</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Card wrapper start
    st.markdown(
        '<div style="background:#141B2D;border:1px solid #1E293B;border-radius:20px;padding:32px 36px;'
        'box-shadow:0 8px 48px rgba(0,0,0,.6);">'
        '<div style="font-size:17px;font-weight:700;color:#F1F5F9;margin-bottom:4px;">Thông tin bệnh nhân</div>'
        '<div style="font-size:13px;color:#475569;margin-bottom:24px;">Vui lòng điền thông tin để tiến hành phân tích</div>',
        unsafe_allow_html=True,
    )

    # Form fields
    col_a, col_b = st.columns(2, gap="medium")
    with col_a:
        age = st.number_input("Tuổi", min_value=1, max_value=120, value=25, key="inp_age")
    with col_b:
        gender = st.selectbox("Giới tính", ["Nam", "Nữ", "Khác"], key="inp_gender")

    duration = st.selectbox(
        "Thời gian xuất hiện triệu chứng",
        ["Dưới 1 ngày", "1 – 3 ngày", "4 – 7 ngày", "Trên 7 ngày"],
        key="inp_duration",
    )

    selected_symptoms = st.multiselect(
        "Triệu chứng đang gặp",
        ALL_SYMPTOMS,
        placeholder="Tìm và chọn triệu chứng…",
        key="inp_symptoms",
    )

    other_symptom = st.text_area(
        "Triệu chứng khác (nếu có)",
        height=90,
        placeholder="Mô tả thêm triệu chứng nếu cần…",
        key="inp_other",
    )

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)

    # Disclaimer inline
    st.markdown(
        '<div style="background:#1C1409;border:1px solid #92400E40;border-left:3px solid #F59E0B;border-radius:10px;padding:10px 14px;margin-bottom:20px;">'
        '<span style="font-size:12.5px;color:#92400E;color:#FCD34D;">⚠️ Chỉ phục vụ mục đích học tập — không thay thế chẩn đoán từ bác sĩ.</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Submit button
    go_btn = st.button("Tiến hành phân tích  →", use_container_width=True, key="go_btn")

    # Close card divs
    st.markdown('</div></div>', unsafe_allow_html=True)

    # Inject button style
    st.markdown("""
    <style>
    div[data-testid="stButton"] button {
        background: linear-gradient(135deg, #38BDF8, #818CF8) !important;
        color: #0A0F1E !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 14px !important;
        font-weight: 800 !important;
        font-size: 15px !important;
        letter-spacing: .02em !important;
        box-shadow: 0 4px 24px rgba(56,189,248,.35) !important;
        transition: all .2s ease !important;
    }
    div[data-testid="stButton"] button:hover {
        box-shadow: 0 8px 32px rgba(56,189,248,.5) !important;
        transform: translateY(-1px);
    }
    </style>
    """, unsafe_allow_html=True)

    if go_btn:
        st.session_state.patient = {
            "age": age, "gender": gender, "duration": duration,
            "symptoms": selected_symptoms, "other": other_symptom,
        }
        st.session_state.page = "dashboard"
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
else:
    p = st.session_state.patient

    # ── Top Nav Bar ──────────────────────────────────────────────────────────
    st.markdown('<div style="padding:20px 40px 0 40px;">', unsafe_allow_html=True)
    nav_l, nav_r = st.columns([1, 1])
    with nav_l:
        st.markdown(
            '<div style="display:flex;align-items:center;gap:12px;">'
            '<div style="background:linear-gradient(135deg,#38BDF8,#818CF8);border-radius:12px;width:40px;height:40px;'
            'display:flex;align-items:center;justify-content:center;box-shadow:0 0 20px rgba(56,189,248,.4);">'
            '<span style="font-size:20px;">🩺</span></div>'
            '<div><div style="font-size:17px;font-weight:800;color:#F1F5F9;letter-spacing:-0.02em;">Gợi ý Bệnh lý Ban đầu</div>'
            '<div style="font-size:12px;color:#475569;">Clinical Decision Support · v1.0</div></div></div>',
            unsafe_allow_html=True,
        )
    with nav_r:
        if st.button("← Nhập lại thông tin", key="back_btn"):
            st.session_state.page = "intake"
            st.rerun()
        st.markdown("""
        <style>
        div[data-testid="stButton"] button {
            background: transparent !important;
            color: #64748B !important;
            border: 1px solid #1E293B !important;
            border-radius: 10px !important;
            padding: 8px 16px !important;
            font-weight: 600 !important;
            font-size: 13px !important;
            float: right;
            box-shadow: none !important;
            transition: all .2s !important;
        }
        div[data-testid="stButton"] button:hover {
            border-color: #475569 !important;
            color: #E2E8F0 !important;
            transform: none !important;
            box-shadow: none !important;
        }
        </style>
        """, unsafe_allow_html=True)

    st.markdown(
        '<div style="width:100%;height:1px;background:linear-gradient(90deg,transparent,#1E293B,transparent);margin:16px 0;"></div>',
        unsafe_allow_html=True,
    )

    # ── Patient Badge Strip ──────────────────────────────────────────────────
    sym_badges = "".join(
        f'<span style="background:#38BDF820;color:#38BDF8;border:1px solid #38BDF840;font-size:12px;font-weight:600;padding:4px 12px;border-radius:999px;">{s}</span>'
        for s in (p["symptoms"] or ["Chưa chọn triệu chứng"])
    )
    st.markdown(
        '<div style="background:#141B2D;border:1px solid #1E293B;border-radius:14px;padding:14px 20px;margin:0 0 20px 0;display:flex;flex-wrap:wrap;align-items:center;gap:10px;">'
        f'<span style="font-size:12px;font-weight:700;color:#475569;text-transform:uppercase;letter-spacing:.06em;flex-shrink:0;">Bệnh nhân:</span>'
        f'<span style="color:#F1F5F9;font-size:14px;font-weight:700;">{p["gender"]}, {p["age"]} tuổi</span>'
        f'<span style="color:#334155;font-size:16px;">·</span>'
        f'<span style="color:#64748B;font-size:13px;">{p["duration"]}</span>'
        f'<span style="color:#334155;font-size:16px;">·</span>'
        f'<div style="display:flex;flex-wrap:wrap;gap:6px;">{sym_badges}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Tabs ─────────────────────────────────────────────────────────────────
    st.markdown('<div style="padding:0 40px 40px 40px;">', unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["🔬  Chẩn đoán ban đầu", "📊  Tổng quan dữ liệu", "📖  Tài liệu thuật toán"])

    # ═══ TAB 1 ═══════════════════════════════════════════════════════════════
    with tab1:
        symptoms = p["symptoms"]
        if not symptoms and not p.get("other", "").strip():
            st.markdown(
                dark_card(
                    '<div style="text-align:center;padding:30px 0;">'
                    '<div style="font-size:44px;margin-bottom:14px;">⚡</div>'
                    '<div style="font-size:17px;font-weight:700;color:#F1F5F9;margin-bottom:8px;">Không có triệu chứng nào được chọn</div>'
                    '<div style="font-size:13px;color:#475569;">Vui lòng quay lại và chọn triệu chứng để hệ thống phân tích.</div>'
                    '</div>'
                ),
                unsafe_allow_html=True,
            )
        else:
            risk_label, risk_msg, risk_bg, risk_border, risk_text = get_risk(symptoms)
            icon_risk = "🔴" if risk_label == "Cao" else ("🟡" if risk_label == "Trung bình" else "🟢")

            st.markdown(
                f'<div style="background:{risk_bg};border:1px solid {risk_border}40;border-left:4px solid {risk_border};border-radius:14px;padding:16px 22px;margin-bottom:20px;display:flex;align-items:center;gap:14px;">'
                f'<span style="font-size:26px;">{icon_risk}</span>'
                f'<div><div style="font-size:11px;font-weight:700;color:{risk_text};text-transform:uppercase;letter-spacing:.07em;opacity:.7;margin-bottom:2px;">Mức độ nguy cơ</div>'
                f'<div style="font-size:20px;font-weight:800;color:{risk_text};">{risk_label}</div>'
                f'<div style="font-size:13px;color:{risk_text};opacity:.8;margin-top:3px;">{risk_msg}</div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            results = []
            for name, data in DISEASE_RULES.items():
                score, matched = calculate_score(symptoms, data["symptoms"])
                if score > 0:
                    results.append({**data, "name": name, "score": score, "matched": matched})
            results.sort(key=lambda x: x["score"], reverse=True)

            if results:
                top = results[:3]
                rank_colors    = ["#38BDF8", "#818CF8", "#34D399"]
                rank_bg        = ["#38BDF815", "#818CF815", "#34D39915"]
                rank_labels    = ["1st", "2nd", "3rd"]
                left_col, right_col = st.columns([1.4, 1], gap="large")

                with left_col:
                    st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:14px;">🏥 Top bệnh gợi ý</div>', unsafe_allow_html=True)
                    for idx, item in enumerate(top):
                        pct = item["score"]
                        c   = rank_colors[idx]
                        cbg = rank_bg[idx]
                        tags = "".join(
                            f'<span style="background:{c}20;color:{c};border:1px solid {c}40;font-size:12px;font-weight:600;padding:3px 10px;border-radius:999px;">{s}</span>'
                            for s in item["matched"]
                        )
                        st.markdown(
                            f'<div style="background:#141B2D;border:1px solid {c}30;border-left:4px solid {c};border-radius:16px;padding:20px 22px;margin-bottom:14px;'
                            f'box-shadow:0 4px 24px {c}15;">'
                            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">'
                            f'<div style="display:flex;align-items:center;gap:10px;">'
                            f'<span style="background:{cbg};color:{c};font-size:11px;font-weight:800;padding:3px 9px;border-radius:999px;border:1px solid {c}40;">{rank_labels[idx]}</span>'
                            f'<span style="font-size:18px;">{item["icon"]}</span>'
                            f'<span style="font-size:17px;font-weight:700;color:#F1F5F9;">{item["name"]}</span>'
                            f'</div>'
                            f'<div style="font-size:26px;font-weight:900;color:{c};letter-spacing:-0.05em;">{pct}%</div>'
                            f'</div>'
                            f'<div style="background:#0A0F1E;border-radius:999px;height:6px;margin-bottom:14px;overflow:hidden;">'
                            f'<div style="background:linear-gradient(90deg,{c},{c}80);width:{pct}%;height:100%;border-radius:999px;"></div></div>'
                            f'<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px;">{tags}</div>'
                            f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">'
                            f'<div style="background:#0A0F1E;border:1px solid #1E293B;border-radius:10px;padding:10px 14px;">'
                            f'<div style="font-size:10px;text-transform:uppercase;letter-spacing:.07em;color:#475569;font-weight:600;margin-bottom:4px;">Chuyên khoa</div>'
                            f'<div style="font-size:13px;font-weight:600;color:#E2E8F0;">{item["department"]}</div></div>'
                            f'<div style="background:#0A0F1E;border:1px solid #1E293B;border-radius:10px;padding:10px 14px;">'
                            f'<div style="font-size:10px;text-transform:uppercase;letter-spacing:.07em;color:#475569;font-weight:600;margin-bottom:4px;">Khuyến nghị</div>'
                            f'<div style="font-size:12px;color:#94A3B8;line-height:1.5;">{item["advice"][:90]}…</div></div>'
                            f'</div></div>',
                            unsafe_allow_html=True,
                        )

                with right_col:
                    st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:14px;">📋 Bảng kết quả</div>', unsafe_allow_html=True)
                    df = pd.DataFrame([
                        {"Bệnh": r["name"], "Phù hợp (%)": r["score"], "Chuyên khoa": r["department"]}
                        for r in results
                    ])
                    st.dataframe(df, use_container_width=True, hide_index=True)

                    # Patient summary card
                    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
                    st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:14px;">👤 Hồ sơ bệnh nhân</div>', unsafe_allow_html=True)
                    sym_tags_r = "".join(
                        f'<span style="background:#38BDF820;color:#38BDF8;border:1px solid #38BDF840;font-size:12px;font-weight:600;padding:3px 9px;border-radius:999px;">{s}</span>'
                        for s in symptoms
                    )
                    st.markdown(
                        f'<div style="background:#141B2D;border:1px solid #1E293B;border-radius:16px;padding:18px 20px;box-shadow:0 4px 24px rgba(0,0,0,.4);">'
                        f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;">'
                        f'<div><div style="font-size:10px;text-transform:uppercase;color:#475569;font-weight:700;letter-spacing:.07em;margin-bottom:4px;">Tuổi</div>'
                        f'<div style="font-size:22px;font-weight:800;color:#F1F5F9;">{p["age"]} <span style="font-size:13px;font-weight:400;color:#64748B;">tuổi</span></div></div>'
                        f'<div><div style="font-size:10px;text-transform:uppercase;color:#475569;font-weight:700;letter-spacing:.07em;margin-bottom:4px;">Giới tính</div>'
                        f'<div style="font-size:20px;font-weight:700;color:#F1F5F9;">{p["gender"]}</div></div>'
                        f'<div style="grid-column:1/-1"><div style="font-size:10px;text-transform:uppercase;color:#475569;font-weight:700;letter-spacing:.07em;margin-bottom:4px;">Thời gian triệu chứng</div>'
                        f'<div style="font-size:14px;font-weight:600;color:#E2E8F0;">{p["duration"]}</div></div>'
                        f'<div style="grid-column:1/-1"><div style="font-size:10px;text-transform:uppercase;color:#475569;font-weight:700;letter-spacing:.07em;margin-bottom:8px;">Triệu chứng</div>'
                        f'<div style="display:flex;flex-wrap:wrap;gap:6px;">{sym_tags_r}</div></div>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    dark_card('<div style="text-align:center;padding:20px 0;font-size:14px;color:#475569;">Hệ thống chưa tìm thấy bệnh phù hợp từ bộ dữ liệu mẫu.</div>'),
                    unsafe_allow_html=True,
                )

    # ═══ TAB 2 ═══════════════════════════════════════════════════════════════
    with tab2:
        # KPI Cards
        st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:14px;">📈 Chỉ số hệ thống</div>', unsafe_allow_html=True)
        kpi_cols = st.columns(4, gap="medium")
        kpi_data = [
            (ICON_STETHOSCOPE, str(len(DISEASE_RULES)), "Bệnh mẫu",          "Số nhóm bệnh",              "#38BDF8"),
            (ICON_ACTIVITY,    str(len(ALL_SYMPTOMS)),   "Triệu chứng",       "Lập chỉ mục toàn bộ",       "#818CF8"),
            (ICON_CLIPBOARD,   str(len(DANGER_SIGNS)),   "Dấu hiệu cảnh báo", "Nguy hiểm cần theo dõi",    "#34D399"),
            (ICON_SHIELD,      "Rule",                   "Thuật toán",        "Rule-Based Scoring Engine",  "#FB923C"),
        ]
        for col, (icon_svg, value, label, desc, accent) in zip(kpi_cols, kpi_data):
            with col:
                st.markdown(
                    f'<div style="background:#141B2D;border:1px solid {accent}25;border-top:3px solid {accent};border-radius:16px;padding:22px 20px;'
                    f'box-shadow:0 4px 24px rgba(0,0,0,.4),0 0 20px {accent}10;">'
                    f'<div style="margin-bottom:14px;">{icon_svg}</div>'
                    f'<div style="font-size:32px;font-weight:900;color:#F1F5F9;letter-spacing:-0.04em;line-height:1;">{value}</div>'
                    f'<div style="font-size:13px;font-weight:700;color:{accent};margin-top:8px;">{label}</div>'
                    f'<div style="font-size:12px;color:#334155;margin-top:3px;">{desc}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        st.markdown('<div style="height:28px"></div>', unsafe_allow_html=True)

        ch_l, ch_r = st.columns(2, gap="large")
        with ch_l:
            st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px;">🦠 Số triệu chứng theo bệnh</div>', unsafe_allow_html=True)
            chart_data = pd.DataFrame({"Triệu chứng": {n: len(d["symptoms"]) for n, d in DISEASE_RULES.items()}})
            st.bar_chart(chart_data, color="#38BDF8")
        with ch_r:
            st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px;">📋 Chi tiết bệnh</div>', unsafe_allow_html=True)
            detail_df = pd.DataFrame([
                {"Bệnh": n, "Icon": d["icon"], "Triệu chứng": ", ".join(d["symptoms"]), "Chuyên khoa": d["department"]}
                for n, d in DISEASE_RULES.items()
            ])
            st.dataframe(detail_df, use_container_width=True, hide_index=True)

        st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px;">🔥 Tần suất triệu chứng</div>', unsafe_allow_html=True)
        freq = {}
        for d in DISEASE_RULES.values():
            for s in d["symptoms"]:
                freq[s] = freq.get(s, 0) + 1
        freq_df = pd.DataFrame({"Tần suất": freq}).sort_values("Tần suất", ascending=False)
        st.bar_chart(freq_df, color="#818CF8")

        st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:14px;font-weight:700;color:#64748B;text-transform:uppercase;letter-spacing:.06em;margin-bottom:10px;">⚠️ Dấu hiệu cảnh báo</div>', unsafe_allow_html=True)
        danger_html = "".join(
            f'<span style="background:#450A0A;color:#FCA5A5;border:1px solid #EF444430;font-size:12.5px;font-weight:600;padding:7px 16px;border-radius:999px;">{s}</span>'
            for s in DANGER_SIGNS
        )
        st.markdown(
            f'<div style="background:#141B2D;border:1px solid #1E293B;border-radius:14px;padding:18px 20px;'
            f'display:flex;flex-wrap:wrap;gap:8px;box-shadow:0 4px 24px rgba(0,0,0,.4);">{danger_html}</div>',
            unsafe_allow_html=True,
        )

    # ═══ TAB 3 ═══════════════════════════════════════════════════════════════
    with tab3:
        steps_html = "".join(
            f'<div style="display:flex;align-items:flex-start;gap:12px;background:#0A0F1E;border:1px solid #1E293B;border-radius:10px;padding:12px 16px;">'
            f'<div style="background:linear-gradient(135deg,#38BDF8,#818CF8);color:#0A0F1E;font-size:12px;font-weight:800;'
            f'width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:1px;">{n}</div>'
            f'<div style="font-size:13.5px;color:#94A3B8;">{text}</div></div>'
            for n, text in [
                (1, "Người dùng chọn danh sách triệu chứng từ bộ dữ liệu."),
                (2, "Hệ thống duyệt qua tất cả các bệnh trong cơ sở dữ liệu."),
                (3, "Với mỗi bệnh, tính Điểm phù hợp theo công thức."),
                (4, "Lọc các bệnh có Điểm phù hợp > 0, sắp xếp giảm dần."),
                (5, "Hiển thị Top 3 bệnh có Điểm phù hợp cao nhất."),
                (6, "Song song đó, kiểm tra dấu hiệu cảnh báo và phân loại mức nguy cơ."),
            ]
        )
        st.markdown(
            '<div style="background:#141B2D;border:1px solid #1E293B;border-radius:18px;padding:28px 32px;max-width:760px;box-shadow:0 4px 32px rgba(0,0,0,.5);">'
            '<div style="font-size:19px;font-weight:800;color:#F1F5F9;margin-bottom:4px;">📐 Tài liệu Thuật toán</div>'
            '<div style="font-size:12px;color:#334155;margin-bottom:24px;">Rule-Based Scoring Engine · v1.0</div>'
            '<div style="font-size:11px;font-weight:700;color:#38BDF8;text-transform:uppercase;letter-spacing:.07em;margin-bottom:10px;">Nguyên lý hoạt động</div>'
            '<div style="font-size:14px;color:#64748B;line-height:1.8;margin-bottom:22px;">Hệ thống sử dụng <b style="color:#E2E8F0;">Rule-Based Scoring</b> — mỗi bệnh được định nghĩa bằng một tập hợp triệu chứng. Hệ thống so khớp và tính điểm phù hợp cho từng bệnh.</div>'
            '<div style="background:#0A0F1E;border:1px solid #1E293B;border-left:3px solid #38BDF8;border-radius:0 12px 12px 0;padding:16px 20px;margin-bottom:22px;">'
            '<div style="font-size:11px;font-weight:700;color:#38BDF8;margin-bottom:10px;text-transform:uppercase;letter-spacing:.07em;">Công thức tính điểm</div>'
            '<div style="font-family:monospace;font-size:14px;color:#818CF8;font-weight:700;">Điểm (%) = Triệu chứng trùng khớp ÷ Tổng triệu chứng × 100</div>'
            '</div>'
            '<div style="font-size:11px;font-weight:700;color:#38BDF8;text-transform:uppercase;letter-spacing:.07em;margin-bottom:10px;">Quy trình xử lý</div>'
            f'<div style="display:flex;flex-direction:column;gap:8px;margin-bottom:22px;">{steps_html}</div>'
            '<div style="font-size:11px;font-weight:700;color:#38BDF8;text-transform:uppercase;letter-spacing:.07em;margin-bottom:10px;">Phân loại nguy cơ</div>'
            '<div style="display:flex;flex-direction:column;gap:8px;margin-bottom:22px;">'
            '<div style="background:#052E16;border-left:3px solid #10B981;border-radius:0 10px 10px 0;padding:10px 14px;font-size:13px;color:#6EE7B7;"><b>🟢 Thấp:</b> Không có dấu hiệu cảnh báo.</div>'
            '<div style="background:#451A03;border-left:3px solid #F59E0B;border-radius:0 10px 10px 0;padding:10px 14px;font-size:13px;color:#FCD34D;"><b>🟡 Trung bình:</b> Có 1 dấu hiệu — nên theo dõi và đi khám.</div>'
            '<div style="background:#450A0A;border-left:3px solid #EF4444;border-radius:0 10px 10px 0;padding:10px 14px;font-size:13px;color:#FCA5A5;"><b>🔴 Cao:</b> Từ 2+ dấu hiệu — đề nghị cấp cứu ngay.</div>'
            '</div>'
            '<div style="background:#1C1409;border:1px solid #92400E40;border-radius:12px;padding:14px 16px;">'
            '<div style="font-size:12px;font-weight:700;color:#FCD34D;margin-bottom:4px;">⚠️ Hạn chế</div>'
            '<div style="font-size:13px;color:#92400E;line-height:1.6;color:#FCD34D;opacity:.75;">Hệ thống không dùng mô hình học máy. Độ chính xác phụ thuộc vào chất lượng dữ liệu mẫu và không thay thế chẩn đoán lâm sàng.</div>'
            '</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)
