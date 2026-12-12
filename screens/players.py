from datetime import date, datetime

import streamlit as st

import context as data
from screens import ui


# Visits tab

def show_visits():
    open_visits = data.sessions.open_visits()
    start, online = st.columns(2)
    with start, st.container(border=True, height="stretch"):
        st.subheader("Start a visit")
        start_visit(open_visits)
    with online, st.container(border=True, height="stretch"):
        st.subheader("Online now")
        if not open_visits:
            st.write("Nobody is online.")
        for visit in open_visits:
            online_row(visit)
    with st.container(border=True):
        st.subheader("Visit history")
        history()


def start_visit(open_visits):
    online_ids = []
    for visit in open_visits:
        online_ids.append(visit["Player_ID"])

    offline = []
    online = []
    for player in data.players.all():
        if player["Player_ID"] in online_ids:
            player["UserName"] += " (online)"
            online.append(player)
        else:
            offline.append(player)
    players = offline + online
    player = ui.pick("Player", players, "Player_ID", "UserName", "visit_player")
    server = ui.pick("Server", data.servers.all(), "Server_ID", "Server_Name", "visit_server")
    if st.button("Start visit", type="primary", disabled=not (player and server)):
        data.sessions.start(player["Player_ID"], server["Server_ID"])
        st.session_state.pop("visit_player", None)
        ui.saved(f"{player['UserName']} joined {server['Server_Name']}")


def online_row(visit):
    session_id, started = visit["Session_ID"], visit["Start_Time"]
    with st.container(horizontal=True, vertical_alignment="center", wrap=False):
        # st.text ignores Markdown, which usernames with underscores need.
        st.text(f"{visit['UserName']} on {visit['Server_Name']}, since {started:%b %d, %H:%M}",
                width="stretch")
        if st.button("End", key=f"end_{session_id}"):
            end_visit(visit)
        with st.popover("Left earlier", key=f"earlier_{session_id}"):
            day = st.date_input("Date", started, key=f"earlier_date_{session_id}")
            time = st.time_input("Time", started, step=60, key=f"earlier_time_{session_id}")
            if st.button("End at this time", key=f"earlier_go_{session_id}", type="primary"):
                left_at = datetime.combine(day, time)
                if left_at > datetime.now():
                    st.error("That time is in the future.")
                else:
                    # The picker drops seconds. Don't land before the join time.
                    if left_at == started.replace(second=0):
                        left_at = started
                    if left_at < started:
                        st.error("The player can't leave before joining.")
                    else:
                        end_visit(visit, left_at)


def end_visit(visit, left_at=None):
    data.sessions.end(visit["Session_ID"], left_at)
    ui.saved(f"Ended {visit['UserName']}'s visit")


def history():
    everyone = data.players.all() + data.players.all(archived=True)
    servers = data.servers.all() + data.servers.all(archived=True)
    with ui.toolbar():
        player = ui.pick("Player", everyone, "Player_ID", "UserName", "hist_player", first="All")
        server = ui.pick("Server", servers, "Server_ID", "Server_Name", "hist_server", first="All")
        with st.popover("Dates"):
            since = st.date_input("From", None, key="hist_from")
            until = st.date_input("To", None, key="hist_to")
    ui.filter_note(since, until)
    rows = data.sessions.history(player["Player_ID"] if player else None,
                                server["Server_ID"] if server else None, since, until)
    ui.table(rows, "No visits match.", "visits.csv")


# Players tab

def show_players():
    with st.container(border=True):
        with ui.toolbar():
            search = st.text_input("Find a player", key="player_search", placeholder="Username")
            with st.popover("Register player", key="box_player_add", type="primary", on_change="rerun"):
                player_form()
            players = data.players.all()
            if players:
                with st.popover("Edit player", key="box_player_edit", on_change="rerun"):
                    player = ui.pick("Player", players, "Player_ID", "UserName", "player_edit_pick")
                    player_form(player)
                    if st.button("Archive", key="archive_players", type="tertiary"):
                        data.players.archive(player["Player_ID"])
                        ui.saved("Archived " + player["UserName"], "box_player_edit")
        ui.table(data.players.all(search=search), "No players match.", hide=["Player_ID"])
    archived = data.players.all(archived=True)
    if archived:
        with st.expander("Archived"), ui.toolbar():
            row = ui.pick("Archived record", archived, "Player_ID", "UserName", "archived_players")
            if st.button("Restore", key="restore_players"):
                data.players.restore(row["Player_ID"])
                ui.saved("Restored " + row["UserName"])


def player_form(player=None):
    key = "new_player"
    if player:
        key = "player_" + str(player["Player_ID"])
    with st.form(key, border=False, clear_on_submit=player is None):
        username = st.text_input("Username", player["UserName"] if player else "", 50)
        joined = st.date_input("Joined", player["Join_Date"] if player else date.today())
        if st.form_submit_button("Save" if player else "Register player", type="primary"):
            if player:
                data.players.update(player["Player_ID"], username, joined)
                ui.saved(f"Saved {username}", "box_player_edit")
            else:
                data.players.add(username, joined)
                ui.saved(f"Added {username}", "box_player_add")


# Playtime tab

def show_playtime():
    rows = data.sessions.playtime()
    everyone, top = st.columns(2)
    with everyone, st.container(border=True, height="stretch"):
        st.subheader("Playtime by player", help="Minutes count completed visits only.")
        ui.table(rows, "No players yet.", "playtime.csv")
    with top, st.container(border=True, height="stretch"):
        st.subheader("Above-average playtime")
        ui.table(data.sessions.above_average(), "Nobody is above the average yet.")


visits, players, playtime = st.tabs(["Visits", "Players", "Playtime"])
with visits:
    show_visits()
with players:
    show_players()
with playtime:
    show_playtime()
