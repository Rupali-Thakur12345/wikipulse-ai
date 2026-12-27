# WikiPulse AI
A data pipeline on Wikipedia's live event stream.

**Flow:** Wikimedia stream → Python → DuckDB → dbt → Gemini → Streamlit

## Features
- Batched loading with duplicates ignored by event ID
- Automatic reconnection when the stream drops
- dbt models with data quality tests
- Activity spike and hot page detection
- AI descriptions of hot pages

## Run it
1. `pip install -r requirements.txt`
2. `python stream.py` (stop with Ctrl+C)
3. `python -m dbt.cli.main build`
4. Put a Gemini API key in `key.txt`, then `python explain.py`
5. `python -m streamlit run dashboard.py`

## Result
Collected 45,000+ events. Pages about the 71st Arima Kinen horse race
ranked among those with the most human editors on race day.

![Dashboard](dashboard.png)
