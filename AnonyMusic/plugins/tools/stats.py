import platform
from sys import version as pyver

import psutil
from pyrogram import __version__ as pyrover
from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.errors import MessageIdInvalid
from pyrogram.types import InputMediaPhoto, Message
from pytgcalls.__version__ import __version__ as pytgver

import config
from config import BANNED_USERS
from AnonyMusic import app
from AnonyMusic.core.userbot import assistants
from AnonyMusic.misc import SUDOERS, pymongodb
from AnonyMusic.plugins import ALL_MODULES
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.database import get_served_chats, get_served_users, get_sudoers
from AnonyMusic.utils.decorators.language import language, languageCB
from AnonyMusic.utils.inline.stats import back_stats_buttons, stats_buttons


@app.on_message(filters.command(["stats", "gstats"]) & filters.group & SUDOERS)
@language
@capture_err
async def stats_global(_, message: Message):
    upl = stats_buttons(True if message.from_user.id in SUDOERS else False)
    await message.reply_photo(
        photo=config.STATS_IMG_URL,
        caption=f"ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ ᴛᴏ ᴄʜᴇᴄᴋ ᴛʜᴇ sᴛᴀᴛs ᴏғ {app.name}.",
        reply_markup=upl,
    )


@app.on_callback_query(filters.regex("stats_back") & ~BANNED_USERS)
@languageCB
async def home_stats(_, CallbackQuery):
    upl = stats_buttons(True if CallbackQuery.from_user.id in SUDOERS else False)
    await CallbackQuery.edit_message_text(
        text=f"ᴄʟɪᴄᴋ ᴏɴ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ʙᴇʟᴏᴡ ᴛᴏ ᴄʜᴇᴄᴋ ᴛʜᴇ sᴛᴀᴛs ᴏғ {app.name}.",
        reply_markup=upl,
    )


@app.on_callback_query(filters.regex("TopOverall") & ~BANNED_USERS)
@languageCB
async def overall_stats(_, CallbackQuery):
    upl = back_stats_buttons()
    try:
        await CallbackQuery.answer()
    except:
        pass
    await CallbackQuery.edit_message_text(
        f"ɢᴇᴛᴛɪɴɢ {app.name} sᴛᴀᴛs ᴀɴᴅ ɪɴғᴏʀᴍᴀᴛɪᴏɴ...\n\nɪᴛ ᴍᴀʏ ᴛᴀᴋᴇ ᴀ ᴡʜɪʟᴇ, ᴘʟᴇᴀsᴇ ʜᴏʟᴅ ᴏɴ..."
    )
    served_chats = len(await get_served_chats())
    served_users = len(await get_served_users())
    blocked = len(BANNED_USERS)
    sudoers = len(SUDOERS)
    mod = len(ALL_MODULES)
    assistant = len(assistants)
    song = config.SONG_DOWNLOAD_DURATION
    play_duration = config.DURATION_LIMIT_MIN

    text = f"""<b><u>{app.name} sᴛᴀᴛs ᴀɴᴅ ɪɴғᴏʀᴍᴀᴛɪᴏɴ :</u></b>

<b>ᴀssɪsᴛᴀɴᴛs :</b> <code>{assistant}</code>
<b>ʙʟᴏᴄᴋᴇᴅ :</b> <code>{blocked}</code>
<b>ᴄʜᴀᴛs:</b> <code>{served_chats}</code>
<b>ᴜsᴇʀs :</b> <code>{served_users}</code>
<b>ᴍᴏᴅᴜʟᴇs :</b> <code>{mod}</code>
<b>sᴜᴅᴏᴇʀs :</b> <code>{sudoers}</code>

<b>ᴘʟᴀʏ ᴅᴜʀᴀᴛɪᴏɴ ʟɪᴍɪᴛ :</b> {play_duration} ᴍɪɴᴜᴛᴇs
<b>sᴏɴɢ ᴅᴏᴡɴʟᴏᴀᴅ ʟɪᴍɪᴛ :</b> {song} ᴍɪɴᴜᴛᴇs"""
    med = InputMediaPhoto(
        media=config.STATS_IMG_URL, caption=text, parse_mode=ParseMode.HTML
    )
    try:
        await CallbackQuery.edit_message_media(media=med, reply_markup=upl)
    except MessageIdInvalid:
        await CallbackQuery.message.reply_photo(
            photo=config.STATS_IMG_URL,
            caption=text,
            parse_mode=ParseMode.HTML,
            reply_markup=upl,
        )


@app.on_callback_query(filters.regex("bot_stats_sudo"))
@languageCB
async def overall_stats(_, CallbackQuery):
    if CallbackQuery.from_user.id not in SUDOERS:
        return await CallbackQuery.answer(
            "ᴛʜɪs ʙᴜᴛᴛᴏɴ ɪs ᴏɴʟʏ ғᴏʀ sᴜᴅᴏᴇʀs.", show_alert=True
        )
    upl = back_stats_buttons()
    try:
        await CallbackQuery.answer()
    except:
        pass
    await CallbackQuery.edit_message_text(
        f"ɢᴇᴛᴛɪɴɢ {app.name} sᴛᴀᴛs ᴀɴᴅ ɪɴғᴏʀᴍᴀᴛɪᴏɴ...\n\nɪᴛ ᴍᴀʏ ᴛᴀᴋᴇ ᴀ ᴡʜɪʟᴇ, ᴘʟᴇᴀsᴇ ʜᴏʟᴅ ᴏɴ..."
    )
    sc = platform.system()
    p_core = psutil.cpu_count(logical=False)
    t_core = psutil.cpu_count(logical=True)
    ram = str(round(psutil.virtual_memory().total / (1024.0**3))) + " ɢʙ"
    try:
        cpu_freq = psutil.cpu_freq().current
        if cpu_freq >= 1000:
            cpu_freq = f"{round(cpu_freq / 1000, 2)}ɢʜᴢ"
        else:
            cpu_freq = f"{round(cpu_freq, 2)}ᴍʜᴢ"
    except:
        cpu_freq = "ғᴀɪʟᴇᴅ ᴛᴏ ғᴇᴛᴄʜ"
    hdd = psutil.disk_usage("/")
    total = hdd.total / (1024.0**3)
    total = str(total)
    used = hdd.used / (1024.0**3)
    used = str(used)
    free = hdd.free / (1024.0**3)
    free = str(free)
    mod = len(ALL_MODULES)
    call = pymongodb.command("dbstats")
    datasize = call["dataSize"] / 1024
    datasize = str(datasize)
    storage = call["storageSize"] / 1024
    objects = call["objects"]
    collections = call["collections"]
    served_chats = len(await get_served_chats())
    served_users = len(await get_served_users())
    blocked = len(BANNED_USERS)
    sudoers = len(await get_sudoers())
    text = f""" <b><u>{app.name} sᴛᴀᴛs ᴀɴᴅ ɪɴғᴏʀᴍᴀᴛɪᴏɴ :</u></b>

<b>ᴍᴏᴅᴜʟᴇs :</b> <code>{mod}</code>
<b>ᴘʟᴀᴛғᴏʀᴍ :</b> <code>{sc}</code>
<b>ʀᴀᴍ :</b> <code>{ram}</code>
<b>ᴘʜʏsɪᴄᴀʟ ᴄᴏʀᴇs :</b> <code>{p_core}</code>
<b>ᴛᴏᴛᴀʟ ᴄᴏʀᴇs :</b> <code>{t_core}</code>
<b>ᴄᴘᴜ ғʀᴇǫᴜᴇɴᴄʏ :</b> <code>{cpu_freq}</code>

<b>ᴘʏᴛʜᴏɴ :</b> <code>{pyver.split()[0]}</code>
<b>ᴘʏʀᴏɢʀᴀᴍ :</b> <code>{pyrover}</code>
<b>ᴘʏ-ᴛɢᴄᴀʟʟs :</b> <code>{pytgver}</code>

<b>sᴛᴏʀᴀɢᴇ ᴀᴠᴀɪʟᴀʙʟᴇ :</b> <code>{total[:4]} ɢɪʙ</code>
<b>sᴛᴏʀᴀɢᴇ ᴜsᴇᴅ :</b> <code>{used[:4]} ɢɪʙ</code>
<b>sᴛᴏʀᴀɢᴇ ʟᴇғᴛ :</b> <code>{free[:4]} ɢɪʙ</code>

<b>sᴇʀᴠᴇᴅ ᴄʜᴀᴛs :</b> <code>{served_chats}</code>
<b>sᴇʀᴠᴇᴅ ᴜsᴇʀs :</b> <code>{served_users}</code>
<b>ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs :</b> <code>{blocked}</code>
<b>sᴜᴅᴏ ᴜsᴇʀs :</b> <code>{sudoers}</code>

<b>ᴛᴏᴛᴀʟ ᴅʙ sɪᴢᴇ :</b> <code>{datasize[:6]} ᴍʙ</code>
<b>ᴛᴏᴛᴀʟ ᴅʙ sᴛᴏʀᴀɢᴇ :</b> <code>{storage} ᴍʙ</code>
<b>ᴛᴏᴛᴀʟ ᴅʙ ᴄᴏʟʟᴇᴄᴛɪᴏɴs :</b> <code>{collections}</code>
<b>ᴛᴏᴛᴀʟ ᴅʙ ᴋᴇʏs :</b> <code>{objects}</code>
    """
    med = InputMediaPhoto(
        media=config.STATS_IMG_URL, caption=text, parse_mode=ParseMode.HTML
    )
    try:
        await CallbackQuery.edit_message_media(media=med, reply_markup=upl)
    except MessageIdInvalid:
        await CallbackQuery.message.reply_photo(
            photo=config.STATS_IMG_URL,
            caption=text,
            parse_mode=ParseMode.HTML,
            reply_markup=upl,
        )
