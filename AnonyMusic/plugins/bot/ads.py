import random
import asyncio

from datetime import datetime, timedelta
from pyrogram.errors import FloodWait
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import clean, ADS_MODE, LOGGER_ID
from AnonyMusic import app
from AnonyMusic.utils.database import get_served_chats


ad = """
💸  𝖡𝗂𝗀𝗀𝖾𝗌𝗍 𝖫𝗈𝗈𝗍  💸

❤️✨ ɴᴇᴡ ᴄᴏʟᴏᴜʀ ɢᴀᴍᴇ ʟᴏᴏᴛ
ᴅᴏᴜʙʟᴇ ʏᴏᴜʀ ᴍᴏɴᴇʏ Jᴜsᴛ ʙʏ ᴘʟᴀʏɪɴɢ 𝟷ᴍɪɴᴜᴛᴇ ᴡɪɴɢᴏ ɢᴀᴍᴇ ✨❤️

✨ 𝖱𝖾𝗀𝗂𝗌𝗍𝗋𝖺𝗍𝗂𝗈𝗇 𝖫𝗂𝗇𝗄 : https://www.9987up.cc/#/register?r_code=MfSUN107690

𝖮𝖿𝖿𝖾𝗋 : ᴀᴅᴅ ₹𝟹𝟶𝟶 ᴀɴᴅ ɢᴇᴛ ᴇxᴛʀᴀ ₹𝟷𝟶𝟶 ʙᴏɴᴜs.
ɢᴇᴛ 𝟻% ʙᴏɴᴜs ᴏɴ ᴀᴅᴅɪɴɢ ₹𝟻𝟶𝟶𝟶 ᴀɴᴅ ɢᴇᴛ 𝟾% ʙᴏɴᴜs ᴏɴ ᴀᴅᴅɪɴɢ ₹𝟾𝟶𝟶𝟶.

• 𝖯𝖾𝗋 𝗋𝖾𝖿𝖾𝗋 : ₹120
• 𝖯𝖾𝗋 𝗋𝖾𝖼𝗁𝖺𝗋𝗀𝖾𝗋 : ₹100
• 𝖬𝗂𝗇. 𝗐𝗂𝗍𝗁𝖽𝗋𝖺𝗐𝖺𝗅 : ₹110

Cᴏɴᴛᴀᴄᴛ : @sanket_936
Gʀᴏᴜᴘ ʟɪɴᴋ : @Tc_lottery_v_ip

🥵✨ 𝖶𝖨𝖳𝖧𝖣𝖱𝖠𝖶𝖠𝖫 𝖶𝖮𝖱𝖪𝖨𝖭𝖦 24*7 ✨🥵
"""
butt = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton(text="✨ ʀᴇɢɪsᴛᴇʀ ɴᴏᴡ ✨", url="https://www.9987up.cc/#/register?r_code=MfSUN107690")
        ]
    ]
)

async def keep_running():
    if ADS_MODE:
        try:
            chats = []
            schats = await get_served_chats()
            for chat in schats:
                chats.append(int(chat["chat_id"]))
            random.shuffle(chats)
            for x in chats:
                if x == LOGGER_ID:
                    continue
                if x == -1001686672798:
                    continue
                try:
                    sent = await app.send_photo(
                        chat_id=x,
                        photo="https://te.legra.ph/file/0f8732d7fc0b9e3ee1539.jpg",
                        caption=ad,
                        reply_markup=butt,
                    )

                    if x not in clean:
                        clean[x] = []
                    put = {
                        "msg_id": sent.id,
                        "timer_after": datetime.now()
                        + timedelta(
                            hours=5,
                            minutes=30
                        ),
                    }
                    clean[x].append(put)
                except FloodWait as fw:
                    flood_time = int(fw.value)
                    if flood_time > 200:
                        continue
                    await asyncio.sleep(flood_time)
                except:
                    continue
        except:
            pass


scheduler = AsyncIOScheduler(timezone="Asia/Kolkata")
scheduler.add_job(keep_running, trigger="cron", hour=9, minute=59)
scheduler.add_job(keep_running, trigger="cron", hour=20, minute=59)
scheduler.start()
