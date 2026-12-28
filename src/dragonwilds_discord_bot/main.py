import asyncio
import os
from dotenv import load_dotenv
from dragonwilds_discord_bot.discord_bot.discord_client import DiscordClient
from dragonwilds_discord_bot.logger.log_reader import LogReader
from dragonwilds_discord_bot.util.utilities import log_str

# force environment variables from .env into `os.environ`
load_dotenv()

async def async_main():
    # normalize environment variable names
    discord_api_token = os.environ["DISCORD_API_TOKEN"]
    discord_channel_id = int(os.environ["DISCORD_CHANNEL_ID"]) # required
    discord_message_id = int(os.environ["DISCORD_MESSAGE_ID"]) # required
    dragonwilds_log_filepath = os.environ.get("DRAGONWILDS_LOG_FILEPATH", 'RSDragonwilds.log') # default path ./RSDragonwilds.log
    file_scan_wait_seconds = int(os.environ.get("FILESCAN_WAIT_SECONDS", 60))

    # configure & instantiate discord bot
    discord_client = DiscordClient(discord_api_token, discord_channel_id, discord_message_id)

    async with discord_client:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(discord_client.initialize_bot())
            await discord_client.wait_until_ready()

            # start filereader
            dragonwilds_log_reader = LogReader(dragonwilds_log_filepath, file_scan_wait_seconds)
            tg.create_task(dragonwilds_log_reader.scan_and_tail(discord_client))

def main():
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        log_str("Closing execution.")

if __name__ == "__main__":
    main()