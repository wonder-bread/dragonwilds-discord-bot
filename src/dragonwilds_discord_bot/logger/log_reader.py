import asyncio
from datetime import datetime, timezone
from file_read_backwards import FileReadBackwards
import os
import re
import time
from dragonwilds_discord_bot.util.utilities import format_datetime_obj_utc, log_str, parse_dragonwilds_log_timestamp

# thanks google AI
join_code_pattern = re.compile(r'^\[([^\]]+)\].*?Setting \["JoinCode"\] written with key\[[^\]]+\] value\[([^\]]+)\]')

class LogReader:
    latest_live_code: str
    latest_live_code_timestamp: str
    dragonwilds_log_filepath: str
    file_scan_wait_seconds: int

    def __init__(self, dragonwilds_log_filepath, file_scan_wait_seconds):
        self.latest_live_code = ''
        # arbitrarily instantiate with RuneScape's original release date
        self.latest_live_code_timestamp = datetime(2001, 1, 4, tzinfo=timezone.utc)
        self.dragonwilds_log_filepath = dragonwilds_log_filepath
        self.file_scan_wait_seconds = file_scan_wait_seconds

    def bundle_live_code_content(self):
        return f'Latest live code: [{self.latest_live_code}] | (updated {format_datetime_obj_utc(self.latest_live_code_timestamp)})'

    async def check_update_live_code(self, line, discord_client):
        match = join_code_pattern.search(line)
        if match:
            matched_timestamp = parse_dragonwilds_log_timestamp(match.group(1))
            matched_join_code = match.group(2)
            if matched_timestamp > self.latest_live_code_timestamp:
                # more recent timestamp found - update with new join code
                self.latest_live_code_timestamp = matched_timestamp
                self.latest_live_code = matched_join_code
                log_str(self.bundle_live_code_content())
                await discord_client.issue_invitation_code_update(self.latest_live_code, self.latest_live_code_timestamp)
            else:
                log_str(f'The latest join code timestamp ([{matched_join_code}] - {format_datetime_obj_utc(matched_timestamp)}) is not more recent than the stored timestamp - no further action will be taken.')
            return True
        else:
            return False
    
    async def scan_and_tail(self, discord_client):
        while True:
            try:
                with FileReadBackwards(self.dragonwilds_log_filepath, encoding="utf-8") as frb:
                    for line in frb:
                        if await self.check_update_live_code(line, discord_client):
                            break

            except FileNotFoundError as e:
                log_str(f'Dragonwilds logfile not found at \'{self.dragonwilds_log_filepath}\' - it may have just rotated')
                log_str('Retrying on next pass...')

            await asyncio.sleep(self.file_scan_wait_seconds)
