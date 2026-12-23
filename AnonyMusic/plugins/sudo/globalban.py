import asyncio

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.errors import FloodWait
from pyrogram.types import Message

from config import BANNED_USERS, LOGGER_ID
from AnonyMusic import app
from AnonyMusic.misc import SUDOERS
from AnonyMusic.utils import get_readable_time
from AnonyMusic.utils.database import (
    add_banned_user,
    get_banned_count,
    get_banned_users,
    get_served_chats,
    is_banned_user,
    remove_banned_user,
)
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.decorators.language import language


__MODULE__ = "G-Bᴀɴ"
__HELP__ = """
<u><b>ɢʟᴏʙᴀʟ ʙᴀɴ ғᴇᴀᴛᴜʀᴇ</b></u> [ᴏɴʟʏ ғᴏʀ sᴜᴅᴏᴇʀs] :

/gban [ᴜsᴇʀɴᴀᴍᴇ ᴏʀ ʀᴇᴩʟʏ ᴛᴏ ᴀ ᴜsᴇʀ] : ɢʟᴏʙᴀʟʟʏ ʙᴀɴs ᴛʜᴇ ᴄʜᴜᴛɪʏᴀ ғʀᴏᴍ ᴀʟʟ ᴛʜᴇ sᴇʀᴠᴇᴅ ᴄʜᴀᴛs ᴀɴᴅ ʙʟᴀᴄᴋʟɪsᴛ ʜɪᴍ ғʀᴏᴍ ᴜsɪɴɢ ᴛʜᴇ ʙᴏᴛ.
/ungban [ᴜsᴇʀɴᴀᴍᴇ ᴏʀ ʀᴇᴩʟʏ ᴛᴏ ᴀ ᴜsᴇʀ] : ɢʟᴏʙᴀʟʟʏ ᴜɴʙᴀɴs ᴛʜᴇ ɢʟᴏʙᴀʟʟʏ ʙᴀɴɴᴇᴅ ᴜsᴇʀ.
/gbannedusers : sʜᴏᴡs ᴛʜᴇ ʟɪsᴛ ᴏғ ɢʟᴏʙᴀʟʟʏ ʙᴀɴɴᴇᴅ ᴜsᴇʀs.
"""


@app.on_message(filters.command(["gban", "globalban"]) & SUDOERS)
@language
@capture_err
async def gbanuser(client, message: Message):
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text(
                "» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ."
            )
        user = message.text.split(None, 1)[1]
        user = await app.get_users(user)
    else:
        user = message.reply_to_message.from_user
    if user.id == message.from_user.id:
        return await message.reply_text("» ᴡʜʏ ᴅɪᴅ ʏᴏᴜ ᴡᴀɴɴᴀ ɢʙᴀɴ ʏᴏᴜʀsᴇʟғ ʙᴀʙʏ ?")
    elif user.id == app.id:
        return await message.reply_text("» ᴡʜʏ sʜᴏᴜʟᴅ ɪ ɢʙᴀɴ ᴍʏsᴇʟғ ?")
    elif user.id in SUDOERS:
        return await message.reply_text("» ʏᴏᴜ ᴄᴀɴ'ᴛ ɢʙᴀɴ ᴍʏ sᴜᴅᴏᴇʀs.")
    is_gbanned = await is_banned_user(user.id)
    if is_gbanned:
        return await message.reply_text(
            f"» {user.mention} ɪs ᴀʟʀᴇᴀᴅʏ ɢʟᴏʙᴀʟʟʏ ʙᴀɴɴᴇᴅ ғʀᴏᴍ ᴛʜᴇ ʙᴏᴛ."
        )
    if user.id not in BANNED_USERS:
        BANNED_USERS.add(user.id)
    served_chats = []
    chats = await get_served_chats()
    for chat in chats:
        served_chats.append(int(chat["chat_id"]))
    time_expected = get_readable_time(len(served_chats))
    mystic = await message.reply_text(
        f"» ɪɴɪᴛɪᴀʟɪᴢɪɴɢ ɢʟᴏʙᴀʟ ʙᴀɴ ᴏɴ {user.mention}.\n\n**ᴛɪᴍᴇ ᴇxᴘᴇᴄᴛᴇᴅ :** {time_expected}"
    )
    number_of_chats = 0
    for chat in served_chats:
        try:
            await app.ban_chat_member(chat_id=chat, user_id=user.id)
            number_of_chats += 1
        except FloodWait as e:
            await asyncio.sleep(e.value)
        except Exception:
            pass
    await add_banned_user(user.id)
    gtext = f"""<b><u>ɴᴇᴡ ɢʟᴏʙᴀʟ ʙᴀɴ ᴏɴ {app.name} :</u></b>

<b>ᴏʀɪɢɪɴᴀᴛᴇᴅ ғʀᴏᴍ :</b> {message.chat.title} [<code>{message.chat.id}</code>]
<b>ᴜsᴇʀ :</b> {user.mention}
<b>ᴜsᴇʀ ɪᴅ :</b> {user.id}

<b>ʙᴀɴɴᴇᴅ ʙʏ :</b> {message.from_user.mention}
<b>ʟɪɴᴋ :</b> {message.link}
<b>ᴄʜᴀᴛs :</b> </code>{number_of_chats}</code>"""
    await message.reply_text(
        text=gtext,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )
    await app.send_message(
        chat_id=LOGGER_ID,
        text=gtext,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )
    await mystic.delete()


@app.on_message(filters.command(["ungban"]) & SUDOERS)
@language
@capture_err
async def ungban_user(client, message: Message):
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text(
                "» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ."
            )
        user = message.text.split(None, 1)[1]
        user = await app.get_users(user)
    else:
        user = message.reply_to_message.from_user
    is_gbanned = await is_banned_user(user.id)
    if not is_gbanned:
        return await message.reply_text(
            f"» {user.mention} ɪs ɴᴏᴛ ɢʙᴀɴɴᴇᴅ ғʀᴏᴍ ᴛʜᴇ ʙᴏᴛ."
        )
    if user.id in BANNED_USERS:
        BANNED_USERS.remove(user.id)
    served_chats = []
    chats = await get_served_chats()
    for chat in chats:
        served_chats.append(int(chat["chat_id"]))
    time_expected = get_readable_time(len(served_chats))
    mystic = await message.reply_text(
        f"» ʟɪғᴛɪɴɢ ɢʟᴏʙᴀʟ ʙᴀɴ ғʀᴏᴍ {user.mention}.\n\n**ᴇxᴘᴇᴄᴛᴇᴅ ᴛɪᴍᴇ :** {time_expected}"
    )
    number_of_chats = 0
    for chat in served_chats:
        try:
            await app.unban_chat_member(chat_id=chat, user_id=user.id)
            number_of_chats += 1
        except FloodWait as e:
            await asyncio.sleep(e.value)
        except Exception:
            pass
    await remove_banned_user(user.id)
    await message.reply_text(
        f"» ʟɪғᴛᴇᴅ ɢʟᴏʙᴀʟ ʙᴀɴ ғʀᴏᴍ {user.mention}.\n\nᴜɴʙᴀɴɴᴇᴅ ɪɴ {number_of_chats} ᴄʜᴀᴛs."
    )
    await mystic.delete()


@app.on_message(filters.command(["gbannedusers", "gbanlist"]) & SUDOERS)
@language
@capture_err
async def gbanned_list(client, message: Message):
    counts = await get_banned_count()
    if counts == 0:
        return await message.reply_text(f"» ɴᴏ ᴏɴᴇ ɪs ɢʟᴏʙᴀʟʟʏ ʙᴀɴɴᴇᴅ ғʀᴏᴍ ᴛʜᴇ ʙᴏᴛ.")
    mystic = await message.reply_text("» ғᴇᴛᴄʜɪɴɢ ɢʙᴀɴɴᴇᴅ ᴜsᴇʀs ʟɪsᴛ...")
    msg = "🙂 **ɢʟᴏʙᴀʟʟʏ ʙᴀɴɴᴇᴅ ᴜsᴇʀs :**\n\n"
    count = 0
    users = await get_banned_users()
    for user_id in users:
        count += 1
        try:
            user = await app.get_users(user_id)
            user = user.first_name if not user.mention else user.mention
            msg += f"{count}➤ {user}\n"
        except Exception:
            msg += f"{count}➤ {user_id}\n"
            continue
    if count == 0:
        return await mystic.edit_text("» ɴᴏ ᴏɴᴇ ɪs ɢʟᴏʙᴀʟʟʏ ʙᴀɴɴᴇᴅ ғʀᴏᴍ ᴛʜᴇ ʙᴏᴛ.")
    else:
        return await mystic.edit_text(msg)
