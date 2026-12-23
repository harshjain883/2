import random

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message

from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.misc import db
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.decorators import AdminRightsCheck
from AnonyMusic.utils.inline import close_markup

__MODULE__ = "Sʜᴜғғʟᴇ"
__HELP__ = """
<b><u>sʜᴜғғʟᴇ ᴏ̨ᴜᴇᴜᴇ :</b></u>

/shuffle : sʜᴜғғʟᴇ's ᴛʜᴇ ᴏ̨ᴜᴇᴜᴇ.
/queue : sʜᴏᴡs ᴛʜᴇ sʜᴜғғʟᴇᴅ ᴏ̨ᴜᴇᴜᴇ.
"""


@app.on_message(
    filters.command(["shuffle", "cshuffle"]) & filters.group & ~BANNED_USERS
)
@capture_err
@AdminRightsCheck
async def admins(Client, message: Message, chat_id):
    check = db.get(chat_id)
    if not check:
        return await message.reply_text("ǫᴜᴇᴜᴇ ᴇᴍᴘᴛʏ.", reply_markup=close_markup())
    try:
        popped = check.pop(0)
    except:
        return await message.reply_text(
            "» ғᴀɪʟᴇᴅ ᴛᴏ sʜᴜғғʟᴇ.\n\n<b>ᴄʜᴇᴄᴋ ǫᴜᴇᴜᴇ ʙʏ :</b> /queue",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )
    check = db.get(chat_id)
    if not check:
        check.insert(0, popped)
        return await message.reply_text(
            "» ғᴀɪʟᴇᴅ ᴛᴏ sʜᴜғғʟᴇ.\n\n<b>ᴄʜᴇᴄᴋ ǫᴜᴇᴜᴇ ʙʏ :</b> /queue",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )
    random.shuffle(check)
    check.insert(0, popped)
    await message.reply_text(
        f"» ǫᴜᴇᴜᴇ sʜᴜғғʟᴇᴅ ʙʏ {message.from_user.mention}.\n\n<b>ᴄʜᴇᴄᴋ sʜᴜғғʟᴇᴅ ǫᴜᴇᴜᴇ ʙʏ :</b> /queue",
        reply_markup=close_markup(),
        parse_mode=ParseMode.HTML,
    )
