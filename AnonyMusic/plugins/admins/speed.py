from pyrogram import filters
from pyrogram.enums import ChatMembersFilter, ParseMode
from pyrogram.types import InlineKeyboardMarkup, Message

from config import BANNED_USERS, adminlist
from AnonyMusic import app
from AnonyMusic.core.call import Anony
from AnonyMusic.misc import SUDOERS, db
from AnonyMusic.utils import AdminRightsCheck
from AnonyMusic.utils.database import (
    get_authuser_names,
    is_active_chat,
    is_nonadmin_chat,
)
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.decorators.language import languageCB
from AnonyMusic.utils.formatters import alpha_to_int
from AnonyMusic.utils.inline import admin_markup, close_markup, speed_markup

checker = []

__MODULE__ = "Sᴘᴇᴇᴅ"
__HELP__ = """
<b><u>sᴘᴇᴇᴅ ᴄᴏᴍᴍᴀɴᴅs :</b></u>

ʏᴏᴜ ᴄᴀɴ ᴄᴏɴᴛʀᴏʟ ᴛʜᴇ ᴘʟᴀʏʙᴀᴄᴋ sᴘᴇᴇᴅ ᴏғ ᴛʜᴇ ᴏɴɢᴏɪɴɢ sᴛʀᴇᴀᴍ. [ᴀᴅᴍɪɴs ᴏɴʟʏ]

/speed or /playback : ғᴏʀ ᴀᴅᴊᴜsᴛɪɴɢ ᴛʜᴇ ᴀᴜᴅɪᴏ ᴘʟᴀʏʙᴀᴄᴋ sᴘᴇᴇᴅ ɪɴ ɢʀᴏᴜᴘ.
/cspeed or /cplayback : ғᴏʀ ᴀᴅᴊᴜsᴛɪɴɢ ᴛʜᴇ ᴀᴜᴅɪᴏ ᴘʟᴀʏʙᴀᴄᴋ sᴘᴇᴇᴅ ɪɴ ᴄʜᴀɴɴᴇʟ.
"""


@app.on_message(
    filters.command(["cspeed", "speed", "cslow", "slow", "playback", "cplayback"])
    & filters.group
    & ~BANNED_USERS
)
@capture_err
@AdminRightsCheck
async def playback(cli, message: Message, chat_id):
    playing = db.get(chat_id)
    if not playing:
        return await message.reply_text("ǫᴜᴇᴜᴇ ᴇᴍᴘᴛʏ.")
    duration_seconds = int(playing[0]["seconds"])
    if duration_seconds == 0:
        return await message.reply_text(
            "» ᴏɴʟʏ ʏᴏᴜᴛᴜʙᴇ sᴛʀᴇᴀᴍ's sᴘᴇᴇᴅ ᴄᴀɴ ʙᴇ ᴄᴏɴᴛʀᴏʟʟᴇᴅ ᴄᴜʀʀᴇɴᴛʟʏ."
        )
    file_path = playing[0]["file"]
    if "downloads" not in file_path:
        return await message.reply_text(
            "» ᴏɴʟʏ ʏᴏᴜᴛᴜʙᴇ sᴛʀᴇᴀᴍ's sᴘᴇᴇᴅ ᴄᴀɴ ʙᴇ ᴄᴏɴᴛʀᴏʟʟᴇᴅ ᴄᴜʀʀᴇɴᴛʟʏ."
        )
    upl = speed_markup(chat_id)
    return await message.reply_text(
        f"<b><u>{app.name} sᴘᴇᴇᴅ ᴄᴏɴᴛʀᴏʟ ᴘᴀɴᴇʟ</b></u>\n\nᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ sᴘᴇᴇᴅ ᴏғ ᴄᴜʀʀᴇɴᴛʟʏ ᴘʟᴀʏɪɴɢ sᴛʀᴇᴀᴍ ᴏɴ ᴠɪᴅᴇᴏᴄʜᴀᴛ.",
        reply_markup=upl,
        parse_mode=ParseMode.HTML,
    )


@app.on_callback_query(filters.regex("SpeedUP") & ~BANNED_USERS)
@languageCB
async def del_back_playlist(client, CallbackQuery):
    callback_data = CallbackQuery.data.strip()
    callback_request = callback_data.split(None, 1)[1]
    chat, speed = callback_request.split("|")
    chat_id = int(chat)
    if not await is_active_chat(chat_id):
        return await CallbackQuery.answer(
            "» ʙᴏᴛ ɪsɴ'ᴛ sᴛʀᴇᴀᴍɪɴɢ ᴏɴ ᴠɪᴅᴇᴏᴄʜᴀᴛ.", show_alert=True
        )
    is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
    if not is_non_admin:
        if CallbackQuery.from_user.id not in SUDOERS:
            if adminlist.get(CallbackQuery.message.chat.id) != None:
                admins = adminlist.get(CallbackQuery.message.chat.id)
            else:
                adminlist[CallbackQuery.message.chat.id] = []
                async for user in app.get_chat_members(
                    CallbackQuery.message.chat.id,
                    filter=ChatMembersFilter.ADMINISTRATORS,
                ):
                    admeme = (
                        await app.get_chat_member(
                            CallbackQuery.message.chat.id, user.user.id
                        )
                    ).privileges
                    if admeme.can_manage_video_chats:
                        adminlist[CallbackQuery.message.chat.id].append(user.user.id)

                authusers = await get_authuser_names(CallbackQuery.message.chat.id)
                for user in authusers:
                    user_id = await alpha_to_int(user)
                    adminlist[CallbackQuery.message.chat.id].append(user_id)
                admins = adminlist.get(CallbackQuery.message.chat.id)

            if CallbackQuery.from_user.id not in admins:
                return await CallbackQuery.answer(
                    "» ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴘᴇʀᴍɪssɪᴏɴs ᴛᴏ ᴍᴀɴᴀɢᴇ ᴠɪᴅᴇᴏ ᴄʜᴀᴛs.\n\nʀᴇʟᴏᴀᴅ ᴀᴅᴍɪɴ ᴄᴀᴄʜᴇ ᴠɪᴀ /reload",
                    show_alert=True,
                )

    playing = db.get(chat_id)
    if not playing:
        return await CallbackQuery.answer("» ǫᴜᴇᴜᴇ ᴇᴍᴘᴛʏ", show_alert=True)
    duration_seconds = int(playing[0]["seconds"])
    if duration_seconds == 0:
        return await CallbackQuery.answer(
            "» ᴏɴʟʏ ʏᴏᴜᴛᴜʙᴇ sᴛʀᴇᴀᴍ's sᴘᴇᴇᴅ ᴄᴀɴ ʙᴇ ᴄᴏɴᴛʀᴏʟʟᴇᴅ ᴄᴜʀʀᴇɴᴛʟʏ.",
            show_alert=True,
        )
    file_path = playing[0]["file"]
    if "downloads" not in file_path:
        return await CallbackQuery.answer(
            "» ᴏɴʟʏ ʏᴏᴜᴛᴜʙᴇ sᴛʀᴇᴀᴍ's sᴘᴇᴇᴅ ᴄᴀɴ ʙᴇ ᴄᴏɴᴛʀᴏʟʟᴇᴅ ᴄᴜʀʀᴇɴᴛʟʏ.",
            show_alert=True,
        )
    checkspeed = (playing[0]).get("speed")
    if checkspeed:
        if str(checkspeed) == str(speed):
            if str(speed) == str("1.0"):
                speed = "ɴᴏʀᴍᴀʟ"
            return await CallbackQuery.answer(
                f"» ʙᴏᴛ ɪs ᴀʟʀᴇᴀᴅʏ ᴘʟᴀʏɪɴɢ ᴏɴ {speed} sᴘᴇᴇᴅ.",
                show_alert=True,
            )
    else:
        if str(speed) == str("1.0"):
            return await CallbackQuery.answer(
                f"» ʙᴏᴛ ɪs ᴀʟʀᴇᴀᴅʏ ᴘʟᴀʏɪɴɢ ᴏɴ ɴᴏʀᴍᴀʟ sᴘᴇᴇᴅ.",
                show_alert=True,
            )
    if chat_id in checker:
        return await CallbackQuery.answer(
            "» ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ...\n\nsᴏᴍᴇᴏɴᴇ ᴇʟsᴇ ɪs ᴛʀʏɪɴɢ ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ sᴘᴇᴇᴅ ᴏғ ᴛʜᴇ sᴛʀᴇᴀᴍ.",
            show_alert=True,
        )
    else:
        checker.append(chat_id)
    try:
        await CallbackQuery.answer("ᴄʜᴀɴɢɪɴɢ sᴘᴇᴇᴅ...", show_alert=True)
    except:
        pass
    mystic = await app.send_message(
        CallbackQuery.message.chat.id,
        text=f"» ᴛʀʏɪɴɢ ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ sᴘᴇᴇᴅ ᴏғ ᴛʜᴇ ᴏɴɢᴏɪɴɢ sᴛʀᴇᴀᴍ...\n\n<b>ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :</b> {CallbackQuery.from_user.mention}",
        parse_mode=ParseMode.HTML,
    )
    try:
        await Anony.speedup_stream(
            chat_id,
            file_path,
            speed,
            playing,
        )
    except:
        if chat_id in checker:
            checker.remove(chat_id)
        return await mystic.edit_text(
            "» ғᴀɪʟᴇᴅ ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ sᴘᴇᴇᴅ ᴏғ ᴛʜᴇ ᴏɴɢᴏɪɴɢ sᴛʀᴇᴀᴍ.",
            reply_markup=close_markup(),
        )
    if chat_id in checker:
        checker.remove(chat_id)
    buttons = admin_markup(chat_id)
    await mystic.edit_text(
        f"» ᴄʜᴀɴɢᴇᴅ ᴛʜᴇ sᴘᴇᴇᴅ ᴏғ ᴛʜᴇ ᴏɴɢᴏɪɴɢ sᴛʀᴇᴀᴍ ᴛᴏ {speed}x\n\n<b>ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :</b> {CallbackQuery.from_user.mention}",
        reply_markup=InlineKeyboardMarkup(buttons),
    )
