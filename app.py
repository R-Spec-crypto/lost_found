import streamlit as st
from database import init_db, get_items
from ui import load_css, hero, stat_card, feature_card

st.set_page_config(page_title="Smart Lost & Found", page_icon="🔍", layout="wide")
init_db()
load_css()

hero("🔍 AI-Based Smart Lost & Found",
     "Lost something? Found something? Our AI matches items using "
     "description and image similarity.")

items = get_items()
lost = [i for i in items if i[2] == "lost"]
found = [i for i in items if i[2] == "found"]
resolved = [i for i in items if i[8] == "resolved"]

c1, c2, c3 = st.columns(3)
with c1:
    stat_card("😟", len(lost), "Lost Reports")
with c2:
    stat_card("🎁", len(found), "Found Reports")
with c3:
    stat_card("✅", len(resolved), "Resolved")

st.write("")
st.subheader("How it works")
a, b, c = st.columns(3)
with a:
    feature_card("📝", "1. Report", "Login and report your lost or found item with details and a photo.")
with b:
    feature_card("🤖", "2. AI Matching", "Sentence embeddings and the CLIP image model compare all reports.")
with c:
    feature_card("🤝", "3. Recover", "Check AI Matches for the best results and contact the finder.")

st.write("")
if "user" in st.session_state:
    st.success(f"Welcome back, {st.session_state['user'][1]}!")
else:
    st.info("Please go to the Login page from the sidebar to get started.")