import asyncio

from datetime import datetime
from pyrogram.enums import ChatType

import config
from AnonyMusic import app
from AnonyMusic.utils.database import (get_client, is_active_chat)


async def auto_leave():
    if config.ASS_AUTO_LEAVE:
        while not await asyncio.sleep(3600):
            from AnonyMusic.core.userbot import assistants

            for num in assistants:
                client = await get_client(num)
                left = 0
                try:
                    async for i in client.get_dialogs():
                        if i.chat.type in [
                            ChatType.SUPERGROUP,
                            ChatType.GROUP,
                            ChatType.CHANNEL,
                        ]:
                            if (
                                i.chat.id != config.LOGGER_ID
                                and i.chat.id != -1001686672798
                                and i.chat.id != -1001549206010
                            ):
                                if left == 20:
                                    continue
                                if not await is_active_chat(i.chat.id):
                                    try:
                                        await client.leave_chat(
                                            i.chat.id
                                        )
                                        left += 1
                                    except:
                                        continue
                except:
                    pass


asyncio.create_task(auto_leave())
