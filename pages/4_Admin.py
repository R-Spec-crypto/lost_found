import os
import altair as alt
import pandas as pd
import streamlit as st
from database import (init_db, get_items, get_all_users,
                      update_item_status, delete_item,
                      set_role, delete_user_completely)
from ui import (load_css, hero, gradient_stat, section_title,
                rate_card, item_header)

st.set_page_config(layout="wide")
init_db()
load_css()

if "user" not in st.session_state:
    st.warning("Please login first from the Login page.")
    st.stop()

my_role = st.session_state["user"][3]
if my_role not in ("admin", "superadmin"):
    st.error("Access denied. Admins only.")
    st.stop()

is_super = my_role == "superadmin"
me = st.session_state["user"][0]

# ---------- Data (superadmin is hidden from normal admins) ----------
all_users = get_all_users()
hidden_ids = {u[0] for u in all_users if u[3] == "superadmin"}

if is_super:
    users = all_users
    items = get_items()
else:
    users = [u for u in all_users if u[3] != "superadmin"]
    items = [i for i in get_items() if i[1] not in hidden_ids]

if is_super:
    hero("👑 Superadmin Panel", "Developer access: you can see and manage everyone.")
else:
    hero("🛠️ Admin Dashboard", "Manage all reports, users and item statuses.")

lost = [i for i in items if i[2] == "lost"]
found = [i for i in items if i[2] == "found"]
resolved = [i for i in items if i[8] == "resolved"]
open_n = len(items) - len(resolved)

# ---------- Gradient stat cards ----------
c1, c2, c3, c4 = st.columns(4)
with c1:
    gradient_stat("👥", len(users), "Total Users", "#6C63FF", "#3FA9F5")
with c2:
    gradient_stat("😟", len(lost), "Lost Items", "#eb3349", "#f45c43")
with c3:
    gradient_stat("🎁", len(found), "Found Items", "#2193b0", "#6dd5ed")
with c4:
    gradient_stat("✅", len(resolved), "Resolved", "#11998e", "#38ef7d")

# ---------- Charts ----------
section_title("📊 Analytics")

if not items:
    st.info("No data yet. Charts will appear after users report items.")
else:
    df = pd.DataFrame(items, columns=["id", "user_id", "type", "title", "desc",
                                      "category", "location", "image", "status", "created"])
    ch1, ch2, ch3 = st.columns([2, 1.3, 1.2])

    with ch1:
        st.markdown("**Reports by Category**")
        cat = df.groupby(["category", "type"]).size().unstack(fill_value=0)
        for col in ("lost", "found"):
            if col not in cat.columns:
                cat[col] = 0
        cat = cat[["lost", "found"]]
        st.bar_chart(cat, color=["#ff6b81", "#5bbcff"], height=280)

    with ch2:
        st.markdown("**Status Overview**")
        status_df = pd.DataFrame({"Status": ["Open", "Resolved"],
                                  "Count": [open_n, len(resolved)]})
        donut = alt.Chart(status_df).mark_arc(innerRadius=60).encode(
            theta="Count:Q",
            color=alt.Color("Status:N", legend=alt.Legend(orient="bottom"),
                            scale=alt.Scale(domain=["Open", "Resolved"],
                                            range=["#ffb347", "#38ef7d"])),
            tooltip=["Status", "Count"],
        ).properties(height=280)
        st.altair_chart(donut, width="stretch")

    with ch3:
        st.markdown("**Resolution Rate**")
        rate = round(len(resolved) / len(items) * 100)
        rate_card(rate, f"{len(resolved)} of {len(items)} items recovered")
        st.write("")
        top_cat = df["category"].value_counts().idxmax()
        st.markdown(f'<div class="panel"><div class="rate-label">Most reported category</div>'
                    f'<div class="rate-num" style="color:#7C6CFF">{top_cat}</div></div>',
                    unsafe_allow_html=True)

    st.markdown("**Reports Over Time**")
    df["date"] = df["created"].astype(str).str[:10]
    daily = df.groupby(["date", "type"]).size().unstack(fill_value=0)
    for col in ("lost", "found"):
        if col not in daily.columns:
            daily[col] = 0
    st.area_chart(daily[["lost", "found"]], color=["#ff6b81", "#5bbcff"], height=220)

# ---------- Tabs ----------
st.write("")
tab1, tab2 = st.tabs(["📦 Items", "👥 Users"])

with tab1:
    f1, f2, f3 = st.columns([2, 1, 1])
    search = f1.text_input("🔎 Search", placeholder="Search by name, location...")
    type_f = f2.selectbox("Type", ["All", "lost", "found"])
    status_f = f3.selectbox("Status", ["All", "open", "resolved"])

    shown = []
    for it in items:
        text = f"{it[3]} {it[4]} {it[6]}".lower()
        if search and search.lower() not in text:
            continue
        if type_f != "All" and it[2] != type_f:
            continue
        if status_f != "All" and it[8] != status_f:
            continue
        shown.append(it)

    st.caption(f"Showing {len(shown)} of {len(items)} items")
    if not shown:
        st.info("No items match your filters.")

    for it in shown:
        item_id, user_id, typ, title, desc, cat_, loc, img, status, created = it
        item_header(typ, title, cat_, loc, status)
        with st.expander("View details"):
            col1, col2 = st.columns([1, 2])
            with col1:
                if img and os.path.exists(img):
                    st.image(img, width=220)
                else:
                    st.caption("No image")
            with col2:
                st.write(f"📝 **Description:** {desc}")
                st.write(f"🕒 **Reported on:** {created}")
                new_status = st.selectbox(
                    "Change status", ["open", "resolved"],
                    index=0 if status == "open" else 1,
                    key=f"status_{item_id}")
                b1, b2, _ = st.columns([1, 1, 3])
                if b1.button("Update", key=f"upd_{item_id}"):
                    update_item_status(item_id, new_status)
                    st.rerun()
                if b2.button("Delete", key=f"del_{item_id}"):
                    delete_item(item_id)
                    st.rerun()

with tab2:
    counts = {}
    for it in items:
        counts[it[1]] = counts.get(it[1], 0) + 1

    ACTIONS = ["Select action", "Make admin", "Remove admin",
               "Delete admin", "Delete user"]
    ROLE_LABEL = {"superadmin": "👑 superadmin", "admin": "🛡️ admin", "user": "👤 user"}

    # display order: superadmin first (ID 0), then everyone else oldest first
    supers = [u for u in users if u[3] == "superadmin"]
    others = sorted([u for u in users if u[3] != "superadmin"], key=lambda u: u[0])
    rows = [(0, u) for u in supers] + [(n, u) for n, u in enumerate(others, start=1)]

    WIDTHS = [0.6, 1.6, 2.4, 1.3, 1, 2, 1]

    h = st.columns(WIDTHS)
    for col, text in zip(h, ["ID", "Name", "Email", "Role", "Reports", "Action", ""]):
        if text:
            col.markdown(f"**{text}**")
    st.markdown('<hr style="margin:4px 0 8px 0; border-color:#2A2E42;">',
                unsafe_allow_html=True)

    for show_id, u in rows:
        uid, name, email, role = u          # uid = real database id (internal)
        c = st.columns(WIDTHS, vertical_alignment="center")
        c[0].write(show_id)                  # number shown on screen
        c[1].write(name)
        c[2].write(email)
        c[3].write(ROLE_LABEL.get(role, role))
        c[4].write(counts.get(uid, 0))

        if role == "superadmin":
            c[5].caption("🔒 Protected")
            continue

        action = c[5].selectbox("Action", ACTIONS, key=f"act_{uid}",
                                label_visibility="collapsed")

        if c[6].button("Apply", key=f"apply_{uid}"):
            if action == "Select action":
                st.warning("Please select an action first.")
            elif uid == me:
                st.error("You cannot change or delete your own account.")
            elif action == "Make admin":
                if role == "admin":
                    st.info(f"{name} is already an admin.")
                else:
                    set_role(uid, "admin")
                    st.success(f"{name} is now an admin.")
                    st.rerun()
            elif action == "Remove admin":
                if role != "admin":
                    st.info(f"{name} is not an admin.")
                else:
                    set_role(uid, "user")
                    st.success(f"{name} is now a normal user.")
                    st.rerun()
            elif action == "Delete admin":
                if role != "admin":
                    st.error(f"{name} is not an admin. Use 'Delete user' instead.")
                else:
                    delete_user_completely(uid)
                    st.success(f"Admin {name} deleted. They can sign up again.")
                    st.rerun()
            elif action == "Delete user":
                if role == "admin":
                    st.error(f"{name} is an admin. Use 'Delete admin' instead.")
                else:
                    delete_user_completely(uid)
                    st.success(f"User {name} deleted. They can sign up again.")
                    st.rerun()