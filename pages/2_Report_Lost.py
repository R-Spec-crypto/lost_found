import os
import uuid
import streamlit as st
from database import init_db, add_item
from ui import load_css, hero

st.set_page_config(layout="wide")
init_db()
load_css()

hero("😟 Report Lost Item", "Tell us what you lost. Our AI will look for matches.")

if "user" not in st.session_state:
    st.warning("Please login first from the Login page.")
    st.stop()

CATEGORIES = ["Mobile", "Wallet", "Keys", "Bag", "Documents/ID Card", "Laptop", "Other"]

_, mid, _ = st.columns([1, 3, 1])
with mid:
    with st.form("lost_form"):
        title = st.text_input("Item Name")
        category = st.selectbox("Category", CATEGORIES)
        description = st.text_area("Description (color, brand, marks, etc.)")
        location = st.text_input("Where did you lose it?")
        image = st.file_uploader("Upload Image (optional)", type=["jpg", "jpeg", "png"])
        submitted = st.form_submit_button("Submit Report")

    if submitted:
        if not (title and description and location):
            st.warning("Please fill name, description and location")
        else:
            image_path = None
            if image:
                os.makedirs("uploads", exist_ok=True)
                ext = image.name.split(".")[-1]
                image_path = f"uploads/{uuid.uuid4().hex}.{ext}"
                with open(image_path, "wb") as f:
                    f.write(image.getbuffer())
            add_item(st.session_state["user"][0], "lost", title, description,
                     category, location, image_path)
            st.success("Lost item reported successfully! Check AI Matches.")