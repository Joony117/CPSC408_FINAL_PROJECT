import streamlit as st
from database import AppError

st.set_page_config(page_title="Minecraft server tracker", page_icon=":material/dns:", layout="wide")

pages = [
    st.Page("screens/servers.py", title="Servers", icon=":material/dns:"),
    st.Page("screens/players.py", title="Players", icon=":material/group:"),
    st.Page("screens/crashes.py", title="Crashes", icon=":material/bug_report:"),
    st.Page("screens/importer.py", title="Import", icon=":material/upload_file:", url_path="import")
]

page = st.navigation(pages, position="top")
if "saved" in st.session_state:
    message, popover = st.session_state.pop("saved")
    if popover:
        st.session_state[popover] = False
    st.toast(message.replace("_", "\\_"))
if "error" in st.session_state:
    st.error(st.session_state.pop("error"))

try:
    page.run()
except AppError as error:
    st.session_state["error"] = str(error)
    st.rerun()
