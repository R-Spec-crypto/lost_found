import os
import streamlit as st
from database import (init_db, get_items, get_user_contact,
                      update_item_status, get_all_users)
from matcher import find_matches
from ui import load_css, hero, score_class

st.set_page_config(layout="wide")
init_db()
load_css()

hero("🤖 AI Matching Results",
     "Best matches between lost and found items, by text and image.")

if "user" not in st.session_state:
    st.warning("Please login first from the Login page.")
    st.stop()

current_user = st.session_state["user"]  # (id, name, email, role)
my_role = current_user[3]
is_admin = my_role in ("admin", "superadmin")

# superadmin accounts are hidden from everyone except the superadmin
hidden_ids = {u[0] for u in get_all_users() if u[3] == "superadmin"}


@st.cache_resource
def load_ai():
    from matcher import get_model
    return get_model()


threshold = st.slider("Minimum match score (%)", 0, 100, 40)

lost = [i for i in get_items("lost") if i[8] == "open"]
found = [i for i in get_items("found") if i[8] == "open"]

# hide superadmin's items from normal users and admins
if my_role != "superadmin":
    lost = [i for i in lost if i[1] not in hidden_ids]
    found = [i for i in found if i[1] not in hidden_ids]

# normal users see matches of their own lost reports only
if not is_admin:
    lost = [i for i in lost if i[1] == current_user[0]]

with st.spinner("Loading AI model..."):
    load_ai()

matches = find_matches(lost, found, threshold)

if not matches:
    st.info("No matches found yet.")

for l, f, score in matches:
    st.markdown(
        f'<div class="match-head"><span class="title">{l[3]} ↔ {f[3]}</span>'
        f'<span class="badge {score_class(score)}">{score}% match</span></div>',
        unsafe_allow_html=True)