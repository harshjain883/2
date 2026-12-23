from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardMarkup, Message

import config
from config import BANNED_USERS
from AnonyMusic import YouTube, app
from AnonyMusic.core.call import Anony, MAX_AUTOPLAY_SKIPS
from AnonyMusic.misc import db
from AnonyMusic.utils.database import get_loop, group_assistant, is_autoplay_on
from AnonyMusic.utils.exceptions import capture_err
from AnonyMusic.utils.decorators import AdminRightsCheck
from AnonyMusic.utils.inline import (
    admin_markup,
    close_markup,
    stream_markup,
    telegram_markup,
)
from AnonyMusic.utils.stream.autoclear import auto_clean
from AnonyMusic.utils.thumbnails import gen_thumb


async def _handle_empty_queue_skip(message: Message, chat_id: int, popped: dict = None):
    if popped:
        _vid = popped.get("vidid", "")
        _t = popped.get("title", "")
        if _vid and _vid not in ("telegram", "soundcloud"):
            Anony._mark_played(chat_id, _vid, _t)

    if await is_autoplay_on(chat_id):
        skips = Anony._autoplay_skip_count.get(chat_id, 0) + 1
        Anony._autoplay_skip_count[chat_id] = skips
        last_vidid = getattr(Anony, f"last_vid_{chat_id}", None)

        if skips <= MAX_AUTOPLAY_SKIPS and last_vidid:
            skip_msg = await message.reply_text(
                f"➻ sᴛʀᴇᴀᴍ sᴋɪᴩᴩᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀",
                parse_mode=ParseMode.HTML,
            )
            assistant = await group_assistant(Anony, chat_id)
            last_user = getattr(Anony, f"last_user_{chat_id}", message.from_user.mention)
            last_user_id = getattr(Anony, f"last_user_id_{chat_id}", message.from_user.id)
            res = await Anony.trigger_autoplay(
                assistant, chat_id, last_vidid, last_user, last_user_id
            )
            try:
                await skip_msg.delete()
            except Exception:
                pass
            return res

    await message.reply_text(
        f"➻ sᴛʀᴇᴀᴍ sᴋɪᴩᴩᴇᴅ 🎄\n│ \n└ʙʏ : {message.from_user.mention} 🥀\n\n<b>» ɴᴏ ᴍᴏʀᴇ ǫᴜᴇᴜᴇᴅ ᴛʀᴀᴄᴋs ɪɴ</b> {message.chat.title}, <b>ʟᴇᴀᴠɪɴɢ ᴠɪᴅᴇᴏᴄʜᴀᴛ.</b>",
        reply_markup=close_markup(),
        parse_mode=ParseMode.HTML,
    )
    try:
        return await Anony.stop_stream(chat_id)
    except Exception:
        return
        

@app.on_message(filters.command(["skip", "cskip"]) & filters.group & ~BANNED_USERS)
@capture_err
@AdminRightsCheck
async def skip(cli, message: Message, chat_id):
    if not len(message.command) < 2:
        loop = await get_loop(chat_id)
        if loop != 0:
            return await message.reply_text(
                "» ᴘʟᴇᴀsᴇ ᴅɪsᴀʙʟᴇ ʟᴏᴏᴘ ᴘʟᴀʏ ᴠɪᴀ <code>/loop disable</code> ᴀɴᴅ ᴛʜᴇɴ ᴛʀʏ ᴛᴏ sᴋɪᴘ ᴀɢᴀɪɴ.",
                parse_mode=ParseMode.HTML,
            )
        state = message.text.split(None, 1)[1].strip()
        if state.isnumeric():
            state = int(state)
            check = db.get(chat_id)
            if check:
                count = len(check)
                if count > 2:
                    count = int(count - 1)
                    if 1 <= state <= count:
                        for x in range(state):
                            popped = None
                            try:
                                popped = check.pop(0)
                            except Exception:
                                return await message.reply_text(
                                    "» ғᴀɪʟᴇᴅ ᴛᴏ sᴋɪᴘ ᴛᴏ sᴘᴇᴄɪғɪᴄ ᴛʀᴀᴄᴋ.\n\nᴄʜᴇᴄᴋ ʟᴇғᴛ ǫᴜᴇᴜᴇ ʙʏ : /queue"
                                )
                            if popped:
                                await auto_clean(popped)
                            if not check:
                                return await _handle_empty_queue_skip(message, chat_id, popped)
                    else:
                        return await message.reply_text(
                            f"» ɴᴏᴛ ᴇɴᴏᴜɢʜ ᴛʀᴀᴄᴋs ɪɴ ǫᴜᴇᴜᴇ ғᴏʀ sᴘᴇᴄɪғɪᴄ sᴋɪᴘ.\n\nᴘʟᴇᴀsᴇ sᴋɪᴘ ʙᴇᴛᴡᴇᴇɴ 1 ᴀɴᴅ {count}"
                        )
                else:
                    return await message.reply_text(
                        "ᴀᴛʟᴇᴀsᴛ 2 ᴛʀᴀᴄᴋs ɴᴇᴇᴅᴇᴅ ɪɴ ǫᴜᴇᴜᴇ ғᴏʀ sᴘᴇᴄɪғɪᴄ sᴋɪᴘ.\n\nᴄʜᴇᴄᴋ ᴛʜᴇ ǫᴜᴇᴜᴇ ʙʏ : /queue"
                    )
            else:
                return await message.reply_text("ǫᴜᴇᴜᴇ ᴇᴍᴘᴛʏ.")
        else:
            return await message.reply_text(
                "ᴘʟᴇᴀsᴇ ᴜsᴇ sᴘᴇᴄɪғɪᴄ ɴᴜᴍʙᴇʀs ғᴏʀ sᴋɪᴘ, ʟɪᴋᴇ 1, 2, 4..."
            )
    else:
        check = db.get(chat_id)
        popped = None
        try:
            popped = check.pop(0)
            if popped:
                await auto_clean(popped)
            if not check:
                return await _handle_empty_queue_skip(message, chat_id, popped)
        except Exception:
            return await _handle_empty_queue_skip(message, chat_id, popped)

    queued = check[0]["file"]
    title = (check[0]["title"]).title()
    user = check[0]["by"]
    duration = check[0]["dur"]
    streamtype = check[0]["streamtype"]
    videoid = check[0]["vidid"]
    user_id = check[0]["user_id"]
    status = True if str(streamtype) == "video" else None
    db[chat_id][0]["played"] = 0
    exis = (check[0]).get("old_dur")
    if exis:
        db[chat_id][0]["dur"] = exis
        db[chat_id][0]["seconds"] = check[0]["old_second"]
        db[chat_id][0]["speed_path"] = None
        db[chat_id][0]["speed"] = 1.0
    ap_status = await is_autoplay_on(chat_id)

    if "live_" in queued:
        n, link = await YouTube.video(videoid, True)
        if n == 0:
            return await message.reply_text(f"ᴇʀʀᴏʀ ᴡʜɪʟᴇ ᴄʜᴀɴɢɪɴɢ sᴛʀᴇᴀᴍ ᴛᴏ {title}.")
        try:
            image = await YouTube.thumbnail(videoid, True)
        except Exception:
            image = None
        try:
            await Anony.skip_stream(chat_id, link, video=status, image=image)
        except Exception:
            buttons = admin_markup(chat_id)
            return await message.reply_text(
                "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        button = telegram_markup(chat_id)
        img = await gen_thumb(videoid, user_id, chat_id)
        run = await message.reply_photo(
            photo=img,
            caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {duration} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
            reply_markup=InlineKeyboardMarkup(button),
        )
        db[chat_id][0]["mystic"] = run
        db[chat_id][0]["markup"] = "tg"
    elif "vid_" in queued:
        mystic = await message.reply_text(
            "» ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ɴᴇxᴛ ᴛʀᴀᴄᴋ ғʀᴏᴍ ǫᴜᴇᴜᴇ.\n\nᴘʟᴇᴀsᴇ ʜᴏʟᴅ ᴏɴ...",
            disable_web_page_preview=True,
        )
        try:
            file_path, direct = await YouTube.download(
                videoid,
                mystic,
                videoid=True,
                video=status,
            )
        except Exception:
            buttons = admin_markup(chat_id)
            return await mystic.edit_text(
                "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        try:
            image = await YouTube.thumbnail(videoid, True)
        except Exception:
            image = None
        try:
            await Anony.skip_stream(chat_id, file_path, video=status, image=image)
        except Exception:
            buttons = admin_markup(chat_id)
            return await mystic.edit_text(
                "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        button = stream_markup(videoid, chat_id, ap_status)
        img = await gen_thumb(videoid, user_id, chat_id)
        run = await message.reply_photo(
            photo=img,
            caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {duration} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
            reply_markup=InlineKeyboardMarkup(button),
        )
        db[chat_id][0]["mystic"] = run
        db[chat_id][0]["markup"] = "stream"
        await mystic.delete()
    elif "index_" in queued:
        try:
            await Anony.skip_stream(chat_id, videoid, video=status)
        except Exception:
            buttons = admin_markup(chat_id)
            return await message.reply_text(
                "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        button = telegram_markup(chat_id)
        run = await message.reply_photo(
            photo=config.STREAM_IMG_URL,
            caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n❄ **sᴛʀᴇᴀᴍ ᴛʏᴘᴇ :** ʟɪᴠᴇ sᴛʀᴇᴀᴍ [ᴜʀʟ]\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
            reply_markup=InlineKeyboardMarkup(button),
        )
        db[chat_id][0]["mystic"] = run
        db[chat_id][0]["markup"] = "tg"
    else:
        if videoid in ("telegram", "soundcloud"):
            image = None
        else:
            try:
                image = await YouTube.thumbnail(videoid, True)
            except Exception:
                image = None
        try:
            await Anony.skip_stream(chat_id, queued, video=status, image=image)
        except Exception:
            buttons = admin_markup(chat_id)
            return await message.reply_text(
                "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                reply_markup=InlineKeyboardMarkup(buttons),
            )
        if videoid == "telegram":
            button = telegram_markup(chat_id)
            run = await message.reply_photo(
                photo=config.TELEGRAM_AUDIO_URL
                if str(streamtype) == "audio"
                else config.TELEGRAM_VIDEO_URL,
                caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** {title[:23]}\n🕕 **ᴅᴜʀᴀᴛɪᴏɴ :** {duration}\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                reply_markup=InlineKeyboardMarkup(button),
            )
            db[chat_id][0]["mystic"] = run
            db[chat_id][0]["markup"] = "tg"
        elif videoid == "soundcloud":
            button = telegram_markup(chat_id)
            run = await message.reply_photo(
                photo=config.SOUNCLOUD_IMG_URL
                if str(streamtype) == "audio"
                else config.TELEGRAM_VIDEO_URL,
                caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** {title[:23]}\n🕕 **ᴅᴜʀᴀᴛɪᴏɴ :** {duration}\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user} ",
                reply_markup=InlineKeyboardMarkup(button),
            )
            db[chat_id][0]["mystic"] = run
            db[chat_id][0]["markup"] = "tg"
        else:
            button = stream_markup(videoid, chat_id, ap_status)
            img = await gen_thumb(videoid, user_id, chat_id)
            run = await message.reply_photo(
                photo=img,
                caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {duration} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                reply_markup=InlineKeyboardMarkup(button),
            )
            db[chat_id][0]["mystic"] = run
            db[chat_id][0]["markup"] = "stream"
