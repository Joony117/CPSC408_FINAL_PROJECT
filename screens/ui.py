import pandas as pd
import streamlit as st

# Column headings that read better than the database names.
LABELS = {
    "UserName": "Player", "Server_Name": "Server", "Mod_Name": "Mod",
    "Mod_Version": "Version", "Pack_Name": "Pack", "Pack_Version": "Release",
    "MC_Version": "Minecraft", "IP_Address": "IP address", "Max_Players": "Player limit",
    "Join_Date": "Joined", "Start_Time": "Started", "End_Time": "Ended",
    "Crash_Time": "Time", "Suspected_Mod": "Suspected mod", "Reports": "Crashes",
}


def saved(message, popover=None):
    st.session_state["saved"] = (message, popover)
    st.rerun()


def toolbar():
    return st.container(horizontal=True, vertical_alignment="bottom")


def table(rows, empty, filename=None, hide=()):
    if not rows:
        st.info(empty)
        return
    frame = pd.DataFrame(rows).drop(columns=list(hide))
    display = frame.rename(columns=LABELS).convert_dtypes()
    st.dataframe(display, hide_index=True, placeholder="–")
    if filename:
        # utf-8-sig lets Excel read accented characters correctly.
        st.download_button("Download CSV", frame.to_csv(index=False).encode("utf-8-sig"),
                           filename, "text/csv", key=f"csv_{filename}",
                           type="tertiary", on_click="ignore")


def pick(label, rows, id_column, name_column, key, first=None, selected=None):
    # Keep the ID selected even when the name changes.
    records = {}
    names = {}
    if first:
        names[0] = first
    for row in rows:
        row_id = row[id_column]
        title = row[name_column]
        while title in names.values():
            title += " #" + str(row_id)
        names[row_id] = title
        records[row_id] = row

    ids = list(names)
    start = ids.index(selected) if selected in ids else 0
    choice = st.selectbox(label, ids, index=start, format_func=names.get, key=key)
    return records.get(choice)


def pick_or_add(label, values, key, selected=None):
    options = sorted(set(values))
    return st.selectbox(
        label, options, key=key, accept_new_options=True,
        index=options.index(selected) if selected in options else None,
        placeholder="Choose or type",
    )


def pack_name(pack):
    return f"{pack['Pack_Name']} {pack['Pack_Version']}"


def mod_name(mod):
    return f"{mod['Mod_Name']} ({mod['Author']})"


def filter_note(since, until, text=""):
    parts = []
    if since:
        parts.append(f"from {since:%b %d, %Y}")
    if until:
        parts.append(f"to {until:%b %d, %Y}")
    if text:
        parts.append(f'containing "{text}"')
    if parts:
        st.caption("Showing results " + " ".join(parts))
