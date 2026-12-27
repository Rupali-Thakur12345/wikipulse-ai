import duckdb
import streamlit as st

con = duckdb.connect("wikipulse.duckdb", read_only=True)
total = con.execute("SELECT COUNT(*) FROM events").fetchone()[0]
minutes = con.execute("""
    SELECT * FROM events_per_minute
    WHERE minute >= (SELECT MAX(minute) - INTERVAL 2 HOUR FROM events_per_minute)
    ORDER BY minute
""").df()
pages = con.execute("""
    SELECT wiki, title, COUNT(*) AS edits, COUNT(DISTINCT username) AS editors
    FROM events WHERE NOT bot AND type = 'edit'
    GROUP BY wiki, title HAVING COUNT(*) >= 5
    ORDER BY editors DESC, edits DESC LIMIT 10
""").df()
con.close()

st.title("WikiPulse AI")
st.metric("Events collected", f"{total:,}")
st.subheader("Activity per minute")
st.line_chart(minutes, x="minute", y=["events", "human_events"])
st.subheader("Hot pages")
st.dataframe(pages, hide_index=True)
st.subheader("AI summary")
try:
    with open("summary.txt", encoding="utf-8") as f:
        st.markdown(f.read())
except FileNotFoundError:
    st.info("Run explain.py first.")