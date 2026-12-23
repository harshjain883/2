from pyrogram import filters
from pyrogram.enums import ParseMode, ChatMemberStatus
from pyrogram.types import Message

import config
from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.inline import close_markup


async def is_admin_or_owner(client, chat_id, user_id) -> bool:
    if user_id == config.OWNER_ID:
        return True
    try:
        member = await client.get_chat_member(chat_id, user_id)
        return member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False


@app.on_message(filters.command("del") & filters.group & ~BANNED_USERS)
@capture_err
async def delete_single_message(cli, message: Message):
    chat_id = message.chat.id

    if not await is_admin_or_owner(cli, chat_id, message.from_user.id):
        return await message.reply_text(
            "➻ ʏᴏᴜ ɴᴇᴇᴅ ᴛᴏ ʙᴇ ᴀɴ ᴀᴅᴍɪɴ ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ.",
            reply_markup=close_markup(),
        )

    if not message.reply_to_message:
        return await message.reply_text(
            "➻ ᴩʟᴇᴀsᴇ ʀᴇᴩʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴅᴇʟᴇᴛᴇ.",
            reply_markup=close_markup(),
        )

    try:
        await app.send_message(
            chat_id,
            f"➻ ᴍᴇssᴀɢᴇ ᴅᴇʟᴇᴛᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )
        await message.reply_to_message.delete()
        await message.delete()

    except Exception as e:
        await app.send_message(
            chat_id,
            f"<b>ᴇʀʀᴏʀ :</b> <code>{e}</code>",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )


@app.on_message(filters.command("purge") & filters.group & ~BANNED_USERS)
@capture_err
async def purge_messages(cli, message: Message):
    chat_id = message.chat.id

    if not await is_admin_or_owner(cli, chat_id, message.from_user.id):
        return await message.reply_text(
            "➻ ʏᴏᴜ ɴᴇᴇᴅ ᴛᴏ ʙᴇ ᴀɴ ᴀᴅᴍɪɴ ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ.",
            reply_markup=close_markup(),
        )

    if not message.reply_to_message:
        return await message.reply_text(
            "➻ ᴩʟᴇᴀsᴇ ʀᴇᴩʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ ᴛᴏ sᴛᴀʀᴛ ᴩᴜʀɢɪɴɢ ғʀᴏᴍ ᴛʜᴇʀᴇ.",
            reply_markup=close_markup(),
        )

    start_id    = message.reply_to_message.id
    end_id      = message.id
    message_ids = list(range(start_id, end_id + 1))
    total       = len(message_ids)

    try:
        for i in range(0, total, 100):
            await cli.delete_messages(chat_id=chat_id, message_ids=message_ids[i:i + 100])

        await app.send_message(
            chat_id,
            f"➻ {total} ᴍᴇssᴀɢᴇs ᴩᴜʀɢᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )

    except Exception as e:
        await app.send_message(
            chat_id,
            f"<b>ᴇʀʀᴏʀ :</b> <code>{e}</code>",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )



@app.on_message(filters.command("del") & filters.group & ~BANNED_USERS)
@capture_err
async def delete_single_message(cli, message: Message):
    chat_id = message.chat.id

    if not await is_admin(cli, chat_id, message.from_user.id):
        return await message.reply_text(
            "➻ ʏᴏᴜ ɴᴇᴇᴅ ᴛᴏ ʙᴇ ᴀɴ ᴀᴅᴍɪɴ ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ.",
            reply_markup=close_markup(),
        )

    if not message.reply_to_message:
        return await message.reply_text(
            "➻ ᴩʟᴇᴀsᴇ ʀᴇᴩʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴅᴇʟᴇᴛᴇ.",
            reply_markup=close_markup(),
        )

    try:
        await app.send_message(
            chat_id,
            f"➻ ᴍᴇssᴀɢᴇ ᴅᴇʟᴇᴛᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )
        await message.reply_to_message.delete()
        await message.delete()

    except Exception as e:
        await app.send_message(
            chat_id,
            f"<b>ᴇʀʀᴏʀ :</b> <code>{e}</code>",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )


@app.on_message(filters.command("purge") & filters.group & ~BANNED_USERS)
@capture_err
async def purge_messages(cli, message: Message):
    chat_id = message.chat.id

    if not await is_admin(cli, chat_id, message.from_user.id):
        return await message.reply_text(
            "➻ ʏᴏᴜ ɴᴇᴇᴅ ᴛᴏ ʙᴇ ᴀɴ ᴀᴅᴍɪɴ ᴛᴏ ᴜsᴇ ᴛʜɪs ᴄᴏᴍᴍᴀɴᴅ.",
            reply_markup=close_markup(),
        )

    if not message.reply_to_message:
        return await message.reply_text(
            "➻ ᴩʟᴇᴀsᴇ ʀᴇᴩʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ ᴛᴏ sᴛᴀʀᴛ ᴩᴜʀɢɪɴɢ ғʀᴏᴍ ᴛʜᴇʀᴇ.",
            reply_markup=close_markup(),
        )

    start_id    = message.reply_to_message.id
    end_id      = message.id
    message_ids = list(range(start_id, end_id + 1))
    total       = len(message_ids)

    try:
        for i in range(0, total, 100):
            await cli.delete_messages(chat_id=chat_id, message_ids=message_ids[i:i + 100])

        await app.send_message(
            chat_id,
            f"➻ {total} ᴍᴇssᴀɢᴇs ᴩᴜʀɢᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )

    except Exception as e:
        await app.send_message(
            chat_id,
            f"<b>ᴇʀʀᴏʀ :</b> <code>{e}</code>",
            reply_markup=close_markup(),
            parse_mode=ParseMode.HTML,
        )
