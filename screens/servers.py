import streamlit as st

import context as data
from screens import ui


# Servers tab

def show_servers():
    servers, packs = data.servers.all(), data.packs.all()
    for pack in packs:
        pack["Release"] = ui.pack_name(pack)
    with st.container(border=True):
        with ui.toolbar():
            server = ui.pick("Server", servers, "Server_ID", "Server_Name", "server")
            if server:
                with st.popover("Edit", key="box_server_edit", on_change="rerun"):
                    server_form(packs, server)
                    if st.button("Archive", key="archive_servers", type="tertiary"):
                        data.servers.archive(server["Server_ID"])
                        ui.saved("Archived " + server["Server_Name"], "box_server_edit")
            with st.popover("Add server", key="box_server_add", on_change="rerun"):
                server_form(packs)
        if server:
            online, pack, minecraft = st.columns(3)
            online.metric("Online", f"{server['Online']} of {server['Max_Players']}")
            pack.metric("Pack", ui.pack_name(server))
            minecraft.metric("Minecraft", server["MC_Version"])
            rows = data.servers.installed_mods(server["Server_ID"])
            ui.table(rows, "This pack has no mods.", f"mods_{server['Server_Name']}.csv", hide=["Mod_ID"])

    with st.expander("All servers"):
        ui.table(servers, "No servers yet.", hide=["Server_ID", "ModPack_ID"])
    archived = data.servers.all(archived=True)
    if archived:
        with st.expander("Archived"), ui.toolbar():
            row = ui.pick("Archived record", archived, "Server_ID", "Server_Name", "archived_servers")
            if st.button("Restore", key="restore_servers"):
                data.servers.restore(row["Server_ID"])
                ui.saved("Restored " + row["Server_Name"])


def server_form(packs, server=None):
    key = "new_server"
    if server:
        key = "server_" + str(server["Server_ID"])
    current = server or {"Server_Name": "", "IP_Address": "127.0.0.1",
                         "Max_Players": 20, "ModPack_ID": None}
    with st.form(key, border=False, clear_on_submit=server is None):
        name = st.text_input("Name", current["Server_Name"], 100)
        ip = st.text_input("IP address", current["IP_Address"], 45)
        limit = st.number_input("Player limit", min_value=1,
                                value=current["Max_Players"])
        pack = ui.pick("Pack", packs, "ModPack_ID", "Release", f"{key}_pack",
                       selected=current["ModPack_ID"])
        label = "Save" if server else "Add server"
        if st.form_submit_button(label, type="primary", disabled=pack is None):
            if server:
                data.servers.update(server["Server_ID"], name, ip, limit, pack["ModPack_ID"])
                ui.saved(f"Saved {name}", "box_server_edit")
            else:
                data.servers.add(name, ip, limit, pack["ModPack_ID"])
                ui.saved(f"Added {name}", "box_server_add")


# Packs tab

def show_packs():
    packs = data.packs.all()
    for pack in packs:
        pack["Release"] = ui.pack_name(pack)
    with st.container(border=True):
        with ui.toolbar():
            pack = ui.pick("Pack", packs, "ModPack_ID", "Release", "pack")
            if pack:
                with st.popover("Edit", key="box_pack_edit", on_change="rerun"):
                    release_form(packs, pack)
                    if st.button("Archive", key="archive_packs", type="tertiary"):
                        data.packs.archive(pack["ModPack_ID"])
                        ui.saved("Archived " + ui.pack_name(pack), "box_pack_edit")
            with st.popover("New release", key="box_pack_add", on_change="rerun"):
                release_form(packs, pack, new=True)
        if pack:
            contents = data.packs.mods(pack["ModPack_ID"])
            ui.table(contents, "This release has no mods.", hide=["Mod_ID"])
            with ui.toolbar():
                with st.popover("Add mod", key="box_pack_mod_add", type="primary", on_change="rerun"):
                    add_mod_form(pack, contents)
                if contents:
                    with st.popover("Change mod", key="box_pack_mod_change", on_change="rerun"):
                        change_mod(pack, contents)
    archived = data.packs.all(archived=True)
    for pack in archived:
        pack["Release"] = ui.pack_name(pack)
    if archived:
        with st.expander("Archived"), ui.toolbar():
            row = ui.pick("Archived record", archived, "ModPack_ID", "Release", "archived_packs")
            if st.button("Restore", key="restore_packs"):
                data.packs.restore(row["ModPack_ID"])
                ui.saved("Restored " + ui.pack_name(row))


def next_version(pack, packs):
    taken = []
    for release in packs:
        if release["Pack_Name"] == pack["Pack_Name"]:
            taken.append(release["Pack_Version"])

    # Increase the last number, like 1.0.9 to 1.0.10.
    version = pack["Pack_Version"]
    prefix = version.rstrip("0123456789")
    digits = version[len(prefix):]
    if not digits:
        return ""
    number = int(digits) + 1
    while f"{prefix}{number}" in taken:
        number += 1
    return f"{prefix}{number}"


def release_form(packs, pack, new=False):
    pack_id = pack["ModPack_ID"] if pack else None
    key = "edit_pack_" + str(pack_id)
    if new:
        key = "new_release_" + str(pack_id)
    current = pack or {"Pack_Name": "", "Pack_Version": "", "MC_Version": None}
    version = current["Pack_Version"]
    if new and pack:
        version = next_version(pack, packs)
    with st.form(key, border=False, clear_on_submit=new):
        name = st.text_input("Pack name", current["Pack_Name"], 100)
        version = st.text_input("Release", version, 50)
        minecraft = ui.pick_or_add("Minecraft version", [p["MC_Version"] for p in packs],
                                   f"{key}_mc", current["MC_Version"])
        if not new:
            if st.form_submit_button("Save", type="primary"):
                data.packs.update(pack_id, name, version, minecraft)
                ui.saved(f"Saved {name} {version}", "box_pack_edit")
            return
        source = ui.pick("Copy mods from", packs, "ModPack_ID", "Release",
                         f"{key}_copy", first="Start empty", selected=pack_id)
        if st.form_submit_button("Add release", type="primary"):
            data.packs.add(name, version, minecraft, source["ModPack_ID"] if source else None)
            ui.saved(f"Added {name} {version}", "box_pack_add")


def add_mod_form(pack, contents):
    pack_id = pack["ModPack_ID"]
    installed = []
    for mod in contents:
        installed.append(mod["Mod_ID"])
    available = []
    for mod in data.mods.all():
        if mod["Mod_ID"] not in installed:
            mod["Mod"] = ui.mod_name(mod)
            available.append(mod)
    if not available:
        st.write("Every mod is already in this pack.")
        return
    key = f"pack_mod_{pack_id}"
    with st.form(key, border=False, clear_on_submit=True):
        mod = ui.pick("Mod", available, "Mod_ID", "Mod", f"{key}_mod")
        version = st.text_input("Version", "1.0", 50)
        if st.form_submit_button("Add mod", type="primary"):
            data.packs.add_mod(pack_id, mod["Mod_ID"], version)
            ui.saved(f"Added {mod['Mod_Name']}", "box_pack_mod_add")


def change_mod(pack, contents):
    pack_id = pack["ModPack_ID"]
    for mod in contents:
        mod["Mod"] = ui.mod_name(mod)
    mod = ui.pick("Mod", contents, "Mod_ID", "Mod", f"pack_change_{pack_id}")
    mod_id = mod["Mod_ID"]
    key = f"pack_change_{pack_id}_{mod_id}"
    with st.form(key, border=False):
        version = st.text_input("Version", mod["Mod_Version"], 50)
        if st.form_submit_button("Save", type="primary"):
            data.packs.set_mod_version(pack_id, mod_id, version)
            ui.saved(f"Saved {mod['Mod_Name']} {version}", "box_pack_mod_change")
    if st.button("Remove from pack", key=f"{key}_remove", type="tertiary"):
        data.packs.remove_mod(pack_id, mod_id)
        ui.saved(f"Removed {mod['Mod_Name']}", "box_pack_mod_change")


# Mods tab

def show_mods():
    mods = data.mods.all()
    with st.container(border=True):
        ui.table(mods, "No mods yet.", hide=["Mod_ID"])
        for mod in mods:
            mod["Mod"] = ui.mod_name(mod)
        with ui.toolbar():
            with st.popover("Register mod", key="box_mod_add", type="primary", on_change="rerun"):
                mod_form(mods)
            if mods:
                with st.popover("Edit mod", key="box_mod_edit", on_change="rerun"):
                    mod = ui.pick("Mod", mods, "Mod_ID", "Mod", "mod_edit_pick")
                    mod_form(mods, mod)
                    if st.button("Archive", key="archive_mods", type="tertiary"):
                        data.mods.archive(mod["Mod_ID"])
                        ui.saved("Archived " + mod["Mod_Name"], "box_mod_edit")
    if mods:
        with st.container(border=True):
            mod = ui.pick("Servers running this mod", mods, "Mod_ID", "Mod", "mod_where")
            ui.table(data.servers.running_mod(mod["Mod_ID"]), "No active server runs this mod.")
    archived = data.mods.all(archived=True)
    for mod in archived:
        mod["Mod"] = ui.mod_name(mod)
    if archived:
        with st.expander("Archived"), ui.toolbar():
            row = ui.pick("Archived record", archived, "Mod_ID", "Mod", "archived_mods")
            if st.button("Restore", key="restore_mods"):
                data.mods.restore(row["Mod_ID"])
                ui.saved("Restored " + ui.mod_name(row))


def mod_form(mods, mod=None):
    key = "new_mod"
    if mod:
        key = "mod_" + str(mod["Mod_ID"])
    with st.form(key, border=False, clear_on_submit=mod is None):
        name = st.text_input("Mod name", mod["Mod_Name"] if mod else "", 100)
        author = ui.pick_or_add("Author", [m["Author"] for m in mods],
                                f"{key}_author", mod["Author"] if mod else None)
        if st.form_submit_button("Save" if mod else "Register mod", type="primary"):
            if mod:
                data.mods.update(mod["Mod_ID"], name, author)
                ui.saved(f"Saved {name}", "box_mod_edit")
            else:
                data.mods.add(name, author)
                ui.saved(f"Added {name}", "box_mod_add")


servers, packs, mods = st.tabs(["Servers", "Packs", "Mods"])
with servers:
    show_servers()
with packs:
    show_packs()
with mods:
    show_mods()
