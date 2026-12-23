from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message

from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database.memorydatabase import get_loop, set_loop
from AnonyMusic.utils.decorators import AdminRightsCheck

__MODULE__ = "Lᴏᴏᴘ"
__HELP__ = """
<b><u>ʟᴏᴏᴘ sᴛʀᴇᴀᴍ :</b></u>

<b>sᴛᴀʀᴛs sᴛʀᴇᴀᴍɪɴɢ ᴛʜᴇ ᴏɴɢᴏɪɴɢ sᴛʀᴇᴀᴍ ɪɴ ʟᴏᴏᴘ</b>

/loop [enable/disable] : ᴇɴᴀʙʟᴇs/ᴅɪsᴀʙʟᴇs ʟᴏᴏᴘ ғᴏʀ ᴛʜᴇ ᴏɴɢᴏɪɴɢ sᴛʀᴇᴀᴍ
/loop [1, 2, 3, ...] : ᴇɴᴀʙʟᴇs ᴛʜᴇ ʟᴏᴏᴘ ғᴏʀ ᴛʜᴇ ɢɪᴠᴇɴ ᴠᴀʟᴜᴇ.
"""


@app.on_message(filters.command(["loop", "cloop"]) & filters.group & ~BANNED_USERS)
@capture_err
@AdminRightsCheck
async def admins(cli, message: Message, chat_id):
    usage = "<b>ᴇxᴀᴍᴘʟᴇ :</b>\n\n/loop <code>enable</code>/<code>disable</code>\n/loop <code>10</code>/<code>9</code>/<code>8</code>/<code>7</code>"
    if len(message.command) != 2:
        return await message.reply_text(usage, parse_mode=ParseMode.HTML)
    state = message.text.split(None, 1)[1].strip()
    if state.isnumeric():
        state = int(state)
        if 1 <= state <= 10:
            got = await get_loop(chat_id)
            if got != 0:
                state = got + state
            if int(state) > 10:
                state = 10
            await set_loop(chat_id, state)
            return await message.reply_text(
                f"» ʟᴏᴏᴘ ᴇɴᴀʙʟᴇᴅ ғᴏʀ <code>{state}</code> ᴛɪᴍᴇs ʙʏ : {message.from_user.mention}.",
                parse_mode=ParseMode.HTML,
            )
        else:
            return await message.reply_text(usage, parse_mode=ParseMode.HTML)
    elif state.lower() == "enable":
        await set_loop(chat_id, 10)
        return await message.reply_text(
            f"» ʟᴏᴏᴘ ᴇɴᴀʙʟᴇᴅ ғᴏʀ <code>{state}</code> ᴛɪᴍᴇs ʙʏ : {message.from_user.mention}.",
            parse_mode=ParseMode.HTML,
        )
    elif state.lower() == "disable":
        await set_loop(chat_id, 0)
        return await message.reply_text(
            f"» ʟᴏᴏᴘ ᴘʟᴀʏ ʜᴀs ʙᴇᴇɴ ᴅɪsᴀʙʟᴇᴅ ʙʏ : {message.from_user.mention}.",
            parse_mode=ParseMode.HTML,
        )
    else:
        return await message.reply_text(usage, parse_mode=ParseMode.HTML)
