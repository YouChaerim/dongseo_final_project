# pages/mainpage.py (UI 100% 유지 최종본)
import streamlit as st
import json, os, base64, uuid, re, time
import requests

# --- 1. 로그인 상태 확인 (가장 먼저 실행) ---
if not st.session_state.get("logged_in"):
    st.warning("로그인이 필요합니다. 로그인 페이지로 돌아가 로그인해주세요.")
    st.stop()

# --- 2. [핵심] 헤더 링크 클릭 처리 로직 ---
# URL에 ?nav=페이지이름.py 와 같은 신호가 있으면 해당 페이지로 이동시킵니다.
nav_target = st.query_params.get("nav")
if nav_target:
    st.query_params.clear()
    # pages/ 폴더 안에 있는 파일로 이동
    st.switch_page(f"pages/{nav_target}")

# --- 3. 기본 설정 및 함수 정의 (test.py 기반) ---
BACKEND_URL = "http://127.0.0.1:8080" # 백엔드 URL 추가
USER_ID = st.session_state.user["id"]   # USER_ID 추가

def _parse_todo_lines(text: str) -> list[str]:
    if not text: return []
    parts = re.split(r"[\n,;]+", text)
    parts = [re.sub(r"^\s*[-*•\d\\.\)]\s*", "", p).strip() for p in parts]
    return [p for p in parts if p]

def _to_data_uri(path: str) -> str:
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")

def _resolve_assets_root():
    here = os.path.dirname(__file__)
    for p in [os.path.abspath(os.path.join(here, "assets")), os.path.abspath(os.path.join(here, "..", "assets"))]:
        if os.path.isdir(p): return p
    return os.path.abspath(os.path.join(here, "assets"))
ASSETS_ROOT = _resolve_assets_root()

# --- 4. 데이터 로딩 (기존 백엔드 방식 사용) ---
if "user_data" not in st.session_state:
    try:
        todos_res = requests.get(f"{BACKEND_URL}/todos/{USER_ID}")
        memos_res = requests.get(f"{BACKEND_URL}/memos/{USER_ID}")
        study_res = requests.get(f"{BACKEND_URL}/study-time/{USER_ID}")
        todos_res.raise_for_status(); memos_res.raise_for_status(); study_res.raise_for_status()
        study_data = study_res.json()
        st.session_state.user_data = {
            "todo_items": [{"id": item["id"], "text": item["contents"], "done": item["complete"]} for item in todos_res.json()],
            "memo": memos_res.json().get("contents", ""), "study_hour": study_data.get("hour", 0), "study_minute": study_data.get("minute", 0),
            "dark_mode": False, "active_char": "rabbit", "owned_hats": [], "equipped_hat": None,
        }
    except requests.exceptions.RequestException:
        st.session_state.user_data = { "todo_items": [], "memo": "", "study_hour": 0, "study_minute": 0, "dark_mode": False, "active_char": "rabbit", "owned_hats": [], "equipped_hat": None }

ud = st.session_state.user_data
ud.setdefault("active_char", "rabbit")
ud.setdefault("owned_hats", [])
ud.setdefault("equipped_hat", None)

if "edit_mode" not in st.session_state: st.session_state.edit_mode = False
if st.session_state.edit_mode:
    if "todo_draft" not in st.session_state: st.session_state.todo_draft = "\n".join([i["text"] for i in ud.get("todo_items", [])])
    if "todo_preview" not in st.session_state: st.session_state.todo_preview = [{"id": str(uuid.uuid4()), "text": t} for t in _parse_todo_lines(st.session_state.todo_draft)]
else:
    if "todo_draft" in st.session_state: del st.session_state.todo_draft
    if "todo_preview" in st.session_state: del st.session_state.todo_preview


# --- 5. Theme, Assets, Styles (test.py와 동일) ---
if "dark_mode" not in st.session_state: st.session_state.dark_mode = ud.get("dark_mode", False)
if st.session_state.dark_mode: bg_color, font_color, card_bg, nav_bg, dark_orange, label_color = "#1C1C1E", "#F2F2F2", "#2C2C2E", "#2C2C2E", "#FF9330", "white"
else: bg_color, font_color, card_bg, nav_bg, dark_orange, label_color = "#FAFAFA", "#333", "white", "rgba(255,255,255,0.9)", "#FF9330", "#333"

def get_char_image_uri(char_key: str, hat_id: str | None = None) -> str:
    keys = [char_key] + (["siba"] if char_key == "shiba" else [])
    cands = []
    if hat_id:
        for k in keys:
            for sep in ["", "_", "-"]: cands += [os.path.join(ASSETS_ROOT, "items", "hats", f"{k}{sep}{hat_id}.png"), os.path.join(ASSETS_ROOT, "characters", f"{k}{sep}{hat_id}.png")]
    for k in keys: cands.append(os.path.join(ASSETS_ROOT, "characters", f"{k}.png"))
    for p in cands:
        if os.path.exists(p): return _to_data_uri(p)
    return "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44'><text x='50%' y='60%' font-size='28' text-anchor='middle'>🐾</text></svg>"

def current_avatar_uri() -> str:
    char_key = ud.get("active_char", "rabbit")
    hat_id = ud.get("equipped_hat")
    return get_char_image_uri(char_key, hat_id) if (hat_id and hat_id in ud.get("owned_hats", [])) else get_char_image_uri(char_key)

st.markdown(f"""
<style>
/* --- test.py의 모든 CSS를 여기에 그대로 유지합니다 --- */
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR&display=swap');
:root {{ --right-col-offset: -28px; }}
html, body {{ background-color:{bg_color}; color:{font_color}; font-family:'Noto Sans KR', sans-serif; zoom:1.10; margin:0; }}
.stApp {{ background-color:{bg_color}; }}
.block-container {{ padding-top:0 !important; }}
.container {{ max-width:1200px; margin:auto; padding:40px; }}
a {{ text-decoration:none !important; color:{font_color}; }}
[data-testid="stSidebar"], [data-testid="stSidebarNav"], [data-testid="stToolbar"] {{ display: none !important; }}
.top-nav {{ display:flex; justify-content:space-between; align-items:center; padding:12px 0; margin-top:-40px !important; background-color:{nav_bg}; box-shadow:0 2px 4px rgba(0,0,0,0.05); }}
.nav-left {{ display:flex; align-items:center; gap:60px; }}
.top-nav .nav-left > div:first-child a {{ color:#000 !important; font-size:28px; font-weight:bold; }}
.nav-menu {{ display:flex; gap:36px; font-size:18px; font-weight:600; }}
.nav-menu div a {{ color:#000 !important; transition:.2s; }}
.nav-menu div:hover a {{ color:#FF9330 !important; }}
.profile-group {{ display:flex; gap:16px; align-items:center; margin-right:12px; }}
.profile-nickname {{ font-weight: 600; font-size: 16px; color: #000; }}
.profile-icon {{ width:36px; height:36px; border-radius:50%; background:linear-gradient(135deg,#DDEFFF,#F8FBFF); overflow:hidden; display:flex; align-items:center; justify-content:center; box-shadow:0 1px 2px rgba(0,0,0,0.06); }}
.profile-icon img {{ width:100%; height:100%; object-fit:contain; }}
.main-box {{ background:{dark_orange}; border-radius:14px; padding:90px 0 140px 0; text-align:center; color:#fff; font-size:36px; font-weight:900; margin-bottom:16px; }}
.main-btn {{ margin-top:30px; padding:16px 40px; background:#fff; color:#000; font-weight:800; border:none; border-radius:8px; font-size:22px; cursor: pointer; }}
div[data-testid="stExpander"] {{ background:{card_bg}; border-radius:10px; border:1px solid #eee; box-shadow:0 1px 2px rgba(0,0,0,0.04); overflow:hidden; margin: 1px 0 !important; }}
header {{ display:none !important; }}
label {{ color:{label_color} !important; font-weight:600; }}
</style>
""", unsafe_allow_html=True)

# --- 6. 페이지 UI (test.py의 UI를 그대로 사용, href만 수정) ---
st.markdown('<div class="container">', unsafe_allow_html=True)
nickname = st.session_state.user.get("nickname", "사용자")
header_avatar_uri = current_avatar_uri()

# [핵심 수정] 기존 HTML 구조를 그대로 사용하되, href 부분만 Python이 인식할 수 있도록 ?nav= 파라미터를 추가합니다.
st.markdown(f"""
<div class="top-nav">
  <div class="nav-left">
    <div><a href="?nav=mainpage.py" target="_self">🐾 딸깍공</a></div>
    <div class="nav-menu">
      <div><a href="?nav=mainpage.py" target="_self">메인페이지</a></div>
      <div><a href="?nav=main.py" target="_self">공부 시작</a></div>
      <div><a href="?nav=ocr_paddle.py" target="_self">PDF요약</a></div>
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

# --- 본문 2열 (test.py와 동일) ---
col1, col2 = st.columns([2.5, 1])
with col1:
    st.markdown(f"""
    <div class="main-box">
      오늘 공부 시작하기<br>
      <a href="?nav=main.py" target="_self">
        <button class="main-btn">공부 시작</button>
      </a>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🌗 다크모드", key="dark_toggle"):
        st.session_state.dark_mode = not st.session_state.get("dark_mode", False); st.rerun()

with col2:
    st.markdown('<div class="right-col-align tight-stack">', unsafe_allow_html=True)
    if not st.session_state.edit_mode:
        with st.expander("📌 오늘 할 일", expanded=True):
            for i, item in enumerate(ud.get("todo_items", [])):
                is_checked = st.checkbox(item["text"], value=item["done"], key=f"todo_{item['id']}")
                if is_checked != item["done"]:
                    try:
                        requests.put(f"{BACKEND_URL}/todos/toggle/{USER_ID}/{item['id']}").raise_for_status()
                        ud["todo_items"][i]["done"] = is_checked; st.rerun()
                    except requests.exceptions.RequestException: st.error("상태 변경에 실패했습니다.")
        with st.expander("🗓 빠른 메모", expanded=True): st.write(ud.get("memo", ""))
        with st.expander("⏰ 오늘 공부시간", expanded=True): st.write(f"{ud.get('study_hour', 0)}시간 {ud.get('study_minute', 0)}분")
        if st.button("✏️ 변경하기", use_container_width=True):
            st.session_state.edit_mode = True; st.rerun()
    else:
        def _on_draft_change(): st.session_state.todo_preview = [{"id": str(uuid.uuid4()), "text": t} for t in _parse_todo_lines(st.session_state.todo_draft)]
        st.text_area("📝 오늘 할 일", key="todo_draft", placeholder="한 줄에 하나씩 입력...", height=140, on_change=_on_draft_change)
        st.caption("미리보기 체크박스가 자동 생성됩니다.")
        if st.session_state.get("todo_preview"):
            for p in st.session_state["todo_preview"]: st.checkbox(p["text"], value=False, key=f"pv_{p['id']}", disabled=True)
        with st.form("save_form"):
            memo_text = st.text_area("🗓 빠른 메모", value=ud.get("memo", ""))
            if st.form_submit_button("저장하기"):
                try:
                    requests.post(f"{BACKEND_URL}/todos/{USER_ID}", json={"todo_items": [{"text": t["text"]} for t in st.session_state.get("todo_preview", [])]}).raise_for_status()
                    requests.post(f"{BACKEND_URL}/memos/{USER_ID}", json={"contents": memo_text}).raise_for_status()
                    st.success("저장되었습니다!")
                    keys_to_delete = ["user_data_loaded", "edit_mode", "todo_draft", "todo_preview"]
                    for key in keys_to_delete:
                        if key in st.session_state: del st.session_state[key]
                    time.sleep(1); st.rerun()
                except requests.exceptions.RequestException as e: st.error(f"저장에 실패했습니다: {e.response.text if e.response else e}")
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)