import streamlit as st

from database import Database
from repositories import ServerRepository, ModPackRepository, ModRepository
from repositories import PlayerRepository, SessionRepository, CrashRepository


db = Database(st.secrets["mysql"])
servers = ServerRepository(db)
packs = ModPackRepository(db)
mods = ModRepository(db)
players = PlayerRepository(db)
sessions = SessionRepository(db)
crashes = CrashRepository(db)
