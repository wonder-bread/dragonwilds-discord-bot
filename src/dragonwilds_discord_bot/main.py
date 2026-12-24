import asyncio
import os
from dotenv import load_dotenv
from dragonwilds_discord_bot.discord_bot.discord_client import DiscordClient
from dragonwilds_discord_bot.logger.log_reader import LogReader

# force environment variables from .env into `os.environ`
load_dotenv()

async def start_processes(discord_client, dragonwilds_log_reader):
    async with asyncio.TaskGroup() as task_group:
        # start discord bot
        task_group.create_task(discord_client.initialize_bot())
        # start tailing logs
        task_group.create_task(dragonwilds_log_reader.scan_and_tail())

async def async_main():
    # normalize environment variable names
    discord_api_token = os.environ["DISCORD_API_TOKEN"]
    discord_channel_id = int(os.environ["DISCORD_CHANNEL_ID"])
    discord_message_id = int(os.environ["DISCORD_MESSAGE_ID"])
    dragonwilds_log_filepath = os.environ["DRAGONWILDS_LOG_FILEPATH"]

    # configure & instantiate discord bot
    discord_client = DiscordClient(discord_api_token, discord_channel_id, discord_message_id)

    async with discord_client:
        discord_bot_task = asyncio.create_task(discord_client.initialize_bot())
        await discord_client.wait_until_ready()

        # start filereader
        dragonwilds_log_reader = LogReader(dragonwilds_log_filepath)
        log_reader_task = asyncio.create_task(dragonwilds_log_reader.scan_and_tail(discord_client))

        await discord_bot_task
        await log_reader_task

def main():
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        print("\nClosing execution.")

if __name__ == "__main__":
    main()