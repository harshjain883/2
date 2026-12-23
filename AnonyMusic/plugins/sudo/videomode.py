from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message

import config
from AnonyMusic import app
from AnonyMusic.misc import SUDOERS
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database import add_off, add_on
from AnonyMusic.utils.decorators.language import language


@app.on_message(filters.command(["videomode", "vidmode"]) & SUDOERS)
@language
@capture_err
async def videoloaymode(client, message: Message):
    usage = "<b>ᴇxᴀᴍᴘʟᴇ :</b>\n\n/videomode [download|m3u8]"
    if len(message.command) != 2:
        return await message.reply_text(usage, parse_mode=ParseMode.HTML)
    state = message.text.split(None, 1)[1].strip()
    state = state.lower()
    if state == "download":
        await add_on(config.YTDOWNLOADER)
        await message.reply_text(
            "» ᴠɪᴅᴇᴏ ᴘʟᴀʏ ᴍᴏᴅᴇ ɪs ɴᴏᴡ sᴇᴛ ᴀs ᴅᴏᴡɴʟᴏᴀᴅᴇʀ. ʙᴏᴛ ᴡɪʟʟ ʙᴇ ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ᴛʀᴀᴄᴋs ɴᴏᴡ."
        )
    elif state == "m3u8":
        await add_off(config.YTDOWNLOADER)
        await message.reply_text(
            "» ᴠɪᴅᴇᴏ ᴘʟᴀʏ ᴍᴏᴅᴇ sᴇᴛ ᴀs ᴍ3ᴜ8. ʙᴏᴛ ᴡɪʟʟ ᴘʟᴀʏ ʟɪᴠᴇ ᴛʀᴀᴄᴋs ɴᴏᴡ."
        )
    else:
        await message.reply_text(usage, parse_mode=ParseMode.HTML)
