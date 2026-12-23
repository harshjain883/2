from pyrogram import filters
from pyrogram.types import Message
from config import OWNER_ID
from AnonyMusic import app
from AnonyMusic.misc import SUDOERS
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database import add_sudo, remove_sudo
from AnonyMusic.utils.decorators.language import language


@app.on_message(filters.command(["addsudo"]) & filters.user(OWNER_ID))
@language
@capture_err
async def useradd(_, message: Message):
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text(
                "» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ/ᴜsᴇʀ ɪᴅ."
            )
        user = message.text.split(None, 1)[1]
        if "@" in user:
            user = user.replace("@", "")
        user = await app.get_users(user)
    if message.reply_to_message:
        user = message.reply_to_message.from_user
    if user.id in SUDOERS:
        return await message.reply_text(
            f"» {user.mention} ɪs ᴀʟʀᴇᴀᴅʏ ɪɴ sᴜᴅᴏ ᴜsᴇʀs ʟɪsᴛ."
        )
    added = await add_sudo(user.id)
    if added:
        SUDOERS.add(user.id)
        await message.reply_text(f"» ᴀᴅᴅᴇᴅ {user.mention} ᴛᴏ sᴜᴅᴏ ᴜsᴇʀs ʟɪsᴛ.")
    else:
        await message.reply_text("ғᴀɪʟᴇᴅ.")


@app.on_message(filters.command(["rmsudo", "delsudo"]) & filters.user(OWNER_ID))
@language
@capture_err
async def userdel(_, message: Message):
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text(
                "» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ/ᴜsᴇʀ ɪᴅ."
            )
        user = message.text.split(None, 1)[1]
        if "@" in user:
            user = user.replace("@", "")
        user = await app.get_users(user)
    if message.reply_to_message:
        user = message.reply_to_message.from_user
    if user.id not in SUDOERS:
        return await message.reply_text(f"» {user.mention} ɪs ɴᴏᴛ ɪɴ sᴜᴅᴏ ᴜsᴇʀs ʟɪsᴛ.")
    removed = await remove_sudo(user.id)
    if removed:
        SUDOERS.remove(user.id)
        await message.reply_text(f"» ʀᴇᴍᴏᴠᴇᴅ {user.mention} ғʀᴏᴍ sᴜᴅᴏ ᴜsᴇʀs ʟɪsᴛ.")
    else:
        await message.reply_text("ғᴀɪʟᴇᴅ.")


@app.on_message(filters.command(["sudolist", "sudoers"]))
@capture_err
async def sudoers_list(client, message: Message):
    user_id = message.from_user.id

    # Normal users get "no sudo users found"
    if user_id != OWNER_ID and user_id not in SUDOERS:
        return await message.reply_text("» ɴᴏ sᴜᴅᴏ ᴜsᴇʀs ғᴏᴜɴᴅ.")

    # Owner and sudo users see the full list
    text = "<u><b>🥀 ᴏᴡɴᴇʀ :</b></u>\n"
    try:
        owner = await app.get_users(OWNER_ID)
        owner_name = owner.mention if owner.mention else owner.first_name
        text += f"1➤ {owner_name}\n\n"
    except Exception:
        text += "1➤ ᴜɴᴋɴᴏᴡɴ\n\n"

    smex = 0
    count = 0
    for sudo_id in SUDOERS:
        if sudo_id == OWNER_ID:
            continue
        try:
            user = await app.get_users(sudo_id)
            user_name = user.mention if user.mention else user.first_name
            if smex == 0:
                smex += 1
                text += "<u><b>✨ sᴜᴅᴏ ᴜsᴇʀs :</b></u>\n"
            count += 1
            text += f"{count}➤ {user_name}\n"
        except Exception:
            continue

    await message.reply_text(text)
