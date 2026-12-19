import streamlit as st
from database import init_db, signup_user, login_user
from ui import load_css, hero

st.set_page_config(layout="wide")
init_db()
load_css()

hero("🔐 Login / Signup", "Create an account or login to report and recover items.")

if "user" in st.session_state:
    u = st.session_state["user"]
    st.success(f"Logged in as {u[1]} ({u[2]})")
    if st.button("Logout"):
        del st.session_state["user"]
        st.rerun()
else:
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        tab1, tab2 = st.tabs(["🔑 Login", "📝 Signup"])

        with tab1:
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login"):
                user = login_user(email, password)
                if user:
                    st.session_state["user"] = user
                    st.rerun()
                else:
                    st.error("Wrong email or password")

        with tab2:
            name = st.text_input("Full Name")
            email2 = st.text_input("Email", key="signup_email")
            pass2 = st.text_input("Password", type="password", key="signup_pass")
            if st.button("Create Account"):
                if not (name and email2 and pass2):
                    st.warning("Please fill all fields")
                elif signup_user(name, email2, pass2):
                    st.success("Account created! Now go to the Login tab.")
                else:
                    st.error("This email is already registered")