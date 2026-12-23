from datetime import datetime

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message

from config import BANNED_USERS, PING_IMG_URL
from AnonyMusic import app
from AnonyMusic.core.call import Anony
from AnonyMusic.utils import bot_sys_stats
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.decorators.language import language
from AnonyMusic.utils.inline import addme_markup

__MODULE__ = "Pɪɴɢ"
__HELP__ = """
<b><u>ᴘɪɴɢ & sᴛᴀᴛs :</b></u>

/start : sᴛᴀʀᴛs ᴛʜᴇ ᴍᴜsɪᴄ ʙᴏᴛ.
/help : ɢᴇᴛ ʜᴇʟᴩ ᴍᴇɴᴜ ᴡɪᴛʜ ᴇxᴩʟᴀɴᴀᴛɪᴏɴ ᴏғ ᴄᴏᴍᴍᴀɴᴅs.

/ping : sʜᴏᴡs ᴛʜᴇ ᴩɪɴɢ ᴀɴᴅ sʏsᴛᴇᴍ sᴛᴀᴛs ᴏғ ᴛʜᴇ ʙᴏᴛ.

/stats : sʜᴏᴡs ᴛʜᴇ ᴏᴠᴇʀᴀʟʟ sᴛᴀᴛs ᴏғ ᴛʜᴇ ʙᴏᴛ.
"""


@app.on_message(filters.command(["ping", "alive"]) & ~BANNED_USERS)
@language
@capture_err
async def ping_com(client, message: Message):
    response = await app.send_photo(
        chat_id=message.chat.id,
        photo=PING_IMG_URL,
        caption=f"{app.name} ɪs ᴘɪɴɢɪɴɢ...",
        protect_content=True,
    )
    start = datetime.now()
    pytgping = await Anony.ping()
    UP, CPU, RAM, DISK = await bot_sys_stats()
    resp = (datetime.now() - start).microseconds / 1000
    await response.edit_text(
        text=f"""
🏓 ᴩᴏɴɢ : <code>{resp}ᴍs</code>

<b><u>{app.name} sʏsᴛᴇᴍ sᴛᴀᴛs :</u></b>

↬ ᴜᴩᴛɪᴍᴇ : {UP}
↬ ʀᴀᴍ : {RAM}
↬ ᴄᴩᴜ : {CPU}
↬ ᴅɪsᴋ : {DISK}
↬ ᴩʏ-ᴛɢᴄᴀʟʟs : <code>{pytgping}ᴍs</code>""",
        parse_mode=ParseMode.HTML,
        reply_markup=addme_markup(),
    )
