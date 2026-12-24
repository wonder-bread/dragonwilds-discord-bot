import asyncio
from datetime import datetime
from file_read_backwards import FileReadBackwards
import os
import re
import time

# thanks google AI
join_code_pattern = re.compile(r'^\[([^\]]+)\].*?Setting \["JoinCode"\] written with key\[[^\]]+\] value\[([^\]]+)\]')

class LogReader:
    latest_live_code: str
    latest_live_code_timestamp: str
    dragonwilds_log_path: str

    def __init__(self, dragonwilds_log_filepath):
        self.latest_live_code = ''
        self.latest_live_code_timestamp = datetime.now()
        self.dragonwilds_log_path = dragonwilds_log_filepath

    def bundle_live_code_content(self):
        return f'Latest live code: [{self.latest_live_code}] | (updated {self.latest_live_code_timestamp.strftime("%Y-%m-%d %H:%M:%S")})'

    async def check_update_live_code(self, line, discord_client):
        match = join_code_pattern.search(line)
        if match:
            self.latest_live_code_timestamp = datetime.strptime(match.group(1), "%Y.%m.%d-%H.%M.%S:%f")
            self.latest_live_code = match.group(2)
            print(self.bundle_live_code_content())
            await discord_client.issue_invitation_code_update(self.latest_live_code, self.latest_live_code_timestamp)
            return True
        else:
            return False
    
    async def scan_and_tail(self, discord_client):
        with open(self.dragonwilds_log_path, "r", encoding="utf-8", errors="replace") as tail_file:
            tail_file.seek(0, os.SEEK_END)
            anchor_offset = tail_file.tell()

            with FileReadBackwards(self.dragonwilds_log_path, encoding="utf-8") as frb:
                for line in frb:
                    if await self.check_update_live_code(line, discord_client):
                        break

            tail_file.seek(anchor_offset)
            while True:
                line = tail_file.readline()
                if line:
                    await self.check_update_live_code(line, discord_client)
                if not line:
                    await asyncio.sleep(0.5)
                    continue