with youtube_data as (
    select * 
    from raw."youtube_data_{{ var('yt_date') }}"
)

select
    "videoId" as "Video ID",
    "title" as "Title",
    "publishedAt" as "Update Date",
    "duration" as "Duration",
    {% if target.name == 'prod' %}
        case when strpos("duration", 'M') > 0 then 'Long' else 'Short' end as "Video Type",
    {% endif %}
    "viewCount" as "Video_Views",
    "likeCount" as "Likes_Count",
    "commentCount" as "Comments_Count",
    LOCALTIMESTAMP as "Local Creation Date"
from youtube_data
