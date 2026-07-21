"""
History module for Student Smart Campus Management System.
Displays system audit trail of student changes, logins, logouts, attendance marks,
announcements, and notices with search, filtering, sorting, and deletion.
"""

import streamlit as st
import pandas as pd
from modules.utils import load_json, save_json, log_history

def render_history() -> None:
    """Render system audit history logs viewer."""
    st.markdown("""
        <div class="page-title">📜 Audit & Action History Log</div>
        <div class="page-subtitle">Track system events, user actions, student updates, and security logs</div>
    """, unsafe_allow_html=True)

    history = load_json("history.json")

    st.markdown('<div class="custom-card">', unsafe_allow_html=True)

    if not history:
        st.info("No activity history logged yet.")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    # Search, Filter, Sort Controls
    c1, c2, c3 = st.columns([2, 1.5, 1.5])

    with c1:
        search = st.text_input("🔍 Search logs (User, Action, Details)", key="hist_search")

    with c2:
        actions = sorted(list(set(h.get("action", "Unknown") for h in history)))
        action_filter = st.selectbox("Filter by Action:", ["All Actions"] + actions)

    with c3:
        sort_order = st.selectbox("Sort Order:", ["Newest First", "Oldest First"])

    filtered = history

    if action_filter != "All Actions":
        filtered = [h for h in filtered if h.get("action") == action_filter]

    if search.strip():
        q = search.strip().lower()
        filtered = [
            h for h in filtered
            if q in h.get("user", "").lower()
            or q in h.get("action", "").lower()
            or q in h.get("details", "").lower()
            or q in h.get("timestamp", "").lower()
        ]

    if sort_order == "Oldest First":
        filtered = list(reversed(filtered))

    st.markdown(f"Showing **{len(filtered)}** history records:")

    if filtered:
        df_hist = pd.DataFrame(filtered)

        # Standardize column labels
        df_hist = df_hist.rename(columns={
            "timestamp": "Timestamp",
            "user": "User",
            "action": "Action",
            "details": "Details"
        })

        st.dataframe(df_hist, use_container_width=True, hide_index=True)

    st.divider()

    # Clear History Control
    col_del1, col_del2 = st.columns([1, 2])
    with col_del1:
        if st.button("🗑️ Clear All History", type="secondary", use_container_width=True):
            save_json("history.json", [])
            username = st.session_state.get("username", "Admin")
            log_history(username, "History Cleared", "Audit log database cleared")
            st.success("History log cleared!")
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)
