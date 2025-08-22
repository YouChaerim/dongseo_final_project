# onboarding.py (온보딩과 로그인을 통합한 최종 메인 파일)
import streamlit as st
import os
import requests
import time

# --- 기본 설정 및 백엔드 URL ---
st.set_page_config(page_title="딸깍공", layout="wide", initial_sidebar_state="collapsed")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080")

# --- 세션 상태 초기화 ---
if 'view' not in st.session_state:
    st.session_state.view = 'onboarding'
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = {}

# --- 공통 함수 ---
def logout():
    st.session_state.logged_in = False
    st.session_state.user = {}
    st.session_state.view = 'login'
    st.success("로그아웃 되었습니다.")
    time.sleep(1)
    st.rerun()

# --- 1. 온보딩 화면 UI 함수 ---
def show_onboarding_ui():
    # 요청하신 온보딩 UI와 CSS를 그대로 사용합니다.
    st.markdown("""
    <style>
    .main .block-container {
        max-width: 1000px; /* 온보딩 카드 3개가 깨지지 않는 적절한 너비 */
        margin: 0 auto; /* 좌우 마진을 auto로 주어 가운데 정렬 */
    }
    [data-testid="stSidebar"], [data-testid="stSidebarNav"], [data-testid="stToolbar"] { display: none !important; }
    .block-container { padding-top: 2rem; padding-left: 2rem; padding-right: 2rem; }
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR&display=swap');
    html, body { font-family: 'Noto Sans KR', sans-serif; background-color: #FFF8F0; }
    .title { font-size: 28px; font-weight: bold; text-align: center; margin-top: 40px; margin-bottom: 20px; color: #222; }
    .card-container { display: flex; justify-content: center; gap: 36px; margin: 20px 0 20px 0; }
    .card { background-color: white; border-radius: 18px; padding: 30px 20px; width: 280px; box-shadow: 0 4px 10px rgba(0,0,0,0.05); text-align: center; }
    .circle { background-color: #FFA741; color: white; border-radius: 50%; width: 36px; height: 36px; display: inline-flex; align-items: center; justify-content: center; font-size: 16px; margin-bottom: 14px; }
    .card-title { font-size: 20px; font-weight: 700; margin-bottom: 8px; }
    .card-desc { font-size: 16px; color: #666; line-height: 1.6; }

    /* --- [핵심] 제공해주신 원래의 CSS 코드를 그대로 사용합니다 --- */
    .start-btn {
        display: flex;
        justify-content: center;
        margin-top: 30px;
    }
    .start-btn a {
        text-decoration: none;
    }
    button.start {
        background-color: #FFA741;
        border: none;
        padding: 18px 48px;
        border-radius: 14px;
        font-size: 22px;
        font-weight: bold;
        color: white;
        cursor: pointer;
        transition: 0.2s;
    }
    button.start:hover {
        background-color: #FF9329;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="title">🐾 딸깍공에 오신 걸 환영해요!</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="card-container">
      <div class="card"><div class="circle">1</div><div class="card-title">공부 목표 설정</div><div class="card-desc">목표를 도달하며<br>성취감을 느껴요!</div></div>
      <div class="card"><div class="circle">2</div><div class="card-title">뽀모도로 기법 체험</div><div class="card-desc">25분 공부하고 5분 쉬며<br>몰입해요!</div></div>
      <div class="card"><div class="circle">3</div><div class="card-title">피드백리포트 받아보기</div><div class="card-desc">리포트를 보며<br>공부 패턴을 분석해요!</div></div>
    </div>
    """, unsafe_allow_html=True)
    
    # [핵심] st.button 대신 원래의 HTML 코드를 사용합니다.
    # href에 ?view=login 파라미터를 추가하여 클릭 시 신호를 보냅니다.
    st.markdown("""
    <div class="start-btn">
      <a href="?view=login" target="_self">
        <button class="start">시작하기</button>
      </a>
    </div>
    """, unsafe_allow_html=True)

# --- 2. 로그인 화면 UI 함수 ---
def show_login_ui():
    # 기존 login_page.py의 UI/로직을 여기에 통합합니다.
    st.markdown("""
        <style>
        .main .block-container {
            max-width: 480px;
            margin: 0 auto;
        }
        /* 로그인 폼 자체의 너비를 조절합니다. */
        [data-testid="stForm"] {
            width: 840px;
            margin: 0 auto; /* 폼을 컨테이너 안에서 다시 한번 가운데 정렬 */
        }
        /* 폼 제출 버튼 너비를 폼 너비에 100% 맞춥니다. */
        [data-testid="stFormSubmitButton"] button {
            width: 100%;
        }
        header, [data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu { display: none !important; }
        [data-testid="stSidebar"], [data-testid="stSidebarNav"] { display: none !important; }
        html, body, [class*="css"] { font-size: 15px; }
        body, .block-container, .main, .stApp { padding-top: 0 !important; margin-top: 0 !important; }
        .main-container { margin-top: 10vh; }
        .logo-box { display:flex; justify-content:center; align-items:center; font-size:2.3rem; font-weight:bold; margin-bottom:0.6rem; color:#FFA500; }
        .paw-icon { font-size:2rem; margin-right:0.4rem; }
        .stTextInput > div > input { margin-top: 8; padding:4; font-size:0.95rem; border-radius:6px; border:2px solid #FFA500; background-color:#F4F6FA; }
        [data-testid="stFormSubmitButton"] button { padding:0.8rem; border-radius:0.6rem; font-weight:700; font-size:1rem; background-color:#FFF5E5; color:#FFA500; border:2px solid #FFA500; }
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

            st.checkbox("로그인 상태 유지", value=True)
        if login_clicked:
            if user_id_input and user_pw_input:
                try:
                    res = requests.post(f"{BACKEND_URL}/auth/local/login", json={"user_id": user_id_input, "password": user_pw_input})
                    if res.status_code == 200:
                        data = res.json()
                        if data.get("result") == "ok":
                            st.session_state.logged_in = True
                            st.session_state.user = data["user"]
                            st.success("로그인 완료!")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error(data.get("message", "아이디 또는 비밀번호가 올바르지 않습니다."))
                    else:
                        st.error("로그인에 실패했습니다. 서버 응답을 확인하세요.")
                except requests.exceptions.RequestException as e:
                    st.error(f"서버 연결에 실패했습니다: {e}")
            else:
                st.warning("아이디와 비밀번호를 모두 입력해주세요.")
        
        # st.markdown('<div class="checkbox-box">', unsafe_allow_html=True)
        # st.checkbox("로그인 상태 유지", value=True)
        # st.markdown('</div>', unsafe_allow_html=True)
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

# --- 3. 메인 로직: 어떤 화면을 보여줄지 결정 ---

if st.query_params.get("view") == "login":
    st.session_state.view = 'login'
    st.query_params.clear()
    # st.rerun()

# 카카오 로그인 성공 후 돌아왔을 때 처리
qp = st.query_params
if qp.get("login") == "success" and not st.session_state.logged_in:
    user_id = qp.get("user_id")
    nickname = qp.get("nickname")
    if user_id:
        st.session_state.logged_in = True
        st.session_state.user = {"id": user_id, "nickname": nickname, "provider": qp.get("provider")}
        st.query_params.clear()
        st.rerun()

# 최종적으로 사용자의 상태에 따라 화면을 보여줌
if st.session_state.logged_in:
    # 로그인 성공 시: 메인 앱 화면 (사이드바 + 페이지 내용)
    st.sidebar.title(f"👋 {st.session_state.user.get('nickname', '사용자')}님")
    pg = st.navigation([
        st.Page("pages/mainpage.py", title="메인페이지", icon="🏠"),
        st.Page("pages/writing_recognition.py", title="PDF 요약/퀴즈", icon="📄"),
        st.Page("pages/quiz.py", title="퀴즈", icon="❓"),
        st.Page("pages/folder_page.py", title="저장폴더", icon="🗂️"),
        st.Page("pages/main.py", title="공부", icon="📄"),
        st.Page("pages/memo_folder.py", title="메모 저장 폴더", icon="🗂️"),
        st.Page("pages/ocr_paddle.py", title="PDF 폴더", icon="🗂️"),
        st.Page("pages/pdf_folder.py", title="PDF 저장 폴더", icon="🗂️"),
        st.Page("pages/ranking.py", title="랭킹", icon="🏆"),
        st.Page("pages/report.py", title="리포트", icon="📄"),
        st.Page("pages/wrong_folder.py", title="오답 저장 폴더", icon="🗂️"),
    ])
    st.sidebar.button("로그아웃", on_click=logout, use_container_width=True)
    pg.run()
else:
    # 로그인이 아직 안 된 경우: 'view' 상태에 따라 온보딩 또는 로그인 화면을 보여줌
    if st.session_state.view == 'onboarding':
        show_onboarding_ui()
    else: # st.session_state.view == 'login'
        show_login_ui()