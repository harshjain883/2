import asyncio
from datetime import datetime

from pyrogram.errors import FloodWait

from config import clean, LOGGER_ID
from AnonyMusic import app


async def ads_clean():
    while not await asyncio.sleep(3600):
        try:
            ids = []
            for chat_id in clean:
                if chat_id == LOGGER_ID:
                    continue
                for x in clean[chat_id]:
                    if datetime.now() > x["timer_after"]:
                        try:
                            await app.delete_messages(
                                chat_id=int(chat_id), message_ids=x["msg_id"], revoke=True
                            )
                            ids.append(chat_id)
                        except FloodWait as fw:
                            flood_time = int(fw.value)
                            if flood_time > 200:
                                continue
                            await asyncio.sleep(flood_time)
                        except:
                            continue
                    else:
                        continue
            for id in ids:
                clean.pop(id, None)
        except:
            continue

asyncio.create_task(ads_clean())
