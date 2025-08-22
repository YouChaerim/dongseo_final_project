# login_page.py
import streamlit as st
import os
import requests
import time

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080")

st.set_page_config(page_title="딸깍공 로그인", layout="centered", initial_sidebar_state="collapsed")

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['user'] = {}

def logout():
    st.session_state['logged_in'] = False
    st.session_state['user'] = {}
    st.success("로그아웃 되었습니다.")
    time.sleep(1)
    st.rerun()

def show_login_ui():
    st.markdown("""
        <style>
        header, [data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu { display: none !important; }
        [data-testid="stSidebar"], [data-testid="stSidebarNav"] { display: none !important; }
        html, body, [class*="css"] { font-size: 15px; }
        body, .block-container, .main, .stApp { padding-top: 0 !important; margin-top: 0 !important; }
        .main-container { margin-top: 10vh; }
        .logo-box { display:flex; justify-content:center; align-items:center; font-size:2.3rem; font-weight:bold; margin-bottom:0.6rem; color:#FFA500; }
        .paw-icon { font-size:2rem; margin-right:0.4rem; }
        .stTextInput > div > input { padding:0.8rem; font-size:0.95rem; border-radius:6px; border:2px solid #FFA500; background-color:#F4F6FA; }
        .login-btn-wrap button { width:100%; padding:0.8rem; border-radius:0.6rem; font-weight:700; font-size:1rem; background-color:#FFF5E5; color:#FFA500; border:2px solid #FFA500; }
        .checkbox-box { margin-top:0.4rem; margin-bottom:1.2rem; }
        .social-login { text-align:center; margin-top:2rem; font-size:1.07rem; color:#111; font-weight:bold; margin-bottom:1.2rem; letter-spacing:.02em; }
        .simple-login-row { display:flex; justify-content:center; align-items:center; gap:24px; margin:16px 0 22px 0; }
        .simple-login-icon { width:48px; height:48px; border-radius:50%; box-shadow:0 2px 10px rgba(0,0,0,.06); background:#fff; display:flex; align-items:center; justify-content:center; transition:box-shadow .2s; }
        .simple-login-icon:hover { box-shadow:0 4px 16px rgba(0,0,0,.10); background:#f5f5f5; }
        .simple-login-icon img { width:28px; height:28px; object-fit:contain; }
        .footer-links { text-align:center; margin-top:2.5rem; font-size:1rem; font-weight:600; }
        .footer-links a, .footer-links span { margin:0 12px; color:#333; text-decoration:underline; cursor:pointer; }
        </style>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="main-container">', unsafe_allow_html=True)
        st.markdown('<div class="logo-box"><span class="paw-icon">🐾</span>딸깍공</div>', unsafe_allow_html=True)
        with st.form("local_login_form"):
            user_id_input = st.text_input("아이디", placeholder="아이디", label_visibility="collapsed")
            user_pw_input = st.text_input("비밀번호", type="password", placeholder="비밀번호", label_visibility="collapsed")
            login_clicked = st.form_submit_button("로그인")
        if login_clicked:
            if user_id_input and user_pw_input:
                try:
                    res = requests.post(f"{BACKEND_URL}/auth/local/login", json={"user_id": user_id_input, "password": user_pw_input})
                    res.raise_for_status()
                    data = res.json()
                    if data.get("result") == "ok":
                        st.session_state["logged_in"] = True
                        st.session_state["user"] = data["user"]
                        st.success("로그인 완료!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("아이디 또는 비밀번호가 올바르지 않습니다.")
                except requests.exceptions.RequestException:
                    st.error("로그인에 실패했습니다. 서버 연결을 확인하세요.")
                except Exception as e:
                    st.error(f"오류가 발생했습니다: {e}")
            else:
                st.warning("아이디와 비밀번호를 모두 입력해주세요.")
        st.markdown('<div class="checkbox-box">', unsafe_allow_html=True)
        st.checkbox("로그인 상태 유지", value=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="social-login">간편 로그인</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="simple-login-row">
            <div class="simple-login-icon">
                <img src="https://img.icons8.com/ios-filled/50/000000/mac-os.png" alt="apple">
            </div>
            <a class="simple-login-icon" href="{BACKEND_URL}/auth/kakao/login">
                <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/KakaoTalk_logo.svg/512px-KakaoTalk_logo.svg.png" alt="kakao">
            </a>
            <div class="simple-login-icon">
                <img src="https://img.icons8.com/fluency/48/000000/instagram-new.png" alt="insta">
            </div>
            <div class="simple-login-icon">
                <img src="https://img.icons8.com/color/48/000000/google-logo.png" alt="google">
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="footer-links">
            <span>아이디 찾기</span> | <span>비밀번호 찾기</span> | <a href="?go=join">회원가입</a>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    qp = st.query_params
    if qp.get("go") == "join":
        st.query_params.clear()
        st.switch_page("pages/join.py")

qp = st.query_params
if qp.get("login") == "success" and not st.session_state.get('logged_in'):
    user_id_from_kakao = qp.get("user_id")
    nickname_from_kakao = qp.get("nickname")
    if user_id_from_kakao:
        st.session_state['logged_in'] = True
        st.session_state['user'] = { "id": user_id_from_kakao, "nickname": nickname_from_kakao, "provider": qp.get("provider", "kakao") }
        st.success(f"{nickname_from_kakao}님, 카카오 로그인 성공!")
        time.sleep(1)
        st.query_params.clear()
        st.rerun()

if st.session_state.get('logged_in'):
    st.sidebar.title(f"👋 {st.session_state['user'].get('nickname', '사용자')}님")
    pg = st.navigation([
        st.Page("pages/mainpage.py", title="메인페이지", icon="🏠"),
        st.Page("pages/writing_recognition.py", title="PDF 요약/퀴즈", icon="📄"),
        st.Page("pages/quiz.py", title="퀴즈", icon="❓"),
        st.Page("pages/folder_page.py", title="저장폴더", icon="🗂️"),
        st.Page("pages/main.py", title="공부", icon="📄"),
        st.Page("pages/memo_folder.py", title="메모 저장 폴더", icon="🗂️"),
        st.Page("pages/ocr_paddle.py", title="PDF 폴더", icon="🗂️"),
        st.Page("pages/pdf_folder.py", title="PDF 저장 폴더", icon="🗂️"),
        st.Page("pages/ranking.py", title="랭킹", icon="📄"),
        st.Page("pages/report.py", title="리포트", icon="📄"),
        st.Page("pages/wrong_folder.py", title="오답 저장 폴더", icon="🗂️"),
    ])
    st.sidebar.button("로그아웃", on_click=logout, use_container_width=True, type="primary")
    pg.run()
else:
    show_login_ui()