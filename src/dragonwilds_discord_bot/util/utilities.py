from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# print provided string w/ timestamp decoration
def log_str(str):
    print(f'[{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}] {str}')

# format UTC datetime object as prettified EST string
def format_datetime_obj_utc(datetime_obj):
    return datetime_obj.astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M:%S")

# parse Dragonwilds log timestamp as UTC datetime object
def parse_dragonwilds_log_timestamp(timestamp):
    return datetime.strptime(timestamp, "%Y.%m.%d-%H.%M.%S:%f").replace(tzinfo=timezone.utc)
