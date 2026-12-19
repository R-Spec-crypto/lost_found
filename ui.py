import streamlit as st


def load_css():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }

.hero {
    background: linear-gradient(135deg, #6C63FF 0%, #3FA9F5 100%);
    padding: 48px 40px; border-radius: 22px; margin-bottom: 28px;
    box-shadow: 0 12px 40px rgba(108, 99, 255, 0.35);
}
.hero h1 { color: white; font-size: 2.6rem; margin: 0 0 10px 0; font-weight: 700; }
.hero p { color: rgba(255,255,255,0.92); font-size: 1.1rem; margin: 0; }

.stat-card {
    background: #1A1D2B; border: 1px solid #2A2E42; border-radius: 18px;
    padding: 22px; text-align: center; transition: all .25s ease;
}
.stat-card:hover { transform: translateY(-5px); border-color: #7C6CFF; }
.stat-card .icon { font-size: 2rem; }
.stat-card .num { font-size: 2.4rem; font-weight: 700; color: #fff; line-height: 1.2; }
.stat-card .label { color: #9AA0B8; font-size: .95rem; }

.feature-card {
    background: #1A1D2B; border: 1px solid #2A2E42; border-radius: 18px;
    padding: 26px; height: 100%; transition: all .25s ease;
}
.feature-card:hover { transform: translateY(-5px); border-color: #3FA9F5; }
.feature-card .icon { font-size: 2.2rem; margin-bottom: 8px; }
.feature-card h3 { color: #fff; margin: 0 0 8px 0; font-size: 1.2rem; }
.feature-card p { color: #9AA0B8; margin: 0; font-size: .95rem; }

.match-head {
    display: flex; justify-content: space-between; align-items: center;
    background: #1A1D2B; border: 1px solid #2A2E42; border-radius: 14px;
    padding: 14px 20px; margin: 18px 0 10px 0;
}
.match-head .title { color: #fff; font-weight: 600; font-size: 1.05rem; }
.badge { padding: 6px 16px; border-radius: 999px; font-weight: 700; color: white; }
.badge.high { background: linear-gradient(90deg, #11998e, #38ef7d); }
.badge.mid  { background: linear-gradient(90deg, #f7971e, #ffd200); color: #222; }
.badge.low  { background: linear-gradient(90deg, #eb3349, #f45c43); }

.tag {
    display: inline-block; padding: 3px 12px; border-radius: 999px;
    font-size: .8rem; font-weight: 600; margin-bottom: 8px;
}
.tag.lost  { background: rgba(235,51,73,.2); color: #ff6b81; }
.tag.found { background: rgba(56,239,125,.2); color: #38ef7d; }

.stButton > button, .stFormSubmitButton > button {
    border-radius: 12px; font-weight: 600; padding: 8px 24px;
    background: linear-gradient(90deg, #6C63FF, #3FA9F5); color: white; border: none;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    box-shadow: 0 6px 20px rgba(108, 99, 255, .45); color: white;
}
[data-testid="stImage"] img { border-radius: 14px; }
[data-testid="stSidebar"] { border-right: 1px solid #2A2E42; }

.gstat {
    border-radius: 20px; padding: 22px 24px; color: white;
    box-shadow: 0 10px 30px rgba(0,0,0,.35); transition: all .25s ease;
}
.gstat:hover { transform: translateY(-5px); }
.gstat .icon { font-size: 2rem; }
.gstat .num { font-size: 2.6rem; font-weight: 700; line-height: 1.1; }
.gstat .label { opacity: .9; font-size: .95rem; }

.section-title {
    color: #fff; font-weight: 600; font-size: 1.15rem;
    border-left: 4px solid #7C6CFF; padding-left: 12px; margin: 26px 0 12px 0;
}
.panel {
    background: #1A1D2B; border: 1px solid #2A2E42; border-radius: 18px;
    padding: 18px 20px;
}
.rate-wrap { background: #2A2E42; border-radius: 999px; height: 14px; overflow: hidden; margin-top: 10px; }
.rate-bar { height: 100%; background: linear-gradient(90deg, #11998e, #38ef7d); border-radius: 999px; }
.rate-num { font-size: 2.2rem; font-weight: 700; color: #38ef7d; }
.rate-label { color: #9AA0B8; font-size: .95rem; }

#MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


def stat_card(icon, number, label):
    st.markdown(
        f'<div class="stat-card"><div class="icon">{icon}</div>'
        f'<div class="num">{number}</div><div class="label">{label}</div></div>',
        unsafe_allow_html=True)


def feature_card(icon, title, text):
    st.markdown(
        f'<div class="feature-card"><div class="icon">{icon}</div>'
        f'<h3>{title}</h3><p>{text}</p></div>',
        unsafe_allow_html=True)


def score_class(score):
    return "high" if score >= 75 else "mid" if score >= 55 else "low"


def gradient_stat(icon, number, label, c1, c2):
    st.markdown(
        f'<div class="gstat" style="background:linear-gradient(135deg,{c1},{c2});">'
        f'<div class="icon">{icon}</div><div class="num">{number}</div>'
        f'<div class="label">{label}</div></div>', unsafe_allow_html=True)


def section_title(text):
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)


def rate_card(percent, caption):
    st.markdown(
        f'<div class="panel"><div class="rate-num">{percent}%</div>'
        f'<div class="rate-label">{caption}</div>'
        f'<div class="rate-wrap"><div class="rate-bar" style="width:{percent}%"></div></div>'
        f'</div>', unsafe_allow_html=True)

def item_header(typ, title, cat, loc, status):
    st.markdown(
        f'<div class="item-card"><div class="row">'
        f'<div><span class="pill {typ}">{typ.upper()}</span> '
        f'<span class="name">&nbsp;{title}</span>'
        f'<div class="meta">{cat} · 📍 {loc}</div></div>'
        f'<span class="pill {status}">{status.upper()}</span>'
        f'</div></div>', unsafe_allow_html=True)