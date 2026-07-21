import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app

st.session_state["current_page"] = "Update Student"
app.main()
