from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message

from AnonyMusic import app
from AnonyMusic.misc import SUDOERS
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database import is_maintenance, maintenance_off, maintenance_on

__MODULE__ = "Mᴀɪɴᴛᴇɴᴀɴᴄᴇ"
__HELP__ = """
<u><b>ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ</b></u> [ᴏɴʟʏ ғᴏʀ sᴜᴅᴏᴇʀs] :

/logs : ɢᴇᴛ ʟᴏɢs ᴏғ ᴛʜᴇ ʙᴏᴛ.

/logger [ᴇɴᴀʙʟᴇ/ᴅɪsᴀʙʟᴇ] : ʙᴏᴛ ᴡɪʟʟ sᴛᴀʀᴛ ʟᴏɢɢɪɴɢ ᴛʜᴇ ᴀᴄᴛɪᴠɪᴛɪᴇs ʜᴀᴩᴩᴇɴ ᴏɴ ʙᴏᴛ.

/maintenance [ᴇɴᴀʙʟᴇ/ᴅɪsᴀʙʟᴇ] : ᴇɴᴀʙʟᴇ ᴏʀ ᴅɪsᴀʙʟᴇ ᴛʜᴇ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ ᴏғ ʏᴏᴜʀ ʙᴏᴛ.
"""


@app.on_message(filters.command("maintenance") & SUDOERS)
@capture_err
async def maintenance(client, message: Message):
    usage = "<b>ᴇxᴀᴍᴘʟᴇ :</b>\n\n/maintenance on/off"
    if len(message.command) != 2:
        return await message.reply_text(usage, parse_mode=ParseMode.HTML)
    state = message.text.split(None, 1)[1].strip()
    state = state.lower()
    if state == "on":
        if await is_maintenance() is False:
            await message.reply_text("» ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ ɪs ᴀʟʀᴇᴀᴅʏ ᴇɴᴀʙʟᴇᴅ.")
        else:
            await maintenance_on()
            await message.reply_text(f"» {app.name} ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ ᴇɴᴀʙʟᴇᴅ.")
    elif state == "off":
        if await is_maintenance() is False:
            await maintenance_off()
            await message.reply_text(f"» {app.name} ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ ᴅɪsᴀʙʟᴇᴅ.")
        else:
            await message.reply_text("» ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ ᴍᴏᴅᴇ ɪs ᴀʟʀᴇᴀᴅʏ ᴅɪsᴀʙʟᴇᴅ.")
    else:
        await message.reply_text(usage, parse_mode=ParseMode.HTML)
