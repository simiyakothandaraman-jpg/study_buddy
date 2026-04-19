import streamlit as st
from rag import process_file, answer_question
from snowflake_helper import get_all_filenames
from auth import setup_users_table, register_user, login_user

st.set_page_config(page_title="Study Buddy 🧠", page_icon="🧠", layout="centered")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }
    .stApp { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%); min-height: 100vh; }
    .main-title { text-align: center; font-size: 3rem; font-weight: 700; background: linear-gradient(90deg, #e94560, #0f3460, #533483); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.2rem; }
    .subtitle { text-align: center; color: #a0aec0; font-size: 1rem; margin-bottom: 2rem; }
    .stTextInput > div > div > input { background: rgba(255,255,255,0.08) !important; border: 1px solid rgba(255,255,255,0.2) !important; border-radius: 10px !important; color: white !important; }
    .stButton > button { background: linear-gradient(90deg, #e94560, #533483) !important; color: white !important; border: none !important; border-radius: 10px !important; padding: 0.6rem 2rem !important; font-weight: 600 !important; width: 100% !important; }
    .chat-message-user { background: linear-gradient(90deg, #e94560, #533483); border-radius: 15px 15px 5px 15px; padding: 1rem; margin: 0.5rem 0; color: white; }
    .chat-message-bot { background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.1); border-radius: 15px 15px 15px 5px; padding: 1rem; margin: 0.5rem 0; color: white; }
    .welcome-badge { background: linear-gradient(90deg, #e94560, #533483); border-radius: 20px; padding: 0.3rem 1rem; color: white; font-weight: 600; display: inline-block; }
    label, .stMarkdown p { color: #e2e8f0 !important; }
    h1, h2, h3 { color: white !important; }
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "messages" not in st.session_state:
    st.session_state.messages = []

try:
    setup_users_table()
except:
    pass

if not st.session_state.logged_in:
    st.markdown('<div class="main-title">🧠 Study Buddy</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Your AI-powered personal tutor</div>', unsafe_allow_html=True)

    page = st.radio("", ["🔐 Login", "✨ Sign Up"], horizontal=True)

    if page == "🔐 Login":
        st.markdown("### Welcome back!")
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        if st.button("Login 🚀"):
            if username and password:
                success, msg = login_user(username, password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.warning("Please fill in all fields!")

    else:
        st.markdown("### Create an account!")
        new_username = st.text_input("Username", placeholder="Choose a username")
        new_password = st.text_input("Password", type="password", placeholder="Choose a password")
        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
        if st.button("Sign Up 🎉"):
            if new_username and new_password and confirm_password:
                if new_password != confirm_password:
                    st.error("Passwords don't match!")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters!")
                else:
                    success, msg = register_user(new_username, new_password)
                    if success:
                        st.success("Account created! Switch to Login 🎉")
                    else:
                        st.error(msg)
            else:
                st.warning("Please fill in all fields!")

else:
    with st.sidebar:
        st.markdown(f'<div class="welcome-badge">👋 Hey, {st.session_state.username}!</div>', unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("### 📚 Your Uploaded Notes")
        try:
            filenames = get_all_filenames()
            if filenames:
                for f in filenames:
                    st.markdown(f"✅ `{f}`")
            else:
                st.info("No notes uploaded yet!")
        except:
            st.warning("Could not load files.")
        st.markdown("---")
        st.markdown("### ⚡ Powered by")
        st.markdown("🔷 Snowflake — Data Storage")
        st.markdown("🤖 Groq LLaMA3 — AI Engine")
        st.markdown("---")
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.messages = []
            st.rerun()

    st.markdown('<div class="main-title">🧠 Study Buddy</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Upload your notes and ask anything!</div>', unsafe_allow_html=True)

    st.markdown("### 📁 Upload Your Notes")
    uploaded_file = st.file_uploader("Upload a PDF or TXT file", type=["pdf", "txt"])

    if uploaded_file:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.info(f"📄 {uploaded_file.name} ready to process!")
        with col2:
            if st.button("⚡ Process"):
                with st.spinner("Storing in Snowflake..."):
                    try:
                        num_chunks = process_file(uploaded_file)
                        st.success(f"✅ {num_chunks} chunks stored!")
                    except Exception as e:
                        st.error(f"Error: {e}")

    st.markdown("---")
    st.markdown("### 💬 Ask Study Buddy")

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant"):
                st.write(msg["content"])

    question = st.chat_input("Ask a question about your notes...")

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    answer = answer_question(question)
                except Exception as e:
                    answer = f"Sorry, I ran into an error: {e}"
            st.write(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
