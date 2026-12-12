from datetime import datetime

import streamlit as st

import context as data
from screens import ui

HIDDEN = ["Crash_ID", "Server_ID", "Mod_ID"]


# Crash log tab

def show_log():
    servers = data.servers.all() + data.servers.all(archived=True)
    suspects = ([{"Mod_ID": "unknown", "Mod_Name": "Unknown"}]
                + data.mods.all() + data.mods.all(archived=True))
    with ui.toolbar():
        server = ui.pick("Server", servers, "Server_ID", "Server_Name", "log_server", first="All")
        mod = ui.pick("Suspected mod", suspects, "Mod_ID", "Mod_Name", "log_mod", first="All")
        with st.popover("More filters"):
            text = st.text_input("Description contains", key="log_text").strip()
            since = st.date_input("From", None, key="log_from")
            until = st.date_input("To", None, key="log_to")
        with st.popover("Update crash", key="box_crash_edit", on_change="rerun"):
            edit_crash()
        with st.popover("Record crash", key="box_crash_add", type="primary", on_change="rerun"):
            record_crash()
    ui.filter_note(since, until, text)
    rows = data.crashes.log(server["Server_ID"] if server else None, mod["Mod_ID"] if mod else None,
                           since, until, text)
    ui.table(rows, "No crashes match.", "crashes.csv", hide=HIDDEN)


def record_crash():
    # Outside the form, so choosing a server reloads its list of suspects.
    server = ui.pick("Server", data.servers.all(), "Server_ID", "Server_Name", "crash_server")
    if not server:
        return
    server_id = server["Server_ID"]
    key = f"crash_{server_id}"
    with st.form(key, border=False, clear_on_submit=True):
        description = st.text_area("What happened?")
        suspects = data.servers.installed_mods(server_id)
        for mod in suspects:
            mod["Mod"] = ui.mod_name(mod)
        mod = ui.pick("Suspected mod", suspects, "Mod_ID", "Mod", f"{key}_mod", first="Unknown")
        now = datetime.now()
        day = st.date_input("Date", now)
        time = st.time_input("Time", now, step=60)
        if st.form_submit_button("Record crash", type="primary"):
            crash_time = datetime.combine(day, time)
            if crash_time > datetime.now():
                st.error("That time is in the future.")
            else:
                data.crashes.add(server_id, crash_time, description, mod["Mod_ID"] if mod else None)
                ui.saved(f"Recorded a crash on {server['Server_Name']}", "box_crash_add")


def edit_crash():
    crashes = data.crashes.log()
    for crash in crashes:
        crash["Crash"] = f"{crash['Server_Name']}, {crash['Crash_Time']:%b %d, %H:%M}"
    crash = ui.pick("Crash", crashes, "Crash_ID", "Crash", "crash_edit_pick")
    if not crash:
        return
    key = f"crash_edit_{crash['Crash_ID']}"
    suspects = data.servers.installed_mods(crash["Server_ID"])
    # The saved suspect stays selectable after it leaves the pack.
    installed_ids = []
    for mod in suspects:
        installed_ids.append(mod["Mod_ID"])
    if crash["Mod_ID"] and crash["Mod_ID"] not in installed_ids:
        suspects.append({"Mod_ID": crash["Mod_ID"], "Mod_Name": crash["Suspected_Mod"],
                         "Author": "no longer installed"})
    for mod in suspects:
        mod["Mod"] = ui.mod_name(mod)
    with st.form(key, border=False):
        description = st.text_area("What happened?", crash["Description"])
        mod = ui.pick("Suspected mod", suspects, "Mod_ID", "Mod", f"{key}_mod",
                      first="Unknown", selected=crash["Mod_ID"])
        if st.form_submit_button("Save", type="primary"):
            data.crashes.update(crash, description, mod["Mod_ID"] if mod else None)
            ui.saved("Saved the crash", "box_crash_edit")


# Reports tab

def show_reports():
    mods, servers = st.columns(2)
    with mods, st.container(border=True, height="stretch"):
        st.subheader("Crashes by suspected mod")
        rows = data.crashes.by_mod()
        ui.table(rows, "No crash has a suspected mod yet.", "crashes_by_mod.csv")
    with servers, st.container(border=True, height="stretch"):
        st.subheader("Crashes by server")
        rows = data.crashes.by_server()
        ui.table(rows, "No servers yet.", "crashes_by_server.csv")


log, reports = st.tabs(["Crash log", "Reports"])
with log, st.container(border=True):
    show_log()
with reports:
    show_reports()
