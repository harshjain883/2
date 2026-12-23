from pyrogram.enums import ChatMemberStatus as CMS
from pyrogram.types import Message, CallbackQuery, ChatMemberUpdated, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram import filters

from AnonyMusic import app
from AnonyMusic.utils.welc import gen_welc, add_welcome, is_welcome, remove_welcome

@app.on_message(filters.command("welcome") & ~filters.private)
async def welc_cont(_, message: Message):
    butt = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(text="ᴇɴᴀʙʟᴇ", callback_data="welcome e"),
                InlineKeyboardButton(text="ᴅɪsᴀʙʟᴇ", callback_data="welcome d"),
            ]
        ]
    )
    return await message.reply_text(
        "ᴄʜᴏᴏsᴇ ᴀɴ ᴏᴘᴛɪᴏɴ ғʀᴏᴍ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ :", reply_markup=butt
    )


@app.on_callback_query(filters.regex("welcome"))
#@can_change_info_cb
async def welc_toggle(_, query: CallbackQuery):
    await query.answer()
    cb_data = query.data.strip()
    cb_data = cb_data.split(None, 1)[1]
    if cb_data == "e":
        await add_welcome(query.message.chat.id)
        return await query.edit_message_text(
            f"ᴡᴇʟᴄᴏᴍᴇ ᴍᴇssᴀɢᴇs ᴇɴᴀʙʟᴇᴅ ʙʏ {query.from_user.mention} ɪɴ {query.message.chat.title}."
        )
    elif cb_data == "d":
        await remove_welcome(query.message.chat.id)
        return await query.edit_message_text(
            f"ᴡᴇʟᴄᴏᴍᴇ ᴍᴇssᴀɢᴇs ᴅɪsᴀʙʟᴇᴅ ʙʏ {query.from_user.mention} ɪɴ {query.message.chat.title}."
        )


@app.on_chat_member_updated()
async def welcome_handler(app: app, member: ChatMemberUpdated):
    if not await is_welcome(member.chat.id):
        return

    if (
        member.new_chat_member
        and member.new_chat_member.status not in [CMS.BANNED, CMS.LEFT, CMS.RESTRICTED]
        and not member.old_chat_member
    ):
        try:
            user = (
                member.new_chat_member.user
                if member.new_chat_member
                else member.from_user
            )
            if user.id == app.me.id:
                return
            elif user.is_bot:
                return
        except:
            return

        try:
            try:
                await app.download_media(
                    user.photo.big_file_id, file_name=f"cache/{user.id}.png"
                )
            except:
                return
            welc = await gen_welc(user.id, member.chat.title)

            if user.username:
                username = "@" + user.username
            else:
                username = None

            await app.send_photo(
                chat_id=member.chat.id,
                photo=welc,
                caption=f"<b>Iᴅ :</b> <code>{user.id}</code>\n<b>Nᴀᴍᴇ :</b> {user.mention}\n<b>Usᴇʀɴᴀᴍᴇ :</b> {username}",
            )
        except:
            pass
