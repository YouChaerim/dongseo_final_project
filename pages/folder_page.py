# pages/folder_page.py (데이터 소스 및 링크 최종 수정)
# -*- coding: utf-8 -*-
import streamlit as st
import os, json, base64

print(f"✅✅✅ Executing: {__file__} ✅✅✅")

# --- 1. 로그인 확인 및 내비게이션 (필수) ---
if not st.session_state.get("logged_in"):
    st.warning("로그인이 필요합니다. 로그인 페이지로 돌아가 로그인해주세요.")
    st.stop()
nav_target = st.query_params.get("nav")
if nav_target:
    st.query_params.clear()
    st.switch_page(f"pages/{nav_target}")

# --- 2. 기본 설정 (st.set_page_config 삭제) ---
USER_ID = st.session_state.user["id"]

# ================== 유틸 (변경 없음) ==================
def _resolve_assets_root():
    here = os.path.dirname(__file__)
    cands = [os.path.abspath(os.path.join(here, "assets")), os.path.abspath(os.path.join(here, "..", "assets"))]
    for p in cands:
        if os.path.isdir(p): return p
    return cands[0]

ASSETS_ROOT = _resolve_assets_root()

def _to_data_uri(path: str) -> str:
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

def get_char_image_uri(char_key: str) -> str:
    p = os.path.join(ASSETS_ROOT, "characters", f"{char_key}.png")
    if os.path.exists(p):
        return _to_data_uri(p)
    return "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44'><text x='50%' y='60%' font-size='28' text-anchor='middle'>🐾</text></svg>"

# ================== 세션 데이터 사용 ==================
u = st.session_state.get("user_data", {})
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = u.get("dark_mode", False)
header_avatar_uri = get_char_image_uri(u.get("active_char", "rabbit"))


# ================== 스타일 (변경 없음) ==================
if st.session_state.dark_mode:
    bg, fg, nav_bg, panel_bg, panel_shadow = "#1C1C1E", "#F2F2F2", "#2C2C2E", "#1F1F22", "rgba(0,0,0,.35)"
else:
    bg, fg, nav_bg, panel_bg, panel_shadow = "#F5F5F7", "#2B2B2E", "rgba(255,255,255,.9)", "#FFFFFF", "rgba(0,0,0,.08)"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;600;800;900&display=swap');
html, body {{ background:{bg}; color:{fg}; font-family:'Noto Sans KR', sans-serif; zoom:1.10; margin:0; }}
.stApp {{ background:{bg}; }}
.block-container {{ padding-top:0 !important; }}
header {{ display:none !important; }}
.container {{ max-width:1200px; margin:auto; padding:4px 40px 24px; }}
a, a:hover, a:focus, a:visited {{ text-decoration:none !important; }}
.top-nav {{ display:flex; justify-content:space-between; align-items:center; padding:12px 0; margin-top:40px !important; background:{nav_bg}; box-shadow:0 2px 4px rgba(0,0,0,.05); }}
.nav-left {{ display:flex; align-items:center; gap:60px; }}
.top-nav .nav-left > div:first-child a {{ color:#000 !important; font-size:28px; font-weight:900; }}
.nav-menu {{ display:flex; gap:36px; font-size:18px; font-weight:700; }}
.nav-menu div a {{ color:#000 !important; transition:.2s; }}
.nav-menu div:hover a {{ color:#FF9330 !important; }}
.profile-group {{ display:flex; gap:16px; align-items:center; margin-right:12px; }}
.profile-nickname {{ font-weight: 600; font-size: 16px; color: #000; }}
.profile-icon {{ width:36px;height:36px;border-radius:50%;background:linear-gradient(135deg,#DDEFFF,#F8FBFF); overflow:hidden;display:flex;align-items:center;justify-content:center;box-shadow:0 1px 2px rgba(0,0,0,.06); }}
.profile-icon img {{ width:100%; height:100%; object-fit:contain; }}
.panel {{ position: relative; background:{panel_bg}; border-radius:18px; box-shadow:0 6px 24px {panel_shadow}; overflow:hidden; margin-top:0px; }}
.panel-head {{ background: linear-gradient(90deg,#FF9330,#FF7A00); color:white; text-align:center; font-size:34px; font-weight:900; padding:18px 20px; }}
.panel-body {{ padding:24px 36px 20px; }}
.card {{ text-align:left; }}
.folder-icon img {{ width:108px; height:108px; object-fit:contain; margin-bottom:8px; }}
.folder-title {{ margin: 6px 0 0; font-size:24px; font-weight:900; letter-spacing:.2px; }}
.block-container > div:empty {{ display:none !important; margin:0 !important; padding:0 !important; }}
</style>
""", unsafe_allow_html=True)

# ================== 헤더 (변경 없음, 이미 올바름) ==================
nickname = st.session_state.user.get("nickname", "사용자")
st.markdown(f"""
<div class="top-nav">
  <div class="nav-left">
    <div><a href="?nav=mainpage.py" target="_self">🐾 딸깍공</a></div>
    <div class="nav-menu">
      <div><a href="?nav=mainpage.py" target="_self">메인페이지</a></div>
      <div><a href="?nav=main.py" target="_self">공부 시작</a></div>
      <div><a href="?nav=ocr_paddle.py" target="_self">PDF 요약</a></div>
      <div><a href="?nav=folder_page.py" target="_self">저장폴더</a></div>
      <div><a href="?nav=quiz.py" target="_self">퀴즈</a></div>
      <div><a href="?nav=report.py" target="_self">리포트</a></div>
      <div><a href="?nav=ranking.py" target="_self">랭킹</a></div>
    </div>
  </div>
  <div class="profile-group">
    <span class="profile-nickname">{nickname}님</span>
    <div class="profile-icon" title="내 캐릭터"><img src="{header_avatar_uri}" alt="avatar"/></div>
  </div>
</div>
""", unsafe_allow_html=True)

# ================== 본문 ==================
st.markdown('<div class="container">', unsafe_allow_html=True)
st.markdown('<div class="panel"><div class="panel-head">저장 폴더</div><div class="panel-body">', unsafe_allow_html=True)
folder_items = [
    {"name": "PDF 폴더", "img": "cute1.png", "link": "?nav=pdf_folder.py"},
    {"name": "오답 폴더", "img": "cute2.png", "link": "?nav=wrong_folder.py"},
    {"name": "메모장 폴더", "img": "cute3.png", "link": "?nav=memo_folder.py"},
]
cols = st.columns(3)
for i, (col, folder) in enumerate(zip(cols, folder_items)):
    with col:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        ipath = os.path.join(ASSETS_ROOT, folder["img"])
        st.markdown(f"<a href=\"{folder['link']}\" target='_self'><div class='folder-icon'><img src='{_to_data_uri(ipath)}'/></div></a>", unsafe_allow_html=True)
        st.markdown(f"<a href=\"{folder['link']}\" target='_self'><div class='folder-title'>{folder['name']}</div></a>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div></div></div>", unsafe_allow_html=True)
