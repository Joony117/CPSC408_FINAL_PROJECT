from datetime import date

import streamlit as st
import context as data
from log_parser import date_from_name, find_visits, read_log
from screens.ui import pick, table


def log_tips():
    st.markdown(r"""
Look for a folder called `logs`:

| Where you play | Folder |
| --- | --- |
| Minecraft Launcher, Windows | `%APPDATA%\.minecraft\logs` |
| Minecraft Launcher, Mac | `~/Library/Application Support/minecraft/logs` |
| CurseForge, Windows | `%USERPROFILE%\curseforge\minecraft\Instances`, then your pack, then `logs` |
| Your own server | `logs` inside the server's folder |

On Windows, press Windows+R and paste the path. On a Mac, use Go > Go to Folder in Finder.

**Which file to pick**
- `latest.log` is the most recent time you played.
- Older ones are named by date, like `2026-12-05-1.log.gz`. You don't need to unzip them.
- Skip files that start with `debug`. They repeat the same visits.

**What it should look like**

The app looks for lines like these:
""")
    st.code("""[20:00:05] [Server thread/INFO]: JoonyPoony joined the game
[20:45:05] [Server thread/INFO]: JoonyPoony left the game""", language=None)
    st.markdown("A log from your own game says `[Render thread/INFO]: [System] [CHAT]` instead, and "
                "only covers the time you were connected.")


with st.container(border=True):
    upload = st.file_uploader("Minecraft log", type=["log", "gz"])
    if not upload:
        with st.expander("Where to find your log"):
            log_tips()
    else:
        server = pick("Server", data.servers.all(), "Server_ID", "Server_Name", "import_server")
        day = date_from_name(upload.name)
        if not day:
            day = st.date_input("Date the log started", date.today(), key=upload.name)

        file_bytes = upload.getvalue()
        if upload.name.endswith(".gz") and not file_bytes.startswith(b"\x1f\x8b"):
            st.error("This file isn't a gzip log.")
            st.stop()

        visits, skipped = find_visits(read_log(upload.name, file_bytes), day)
        table(visits, "No complete visits in this log.")
        if skipped:
            st.caption(f"Skipped {skipped} with only a join or only a leave.")
        if st.button("Import visits", type="primary", disabled=not visits or not server):
            added = data.sessions.import_visits(server["Server_ID"], visits)
            st.toast(f"New visits: {added}. Already imported: {len(visits) - added}.")
