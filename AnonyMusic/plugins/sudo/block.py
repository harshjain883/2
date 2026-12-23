from pyrogram import filters
from pyrogram.types import Message

from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.misc import SUDOERS
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database import add_gban_user, remove_gban_user
from AnonyMusic.utils.database import get_cblocked_users, add_cblock_user, remove_cblock_user
from pyrogram.enums import ParseMode

__MODULE__ = "Bʟᴀᴄᴋʟɪsᴛ"
__HELP__ = """
<u><b>ʙʟᴏᴄᴋ ᴜsᴇʀs:</b></u> [ᴏɴʟʏ ғᴏʀ sᴜᴅᴏᴇʀs]

sᴛᴀʀᴛs ɪɢɴᴏʀɪɴɢ ᴛʜᴇ ʙʟᴀᴄᴋʟɪsᴛᴇᴅ ᴜsᴇʀ, sᴏ ᴛʜᴀᴛ ʜᴇ ᴄᴀɴ'ᴛ ᴜsᴇ ʙᴏᴛ ᴄᴏᴍᴍᴀɴᴅs.

/block [ᴜsᴇʀɴᴀᴍᴇ ᴏʀ ʀᴇᴩʟʏ] : ʙʟᴏᴄᴋ ɢʟᴏʙᴀʟʟʏ.
/unblock [ᴜsᴇʀɴᴀᴍᴇ ᴏʀ ʀᴇᴩʟʏ] : ᴜɴʙʟᴏᴄᴋ ɢʟᴏʙᴀʟʟʏ.
/blockedusers : sʜᴏᴡs ɢʟᴏʙᴀʟ ʙʟᴏᴄᴋ ʟɪsᴛ.

<u><b>ᴄʜᴀᴛ ʙʟᴏᴄᴋ:</b></u> [ᴏɴʟʏ ғᴏʀ sᴜᴅᴏᴇʀs/ᴀᴅᴍɪɴs]
/cblock [ᴜsᴇʀɴᴀᴍᴇ ᴏʀ ʀᴇᴩʟʏ] : ʙʟᴏᴄᴋs ᴜsᴇʀ ɪɴ ᴄᴜʀʀᴇɴᴛ ᴄʜᴀᴛ ᴏɴʟʏ.
/cunblock [ᴜsᴇʀɴᴀᴍᴇ ᴏʀ ʀᴇᴩʟʏ] : ᴜɴʙʟᴏᴄᴋs ᴜsᴇʀ ғʀᴏᴍ ᴄᴜʀʀᴇɴᴛ ᴄʜᴀᴛ.
/cblocked : sʜᴏᴡs ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ʟɪsᴛ ᴏғ ᴄᴜʀʀᴇɴᴛ ᴄʜᴀᴛ.
"""

# Chat specific blocked users list {chat_id: {user_ids}}
CHATS_BLOCKED_USERS = {}

@app.on_message(filters.command(["block"]) & SUDOERS)
@capture_err
async def useradd(client, message: Message):
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text("» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ.")
        user = message.text.split(None, 1)[1].replace("@", "")
        user = await app.get_users(user)
    else:
        user = message.reply_to_message.from_user
    
    if user.id in BANNED_USERS:
        return await message.reply_text(f"» {user.mention} ɪs ᴀʟʀᴇᴀᴅʏ ʙʟᴏᴄᴋᴇᴅ ғʀᴏᴍ ᴛʜᴇ ʙᴏᴛ.")
    await add_gban_user(user.id)
    BANNED_USERS.add(user.id)
    return await message.reply_text(f"» ᴀᴅᴅᴇᴅ {user.mention} ᴛᴏ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ʟɪsᴛ.")


@app.on_message(filters.command(["unblock"]) & SUDOERS)
@capture_err
async def userdel(client, message: Message):
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text("» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ.")
        user = message.text.split(None, 1)[1].replace("@", "")
        user = await app.get_users(user)
    else:
        user = message.reply_to_message.from_user
        
    if user.id not in BANNED_USERS:
        return await message.reply_text(f"» {user.mention} ɪs ɴᴏᴛ ɪɴ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ʟɪsᴛ.")
    await remove_gban_user(user.id)
    BANNED_USERS.remove(user.id)
    return await message.reply_text(f"» ʀᴇᴍᴏᴠᴇᴅ {user.mention} ғʀᴏᴍ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ʟɪsᴛ.")


# ────────────── CHAT BLOCK COMMANDS ──────────────

@app.on_message(filters.command(["cblock"]) & filters.group & SUDOERS)
@capture_err
async def chat_block_user(client, message: Message):
    chat_id = message.chat.id
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text("» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ.")
        user = message.text.split(None, 1)[1].replace("@", "")
        user = await app.get_users(user)
    else:
        user = message.reply_to_message.from_user

    if chat_id not in CHATS_BLOCKED_USERS:
        CHATS_BLOCKED_USERS[chat_id] = set()

    if user.id in CHATS_BLOCKED_USERS[chat_id]:
        return await message.reply_text(f"» {user.mention} ɪs ᴀʟʀᴇᴀᴅʏ ʙʟᴏᴄᴋᴇᴅ ɪɴ ᴛʜɪs ᴄʜᴀᴛ.")
        
    CHATS_BLOCKED_USERS[chat_id].add(user.id)
    return await message.reply_text(f"» ᴀᴅᴅᴇᴅ {user.mention} ᴛᴏ ʙʟᴏᴄᴋᴇᴅ ʟɪsᴛ <b>ғᴏʀ ᴛʜɪs ᴄʜᴀᴛ ᴏɴʟʏ</b>.", parse_mode=ParseMode.HTML)


@app.on_message(filters.command(["cunblock"]) & filters.group & SUDOERS)
@capture_err
async def chat_unblock_user(client, message: Message):
    chat_id = message.chat.id
    if not message.reply_to_message:
        if len(message.command) != 2:
            return await message.reply_text("» ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜsᴇʀ's ᴍᴇssᴀɢᴇ ᴏʀ ɢɪᴠᴇ ᴜsᴇʀɴᴀᴍᴇ.")
        user = message.text.split(None, 1)[1].replace("@", "")
        user = await app.get_users(user)
    else:
        user = message.reply_to_message.from_user

    if chat_id not in CHATS_BLOCKED_USERS or user.id not in CHATS_BLOCKED_USERS[chat_id]:
        return await message.reply_text(f"» {user.mention} ɪs ɴᴏᴛ ʙʟᴏᴄᴋᴇᴅ ɪɴ ᴛʜɪs ᴄʜᴀᴛ.")
        
    CHATS_BLOCKED_USERS[chat_id].remove(user.id)
    return await message.reply_text(f"» ʀᴇᴍᴏᴠᴇᴅ {user.mention} ғʀᴏᴍ ʙʟᴏᴄᴋᴇᴅ ʟɪsᴛ ᴏғ ᴛʜɪs ᴄʜᴀᴛ.")


# ────────────── NEW: CHAT BLOCKED USERS LIST ──────────────

@app.on_message(filters.command(["cblocked", "cblockedusers"]) & filters.group & SUDOERS)
@capture_err
async def chat_sudoers_list(client, message: Message):
    chat_id = message.chat.id
    
    # Agar is chat me koi bhi blocked nahi h ya dict me chat hi nahi h
    if chat_id not in CHATS_BLOCKED_USERS or not CHATS_BLOCKED_USERS[chat_id]:
        return await message.reply_text("» ɴᴏ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ғᴏᴜɴᴅ ɪɴ ᴛʜɪs ᴄʜᴀᴛ.")
        
    mystic = await message.reply_text("» ɢᴇᴛᴛɪɴɢ ᴄʜᴀᴛ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ʟɪsᴛ...")
    msg = "<b>🚫 ᴄʜᴀᴛ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs :</b>\n\n"
    count = 0
    
    for user_id in list(CHATS_BLOCKED_USERS[chat_id]):
        try:
            user = await app.get_users(user_id)
            user_text = user.first_name if not user.mention else user.mention
            count += 1
            msg += f"{count}➤ {user_text} (<code>{user_id}</code>)\n"
        except:
            # Agar user data fetch nahi hota toh simple ID dikha dega
            count += 1
            msg += f"{count}➤ ᴜsᴇʀ (<code>{user_id}</code>)\n"
            continue
            
    if count == 0:
        return await mystic.edit_text("» ɴᴏ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ғᴏᴜɴᴅ ɪɴ ᴛʜɪs ᴄʜᴀᴛ.")
    else:
        return await mystic.edit_text(msg, parse_mode=ParseMode.HTML)


@app.on_message(filters.command(["blocked", "blockedusers"]) & SUDOERS)
@capture_err
async def sudoers_list(client, message: Message):
    if not BANNED_USERS:
        return await message.reply_text("» ɴᴏ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ғᴏᴜɴᴅ.")
    mystic = await message.reply_text("» ɢᴇᴛᴛɪɴɢ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ʟɪsᴛ...")
    msg = "**😫 ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs :**\n\n"
    count = 0
    for users in BANNED_USERS:
        try:
            user = await app.get_users(users)
            user = user.first_name if not user.mention else user.mention
            count += 1
        except:
            continue
        msg += f"{count}➤ {user}\n"
    if count == 0:
        return await mystic.edit_text("» ɴᴏ ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs ғᴏᴜɴᴅ.")
    else:
        return await mystic.edit_text(msg)


# ────────────── INTERCEPTOR FOR CHAT BLOCKS ──────────────
@app.on_message(filters.group, group=-1)
async def check_chat_banned_user(client, message: Message):
    if not message.from_user:
        return
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if chat_id in CHATS_BLOCKED_USERS:
        if user_id in CHATS_BLOCKED_USERS[chat_id]:
            await message.stop_propagation()
            
