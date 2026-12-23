import asyncio
import os
import re
import time

import psutil
from pyrogram import Client, filters
from pyrogram.enums import ChatMembersFilter, ChatType, ParseMode
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    InputMediaVideo,
    Message,
)
from unidecode import unidecode
from ytSearch import VideosSearch

import config
from config import BANNED_USERS, HELPABLE
from AnonyMusic import Telegram, app
from AnonyMusic.misc import _boot_
from AnonyMusic.plugins.sudo.sudoers import sudoers_list
from AnonyMusic.utils.database import (
    add_served_chat,
    add_served_user,
    blacklisted_chats,
    get_assistant,
    get_served_chats,
    get_served_users,
)
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database.mongodatabase import is_banned_user
from AnonyMusic.utils.decorators import languageCB
from AnonyMusic.utils.formatters import get_readable_time, paginate_modules
from AnonyMusic.utils.inline import (
    dead_back_markup,
    dead_help_markup,
    new_gp_panel,
    private_panel,
    start_panel,
)

loop = asyncio.get_running_loop()


PM_START_TEXT = """
<b>нєу</b> {}, 🥀

๏ ᴛʜɪs ɪs {} !
➻ ᴀ ғᴀsᴛ & ᴘᴏᴡᴇʀғᴜʟ ᴛᴇʟᴇɢʀᴀᴍ ᴍᴜsɪᴄ ᴘʟᴀʏᴇʀ ʙᴏᴛ ᴡɪᴛʜ sᴏᴍᴇ ᴀᴡᴇsᴏᴍᴇ ғᴇᴀᴛᴜʀᴇs.

<b><u>Sᴜᴘᴘᴏʀᴛᴇᴅ Pʟᴀᴛғᴏʀᴍs :</b></u> ʏᴏᴜᴛᴜʙᴇ, sᴘᴏᴛɪғʏ, ʀᴇssᴏ, ᴀᴘᴘʟᴇ ᴍᴜsɪᴄ ᴀɴᴅ sᴏᴜɴᴅᴄʟᴏᴜᴅ.
──────────────────
<b>๏ ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʜᴇʟᴩ ʙᴜᴛᴛᴏɴ ᴛᴏ ɢᴇᴛ ɪɴғᴏʀᴍᴀᴛɪᴏɴ ᴀʙᴏᴜᴛ ᴍʏ ᴍᴏᴅᴜʟᴇs ᴀɴᴅ ᴄᴏᴍᴍᴀɴᴅs.</b>
"""

PM_HELP_TEXT = f"""
ᴄʜᴏᴏsᴇ ᴛʜᴇ ᴄᴀᴛᴇɢᴏʀʏ ғᴏʀ ᴡʜɪᴄʜ ʏᴏᴜ ᴡᴀɴɴᴀ ɢᴇᴛ ʜᴇʟᴩ.
ᴀsᴋ ʏᴏᴜʀ ᴅᴏᴜʙᴛs ᴀᴛ <a href={config.SUPPORT_CHAT}>sᴜᴘᴘᴏʀᴛ ᴄʜᴀᴛ</a>

ᴀʟʟ ᴄᴏᴍᴍᴀɴᴅs ᴄᴀɴ ʙᴇ ᴜsᴇᴅ ᴡɪᴛʜ : <code>/</code>
"""


@app.on_message(filters.command("start") & filters.private & ~BANNED_USERS)
async def start_msg(_, message: Message):
    await add_served_user(message.from_user.id)
    if len(message.text.split()) > 1:
        name = message.text.split(None, 1)[1]
        if name[0:4] == "veri":
            return await message.reply_text(
                f"ʜᴇʏ {message.from_user.first_name},\nᴛʜᴀɴᴋs ғᴏʀ ᴠᴇʀɪғʏɪɴɢ ʏᴏᴜʀsᴇʟғ ɪɴ {app.name}, ɴᴏᴡ ʏᴏᴜ ᴄᴀɴ ɢᴏ ʙᴀᴄᴋ ᴀɴᴅ sᴛᴀʀᴛ ᴜsɪɴɢ ᴍᴇ."
            )
        elif name[0:4] == "help":
            text, keyboard = await help_parser()
            return await app.send_photo(
                chat_id=message.chat.id,
                photo=config.START_IMG_URL,
                caption=text,
                reply_markup=keyboard,
                parse_mode=ParseMode.HTML,
                protect_content=True,
            )
        elif name[0:3] == "sud":
            return await sudoers_list(_=_, message=message)
        elif name[0:3] == "lyr":
            query = (str(name)).replace("lyrics_", "", 1)
            lyrical = config.lyrical
            lyrics = lyrical.get(query)
            if lyrics:
                return await Telegram.send_split_text(message, lyrics)
            else:
                return await message.reply_text("ғᴀɪʟᴇᴅ ᴛᴏ ɢᴇᴛ ʟʏʀɪᴄs.")
        elif name[0:3] == "inf":
            m = await message.reply_text("🔎")
            query = (str(name)).replace("info_", "", 1)
            query = f"https://www.youtube.com/watch?v={query}"
            results = VideosSearch(query, limit=1)
            for result in (await results.next())["result"]:
                title = result["title"]
                duration = result["duration"]
                views = result["viewCount"]["short"]
                thumbnail = result["thumbnails"][0]["url"].split("?")[0]
                channellink = result["channel"]["link"]
                channel = result["channel"]["name"]
                link = result["link"]
                published = result["publishedTime"]
            searched_text = f"""
😲 <b>ᴛʀᴀᴄᴋ ɪɴғᴏʀᴍᴀᴛɪᴏɴ</b> 😲

📌 <b>ᴛɪᴛʟᴇ :</b> {title}

⏳ <b>ᴅᴜʀᴀᴛɪᴏɴ :</b> {duration} ᴍɪɴᴜᴛᴇs
👀 <b>ᴠɪᴇᴡs :</b> <code>{views}</code>
⏰ <b>ᴩᴜʙʟɪsʜᴇᴅ ᴏɴ :</b> {published}
📎 <b>ᴄʜᴀɴɴᴇʟ :</b> <a href={channellink}>{channel}</a>

<u><b>🥀 sᴇᴀʀᴄʜ ᴩᴏᴡᴇʀᴇᴅ ʙʏ {app.name}</b></u>
"""
            key = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(text="👀 ʏᴏᴜᴛᴜʙᴇ 👀", url=link),
                        InlineKeyboardButton(text="🥀 sᴜᴩᴩᴏʀᴛ 🥀", url=config.SUPPORT_CHAT),
                    ],
                ]
            )
            await m.delete()
            return await app.send_photo(
                message.chat.id,
                photo=thumbnail,
                caption=searched_text,
                parse_mode=ParseMode.HTML,
                reply_markup=key,
            )
    else:
        out = private_panel()
        return await app.send_photo(
            chat_id=message.chat.id,
            photo=config.START_IMG_URL,
            caption=PM_START_TEXT.format(
                message.from_user.first_name, app.name
            ),
            reply_markup=InlineKeyboardMarkup(out),
            parse_mode=ParseMode.HTML,
            protect_content=True,
        )


@app.on_message(filters.command("start") & filters.group & ~BANNED_USERS)
async def gp_start(_, message: Message):
    out = start_panel()
    uptime = int(time.time() - _boot_)
    return await app.send_photo(
        chat_id=message.chat.id,
        photo=config.START_IMG_URL,
        caption=f"{app.name} ɪs ᴀʟɪᴠᴇ ʙᴀʙʏ.\n\n<b>✫ ᴜᴘᴛɪᴍᴇ :</b> {get_readable_time(uptime)}",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup(out),
        protect_content=True,
        reply_to_message_id=message.id,
    )


@app.on_callback_query(filters.regex("Anony") & ~BANNED_USERS)
@languageCB
async def Anony_cb(_, CallbackQuery):
    callback_data = CallbackQuery.data.strip()
    try:
        cb = callback_data.split(None, 1)[1]
    except:
        return
    key = dead_back_markup()

    if cb == "home":
        try:
            await CallbackQuery.answer()
        except:
            pass
        out = private_panel()
        med = InputMediaPhoto(
            media=config.START_IMG_URL,
            caption=PM_START_TEXT.format(
                CallbackQuery.from_user.first_name, app.name
            ),
            parse_mode=ParseMode.HTML,
        )
        return await CallbackQuery.edit_message_media(
            media=med, reply_markup=InlineKeyboardMarkup(out)
        )
    elif cb == "about":
        uptime = int(time.time() - _boot_)
        process = psutil.Process(os.getpid())
        return await CallbackQuery.answer(
            text=f""" sᴛᴀᴛs :

↬ ᴜᴩᴛɪᴍᴇ : {get_readable_time(uptime)}
↬ ʙᴏᴛ : {round(process.memory_info()[0] / 1024 ** 2)} ᴍʙ
↬ ʀᴀᴍ : {psutil.virtual_memory().percent}%
↬ ᴄᴩᴜ : {psutil.cpu_percent(interval=0.5)}%
↬ ᴅɪsᴋ : {psutil.disk_usage("/").percent}%
↬ ᴄʜᴀᴛs : {len(await get_served_chats()) + 1500}
↬ ᴜsᴇʀs : {len(await get_served_users()) + 4697}
""",
            show_alert=True,
        )
    elif cb == "source":
        try:
            await CallbackQuery.answer()
        except:
            pass
        med = InputMediaVideo(
            media="https://te.legra.ph/file/c29f0c8fb1e15af5d6528.mp4",
            has_spoiler=True,
            supports_streaming=True,
        )
        butt = dead_back_markup()
        return await CallbackQuery.edit_message_media(media=med, reply_markup=butt)


async def help_parser(keyboard=None):
    if not keyboard:
        keyboard = InlineKeyboardMarkup(paginate_modules(0, HELPABLE, "help"))
    return (
        PM_HELP_TEXT,
        keyboard,
    )


@app.on_callback_query(filters.regex("help_menu") & ~BANNED_USERS)
@languageCB
@capture_err
async def Anony_help(_, CallbackQuery):
    text, keyboard = await help_parser()
    await CallbackQuery.edit_message_text(
        text=text,
        reply_markup=keyboard,
    )


@app.on_callback_query(filters.regex("support") & ~BANNED_USERS)
@languageCB
async def support(client, CallbackQuery):
    await CallbackQuery.edit_message_text(
        text="ʜᴇʀᴇ ᴀʀᴇ sᴏᴍᴇ ɪᴍᴘᴏʀᴛᴀɴᴛ ʟɪɴᴋs",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(text="ꜱᴜᴘᴘᴏʀᴛ", callback_data="Anony source"),
              InlineKeyboardButton(text="ᴜᴘᴅᴀᴛᴇs", callback_data="Anony source"),],
            [InlineKeyboardButton(text="◁", callback_data=f"Anony home")]]
        ),
    )


@app.on_message(filters.command("help") & ~BANNED_USERS)
async def pm_help(_, message: Message):
    if message.chat.type == ChatType.PRIVATE:
        text, keyboard = await help_parser()
        return await app.send_photo(
            chat_id=message.chat.id,
            photo=config.START_IMG_URL,
            caption=text,
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML,
            protect_content=True,
        )
    else:
        ikm = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        text="ʜᴇʟᴘ", url=f"https://t.me/{app.username}?start=help"
                    )
                ]
            ]
        )
        return await message.reply_photo(
            photo=config.START_IMG_URL,
            caption="ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ ᴛᴏ ɢᴇᴛ ᴍʏ ʜᴇʟᴘ ᴍᴇɴᴜ ɪɴ ʏᴏᴜʀ ᴘᴍ.",
            reply_markup=ikm,
            parse_mode=ParseMode.HTML,
        )


@app.on_callback_query(filters.regex(r"help_(.*?)") & ~BANNED_USERS)
async def help_button(_, query: CallbackQuery):
    mod_match = re.match(r"help_module\((.+?)\)", query.data)
    prev_match = re.match(r"help_prev\((.+?)\)", query.data)
    next_match = re.match(r"help_next\((.+?)\)", query.data)
    back_match = re.match(r"help_back", query.data)
    create_match = re.match(r"help_create", query.data)
    key = dead_help_markup()
    if mod_match:
        module = (mod_match.group(1)).replace(" ", "_")
        text = (
            f"<b>Hᴇʀᴇ Is Tʜᴇ Hᴇʟᴘ Fᴏʀ {HELPABLE[module].__MODULE__} Mᴏᴅᴜʟᴇ :</b>\n────────────────────────\n"
            + HELPABLE[module].__HELP__
        )
        await query.edit_message_text(
            text=text,
            reply_markup=key,
            parse_mode=ParseMode.HTML,
        )
    elif prev_match:
        curr_page = int(prev_match.group(1))
        await query.edit_message_text(
            text=PM_HELP_TEXT,
            reply_markup=InlineKeyboardMarkup(
                paginate_modules(curr_page - 1, HELPABLE, "help")
            ),
            parse_mode=ParseMode.HTML,
        )
    elif next_match:
        next_page = int(next_match.group(1))
        await query.edit_message_text(
            text=PM_HELP_TEXT,
            reply_markup=InlineKeyboardMarkup(
                paginate_modules(next_page + 1, HELPABLE, "help")
            ),
            parse_mode=ParseMode.HTML,
        )
    elif back_match:
        await query.edit_message_text(
            text=PM_HELP_TEXT,
            reply_markup=InlineKeyboardMarkup(paginate_modules(0, HELPABLE, "help")),
            parse_mode=ParseMode.HTML,
        )
    elif create_match:
        text, keyboard = await help_parser()
        await query.edit_message_text(
            text=text,
            reply_markup=keyboard,
            parse_mode=ParseMode.HTML,
        )

    return await query.answer()


@app.on_message(filters.new_chat_members, group=2)
async def welcome(_, message: Message):
    await add_served_chat(message.chat.id)
    for member in message.new_chat_members:
        if await is_banned_user(member.id):
            try:
                await message.chat.ban_member(member.id)
            except:
                pass
        if member.id == app.id:
            if message.chat.type != ChatType.SUPERGROUP:
                await message.reply_text(
                    f"🎄 <b>sᴜᴘᴇʀɢʀᴏᴜᴘ ɴᴇᴇᴅᴇᴅ</b> 🎄\n\nᴘʟᴇᴀsᴇ ᴄᴏɴᴠᴇʀᴛ ʏᴏᴜʀ <b>ɢʀᴏᴜᴘ</b> ᴛᴏ <b>sᴜᴘᴇʀɢʀᴏᴜᴘ</b> ᴀɴᴅ ᴛʜᴇɴ ᴀᴅᴅ ᴍᴇ ᴀɢᴀɪɴ.\n\n<b>ʜᴏᴡ ᴛᴏ ᴍᴀᴋᴇ sᴜᴘᴇʀɢʀᴏᴜᴘ ?</b>\n- ᴍᴀᴋᴇ ʏᴏᴜʀ ɢʀᴏᴜᴘ's ᴄʜᴀᴛ ʜɪsᴛᴏʀʏ <b>ᴠɪsɪʙʟᴇ</b> ᴏɴᴄᴇ.",
                    parse_mode=ParseMode.HTML,
                )
                return await app.leave_chat(message.chat.id)
            if message.chat.id in await blacklisted_chats():
                await message.reply_text(
                    text=f"<b>↝ ʙʟᴀᴄᴋʟɪsᴛᴇᴅ ᴄʜᴀᴛ ↜</b>\n\nᴛʜɪs ᴄʜᴀᴛ ɪs ʙʟᴀᴄᴋʟɪsᴛᴇᴅ ᴏɴ {app.name} ᴅᴀᴛᴀʙᴀsᴇ.\nʀᴇǫᴜᴇsᴛ ᴀ <a href=https://t.me/{app.username}?start=sudolist>sᴜᴅᴏ ᴜsᴇʀ</a> ᴛᴏ ᴜɴʙʟᴀᴄᴋʟɪsᴛ ʏᴏᴜʀ ᴄʜᴀᴛ ᴏʀ ᴠɪsɪᴛ <a href={config.SUPPORT_CHAT}>sᴜᴘᴘᴏʀᴛ ᴄʜᴀᴛ.</a>",
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True,
                )
                return await app.leave_chat(message.chat.id)
        if app.username.lower() in config.BOT_USERNAMES:
            if message.chat.id != config.LOGGER_ID:
                async for bot in app.get_chat_members(message.chat.id, filter=ChatMembersFilter.BOTS):
                    try:
                        if bot.user.username.lower() in config.BOT_USERNAMES and bot.user.id != app.id:
                            await app.send_message(
                                chat_id=message.chat.id,
                                text=f"<u><b>{app.name}'s ᴀʙᴜsᴇ ᴘʀᴏᴛᴇᴄᴛɪᴏɴ</b></u>\n\nᴘʟᴇᴀsᴇ ᴍᴀɪɴᴛᴀɪɴ ᴛʜᴇ ᴅɪɢɴɪᴛʏ ᴀɴᴅ ᴜsᴀɢᴇ ᴏғ ᴛʜᴇ ʙᴏᴛs, ᴀᴅᴅ ᴏɴʟʏ ᴏɴᴇ ᴍᴜsɪᴄ ʙᴏᴛ ɪɴ ʏᴏᴜʀ ᴄʜᴀᴛ.",
                                disable_web_page_preview=True,
                                protect_content=True,
                            )
                            await app.leave_chat(message.chat.id)
                            break
                    except:
                        pass


@app.on_message(filters.new_chat_members, group=1)
async def new_gp(_, message: Message):
    for member in message.new_chat_members:
        if member.id == app.id:
            out = new_gp_panel()
            await app.send_video(
                chat_id=message.chat.id,
                video="https://te.legra.ph/file/f697ec286ea0621eb60a5.mp4",
                caption=f"ʜᴇʏ {message.from_user.first_name},\nᴛʜɪs ɪs {app.name}\n\nᴛʜᴀɴᴋs ғᴏʀ ᴀᴅᴅɪɴɢ ᴍᴇ ɪɴ {message.chat.title}, {app.name} ᴄᴀɴ ɴᴏᴡ ᴩʟᴀʏ sᴏɴɢs ɪɴ ᴛʜɪs ᴄʜᴀᴛ.",
                reply_markup=InlineKeyboardMarkup(out),
                protect_content=True,
                reply_to_message_id=message.id,
            )
            msg = f"<b>✫ ɴᴇᴡ ɢʀᴏᴜᴘ :</b>\nɪᴅ : <code>{message.chat.id}</code>\nɴᴀᴍᴇ : {unidecode(message.chat.title)}"
            if message.chat.username:
                msg += f"\nᴜsᴇʀɴᴀᴍᴇ : @{message.chat.username}"
            msg += f"\n\nᴀᴅᴅᴇᴅ ʙʏ : {unidecode(message.from_user.mention)} | <code>{message.from_user.id}</code>"
            try:
                await app.send_message(
                    chat_id=config.LOGGER_ID,
                    text=msg,
                    parse_mode=ParseMode.HTML,
                    reply_markup=InlineKeyboardMarkup(
                        [
                            [
                                InlineKeyboardButton(
                                    text=message.from_user.first_name,
                                    user_id=message.from_user.id,
                                )
                            ]
                        ]
                    ),
                )
            except:
                await app.send_message(
                    chat_id=config.LOGGER_ID, text=msg, parse_mode=ParseMode.HTML
                )
            await add_served_chat(message.chat.id)
            await message.stop_propagation()

@app.on_message(filters.left_chat_member)
async def on_left_chat_member(_, message: Message):
    if message.left_chat_member.id == app.id:
        remove_by = message.from_user.mention if message.from_user else "ᴜɴᴋɴᴏᴡɴ ᴜsᴇʀ"
        username = ("@" + message.chat.username) if message.chat.username else "Private Chat"
        anonbsdiwala = f"✫ <b><u>ʟᴇғᴛ ɢʀᴏᴜᴘ</u></b> :\n\n<b>ᴄʜᴀᴛ ɪᴅ :</b> {message.chat.id}\n<b>ᴄʜᴀᴛ ᴜsᴇʀɴᴀᴍᴇ :</b> {username}\n<b>ᴄʜᴀᴛ ᴛɪᴛʟᴇ :</b> {message.chat.title}\n\n<b>ʀᴇᴍᴏᴠᴇᴅ ʙʏ :</b> {remove_by}"
        butt = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        text=message.from_user.first_name if message.from_user.first_name else "Unknown",
                        user_id=message.from_user.id,
                    ),
                ],
            ]
        )
        await app.send_message(
            chat_id=config.LOGGER_ID,
            text=anonbsdiwala,
            reply_markup=butt,
            parse_mode=ParseMode.HTML,
        )
        await message.stop_propagation()
