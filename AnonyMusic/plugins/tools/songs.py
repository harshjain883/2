import os
import re

from pykeyboard import InlineKeyboard
from pyrogram import filters
from pyrogram.enums import ChatAction
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaAudio,
    InputMediaVideo,
    Message,
)

from AnonyMusic import YouTube, app
from AnonyMusic.utils.decorators.language import language, languageCB
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.formatters import convert_bytes
from AnonyMusic.utils.inline.song import song_markup
from config import BANNED_USERS, SONG_DOWNLOAD_DURATION_LIMIT

__MODULE__ = "Sᴏɴɢ"
__HELP__ = """
<b><u>sᴏɴɢ ᴅᴏᴡɴʟᴏᴀᴅ</b></u>

/song [sᴏɴɢ ɴᴀᴍᴇ/ʏᴛ ᴜʀʟ] : ᴅᴏᴡɴʟᴏᴀᴅ ᴀɴʏ ᴛʀᴀᴄᴋ ғʀᴏᴍ ʏᴏᴜᴛᴜʙᴇ ɪɴ ᴍᴘ3 ᴏʀ ᴍᴘ4 ғᴏʀᴍᴀᴛs.
"""


@app.on_message(filters.command(["song", "vsong", "video"]) & ~BANNED_USERS)
@language
@capture_err
async def song_commad_private(client, message: Message):
    try:
        await message.delete()
    except Exception:
        pass

    url = await YouTube.url(message)
    if url:
        if not await YouTube.exists(url):
            return await message.reply_text(
                "» ᴛʜᴀᴛ ᴜʀʟ ᴅᴏᴇsɴ'ᴛ ʙᴇʟᴏɴɢ ᴛᴏ ᴀ ʏᴏᴜᴛᴜʙᴇ ᴠɪᴅᴇᴏ."
            )
        mystic = await message.reply_text("» sᴇᴀʀᴄʜɪɴɢ, ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ...")
        try:
            title, duration_min, duration_sec, thumbnail, vidid = await YouTube.details(
                url
            )
        except Exception:
            return await mystic.edit_text("» ғᴀɪʟᴇᴅ ᴛᴏ ғᴇᴛᴄʜ.")
    else:
        if len(message.command) < 2:
            return await message.reply_text(
                "**ᴇxᴀᴍᴘʟᴇ :**\n\n/song [sᴏɴɢ ɴᴀᴍᴇ ᴏʀ ʏᴏᴜᴛᴜʙᴇ ᴜʀʟ]"
            )
        mystic = await message.reply_text("» sᴇᴀʀᴄʜɪɴɢ, ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ...")
        query = message.text.split(None, 1)[1].strip()
        try:
            title, duration_min, duration_sec, thumbnail, vidid = await YouTube.details(
                query
            )
        except Exception:
            return await mystic.edit_text("» ғᴀɪʟᴇᴅ ᴛᴏ ғᴇᴛᴄʜ.")

    if not vidid or str(duration_min) == "None" or not duration_min:
        return await mystic.edit_text(
            "» ʟɪᴠᴇ sᴛʀᴇᴀᴍ's ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ɪsɴ'ᴛ sᴜᴘᴘᴏʀᴛᴇᴅ ʏᴇᴛ."
        )
    if int(duration_sec or 0) > SONG_DOWNLOAD_DURATION_LIMIT:
        return await mystic.edit_text(
            f"» ᴛʀᴀᴄᴋs ʟᴏɴɢᴇʀ ᴛʜᴀɴ {duration_min}ᴍɪɴᴜᴛᴇs ᴀʀᴇɴ'ᴛ ᴀʟʟᴏᴡᴇᴅ ᴛᴏ ᴅᴏᴡɴʟᴏᴀᴅ ᴏɴ {app.name}."
        )

    buttons = song_markup(vidid)
    try:
        await mystic.delete()
    except Exception:
        pass
    return await message.reply_photo(
        thumbnail,
        caption=f"**ᴛɪᴛʟᴇ :** {title}\n\nᴘʟᴇᴀsᴇ sᴇʟᴇᴄᴛ ᴛʜᴇ ᴛʏᴘᴇ ɪɴ ᴡʜɪᴄʜ ʏᴏᴜ ᴡᴀɴɴᴀ ᴅᴏᴡɴʟᴏᴀᴅ.",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@app.on_callback_query(filters.regex(pattern=r"^song_back") & ~BANNED_USERS)
@languageCB
async def songs_back_helper(_, CallbackQuery: CallbackQuery):
    if not CallbackQuery.data:
        return
    parts = CallbackQuery.data.strip().split(None, 1)
    if len(parts) < 2:
        return
    _, vidid = parts[1].split("|")
    buttons = song_markup(vidid)
    try:
        return await CallbackQuery.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    except Exception:
        return


@app.on_callback_query(filters.regex(pattern=r"^song_helper") & ~BANNED_USERS)
@languageCB
async def song_helper_cb(_, CallbackQuery: CallbackQuery):
    if not CallbackQuery.data:
        return
    parts = CallbackQuery.data.strip().split(None, 1)
    if len(parts) < 2:
        return
    stype, vidid = parts[1].split("|")
    try:
        await CallbackQuery.answer(
            "» ᴘʟᴇᴀsᴇ ᴡᴀɪᴛ...\n\nɢᴇᴛᴛɪɴɢ ғᴏʀᴍᴀᴛs ғʀᴏᴍ ᴀᴘɪ...",
            show_alert=False,
        )
    except Exception:
        pass

    try:
        formats_available, _ = await YouTube.formats(vidid, True)
    except Exception:
        formats_available = []

    keyboard = InlineKeyboard()
    if stype == "audio":
        done: list[str] = []
        for x in formats_available or []:
            check = str(x.get("format") or "")
            if "audio" in check and x.get("filesize") is not None:
                form = str(x.get("format_note") or "Audio").title()
                if form in done:
                    continue
                done.append(form)
                sz = convert_bytes(x["filesize"])
                fom = x.get("format_id")
                keyboard.row(
                    InlineKeyboardButton(
                        text=f"{form} ǫᴜᴀʟɪᴛʏ : {sz}",
                        callback_data=f"song_download {stype}|{fom}|{vidid}",
                    )
                )
        # Fallback direct API audio button if API /formats returned empty
        if not done:
            keyboard.row(
                InlineKeyboardButton(
                    text="ᴀᴜᴅɪᴏ ( ᴍᴘ3 )",
                    callback_data=f"song_download audio|bestaudio|{vidid}",
                )
            )
    else:
        allowed_ids = {160, 133, 134, 135, 136, 137, 298, 299, 264, 304, 266}
        added_video = False
        for x in formats_available or []:
            check = str(x.get("format") or "")
            if x.get("filesize") is None:
                continue
            try:
                fmt_id = int(x.get("format_id"))
            except (TypeError, ValueError):
                continue
            if fmt_id not in allowed_ids:
                continue
            sz = convert_bytes(x["filesize"])
            ap = check.split("-")[1] if "-" in check else check
            keyboard.row(
                InlineKeyboardButton(
                    text=f"{ap} : {sz}",
                    callback_data=f"song_download {stype}|{fmt_id}|{vidid}",
                )
            )
            added_video = True
        # Fallback direct API video button if API /formats returned empty
        if not added_video:
            keyboard.row(
                InlineKeyboardButton(
                    text="ᴠɪᴅᴇᴏ ( ᴍᴘ4 )",
                    callback_data=f"song_download video|best|{vidid}",
                )
            )

    keyboard.row(
        InlineKeyboardButton(
            text="ʙᴀᴄᴋ",
            callback_data=f"song_back {stype}|{vidid}",
        ),
        InlineKeyboardButton(text="ᴄʟᴏsᴇ", callback_data="close"),
    )
    try:
        return await CallbackQuery.edit_message_reply_markup(reply_markup=keyboard)
    except Exception:
        return


@app.on_callback_query(filters.regex(pattern=r"^song_download") & ~BANNED_USERS)
@languageCB
async def song_download_cb(_, CallbackQuery: CallbackQuery):
    if not CallbackQuery.data or not CallbackQuery.message:
        return
    try:
        await CallbackQuery.answer("» ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ᴠɪᴀ ᴀᴘɪ...")
    except Exception:
        pass

    parts = CallbackQuery.data.strip().split(None, 1)
    if len(parts) < 2:
        return
    stype, format_id, vidid = parts[1].split("|")
    mystic = await CallbackQuery.edit_message_text(
        "» ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ...\n\nᴘʟᴇᴀsᴇ ʜᴏʟᴅ ᴏɴ..."
    )
    yturl = f"https://www.youtube.com/watch?v={vidid}"

    # Fetch metadata directly from YouTube API (youtube.py) instead of yt-dlp
    try:
        api_title, _, duration_sec, _, _ = await YouTube.details(yturl, videoid=vidid)
    except Exception:
        api_title, duration_sec = None, 0

    raw_title = str(api_title or "Track").title()
    clean_title = re.sub(r"\W+", " ", raw_title).strip() or "Track"
    duration = int(duration_sec or 0)
    performer = app.name
    api_fmt = None if format_id in ("best", "bestaudio", "None", "") else format_id

    thumb_image_path = None
    try:
        thumb_image_path = await CallbackQuery.message.download()
    except Exception:
        thumb_image_path = None

    if stype == "video":
        photo_obj = getattr(CallbackQuery.message, "photo", None)
        width = getattr(photo_obj, "width", 1280) or 1280
        height = getattr(photo_obj, "height", 720) or 720
        try:
            file_path, _ = await YouTube.download(
                yturl,
                mystic,
                videoid=vidid,
                songvideo=True,
                format_id=api_fmt,
                title=clean_title,
            )
        except Exception as e:
            return await mystic.edit_text(
                f"ғᴀɪʟᴇᴅ ᴛᴏ ᴅᴏᴡɴʟᴏᴀᴅ ᴠɪᴅᴇᴏ ғʀᴏᴍ ᴀᴘɪ.\n\nʀᴇᴀsᴏɴ : `{e}`"
            )
        if not file_path or not os.path.isfile(file_path):
            return await mystic.edit_text("» ғᴀɪʟᴇᴅ ᴛᴏ ᴅᴏᴡɴʟᴏᴀᴅ ᴠɪᴅᴇᴏ ғɪʟᴇ ғʀᴏᴍ ᴀᴘɪ.")

        med = InputMediaVideo(
            media=file_path,
            duration=duration,
            width=width,
            height=height,
            thumb=thumb_image_path,
            caption=clean_title,
            supports_streaming=True,
        )
        await mystic.edit_text("» ᴜᴘʟᴏᴀᴅɪɴɢ...\n\nᴘʟᴇᴀsᴇ ʜᴏʟᴅ ᴏɴ...")
        try:
            await app.send_chat_action(
                chat_id=CallbackQuery.message.chat.id,
                action=ChatAction.UPLOAD_VIDEO,
            )
        except Exception:
            pass
        try:
            await CallbackQuery.edit_message_media(media=med)
        except Exception:
            return await mystic.edit_text(
                "» ғᴀɪʟᴇᴅ ᴛᴏ ᴜᴘʟᴏᴀᴅ ᴛʜᴇ ᴅᴏᴡɴʟᴏᴀᴅ ᴛʀᴀᴄᴋ ᴏɴ ᴛᴇʟᴇɢʀᴀᴍ sᴇʀᴠᴇʀs."
            )
        finally:
            if os.path.isfile(file_path):
                try:
                    os.remove(file_path)
                except Exception:
                    pass
            if thumb_image_path and os.path.isfile(thumb_image_path):
                try:
                    os.remove(thumb_image_path)
                except Exception:
                    pass

    elif stype == "audio":
        try:
            filename, _ = await YouTube.download(
                yturl,
                mystic,
                videoid=vidid,
                songaudio=True,
                format_id=api_fmt,
                title=clean_title,
            )
        except Exception as e:
            return await mystic.edit_text(
                f"ғᴀɪʟᴇᴅ ᴛᴏ ᴅᴏᴡɴʟᴏᴀᴅ ᴀᴜᴅɪᴏ ғʀᴏᴍ ᴀᴘɪ.\n\nʀᴇᴀsᴏɴ : `{e}`"
            )
        if not filename or not os.path.isfile(filename):
            return await mystic.edit_text("» ғᴀɪʟᴇᴅ ᴛᴏ ᴅᴏᴡɴʟᴏᴀᴅ ᴀᴜᴅɪᴏ ғɪʟᴇ ғʀᴏᴍ ᴀᴘɪ.")

        med = InputMediaAudio(
            media=filename,
            caption=clean_title,
            thumb=thumb_image_path,
            title=clean_title,
            performer=performer,
        )
        await mystic.edit_text("» ᴜᴘʟᴏᴀᴅɪɴɢ...\n\nᴘʟᴇᴀsᴇ ʜᴏʟᴅ ᴏɴ...")
        try:
            await app.send_chat_action(
                chat_id=CallbackQuery.message.chat.id,
                action=ChatAction.UPLOAD_AUDIO,
            )
        except Exception:
            pass
        try:
            await CallbackQuery.edit_message_media(media=med)
        except Exception:
            return await mystic.edit_text(
                "» ғᴀɪʟᴇᴅ ᴛᴏ ᴜᴘʟᴏᴀᴅ ᴛʜᴇ ᴅᴏᴡɴʟᴏᴀᴅ ᴛʀᴀᴄᴋ ᴏɴ ᴛᴇʟᴇɢʀᴀᴍ sᴇʀᴠᴇʀs."
            )
        finally:
            if os.path.isfile(filename):
                try:
                    os.remove(filename)
                except Exception:
                    pass
            if thumb_image_path and os.path.isfile(thumb_image_path):
                try:
                    os.remove(thumb_image_path)
                except Exception:
                    pass
