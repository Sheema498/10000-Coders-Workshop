"""
Notice module for Student Smart Campus Management System.
Allows creating, updating, searching, filtering, and deleting notices across categories:
Academic, Examination, Holiday, Placement, Events.
"""

import streamlit as st
from datetime import date
from modules.utils import load_json, save_json, log_history

CATEGORIES = ["Academic", "Examination", "Holiday", "Placement", "Events"]

def render_notice() -> None:
    """Render the notices management interface."""
    st.markdown("""
        <div class="page-title">📌 Campus Notices & Circulars</div>
        <div class="page-subtitle">Manage official notices categorized by department and event type</div>
    """, unsafe_allow_html=True)

    notices = load_json("notices.json")

    tab_view, tab_add = st.tabs(["📋 Notice Board", "➕ Post New Notice"])

    with tab_view:
        render_notice_board(notices)

    with tab_add:
        render_post_notice(notices)

def render_notice_board(notices: list) -> None:
    """Render searchable and filterable notice board."""
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)

    c1, c2 = st.columns([2, 1])
    with c1:
        search_query = st.text_input("🔍 Search notices...", key="notice_search")
    with c2:
        category_filter = st.selectbox("Filter Category:", ["All Categories"] + CATEGORIES)

    filtered = notices

    if category_filter != "All Categories":
        filtered = [n for n in filtered if n.get("category") == category_filter]

    if search_query.strip():
        q = search_query.strip().lower()
        filtered = [
            n for n in filtered
            if q in n.get("title", "").lower() or q in n.get("description", "").lower()
        ]

    if not filtered:
        st.info("No notices found matching criteria.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    st.markdown(f"Showing **{len(filtered)}** notices:")

    for idx, noti in enumerate(filtered):
        noti_id = noti.get("id", f"NOT_{idx}")
        title = noti.get("title", "Untitled Notice")
        desc = noti.get("description", "")
        cat = noti.get("category", "Academic")
        noti_date = noti.get("date", "")
        author = noti.get("author", "Admin")

        st.markdown(f"""
            <div class="feed-card" style="border-left: 5px solid #7C3AED; background: #FFFFFF; padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <h3 style="margin: 0; color: #5B21B6;">📌 {title}</h3>
                    <span class="badge-category">{cat}</span>
                </div>
                <p style="margin: 0 0 0.75rem 0; color: #334155; font-size: 0.95rem; line-height: 1.5;">{desc}</p>
                <div class="feed-meta" style="color: #64748B; font-size: 0.85rem;">
                    <span>🗓️ Published: {noti_date}</span> | <span>👤 Issued By: {author}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        col_e, col_d = st.columns([1, 5])

        with col_e:
            with st.popover(f"✏️ Edit", use_container_width=True):
                with st.form(f"edit_notice_form_{noti_id}"):
                    new_title = st.text_input("Notice Title", value=title)
                    new_cat = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(cat) if cat in CATEGORIES else 0)
                    new_desc = st.text_area("Description", value=desc)
                    sub_edit = st.form_submit_button("Save Changes")

                    if sub_edit:
                        if not new_title.strip() or not new_desc.strip():
                            st.error("Title and Description are required.")
                        else:
                            noti["title"] = new_title.strip()
                            noti["category"] = new_cat
                            noti["description"] = new_desc.strip()
                            save_json("notices.json", notices)
                            username = st.session_state.get("username", "Admin")
                            log_history(username, "Notice Updated", f"Updated notice '{new_title.strip()}'")
                            st.success("Notice updated successfully!")
                            st.rerun()

        with col_d:
            if st.button(f"🗑️ Delete", key=f"del_notice_{noti_id}"):
                notices = [n for n in notices if n.get("id") != noti_id]
                save_json("notices.json", notices)
                username = st.session_state.get("username", "Admin")
                log_history(username, "Notice Deleted", f"Deleted notice '{title}'")
                st.success("Notice deleted!")
                st.rerun()

        st.divider()

    st.markdown('</div>', unsafe_allow_html=True)

def render_post_notice(notices: list) -> None:
    """Post a new official notice."""
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.subheader("Post New Official Notice")

    with st.form("add_notice_form"):
        title = st.text_input("Notice Title *", placeholder="e.g. Schedule for Campus Recruitment Drive")
        category = st.selectbox("Notice Category *", CATEGORIES)
        desc = st.text_area("Description / Details *", placeholder="Enter notice details...", height=120)
        pub_date = st.date_input("Date", date.today())

        submitted = st.form_submit_button("📌 Post Notice", use_container_width=True)

        if submitted:
            if not title.strip() or not desc.strip():
                st.error("Title and Description are required.")
                return

            username = st.session_state.get("username", "Admin")
            new_id = f"NOT{len(notices) + 201}"

            new_noti = {
                "id": new_id,
                "title": title.strip(),
                "category": category,
                "description": desc.strip(),
                "date": pub_date.strftime("%Y-%m-%d"),
                "author": username
            }

            notices.insert(0, new_noti)
            if save_json("notices.json", notices):
                log_history(username, "Notice Added", f"Posted notice '{title.strip()}' under {category}")
                st.success("✅ Notice posted successfully!")
                st.rerun()
            else:
                st.error("Failed to post notice.")

    st.markdown('</div>', unsafe_allow_html=True)
