from database import AppError


def required(value, label):
    value = (value or "").strip()
    if not value:
        raise AppError(f"{label} can't be blank.")
    return value


class ServerRepository:
    def __init__(self, db):
        self.db = db

    def all(self, archived=False):
        # The subquery counts who is online right now.
        return self.db.query(
            """SELECT s.Server_ID, s.Server_Name, s.IP_Address, s.Max_Players,
                      s.ModPack_ID, p.Pack_Name, p.Pack_Version, p.MC_Version,
                      (SELECT COUNT(*) FROM Play_Session ps
                       WHERE ps.Server_ID = s.Server_ID
                         AND ps.End_Time IS NULL) AS Online
               FROM Server s
               INNER JOIN ModPack p ON p.ModPack_ID = s.ModPack_ID
               WHERE s.Is_Deleted = %s
               ORDER BY s.Server_Name""",
            (archived,),
        )

    def installed_mods(self, server_id):
        return self.db.query(
            """SELECT Mod_ID, Mod_Name, Mod_Version, Author FROM vw_server_mods
               WHERE Server_ID = %s ORDER BY Mod_Name""",
            (server_id,),
        )

    def running_mod(self, mod_id):
        return self.db.query(
            """SELECT Server_Name, Pack_Name, Pack_Version, Mod_Version
               FROM vw_server_mods
               WHERE Mod_ID = %s AND Server_Archived = 0 ORDER BY Server_Name""",
            (mod_id,),
        )

    def add(self, name, ip, max_players, pack_id):
        self.db.execute(
            """INSERT INTO Server (Server_Name, IP_Address, Max_Players, ModPack_ID)
               VALUES (%s, %s, %s, %s)""",
            (required(name, "Server name"), required(ip, "IP address"), max_players, pack_id),
        )

    def update(self, server_id, name, ip, max_players, pack_id):
        self.db.execute(
            """UPDATE Server SET Server_Name = %s, IP_Address = %s,
                      Max_Players = %s, ModPack_ID = %s
               WHERE Server_ID = %s""",
            (required(name, "Server name"), required(ip, "IP address"),
             max_players, pack_id, server_id),
        )

    def archive(self, server_id):
        with self.db.transaction() as cursor:
            cursor.execute(
                """UPDATE Play_Session SET End_Time = NOW()
                   WHERE Server_ID = %s AND End_Time IS NULL""",
                (server_id,),
            )
            cursor.execute("UPDATE Server SET Is_Deleted = 1 WHERE Server_ID = %s", (server_id,))

    def restore(self, server_id):
        with self.db.transaction() as cursor:
            cursor.execute(
                """SELECT p.Is_Deleted FROM Server s
                   INNER JOIN ModPack p ON p.ModPack_ID = s.ModPack_ID
                   WHERE s.Server_ID = %s""",
                (server_id,),
            )
            if cursor.fetchone()["Is_Deleted"]:
                raise AppError("This server's pack is archived. Restore the pack first.")
            cursor.execute("UPDATE Server SET Is_Deleted = 0 WHERE Server_ID = %s", (server_id,))


class ModRepository:
    def __init__(self, db):
        self.db = db

    def all(self, archived=False):
        return self.db.query(
            """SELECT Mod_ID, Mod_Name, Author FROM `Mod`
               WHERE Is_Deleted = %s ORDER BY Mod_Name""",
            (archived,),
        )

    def check_mod(self, name, author, mod_id=None):
        rows = self.db.query("SELECT Mod_ID FROM `Mod` WHERE Mod_Name = %s AND Author = %s",
                             (name.strip(), (author or "").strip()))
        if rows and rows[0]["Mod_ID"] != mod_id:
            raise AppError("That mod already exists. Check archived mods too.")

    def add(self, name, author):
        self.check_mod(name, author)
        self.db.execute(
            "INSERT INTO `Mod` (Mod_Name, Author) VALUES (%s, %s)",
            (required(name, "Mod name"), required(author, "Author")),
        )

    def update(self, mod_id, name, author):
        self.check_mod(name, author, mod_id)
        self.db.execute(
            "UPDATE `Mod` SET Mod_Name = %s, Author = %s WHERE Mod_ID = %s",
            (required(name, "Mod name"), required(author, "Author"), mod_id),
        )

    def archive(self, mod_id):
        with self.db.transaction() as cursor:
            cursor.execute(
                """SELECT COUNT(*) AS in_use FROM vw_server_mods
                   WHERE Mod_ID = %s AND Server_Archived = 0""",
                (mod_id,),
            )
            if cursor.fetchone()["in_use"]:
                raise AppError("An active server runs this mod. Remove it from that pack first.")
            cursor.execute("UPDATE `Mod` SET Is_Deleted = 1 WHERE Mod_ID = %s", (mod_id,))

    def restore(self, mod_id):
        self.db.execute("UPDATE `Mod` SET Is_Deleted = 0 WHERE Mod_ID = %s", (mod_id,))


class ModPackRepository:
    def __init__(self, db):
        self.db = db

    def all(self, archived=False):
        return self.db.query(
            """SELECT ModPack_ID, Pack_Name, Pack_Version, MC_Version FROM ModPack
               WHERE Is_Deleted = %s ORDER BY Pack_Name, Pack_Version""",
            (archived,),
        )

    def mods(self, pack_id):
        return self.db.query(
            """SELECT m.Mod_ID, m.Mod_Name, pm.Mod_Version, m.Author
               FROM ModPack_Mod pm INNER JOIN `Mod` m ON m.Mod_ID = pm.Mod_ID
               WHERE pm.ModPack_ID = %s ORDER BY m.Mod_Name""",
            (pack_id,),
        )

    def check_release(self, name, version, pack_id=None):
        rows = self.db.query("SELECT ModPack_ID FROM ModPack WHERE Pack_Name = %s AND Pack_Version = %s",
                             (name.strip(), version.strip()))
        if rows and rows[0]["ModPack_ID"] != pack_id:
            raise AppError("That release already exists. Check archived packs too.")

    def add(self, name, version, mc_version, copy_from=None):
        self.check_release(name, version)
        with self.db.transaction() as cursor:
            cursor.execute(
                """INSERT INTO ModPack (Pack_Name, Pack_Version, MC_Version)
                   VALUES (%s, %s, %s)""",
                (required(name, "Pack name"), required(version, "Pack version"),
                 required(mc_version, "Minecraft version")),
            )
            if copy_from:
                cursor.execute(
                    """INSERT INTO ModPack_Mod (ModPack_ID, Mod_ID, Mod_Version)
                       SELECT %s, pm.Mod_ID, pm.Mod_Version
                       FROM ModPack_Mod pm INNER JOIN `Mod` m ON m.Mod_ID = pm.Mod_ID
                       WHERE pm.ModPack_ID = %s AND m.Is_Deleted = 0""",
                    (cursor.lastrowid, copy_from),
                )

    def update(self, pack_id, name, version, mc_version):
        self.check_release(name, version, pack_id)
        self.db.execute(
            """UPDATE ModPack SET Pack_Name = %s, Pack_Version = %s, MC_Version = %s
               WHERE ModPack_ID = %s""",
            (required(name, "Pack name"), required(version, "Pack version"),
             required(mc_version, "Minecraft version"), pack_id),
        )

    def archive(self, pack_id):
        with self.db.transaction() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS in_use FROM Server WHERE ModPack_ID = %s AND Is_Deleted = 0",
                (pack_id,),
            )
            if cursor.fetchone()["in_use"]:
                raise AppError("An active server uses this pack. Move the server first.")
            cursor.execute("UPDATE ModPack SET Is_Deleted = 1 WHERE ModPack_ID = %s", (pack_id,))

    def add_mod(self, pack_id, mod_id, version):
        self.db.execute(
            "INSERT INTO ModPack_Mod (ModPack_ID, Mod_ID, Mod_Version) VALUES (%s, %s, %s)",
            (pack_id, mod_id, required(version, "Mod version")),
        )

    def set_mod_version(self, pack_id, mod_id, version):
        self.db.execute(
            "UPDATE ModPack_Mod SET Mod_Version = %s WHERE ModPack_ID = %s AND Mod_ID = %s",
            (required(version, "Mod version"), pack_id, mod_id),
        )

    def remove_mod(self, pack_id, mod_id):
        self.db.execute(
            "DELETE FROM ModPack_Mod WHERE ModPack_ID = %s AND Mod_ID = %s",
            (pack_id, mod_id),
        )

    def restore(self, pack_id):
        self.db.execute("UPDATE ModPack SET Is_Deleted = 0 WHERE ModPack_ID = %s", (pack_id,))


class PlayerRepository:
    def __init__(self, db):
        self.db = db

    def all(self, archived=False, search=""):
        return self.db.query(
            """SELECT Player_ID, UserName, Join_Date FROM Player
               WHERE Is_Deleted = %s AND UserName LIKE %s
               ORDER BY UserName""",
            (archived, "%" + search.strip() + "%"),
        )

    def check_username(self, username, player_id=None):
        rows = self.db.query("SELECT Player_ID FROM Player WHERE UserName = %s", (username.strip(),))
        if rows and rows[0]["Player_ID"] != player_id:
            raise AppError("That username is taken. Check archived players too.")

    def add(self, username, join_date):
        self.check_username(username)
        self.db.execute(
            "INSERT INTO Player (UserName, Join_Date) VALUES (%s, %s)",
            (required(username, "Username"), join_date),
        )

    def update(self, player_id, username, join_date):
        self.check_username(username, player_id)
        self.db.execute(
            "UPDATE Player SET UserName = %s, Join_Date = %s WHERE Player_ID = %s",
            (required(username, "Username"), join_date, player_id),
        )

    def archive(self, player_id):
        with self.db.transaction() as cursor:
            cursor.execute(
                """UPDATE Play_Session SET End_Time = NOW()
                   WHERE Player_ID = %s AND End_Time IS NULL""",
                (player_id,),
            )
            cursor.execute("UPDATE Player SET Is_Deleted = 1 WHERE Player_ID = %s", (player_id,))

    def restore(self, player_id):
        self.db.execute("UPDATE Player SET Is_Deleted = 0 WHERE Player_ID = %s", (player_id,))


class SessionRepository:
    def __init__(self, db):
        self.db = db

    def open_visits(self):
        return self.db.query(
            "SELECT * FROM vw_visits WHERE End_Time IS NULL ORDER BY Start_Time"
        )

    def history(self, player_id=None, server_id=None, start=None, end=None):
        # Start with all visits so each filter can just add AND.
        sql = """SELECT UserName, Server_Name, Start_Time, End_Time, Minutes
                 FROM vw_visits WHERE 1 = 1"""
        values = []
        if player_id:
            sql += " AND Player_ID = %s"
            values.append(player_id)
        if server_id:
            sql += " AND Server_ID = %s"
            values.append(server_id)
        if start:
            sql += " AND Start_Time >= %s"
            values.append(start)
        if end:
            sql += " AND Start_Time < DATE_ADD(%s, INTERVAL 1 DAY)"
            values.append(end)
        return self.db.query(sql + " ORDER BY Start_Time DESC", values)
    # <AI DISCLOSURE> claude helped me brainstorm and refine this part of the code
    def start(self, player_id, server_id):
        with self.db.transaction() as cursor:
            cursor.execute(
                "SELECT Is_Deleted FROM Player WHERE Player_ID = %s FOR UPDATE", (player_id,)
            )
            player = cursor.fetchone()
            cursor.execute(
                "SELECT Max_Players, Is_Deleted FROM Server WHERE Server_ID = %s FOR UPDATE",
                (server_id,),
            )
            server = cursor.fetchone()
            if player["Is_Deleted"] or server["Is_Deleted"]:
                raise AppError("That player or server has been archived.")
            max_players = server["Max_Players"]

            cursor.execute(
                """SELECT
                       (SELECT COUNT(*) FROM Play_Session
                        WHERE Player_ID = %s AND End_Time IS NULL) AS mine,
                       (SELECT COUNT(*) FROM Play_Session
                        WHERE Server_ID = %s AND End_Time IS NULL) AS online""",
                (player_id, server_id)
            )
            counts = cursor.fetchone()

            # Check the rules
            if counts["mine"]:
                raise AppError("Already online")
            if counts["online"] >= max_players:
                raise AppError("Server is full")

            # Save the visit
            cursor.execute(
                """INSERT INTO Play_Session (Player_ID, Server_ID, Start_Time)
                   VALUES (%s, %s, NOW())""",
                (player_id, server_id),
            )
    # </AI DISCLOSURE> END
    def end(self, session_id, end_time=None):
        changed = self.db.execute(
            """UPDATE Play_Session SET End_Time = COALESCE(%s, NOW())
               WHERE Session_ID = %s AND End_Time IS NULL""",
            (end_time, session_id),
        )
        if not changed:
            raise AppError("That visit was already closed.")

    def import_visits(self, server_id, visits):
        added = 0
        with self.db.transaction() as cursor:
            # Lock the server row so two imports at once can't add duplicates.
            cursor.execute(
                "SELECT Server_ID FROM Server WHERE Server_ID = %s FOR UPDATE", (server_id,)
            )
            cursor.fetchone()
            for visit in visits:
                cursor.execute(
                    "SELECT Player_ID FROM Player WHERE UserName = %s", (visit["UserName"],)
                )
                player = cursor.fetchone()
                if player:
                    player_id = player["Player_ID"]
                else:
                    cursor.execute(
                        "INSERT INTO Player (UserName, Join_Date) VALUES (%s, %s)",
                        (visit["UserName"], visit["Start_Time"].date()),
                    )
                    player_id = cursor.lastrowid
                start = visit["Start_Time"]
                cursor.execute(
                    """SELECT COUNT(*) AS matches FROM Play_Session
                       WHERE Player_ID = %s AND Server_ID = %s AND Start_Time = %s""",
                    (player_id, server_id, start)
                )
                if cursor.fetchone()["matches"] == 0:
                    cursor.execute(
                        """INSERT INTO Play_Session (Player_ID, Server_ID, Start_Time, End_Time)
                           VALUES (%s, %s, %s, %s)""",
                        (player_id, server_id, start, visit["End_Time"])
                    )
                    added += 1
        return added

    def playtime(self):
        return self.db.query(
            """SELECT p.UserName, COUNT(v.Session_ID) AS Visits,
                      IFNULL(SUM(v.Minutes), 0) AS Minutes
               FROM Player p LEFT JOIN vw_visits v ON v.Player_ID = p.Player_ID
               WHERE p.Is_Deleted = 0
               GROUP BY p.Player_ID, p.UserName
               ORDER BY Minutes DESC, p.UserName"""
        )

    def above_average(self):
        return self.db.query(
            """SELECT UserName, SUM(Minutes) AS Minutes
               FROM vw_visits WHERE Minutes IS NOT NULL
               GROUP BY Player_ID, UserName
               HAVING SUM(Minutes) > (
                   SELECT AVG(total) FROM (
                       SELECT SUM(Minutes) AS total FROM vw_visits
                       WHERE Minutes IS NOT NULL GROUP BY Player_ID
                   ) AS totals)
               ORDER BY Minutes DESC"""
        )


class CrashRepository:
    def __init__(self, db):
        self.db = db

    def log(self, server_id=None, mod_id=None, start=None, end=None, text=None):
        sql = "SELECT * FROM vw_crash_log WHERE 1 = 1"
        values = []
        if server_id:
            sql += " AND Server_ID = %s"
            values.append(server_id)
        if mod_id == "unknown":
            sql += " AND Mod_ID IS NULL"
        elif mod_id:
            sql += " AND Mod_ID = %s"
            values.append(mod_id)
        if start:
            sql += " AND Crash_Time >= %s"
            values.append(start)
        if end:
            sql += " AND Crash_Time < DATE_ADD(%s, INTERVAL 1 DAY)"
            values.append(end)
        if text:
            sql += " AND Description LIKE %s"
            values.append("%" + text + "%")
        return self.db.query(sql + " ORDER BY Crash_Time DESC", values)

    def add(self, server_id, crash_time, description, mod_id):
        with self.db.transaction() as cursor:
            self.check_suspect(cursor, server_id, mod_id)
            cursor.execute(
                """INSERT INTO Crash_Report (Server_ID, Crash_Time, Description, Mod_ID)
                   VALUES (%s, %s, %s, %s)""",
                (server_id, crash_time, required(description, "Description"), mod_id),
            )

    def update(self, crash, description, mod_id):
        with self.db.transaction() as cursor:
            # Keeping the old suspect is fine even if it has since left the pack.
            if mod_id != crash["Mod_ID"]:
                self.check_suspect(cursor, crash["Server_ID"], mod_id)
            cursor.execute(
                "UPDATE Crash_Report SET Description = %s, Mod_ID = %s WHERE Crash_ID = %s",
                (required(description, "Description"), mod_id, crash["Crash_ID"]),
            )

    def check_suspect(self, cursor, server_id, mod_id):
        if mod_id is None:
            return
        cursor.execute(
            "SELECT COUNT(*) AS found FROM vw_server_mods WHERE Server_ID = %s AND Mod_ID = %s",
            (server_id, mod_id),
        )
        if not cursor.fetchone()["found"]:
            raise AppError("That mod isn't in the server's current pack.")

    def by_mod(self):
        return self.db.query(
            """SELECT m.Mod_Name, COUNT(*) AS Reports
               FROM Crash_Report c INNER JOIN `Mod` m ON m.Mod_ID = c.Mod_ID
               GROUP BY m.Mod_ID, m.Mod_Name ORDER BY Reports DESC, m.Mod_Name"""
        )

    def by_server(self):
        return self.db.query(
            """SELECT s.Server_Name, COUNT(c.Crash_ID) AS Reports,
                      MAX(c.Crash_Time) AS Latest
               FROM Server s LEFT JOIN Crash_Report c ON c.Server_ID = s.Server_ID
               GROUP BY s.Server_ID, s.Server_Name ORDER BY Reports DESC, s.Server_Name"""
        )
