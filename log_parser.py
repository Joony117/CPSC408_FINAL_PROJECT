import gzip
from datetime import datetime, timedelta


def read_log(name, data):
    if name.endswith(".gz"):
        data = gzip.decompress(data)
    return data.decode("utf-8", errors="replace")


def date_from_name(name):
    # Old logs start with a date. latest.log doesn't.
    if len(name) < 10 or name[4] != "-" or name[7] != "-":
        return None
    if name[:4].isdigit() and name[5:7].isdigit() and name[8:10].isdigit():
        return datetime.strptime(name[:10], "%Y-%m-%d").date()
    return None

# <AI DISCLOSURE> claude helped me with the formatting and debugging of the log parsing below
def find_visits(text, day):
    visits = []
    joined = {}
    skipped = 0
    previous = None

    for line in text.splitlines():
        header, separator, message = line.partition("]: ")
        if not separator or "] [" not in header:
            continue

        message = message.removeprefix("[System] [CHAT] ").strip()
        switching_servers = message.startswith("Connecting to ")
        if not switching_servers:
            # Ignore chat like "<Bob> Steve left the game".
            words = message.split()
            if len(words) != 4 or words[2:] != ["the", "game"]:
                continue
            player = words[0]
            action = words[1]
            if action not in ["joined", "left"]:
                continue
            if not 3 <= len(player) <= 16:
                continue
            # Usernames can have letters, numbers and underscores.
            if not player.replace("_", "a").isalnum():
                continue

        # Client logs can include a date and milliseconds.
        timestamp = header.split("]")[0].strip("[")
        timestamp = timestamp.split(".")[0]
        if len(timestamp) == 18 and timestamp[9] == " ":
            when = datetime.strptime(timestamp, "%d%b%Y %H:%M:%S")
            day = when.date()
        elif len(timestamp) == 8 and timestamp.count(":") == 2:
            time = datetime.strptime(timestamp, "%H:%M:%S").time()
            if previous and time < previous:
                day += timedelta(days=1)  # past midnight
            when = datetime.combine(day, time)
        else:
            continue
        previous = when.time()

        if switching_servers:
            skipped += len(joined)
            joined.clear()
            continue

        if action == "joined":
            if player in joined:
                skipped += 1
            joined[player] = when
        elif player in joined:
            visits.append({"UserName": player, "Start_Time": joined[player], "End_Time": when})
            del joined[player]
        else:
            skipped += 1

    return visits, skipped + len(joined)
