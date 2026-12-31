# Shadow XForward | 𝙇𝙤𝙧𝙙 𝙎𝙝𝙖𝙙𝙤𝙬
# GitHub: https://github.com/Shadow100x

import asyncio, logging, html
import pytz
from datetime import datetime
from config import Config
from pyrogram import Client as Shadow, idle
from typing import Union, Optional, AsyncGenerator
from logging.handlers import RotatingFileHandler
from plugins.regix import restart_forwards
from plugins.auto import start_all

if __name__ == "__main__":
    ShadowBot = Shadow(
        "Shadow-XForward",
        bot_token=Config.BOT_TOKEN,
        api_id=Config.API_ID,
        api_hash=Config.API_HASH,
        sleep_threshold=120,
        plugins=dict(root="plugins")
    )  
    async def iter_messages(
        self,
        chat_id: Union[int, str],
        limit: int,
        offset: int = 0,
    ) -> Optional[AsyncGenerator["types.Message", None]]:
        """Iterate through a chat sequentially.
        This convenience method does the same as repeatedly calling :meth:`~pyrogram.Client.get_messages` in a loop, thus saving
        you from the hassle of setting up boilerplate code. It is useful for getting the whole chat messages with a
        single call.
        Parameters:
            chat_id (``int`` | ``str``):
                Unique identifier (int) or username (str) of the target chat.
                For your personal cloud (Saved Messages) you can simply use "me" or "self".
                For a contact that exists in your Telegram address book you can use his phone number (str).
                
            limit (``int``):
                Identifier of the last message to be returned.
                
            offset (``int``, *optional*):
                Identifier of the first message to be returned.
                Defaults to 0.
        Returns:
            ``Generator``: A generator yielding :obj:`~pyrogram.types.Message` objects.
        Example:
            .. code-block:: python
                for message in app.iter_messages("pyrogram", 1, 15000):
                    print(message.text)
        """
        current = offset
        while True:
            new_diff = min(200, limit - current)
            if new_diff <= 0:
                return
            messages = await self.get_messages(chat_id, list(range(current, current+new_diff+1)))
            for message in messages:
                yield message
                current += 1
               
    async def send_restart_log(name):
        if not Config.LOG_CHANNEL:
            return
        now = datetime.now(pytz.timezone("Asia/Kolkata"))
        text = (f'<b><a href="https://t.me/ShadowXForwardBot">{html.escape(name)}</a> Bᴏᴛ Rᴇsᴛᴀʀᴛᴇᴅ !\n\n'
                f'📅 Dᴀᴛᴇ : <code>{now:%Y-%m-%d}</code>\n'
                f'⏰ Tɪᴍᴇ : <code>{now:%I:%M:%S %p}</code>\n'
                '🌐 Tɪᴍᴇᴢᴏɴᴇ : <code>Asia/Kolkata</code>\n'
                '🛠️ Bᴜɪʟᴅ Sᴛᴀᴛᴜs: <code> ᴠ1.0.0 [ ꜱᴛᴀʙʟᴇ ]</code>\n'
                '</b>'
               )
        try:
            await ShadowBot.send_message(Config.LOG_CHANNEL, text)
        except Exception as e:
            logging.warning(f"Couldn't send restart log: {e}")

    async def main():
        await ShadowBot.start()
        bot_info  = await ShadowBot.get_me()
        await send_restart_log(bot_info.first_name)
        auto = asyncio.create_task(start_all())
        await restart_forwards(ShadowBot)
        print("Bot Started.")
        await idle()

    asyncio.get_event_loop().run_until_complete(main())

