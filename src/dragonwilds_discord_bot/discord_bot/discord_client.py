from datetime import datetime
import discord
import logging
from dragonwilds_discord_bot.util.utilities import format_datetime_obj_utc, log_str

class DiscordClient:
    api_token: str
    channel: discord.abc.GuildChannel
    client: discord.Client
    channel_id: int
    message_id: int

    def __init__(self, token, channel_id, message_id):
        self.api_token = token
        self.channel_id = channel_id
        self.message_id = message_id

        intents = discord.Intents.default()
        intents.message_content = True
        self.client = discord.Client(intents=intents)

        # register client event(s)
        self.client.event(self.on_ready)

    ### wrapper methods ###
    
    async def __aenter__(self):
        await self.client.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.__aexit__(exc_type, exc_val, exc_tb)

    async def wait_until_ready(self):
        await self.client.wait_until_ready()

    async def on_ready(self):
        log_str(f'I have successfully logged in as {self.client.user}.')
        self.channel = self.client.get_channel(self.channel_id)
        if self.channel:
            log_str(f'I have attached to text channel #{self.channel}.')
        else:
            log_str(f'I failed to find a channel matching channel ID {self.channel_id}. Are you sure that this channel ID is correct?')
            raise RuntimeError('No channel found for channel ID')

    ### custom methods ###

    def format_invitation_code_message(self, invitation_code, invitation_code_timestamp):
        # is this seriously how you have to format multiline strings to not break indentation in python?
        return f'''
-----------------------------------------
JOIN CODE: [**{invitation_code}**]
(logged at {format_datetime_obj_utc(invitation_code_timestamp)})
Last updated @ {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
-----------------------------------------'''
    
    async def initialize_bot(self):
        log_str('Connecting to Discord...')
        discord.utils.setup_logging(level=logging.INFO)
        await self.client.start(self.api_token)
    
    async def issue_invitation_code_update(self, invitation_code, invitation_code_timestamp):
        log_str('Issuing updated invitation code to Discord server.')
        invitation_code_message = await self.channel.fetch_message(self.message_id)
        await invitation_code_message.edit(content=self.format_invitation_code_message(invitation_code, invitation_code_timestamp))
