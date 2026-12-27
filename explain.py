import duckdb
from google import genai

con = duckdb.connect("wikipulse.duckdb")
rows = con.execute("""
    SELECT wiki, title, COUNT(*) AS edits, COUNT(DISTINCT username) AS editors
    FROM events WHERE NOT bot AND type = 'edit'
    GROUP BY wiki, title HAVING COUNT(*) >= 5
    ORDER BY editors DESC, edits DESC LIMIT 5
""").fetchall()
con.close()

prompt = ("For each Wikipedia page below (wiki, title, edits, editors), say in one "
          "English sentence what the title refers to and how active it was. "
          "Say 'unknown' if unsure. Do not guess why it was edited.\n")
prompt += "\n".join(str(r) for r in rows)

with open("key.txt") as f:
    client = genai.Client(api_key=f.read().strip())
reply = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
print(reply.text)
with open("summary.txt", "w", encoding="utf-8") as f:
    f.write(reply.text)