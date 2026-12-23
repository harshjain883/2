from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from unidecode import unidecode

import config
from AnonyMusic import app
from AnonyMusic.utils.database import add_served_user, get_assistant


@app.on_chat_join_request(filters.group)
async def got_req(_, message: Message):
    try:
        userbot = await get_assistant(message.chat.id)
        if message.from_user.id == userbot.id:
            return await app.approve_chat_join_request(message.chat.id, message.from_user.id)
    except:
        pass

    try:
        await app.send_photo(
            chat_id=message.from_user.id,
            photo=config.START_IMG_URL,
            caption=f"нєу {message.from_user.first_name},\nтнιѕ ιѕ {app.mention}\n\nғᴇᴇʟ ғʀᴇᴇ ᴛᴏ ᴀᴅᴅ ᴍᴇ ɪɴ ʏᴏᴜʀ ɢʀᴏᴜᴘ's ғᴏʀ ᴘʟᴀʏɪɴɢ sᴏɴɢs ɪɴ ʏᴏᴜʀ ᴠɪᴅᴇᴏᴄʜᴀᴛ.\n\nCʜᴇᴄᴋ Sᴛᴀᴛᴜs Oғ Tʜᴇ Bᴏᴛ's : <a href=https://t.me/FallenAssociation/19>Hᴇʀᴇ</a>",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(text=app.name, user_id=app.id),
                    ],
                ]
            ),
        )
        await add_served_user(message.from_user.id)
    except:
        pass
