select id as event_id, ts as event_time, wiki, type as event_type,
       username, title, bot as is_bot
from {{ source('raw', 'events') }}