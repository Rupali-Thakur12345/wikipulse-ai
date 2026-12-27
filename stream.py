import json, time
import duckdb
import requests

URL = "https://stream.wikimedia.org/v2/stream/recentchange"
HEADERS = {"User-Agent": "WikiPulse/0.1 (your-email@example.com)"}

con = duckdb.connect("wikipulse.duckdb")
con.execute("""CREATE TABLE IF NOT EXISTS events (
    id VARCHAR PRIMARY KEY, ts TIMESTAMP, wiki VARCHAR, type VARCHAR,
    username VARCHAR, title VARCHAR, bot BOOLEAN)""")
INSERT = "INSERT OR IGNORE INTO events VALUES (?, to_timestamp(?), ?, ?, ?, ?, ?)"
batch, last_id, new_id = [], None, None

try:
    while True:
        try:
            headers = dict(HEADERS)
            if last_id:
                headers["Last-Event-ID"] = last_id   # resume where we stopped
            with requests.get(URL, headers=headers, stream=True, timeout=60) as r:
                r.raise_for_status()
                r.encoding = "utf-8"
                for line in r.iter_lines(decode_unicode=True):
                    if line.startswith("id: "):
                        new_id = line[4:]
                    if not line.startswith("data: "):
                        continue
                    e = json.loads(line[6:])
                    if e["meta"]["domain"] != "canary":
                        batch.append((e["meta"]["id"], e["timestamp"], e["wiki"],
                                      e["type"], e["user"], e["title"], e["bot"]))
                    last_id = new_id
                    if len(batch) >= 100:
                        con.executemany(INSERT, batch)
                        batch.clear()
                        print("Total stored:", con.execute("SELECT COUNT(*) FROM events").fetchone()[0])
        except (requests.exceptions.RequestException, json.JSONDecodeError) as err:
            print("Connection problem:", err)
        print("Reconnecting in 5 seconds...")
        time.sleep(5)
except KeyboardInterrupt:
    print("Stopped.")
except RuntimeError as err:
    if "interrupted" not in str(err).lower():
        raise
    print("Stopped.")
finally:
    if batch:
        con.executemany(INSERT, batch)
    con.close()

