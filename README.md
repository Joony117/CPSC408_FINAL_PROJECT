# Minecraft server tracker

Jun Yi · CPSC 408-02

Use the sample data to track servers, visits and crashes. You do not need Minecraft.

## Set up once

Install Python 3.14 and MySQL Server 8.0 or later. Start MySQL. Make sure `mysql` is on your PATH.

Open **Windows Command Prompt** in `06_app`. PowerShell cannot run the `<` commands.

**1. Load the sample data and views.**

Use a new database. The dump replaces tables with the same names. Enter your MySQL password at each prompt.

```cmd
mysql -u root -p -e "CREATE DATABASE minecraft_server_management CHARACTER SET utf8mb4;"
mysql -u root -p minecraft_server_management < sql/data-dump.sql
mysql -u root -p minecraft_server_management < sql/views.sql
```

**2. Install the packages in [requirements.txt](requirements.txt).** These are `streamlit==1.68.0`, `pandas==3.1.2` and `mysql-connector-python==26.10.0`.

```cmd
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**3. Set the MySQL login.**

```cmd
if not exist .streamlit\secrets.toml copy .streamlit\secrets.toml.example .streamlit\secrets.toml
notepad .streamlit\secrets.toml
```

Replace `your-password-here` with your MySQL password. Keep the quotes. Use the same MySQL account as in step 1.

## Run the app from `06_app`

```cmd
.venv\Scripts\python -m streamlit run app.py
```

Open the **Local URL** in the terminal, usually [localhost:8501](http://localhost:8501). Press **Ctrl+C** to stop the app.

**macOS or Linux** — Use `python3` and `.venv/bin/python` in Terminal. For step 3, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`. Edit the copy.

## Test a visit

1. Select **Players** in the top menu. Select **Visits** in the second row.
2. Select **BirchFox** and **Meadow**. Click **Start visit**.
3. Select **BirchFox (online)** from the list. Click **Start visit** again.
4. Check for **Already online**. Under **Online now**, click **End** next to **BirchFox**.

## Menu guide

Use the drop-down lists to select records. Click the button inside the form to save. Click outside to close it.

| Menu | Action |
| --- | --- |
| **Players → Players** | Click **Register player**. Use a unique name such as `Test_User1`. The form allows up to 50 characters. For log import, use 3–16 letters, digits or underscores. Omit spaces. |
| **Players → Visits** | Use **Dates** to filter the history. Click **Download CSV** below the results. **Playtime** counts completed minutes. |
| **Servers → Servers** | Select a server to see its mods. Expand **All servers** to see IP addresses. |
| **Servers → Packs** | **New release** copies mods by default. Select **Start empty** to skip the copy. Register new mods under **Mods** first. |
| **Crashes → Crash log** | Click **Record crash**. Select a server first. Select an installed mod or **Unknown**. See **Reports** for totals. |
| **Import** | Upload [sample-logs/2026-12-05-1.log](sample-logs/2026-12-05-1.log). Select **Foundry**. Click **Import visits**. Expect three visits and one skipped entry. Repeat on the same server. Expect zero new visits. |

**Archive** hides a record. Archived usernames stay reserved. Expand **Archived** and click **Restore** to use one again.

<details>
<summary>Other Python packages in the project environment</summary>

The project environment uses pip 26.0.1. pip installs these dependencies automatically. Versions can vary.

`altair 6.3.0`, `anyio 4.16.0`, `attrs 26.1.0`, `certifi 2026.11.20`, `charset-normalizer 3.5.3`, `click 8.5.1`, `h11 0.16.0`, `idna 3.21`, `itsdangerous 2.2.0`, `Jinja2 3.1.6`, `jsonschema 4.26.0`, `jsonschema-specifications 2025.9.1`, `MarkupSafe 3.0.4`, `narwhals 2.30.0`, `numpy 2.5.5`, `packaging 26.4`, `pillow 13.0.0`, `protobuf 7.36.2`, `pyarrow 26.0.1`, `pydeck 0.9.3`, `python-dateutil 4.0.0`, `python-multipart 0.0.34`, `referencing 0.37.0`, `requests 2.34.2`, `rpds-py 2026.9.1`, `starlette 1.10.0`, `typing_extensions 4.16.0`, `tzdata 2026.6`, `urllib3 2.8.0`, `uvicorn 0.55.0`, `watchdog 7.1.1`, `websockets 17.4`.

<AI DISCLOSURE> 
claude was used heavily on the following parts of code:
database.py - line 13~19
repositories.py - line 285~322
log_parser.py - line 20


also used for learning how to use streamlit, since i had no experience with front end work. 
</AI DISCLOSURE> 


</details>
