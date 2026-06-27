import streamlit as st
import socket
import getpass
import platform
from datetime import datetime

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="EXAM MONITOR — RPL Final",
    page_icon="👁",
    layout="centered",
)

# ── Session state ─────────────────────────────────────────────
if "agreed" not in st.session_state:
    st.session_state.agreed = False

# ── CSS ───────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #020508 !important;
    color: #c8d8e8 !important;
    font-family: 'Share Tech Mono', monospace;
}
[data-testid="stHeader"]  { background: transparent !important; }
[data-testid="stToolbar"] { display: none; }
footer { visibility: hidden; }

/* scanline */
body::before {
    content: '';
    position: fixed; inset: 0;
    background: repeating-linear-gradient(
        0deg,
        transparent, transparent 3px,
        rgba(180,210,255,0.018) 3px, rgba(180,210,255,0.018) 4px
    );
    pointer-events: none;
    z-index: 9999;
}

/* vignette */
body::after {
    content: '';
    position: fixed; inset: 0;
    background: radial-gradient(ellipse at center,
        transparent 40%,
        rgba(0,0,0,0.75) 100%);
    pointer-events: none;
    z-index: 9998;
}

/* ── HEADER STRIP ── */
.header-strip {
    border-top: 1px solid rgba(255,60,60,0.4);
    border-bottom: 1px solid rgba(255,60,60,0.4);
    background: rgba(255,30,30,0.06);
    padding: 0.55rem 0;
    text-align: center;
    font-size: 0.9rem;
    letter-spacing: 0.2em;
    color: rgba(255,100,100,0.85);
    margin-bottom: 1.5rem;
    animation: strip-flicker 5s ease-in-out infinite;
}
@keyframes strip-flicker {
    0%,100%  { opacity:1; }
    48%      { opacity:1; }
    50%      { opacity:0.4; }
    52%      { opacity:1; }
    94%      { opacity:1; }
    95%      { opacity:0.5; }
    96%      { opacity:1; }
}

/* ── TITLE ── */
.page-title {
    font-family: 'Orbitron', monospace;
    font-size: 2.8rem;
    font-weight: 900;
    letter-spacing: 0.3em;
    text-align: center;
    color: #e8f0ff;
    text-shadow: 0 0 20px rgba(100,160,255,0.6), 0 0 60px rgba(100,160,255,0.2);
    margin: 0.2rem 0 0;
}
.page-subtitle {
    text-align: center;
    font-size: 1rem;
    letter-spacing: 0.2em;
    color: rgba(200,216,232,0.65);
    margin: 0.5rem 0 0.2rem;
}
.designer-tag {
    text-align: center;
    font-size: 0.85rem;
    letter-spacing: 0.2em;
    color: rgba(200,216,232,0.4);
    margin: 2rem 0 1rem;
    border-top: 1px solid rgba(74,144,255,0.1);
    padding-top: 1rem;
}

/* ── EYE ── */
.eye-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin: 1.8rem auto 0.8rem;
}
.eye {
    position: relative;
    width: 140px; height: 70px;
    border-top: 2px solid #4a90ff;
    border-bottom: 2px solid #4a90ff;
    border-radius: 50%;
    box-shadow: 0 0 18px #4a90ff, 0 0 50px rgba(74,144,255,0.25), inset 0 0 20px rgba(74,144,255,0.08);
    animation: blink 5s ease-in-out infinite;
    overflow: hidden;
}
.eye::before {
    content: '';
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%,-50%);
    width: 46px; height: 46px;
    background: radial-gradient(circle at 35% 35%, #6aaeff, #0a1a40);
    border-radius: 50%;
    box-shadow: 0 0 18px #4a90ff, 0 0 5px #fff;
    animation: pupil-move 7s ease-in-out infinite;
}
.eye::after {
    content: '';
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%,-50%);
    width: 28px; height: 28px;
    border: 1.5px solid rgba(74,144,255,0.5);
    border-radius: 50%;
}
.eye-corner-left, .eye-corner-right {
    position: absolute; top: 50%; width:0; height:0;
}
.eye-corner-left  { left:-1px;  border-right:8px solid #4a90ff; border-top:4px solid transparent; border-bottom:4px solid transparent; transform:translateY(-50%); }
.eye-corner-right { right:-1px; border-left: 8px solid #4a90ff; border-top:4px solid transparent; border-bottom:4px solid transparent; transform:translateY(-50%); }

@keyframes blink {
    0%,85%,100% { transform: scaleY(1); }
    91%          { transform: scaleY(0.04); }
}
@keyframes pupil-move {
    0%,100% { transform: translate(-50%,-50%); }
    20%     { transform: translate(-38%,-58%); }
    45%     { transform: translate(-62%,-45%); }
    70%     { transform: translate(-48%,-42%); }
}

/* ── MONITOR BADGE ── */
.monitor-badge {
    font-family: 'Orbitron', monospace;
    font-size: 1.1rem;
    letter-spacing: 0.2em;
    color: #ff4444;
    text-shadow: 0 0 8px #ff4444, 0 0 25px rgba(255,60,60,0.4);
    animation: red-pulse 1.6s ease-in-out infinite;
    margin-top: 1rem;
}
@keyframes red-pulse {
    0%,100% { opacity:1; text-shadow: 0 0 8px #ff4444, 0 0 25px rgba(255,60,60,0.5); }
    50%     { opacity:0.65; text-shadow: 0 0 3px #ff4444; }
}

/* ── DIVIDER ── */
.divider {
    border: none;
    border-top: 1px solid rgba(74,144,255,0.18);
    margin: 1.4rem 0;
}
.divider-red {
    border: none;
    border-top: 1px solid rgba(255,60,60,0.25);
    margin: 1.4rem 0;
}

/* ── INFO CARDS ── */
.info-card {
    background: rgba(74,144,255,0.04);
    border: 1px solid rgba(74,144,255,0.18);
    border-left: 3px solid #4a90ff;
    border-radius: 3px;
    padding: 1rem 1.4rem;
    margin: 0.6rem 0;
    position: relative;
    overflow: hidden;
}
.info-card::before {
    content:'';
    position:absolute; top:0; right:0;
    width:7px; height:7px;
    border-top:2px solid #4a90ff;
    border-right:2px solid #4a90ff;
}
.info-label {
    font-size: 0.85rem;
    letter-spacing: 0.22em;
    color: rgba(100,160,255,0.65);
    text-transform: uppercase;
    margin-bottom: 0.3rem;
}
.info-value {
    font-size: 1.35rem;
    color: #d0e4ff;
    text-shadow: 0 0 6px rgba(74,144,255,0.35);
    word-break: break-all;
}

/* ── STATUS ── */
.status-row {
    display: flex; align-items: center; gap: 0.6rem;
    font-size: 0.9rem; letter-spacing: 0.15em;
    color: rgba(200,216,232,0.55);
    margin: 1.2rem 0 0.5rem;
    justify-content: center;
}
.dot {
    width:7px; height:7px;
    background: #ff4444;
    border-radius:50%;
    box-shadow: 0 0 5px #ff4444;
    animation: dot-blink 1s step-start infinite;
}
@keyframes dot-blink { 0%,100%{opacity:1} 50%{opacity:0} }

/* ── TERM BOX ── */
.term-box {
    background: rgba(255,30,30,0.05);
    border: 1px solid rgba(255,60,60,0.3);
    border-left: 4px solid #ff3333;
    border-radius: 4px;
    padding: 1.4rem 1.6rem;
    margin: 1.2rem 0 1rem;
    position: relative;
}
.term-box::before {
    content: '⚠  PERNYATAAN PENGAWASAN AKADEMIK';
    display: block;
    font-size: 0.85rem;
    letter-spacing: 0.2em;
    color: rgba(255,80,80,0.8);
    margin-bottom: 0.9rem;
}
.term-text {
    font-size: 1rem;
    line-height: 1.85;
    color: rgba(230,230,230,0.9);
    font-style: italic;
}

/* ── CHECKBOX override ── */
[data-testid="stCheckbox"] label {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 1rem !important;
    color: rgba(200,216,232,0.9) !important;
    letter-spacing: 0.08em;
}
[data-testid="stCheckbox"] svg { color: #4a90ff !important; }

/* ── BUTTON override ── */
[data-testid="stLinkButton"] a,
.stButton > button {
    background: linear-gradient(135deg, #0a1a40 0%, #0d2060 100%) !important;
    border: 1px solid #4a90ff !important;
    color: #a8ccff !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 1rem !important;
    letter-spacing: 0.18em !important;
    border-radius: 3px !important;
    padding: 0.9rem 1.5rem !important;
    text-shadow: 0 0 8px rgba(74,144,255,0.5) !important;
    box-shadow: 0 0 15px rgba(74,144,255,0.15), inset 0 0 20px rgba(74,144,255,0.05) !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
    text-align: center !important;
    text-decoration: none !important;
    display: block !important;
}
[data-testid="stLinkButton"] a:hover,
.stButton > button:hover {
    box-shadow: 0 0 25px rgba(74,144,255,0.35), inset 0 0 20px rgba(74,144,255,0.1) !important;
    color: #d0e8ff !important;
}

/* ── KOLOM KELAS ── */
[data-testid="stColumns"] {
    gap: 1rem !important;
}

/* locked button */
.btn-locked {
    background: rgba(60,60,70,0.4) !important;
    border: 1px solid rgba(100,100,120,0.3) !important;
    color: rgba(150,150,160,0.5) !important;
    font-family: 'Orbitron', monospace;
    font-size: 1rem;
    letter-spacing: 0.15em;
    border-radius: 3px;
    padding: 0.9rem 1.5rem;
    text-align: center;
    cursor: not-allowed;
    user-select: none;
    margin-top: 0.5rem;
}
</style>
""",
    unsafe_allow_html=True,
)


# ── Gather system info ─────────────────────────────────────────
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return socket.gethostbyname(socket.gethostname())


hostname = socket.gethostname()
local_ip = get_local_ip()
username = getpass.getuser()
os_info = f"{platform.system()} {platform.release()}"
timestamp = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")

# ══════════════════════════════════════════════════════════════
# LAYOUT
# ══════════════════════════════════════════════════════════════

# Header strip
st.markdown(
    '<div class="header-strip">▸ SISTEM PENGAWASAN UJIAN AKTIF &nbsp;|&nbsp; SEMUA AKTIVITAS DIREKAM &nbsp;|&nbsp; REKAYASA PERANGKAT LUNAK ◂</div>',
    unsafe_allow_html=True,
)

# Title
st.markdown('<p class="page-title">EXAM MONITOR</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="page-subtitle">TUGAS FINAL — REKAYASA PERANGKAT LUNAK</p>',
    unsafe_allow_html=True,
)

# Eye
st.markdown(
    """
<div class="eye-wrapper">
  <div class="eye">
    <div class="eye-corner-left"></div>
    <div class="eye-corner-right"></div>
  </div>
  <div class="monitor-badge">⬡ &nbsp; MONITORING MODE: ENABLED &nbsp; ⬡</div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# Info cards
cards = [
    ("IP ADDRESS", local_ip),
    ("USERNAME / DEVICE", username),
    ("HOSTNAME", hostname),
    ("SISTEM OPERASI", os_info),
    ("WAKTU AKSES", timestamp),
]
for label, value in cards:
    st.markdown(
        f"""
    <div class="info-card">
      <div class="info-label">{label}</div>
      <div class="info-value">{value}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

# Status
st.markdown(
    """
<div class="status-row">
  <span class="dot"></span>
  SESI AKTIF &nbsp;—&nbsp; DATA PERANGKAT DIKUMPULKAN SECARA REAL-TIME
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<hr class="divider-red">', unsafe_allow_html=True)

# Term box
st.markdown(
    """
<div class="term-box">
  <div class="term-text">
    "Pengerjaan soal ini direkam secara sistem, termasuk waktu akses, durasi pengerjaan,
    dan akun Microsoft yang digunakan serta penggunaan teknologi AI.
    Segala bentuk kecurangan akan diproses sesuai peraturan akademik."
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# Checkbox
agreed = st.checkbox("☑  Saya memahami dan menyetujui pernyataan pengawasan di atas")

st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

# Button / locked
if agreed:
    st.markdown(
        """
    <div style="margin: 1rem 0 0.5rem;">
      <div style="font-family:'Orbitron',monospace; font-size:0.8rem; letter-spacing:0.2em;
                  color:rgba(100,160,255,0.7); text-align:center; margin-bottom:1rem;">
        ▸ &nbsp; PILIH KELAS ANDA &nbsp; ◂
      </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.link_button(
            "🔓  IF-C SORE",
            "https://forms.cloud.microsoft/r/uNT0kZy87P",
            use_container_width=True,
        )
    with col2:
        st.link_button(
            "🔓  IF-A SORE",
            "https://forms.cloud.microsoft/r/Ffsx7cFBWN",
            use_container_width=True,
        )
else:
    st.markdown(
        '<div class="btn-locked">🔒 &nbsp; AKSES SOAL TUGAS FINAL &nbsp;— Centang persetujuan terlebih dahulu</div>',
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)

# Designer tag — paling bawah
st.markdown('<p class="designer-tag">designed by Arisman</p>', unsafe_allow_html=True)
