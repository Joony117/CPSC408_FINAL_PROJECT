-- Views used by the app. Load this after data-dump.sql.
-- They only read from the seven tables, so it is safe to run again.

-- Every mod on every server, through the server's current pack (4 tables).
CREATE OR REPLACE VIEW vw_server_mods AS
SELECT s.Server_ID, s.Server_Name, s.Is_Deleted AS Server_Archived,
       p.ModPack_ID, p.Pack_Name, p.Pack_Version, p.MC_Version,
       m.Mod_ID, m.Mod_Name, m.Author, pm.Mod_Version
FROM Server s
JOIN ModPack p      ON p.ModPack_ID = s.ModPack_ID
JOIN ModPack_Mod pm ON pm.ModPack_ID = p.ModPack_ID
JOIN `Mod` m        ON m.Mod_ID = pm.Mod_ID;

-- Visits with names (3 tables). Minutes is NULL while a visit is open.
CREATE OR REPLACE VIEW vw_visits AS
SELECT ps.Session_ID, ps.Player_ID, pl.UserName, ps.Server_ID, s.Server_Name,
       ps.Start_Time, ps.End_Time,
       TIMESTAMPDIFF(MINUTE, ps.Start_Time, ps.End_Time) AS Minutes
FROM Play_Session ps
JOIN Player pl ON pl.Player_ID = ps.Player_ID
JOIN Server s  ON s.Server_ID = ps.Server_ID;

-- Crashes with names (3 tables). LEFT JOIN keeps crashes with no known cause.
CREATE OR REPLACE VIEW vw_crash_log AS
SELECT c.Crash_ID, c.Crash_Time, c.Server_ID, s.Server_Name,
       c.Mod_ID, COALESCE(m.Mod_Name, 'Unknown') AS Suspected_Mod, c.Description
FROM Crash_Report c
JOIN Server s     ON s.Server_ID = c.Server_ID
LEFT JOIN `Mod` m ON m.Mod_ID = c.Mod_ID;
