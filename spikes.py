import duckdb

con = duckdb.connect("wikipulse.duckdb")

print("Unusually busy minutes (human activity)")
con.sql("""
    WITH per_minute AS (
        SELECT date_trunc('minute', ts) AS minute, COUNT(*) AS events
        FROM events WHERE bot = false
        GROUP BY minute
    ),
    normal AS (SELECT median(events) AS typical FROM per_minute)
    SELECT minute, events, round(events / typical, 2) AS times_normal
    FROM per_minute, normal
    WHERE events > 1.5 * typical
    ORDER BY times_normal DESC
""").show()

print("Hot pages")
con.sql("""
    SELECT wiki, title, COUNT(*) AS edits,
           COUNT(DISTINCT username) AS editors
    FROM events
    WHERE bot = false AND type = 'edit'
    GROUP BY wiki, title
    HAVING COUNT(*) >= 5
    ORDER BY editors DESC, edits DESC
    LIMIT 10
""").show()

con.close()