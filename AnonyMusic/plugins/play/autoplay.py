from pyrogram import filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

from AnonyMusic import app
from AnonyMusic.utils.database import (
    autoplay_off,
    autoplay_on,
    is_active_chat,
    is_autoplay_on,
    is_commanddelete_on,
)


def _slider_label(is_on: bool) -> str:
    return "ᴀᴜᴛᴏᴘʟᴀʏ  ━━━● ᴏɴ" if is_on else "ᴀᴜᴛᴏᴘʟᴀʏ  ●━━━ ᴏғғ"


def _main_markup(is_on: bool, user_id: int):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                _slider_label(is_on),
                callback_data=f"autoplay_toggle|{user_id}",
            ),
        ],
        [
            InlineKeyboardButton("❔ ʜᴏᴡ ɪᴛ ᴡᴏʀᴋs", callback_data=f"autoplay_how|{user_id}"),
            InlineKeyboardButton("✯ ᴄʟᴏsᴇ ✯", callback_data=f"autoplay_close|{user_id}"),
        ],
    ])


def _how_markup(user_id: int):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("◁ ʙᴀᴄᴋ", callback_data=f"autoplay_back|{user_id}"),
            InlineKeyboardButton("✯ ᴄʟᴏsᴇ ✯", callback_data=f"autoplay_close|{user_id}"),
        ],
    ])


def _main_text(is_on: bool, user_mention: str) -> str:
    status_text = "ᴏɴ ━━━●" if is_on else "●━━━ ᴏғғ"
    return (
        f"🎶 **ᴀᴜᴛᴏᴩʟᴀʏ ᴍᴏᴅᴇ**\n\n"
        f"ᴋᴇᴇᴘ ᴛʜᴇ ᴍᴜsɪᴄ ғʟᴏᴡɪɴɢ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴡʜᴇɴ ʏᴏᴜʀ ǫᴜᴇᴜᴇ ᴇɴᴅs — ᴘᴏᴡᴇʀᴇᴅ ʙʏ sᴍᴀʀᴛ sɪᴍɪʟᴀʀ ᴛʀᴀᴄᴋ ᴍɪxᴇs.\n\n"
        f"• **sᴛᴀᴛᴜs :** `{status_text}`\n"
        f"• **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user_mention}"
    )


@app.on_message(filters.command(["autoplay"]) & filters.group)
async def autoplay_command(client, message):
    if await is_commanddelete_on(message.chat.id):
        try:
            await message.delete()
        except Exception:
            pass

    chat_id = message.chat.id
    if not await is_active_chat(chat_id):
        return await message.reply_text(
            "» ʙᴏᴛ ɪsɴ'ᴛ sᴛʀᴇᴀᴍɪɴɢ ᴏɴ ᴠɪᴅᴇᴏᴄʜᴀᴛ.",
        )

    user_mention = message.from_user.mention if message.from_user else "Admin"
    user_id = message.from_user.id if message.from_user else 0
    is_on = await is_autoplay_on(chat_id)

    await message.reply_text(
        _main_text(is_on, user_mention),
        reply_markup=_main_markup(is_on, user_id),
    )


@app.on_callback_query(filters.regex(r"^autoplay_toggle\|"))
async def autoplay_toggle_cb(client, cb: CallbackQuery):
    chat_id = cb.message.chat.id
    is_on = await is_autoplay_on(chat_id)

    if is_on:
        await autoplay_off(chat_id)
        new_state = False
        alert = "✧ Autoplay OFF ●━━━"
    else:
        await autoplay_on(chat_id)
        new_state = True
        alert = "✦ Autoplay ON ━━━●"

    await cb.edit_message_text(
        _main_text(new_state, cb.from_user.mention),
        reply_markup=_main_markup(new_state, cb.from_user.id),
    )
    await cb.answer(alert, show_alert=False)


@app.on_callback_query(filters.regex(r"^autoplay_how\|"))
async def autoplay_how_cb(client, cb: CallbackQuery):
    user_id = cb.from_user.id
    text = (
        f"❔ **ʜᴏᴡ ᴀᴜᴛᴏᴩʟᴀʏ ᴡᴏʀᴋs**\n\n"
        f"✨ **sᴍᴀʀᴛ ᴠɪʙᴇ ᴍᴀᴛᴄʜɪɴɢ**\n"
        f"ᴊᴀɪsᴇ ʜɪ ᴀᴀᴘᴋᴀ ǫᴜᴇᴜᴇ ᴋʜᴀᴛᴀᴍ ʜᴏᴛᴀ ʜᴀɪ, {app.name} ᴀᴀᴘᴋᴇ ʟᴀsᴛ sᴏɴɢ ᴋᴇ ᴍᴏᴏᴅ ᴀᴜʀ ɢᴇɴʀᴇ ᴋᴇ ʜɪsᴀᴀʙ sᴇ ɴᴇxᴛ ʙᴇsᴛ ᴛʀᴀᴄᴋ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴘʟᴀʏ ᴋᴀʀᴛᴀ ʜᴀɪ.\n\n"
        f"⚡ **ᴋᴇʏ ʜɪɢʜʟɪɢʜᴛs :**\n"
        f"› **ᴢᴇʀᴏ sɪʟᴇɴᴄᴇ **"
        f"› **ᴏɴᴇ-ᴛᴀᴘ ᴄᴏɴᴛʀᴏʟ **"
    )
    await cb.edit_message_text(text, reply_markup=_how_markup(user_id))
    await cb.answer()


@app.on_callback_query(filters.regex(r"^autoplay_back\|"))
async def autoplay_back_cb(client, cb: CallbackQuery):
    chat_id = cb.message.chat.id
    is_on = await is_autoplay_on(chat_id)

    await cb.edit_message_text(
        _main_text(is_on, cb.from_user.mention),
        reply_markup=_main_markup(is_on, cb.from_user.id),
    )
    await cb.answer()


@app.on_callback_query(filters.regex(r"^autoplay_close\|"))
async def autoplay_close_cb(client, cb: CallbackQuery):
    try:
        await cb.message.delete()
    except Exception:
        await cb.answer()


@app.on_callback_query(filters.regex(r"^stream_ap_toggle\|"))
async def stream_autoplay_slider_cb(client, cb: CallbackQuery):
    chat_id = int(cb.data.split("|")[1])
    is_on = await is_autoplay_on(chat_id)

    if is_on:
        await autoplay_off(chat_id)
        new_btn = InlineKeyboardButton(
            text="ᴀᴜᴛᴏᴘʟᴀʏ  ●━━━ ᴏғғ",
            callback_data=f"stream_ap_toggle|{chat_id}",
        )
        alert = "✧ Autoplay OFF ●━━━"
    else:
        await autoplay_on(chat_id)
        new_btn = InlineKeyboardButton(
            text="ᴀᴜᴛᴏᴘʟᴀʏ  ━━━● ᴏɴ",
            callback_data=f"stream_ap_toggle|{chat_id}",
        )
        alert = "✦ Autoplay ON ━━━●"

    await cb.answer(alert, show_alert=False)

    keyboard = cb.message.reply_markup.inline_keyboard
    for row in keyboard:
        for i, btn in enumerate(row):
            if btn.callback_data and btn.callback_data.startswith("stream_ap_toggle|"):
                row[i] = new_btn
                break

    try:
        await cb.message.edit_reply_markup(
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    except Exception:
        pass
