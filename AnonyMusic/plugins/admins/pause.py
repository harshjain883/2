from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardMarkup, Message

from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.core.call import Anony
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database import is_music_playing, music_off
from AnonyMusic.utils.decorators import AdminRightsCheck
from AnonyMusic.utils.inline import admin_markup


@app.on_message(filters.command(["pause", "cpause"]) & filters.group & ~BANNED_USERS)
@capture_err
@AdminRightsCheck
async def pause_admin(cli, message: Message, chat_id):
    if not await is_music_playing(chat_id):
        return await message.reply_text(
            "» ᴅɪᴅ ʏᴏᴜ ʀᴇᴍᴇᴍʙᴇʀ ᴛʜᴀᴛ ʏᴏᴜ'ᴠᴇ ʀᴇsᴜᴍᴇᴅ ᴛʜᴇ sᴛʀᴇᴀᴍ ?"
        )
    await music_off(chat_id)
    await Anony.pause_stream(chat_id)
    buttons = admin_markup(chat_id)
    await message.reply_text(
        f"➻ sᴛʀᴇᴀᴍ ᴘᴀᴜsᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀",
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode=ParseMode.HTML,
    )
