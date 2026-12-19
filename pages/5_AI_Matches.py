import os
import streamlit as st
from database import init_db, get_items, get_user_contact, update_item_status
from matcher import find_matches
from ui import load_css, score_class
init_db()
load_css()
st.title("AI Matching Results")

if "user" not in st.session_state:
    st.warning("Please login first from the Login page.")
    st.stop()

threshold = st.slider("Minimum match score (%)", 0, 100, 40)

lost = [i for i in get_items("lost") if i[8] == "open"]
found = [i for i in get_items("found") if i[8] == "open"]

@st.cache_resource
def load_ai():
    from matcher import get_model
    return get_model()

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
    c1, c2 = st.columns(2)
    for col, item, label in ((c1, l, "lost"), (c2, f, "found")):
        with col:
            st.markdown(f'<span class="tag {label}">{label.upper()}</span>',
                        unsafe_allow_html=True)
            if item[7] and os.path.exists(item[7]):
                st.image(item[7], width=220)
            st.write(f"**{item[3]}** · {item[5]}")
            st.write(f"📍 {item[6]}")
            st.write(f"📝 {item[4]}")
            
        finder = get_user_contact(f[1])
    if finder:
        st.info(f"📞 Contact the finder: **{finder[0]}** ({finder[1]})")
    if st.button("✅ Mark as Returned", key=f"ret_{l[0]}_{f[0]}"):
        update_item_status(l[0], "resolved")
        update_item_status(f[0], "resolved")
        st.rerun()
    st.divider()