"""
Announcement module for Student Smart Campus Management System.
Allows creating, editing, searching, and deleting campus announcements
presented in attractive glassmorphism cards.
"""

import streamlit as st
from datetime import date
from modules.utils import load_json, save_json, log_history

def render_announcement() -> None:
    """Render the announcements management interface."""
    st.markdown("""
        <div class="page-title">📢 Campus Announcements</div>
        <div class="page-subtitle">Publish, manage, and broadcast campus updates</div>
    """, unsafe_allow_html=True)

    announcements = load_json("announcements.json")

    tab_view, tab_add = st.tabs(["📋 View Announcements", "➕ Publish Announcement"])

    with tab_view:
        render_announcements_feed(announcements)

    with tab_add:
        render_publish_announcement(announcements)

def render_announcements_feed(announcements: list) -> None:
    """Render searchable card-based announcements feed with edit & delete controls."""
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)

    c1, c2 = st.columns([3, 1])
    with c1:
        search_query = st.text_input("🔍 Search announcements by title or content...", key="ann_search")
    with c2:
        st.write("") # spacing

    filtered = announcements
    if search_query.strip():
        q = search_query.strip().lower()
        filtered = [
            a for a in announcements
            if q in a.get("title", "").lower() or q in a.get("description", "").lower()
        ]

    if not filtered:
        st.info("No announcements found.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    st.markdown(f"Showing **{len(filtered)}** announcements:")

    for idx, ann in enumerate(filtered):
        ann_id = ann.get("id", f"ANN_{idx}")
        title = ann.get("title", "Untitled")
        desc = ann.get("description", "")
        ann_date = ann.get("date", "")
        author = ann.get("author", "Admin")

        st.markdown(f"""
            <div class="feed-card" style="border-left: 5px solid #2563EB; background: #FFFFFF; padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem;">
                <h3 style="margin: 0 0 0.5rem 0; color: #1E3A8A;">📢 {title}</h3>
                <p style="margin: 0 0 0.75rem 0; color: #334155; font-size: 0.95rem; line-height: 1.5;">{desc}</p>
                <div class="feed-meta" style="color: #64748B; font-size: 0.85rem;">
                    <span>🗓️ Date: {ann_date}</span> | <span>👤 Author: {author}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        col_e, col_d = st.columns([1, 5])
        with col_e:
            with st.popover(f"✏️ Edit", use_container_width=True):
                with st.form(f"edit_ann_form_{ann_id}"):
                    new_title = st.text_input("Title", value=title)
                    new_desc = st.text_area("Description", value=desc)
                    sub_edit = st.form_submit_button("Save Changes")

                    if sub_edit:
                        if not new_title.strip() or not new_desc.strip():
                            st.error("Title and Description cannot be blank.")
                        else:
                            ann["title"] = new_title.strip()
                            ann["description"] = new_desc.strip()
                            save_json("announcements.json", announcements)
                            username = st.session_state.get("username", "Admin")
                            log_history(username, "Announcement Updated", f"Updated announcement '{new_title.strip()}'")
                            st.success("Announcement updated!")
                            st.rerun()

        with col_d:
            if st.button(f"🗑️ Delete", key=f"del_ann_{ann_id}"):
                announcements = [a for a in announcements if a.get("id") != ann_id]
                save_json("announcements.json", announcements)
                username = st.session_state.get("username", "Admin")
                log_history(username, "Announcement Deleted", f"Deleted announcement '{title}'")
                st.success("Announcement deleted!")
                st.rerun()

        st.divider()

    st.markdown('</div>', unsafe_allow_html=True)

def render_publish_announcement(announcements: list) -> None:
    """Publish a new announcement."""
    st.markdown('<div class="custom-card">', unsafe_allow_html=True)
    st.subheader("Publish New Announcement")

    with st.form("add_announcement_form"):
        title = st.text_input("Announcement Title *", placeholder="e.g. Mid-Term Project Submissions")
        desc = st.text_area("Description / Content *", placeholder="Detail the announcement announcement message here...", height=120)
        pub_date = st.date_input("Date", date.today())

        submitted = st.form_submit_button("📢 Publish Announcement", use_container_width=True)

        if submitted:
            if not title.strip() or not desc.strip():
                st.error("Title and Description are required.")
                return

            username = st.session_state.get("username", "Admin")
            new_id = f"ANN{len(announcements) + 101}"

            new_ann = {
                "id": new_id,
                "title": title.strip(),
                "description": desc.strip(),
                "date": pub_date.strftime("%Y-%m-%d"),
                "author": username
            }

            announcements.insert(0, new_ann)
            if save_json("announcements.json", announcements):
                log_history(username, "Announcement Added", f"Published announcement '{title.strip()}'")
                st.success("✅ Announcement published successfully!")
                st.rerun()
            else:
                st.error("Failed to save announcement.")

    st.markdown('</div>', unsafe_allow_html=True)
