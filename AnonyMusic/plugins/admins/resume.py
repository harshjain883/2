from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardMarkup, Message

from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.core.call import Anony
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database import is_music_playing, music_on
from AnonyMusic.utils.decorators import AdminRightsCheck
from AnonyMusic.utils.inline import admin_markup


@app.on_message(filters.command(["resume", "cresume"]) & filters.group & ~BANNED_USERS)
@capture_err
@AdminRightsCheck
async def resume_com(cli, message: Message, chat_id):
    if await is_music_playing(chat_id):
        return await message.reply_text(
            "» ᴅɪᴅ ʏᴏᴜ ʀᴇᴍᴇᴍʙᴇʀ ᴛʜᴀᴛ ʏᴏᴜ'ᴠᴇ ᴘᴀᴜsᴇᴅ ᴛʜᴇ sᴛʀᴇᴀᴍ ?"
        )
    await music_on(chat_id)
    await Anony.resume_stream(chat_id)
    buttons = admin_markup(chat_id)
    await message.reply_text(
        f"➻ sᴛʀᴇᴀᴍ ʀᴇsᴜᴍᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀",
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode=ParseMode.HTML,
    )
