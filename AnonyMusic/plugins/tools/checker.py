from pyrogram import filters
from pyrogram.types import Message

from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.utils import bot_sys_stats
from AnonyMusic.core.userbot import assistants
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database.memorydatabase import get_active_chats


@app.on_message(
    filters.command("respondtostatuschecker") & filters.private & ~BANNED_USERS
)
@capture_err
async def respond(_, message: Message):
    get = await bot_sys_stats()
    assnum = ""
    for x in assistants:
        assnum += "✨ "
    active_vc = len(await get_active_chats()) * 2
    await message.reply_text(f"{get[0]}~{get[1]}~{active_vc}~{assnum}")
