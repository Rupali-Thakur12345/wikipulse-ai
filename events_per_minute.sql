{{ config(materialized='table') }}

select date_trunc('minute', event_time) as minute,
       count(*) as events,
       count(*) filter (where not is_bot) as human_events
from {{ ref('stg_events') }}
group by 1