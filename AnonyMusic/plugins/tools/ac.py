from pyrogram import filters, types

from AnonyMusic import app
from AnonyMusic.misc import SUDOERS
from AnonyMusic.utils.inline import close_markup
from AnonyMusic.utils.decorators.language import language
from AnonyMusic.utils.database import get_active_chats, get_active_video_chats


@app.on_message(filters.command("ac") & SUDOERS)

async def checkvc(client, message: types.Message):
    ac = len(await get_active_chats())
    vc = len(await get_active_video_chats())
    butt = close_markup()
    await message.reply_text(
        text=f"<u><b>✫ ᴀᴄᴛɪᴠᴇ ᴄʜᴀᴛs ɪɴғᴏ :</b></u>\n\nᴠᴏɪᴄᴇ : <code>{ac}</code>\nᴠɪᴅᴇᴏ  : <code>{vc}</code>",
        reply_markup=butt,
    )
