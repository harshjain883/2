import asyncio

from pyrogram import filters
from pyrogram.enums import ChatMembersFilter
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import (
    BANNED_USERS,
    SOUNCLOUD_IMG_URL,
    STREAM_IMG_URL,
    TELEGRAM_AUDIO_URL,
    TELEGRAM_VIDEO_URL,
    adminlist,
    confirmer,
    votemode,
)
from AnonyMusic import YouTube, app
from AnonyMusic.core.call import Anony, MAX_AUTOPLAY_SKIPS
from AnonyMusic.misc import SUDOERS, db
from AnonyMusic.utils.database import (
    get_active_chats,
    get_authuser_names,
    group_assistant,
    is_active_chat,
    is_autoplay_on,
    is_music_playing,
    is_nonadmin_chat,
    music_off,
    music_on,
    set_loop,
)
from AnonyMusic.utils.database.memorydatabase import get_upvote_count
from AnonyMusic.utils.decorators.language import languageCB
from AnonyMusic.utils.formatters import alpha_to_int, seconds_to_min
from AnonyMusic.utils.inline import (
    admin_markup,
    close_markup,
    stream_markup,
    stream_markup_timer,
    telegram_markup,
    telegram_markup_timer,
)
from AnonyMusic.utils.stream.autoclear import auto_clean
from AnonyMusic.utils.thumbnails import gen_thumb

checker = {}
upvoters = {}


async def _handle_cb_empty_queue_skip(CallbackQuery, chat_id: int, buttons, popped: dict = None):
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
            await CallbackQuery.answer()
            try:
                await CallbackQuery.message.delete()
            except Exception:
                pass
            skip_msg = await CallbackQuery.message.reply_text(
                f"➻ sᴛʀᴇᴀᴍ sᴋɪᴘᴘᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀",
            )
            assistant = await group_assistant(Anony, chat_id)
            last_user = getattr(Anony, f"last_user_{chat_id}", CallbackQuery.from_user.mention)
            last_user_id = getattr(Anony, f"last_user_id_{chat_id}", CallbackQuery.from_user.id)
            res = await Anony.trigger_autoplay(
                assistant, chat_id, last_vidid, last_user, last_user_id
            )
            try:
                await skip_msg.delete()
            except Exception:
                pass
            return res

    try:
        await CallbackQuery.edit_message_text(
            f"➻ sᴛʀᴇᴀᴍ sᴋɪᴘᴘᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
    except Exception:
        pass
    await CallbackQuery.message.reply_text(
        f"➻ sᴛʀᴇᴀᴍ sᴋɪᴘᴘᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀\n\n**ɴᴏ ᴍᴏʀᴇ ǫᴜᴇᴜᴇᴅ ᴛʀᴀᴄᴋs** ɪɴ {CallbackQuery.message.chat.title}, ʟᴇᴀᴠɪɴɢ ᴠɪᴅᴇᴏᴄʜᴀᴛ.",
        reply_markup=close_markup(),
    )
    try:
        return await Anony.stop_stream(chat_id)
    except Exception:
        return


@app.on_callback_query(filters.regex("ADMIN") & ~BANNED_USERS)
@languageCB
async def admin_cbs(client, CallbackQuery):
    callback_data = CallbackQuery.data.strip()
    callback_request = callback_data.split(None, 1)[1]
    command, chat = callback_request.split("|")
    if "_" in str(chat):
        bet = chat.split("_")
        chat = bet[0]
        counter = bet[1]
    chat_id = int(chat)
    if not await is_active_chat(chat_id):
        return await CallbackQuery.answer(
            "» ʙᴏᴛ ɪsɴ'ᴛ sᴛʀᴇᴀᴍɪɴɢ ᴏɴ ᴠɪᴅᴇᴏᴄʜᴀᴛ.", show_alert=True
        )
    mention = CallbackQuery.from_user.mention
    if command == "UpVote":
        if chat_id not in votemode:
            votemode[chat_id] = {}
        if chat_id not in upvoters:
            upvoters[chat_id] = {}

        voters = (upvoters[chat_id]).get(CallbackQuery.message.id)
        if not voters:
            upvoters[chat_id][CallbackQuery.message.id] = []

        vote = (votemode[chat_id]).get(CallbackQuery.message.id)
        if not vote:
            votemode[chat_id][CallbackQuery.message.id] = 0

        if CallbackQuery.from_user.id in upvoters[chat_id][CallbackQuery.message.id]:
            (upvoters[chat_id][CallbackQuery.message.id]).remove(
                CallbackQuery.from_user.id
            )
            votemode[chat_id][CallbackQuery.message.id] -= 1
        else:
            (upvoters[chat_id][CallbackQuery.message.id]).append(
                CallbackQuery.from_user.id
            )
            votemode[chat_id][CallbackQuery.message.id] += 1
        upvote = await get_upvote_count(chat_id)
        get_upvotes = int(votemode[chat_id][CallbackQuery.message.id])
        if get_upvotes >= upvote:
            votemode[chat_id][CallbackQuery.message.id] = upvote
            try:
                exists = confirmer[chat_id][CallbackQuery.message.id]
                current = db[chat_id][0]
            except Exception:
                return await CallbackQuery.edit_message_text(f"ғᴀɪʟᴇᴅ.")
            try:
                if current["vidid"] != exists["vidid"]:
                    return await CallbackQuery.edit_message_text(
                        "ᴛʜᴇ ᴠᴏᴛɪɴɢ ʜᴀs ᴇɴᴅᴇᴅ ʙᴇᴄᴀᴜsᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ʜᴀs ᴇɴᴅᴇᴅ ғᴏʀ ᴡʜɪᴄʜ ᴛʜᴇ ᴠᴏᴛɪɴɢ ᴡᴀs ᴘʀᴏᴠɪᴅᴇᴅ."
                    )
                if current["file"] != exists["file"]:
                    return await CallbackQuery.edit_message_text(
                        "ᴛʜᴇ ᴠᴏᴛɪɴɢ ʜᴀs ᴇɴᴅᴇᴅ ʙᴇᴄᴀᴜsᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ʜᴀs ᴇɴᴅᴇᴅ ғᴏʀ ᴡʜɪᴄʜ ᴛʜᴇ ᴠᴏᴛɪɴɢ ᴡᴀs ᴘʀᴏᴠɪᴅᴇᴅ."
                    )
            except Exception:
                return await CallbackQuery.edit_message_text(
                    f"ғᴀɪʟᴇᴅ ᴛᴏ ᴘᴇʀғᴏʀᴍ ᴛʜɪs ᴀᴄᴛɪᴏɴ ʙᴇᴄᴀᴜsᴇ ғᴏʀ ᴡʜɪᴄʜ ᴛʀᴀᴄᴋ ᴛʜᴇ ᴠᴏᴛɪɴɢ ᴡᴀs ᴘʀᴏᴠɪᴅᴇᴅ ɪs ᴇɪᴛʜᴇʀ ᴇɴᴅᴇᴅ ᴏʀ sᴛᴏᴘᴘᴇᴅ."
                )
            try:
                await CallbackQuery.edit_message_text(
                    f"sᴜᴄᴄᴇssғᴜʟʟʏ ɢᴏᴛ `{upvote}` ᴜᴘᴠᴏᴛᴇs."
                )
            except Exception:
                pass
            command = counter
        else:
            if (
                CallbackQuery.from_user.id
                in upvoters[chat_id][CallbackQuery.message.id]
            ):
                await CallbackQuery.answer("» ᴀᴅᴅᴇᴅ 1 ᴜᴘᴠᴏᴛᴇ.", show_alert=True)
            else:
                await CallbackQuery.answer("» ʀᴇᴍᴏᴠᴇᴅ 1 ᴜᴘᴠᴏᴛᴇ.", show_alert=True)
            upl = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            text=f"👍 {get_upvotes}",
                            callback_data=f"ADMIN  UpVote|{chat_id}_{counter}",
                        )
                    ]
                ]
            )
            await CallbackQuery.answer("ᴜᴘᴠᴏᴛᴇᴅ.", show_alert=True)
            return await CallbackQuery.edit_message_reply_markup(reply_markup=upl)
    else:
        is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
        if not is_non_admin:
            if CallbackQuery.from_user.id not in SUDOERS:
                if adminlist.get(CallbackQuery.message.chat.id) is not None:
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
                            adminlist[CallbackQuery.message.chat.id].append(
                                user.user.id
                            )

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
    if command == "Pause":
        if not await is_music_playing(chat_id):
            return await CallbackQuery.answer(
                "» ᴅɪᴅ ʏᴏᴜ ʀᴇᴍᴇᴍʙᴇʀ ᴛʜᴀᴛ ʏᴏᴜ'ᴠᴇ ʀᴇsᴜᴍᴇᴅ ᴛʜᴇ sᴛʀᴇᴀᴍ ?", show_alert=True
            )
        await CallbackQuery.answer()
        await music_off(chat_id)
        await Anony.pause_stream(chat_id)
        buttons = admin_markup(chat_id)
        await CallbackQuery.message.reply_text(
            f"➻ sᴛʀᴇᴀᴍ ᴘᴀᴜsᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        await CallbackQuery.message.delete()
    elif command == "Resume":
        if await is_music_playing(chat_id):
            return await CallbackQuery.answer(
                "» ᴅɪᴅ ʏᴏᴜ ʀᴇᴍᴇᴍʙᴇʀ ᴛʜᴀᴛ ʏᴏᴜ'ᴠᴇ ᴘᴀᴜsᴇᴅ ᴛʜᴇ sᴛʀᴇᴀᴍ ?", show_alert=True
            )
        await CallbackQuery.answer()
        await music_on(chat_id)
        await Anony.resume_stream(chat_id)
        buttons = admin_markup(chat_id)
        await CallbackQuery.message.reply_text(
            f"➻ sᴛʀᴇᴀᴍ ʀᴇsᴜᴍᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        await CallbackQuery.message.delete()
    elif command == "Stop" or command == "End":
        await CallbackQuery.answer()
        await Anony.stop_stream(chat_id)
        await set_loop(chat_id, 0)
        await CallbackQuery.message.reply_text(
            f"➻ sᴛʀᴇᴀᴍ ᴇɴᴅᴇᴅ/sᴛᴏᴩᴩᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀",
            reply_markup=close_markup(),
        )
        await CallbackQuery.message.delete()
    elif command == "Skip" or command == "Replay" or command == "Jump":
        check = db.get(chat_id)
        if command == "Skip":
            txt = f"➻ sᴛʀᴇᴀᴍ sᴋɪᴘᴘᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀"
            buttons = admin_markup(chat_id)
            popped = None
            try:
                popped = check.pop(0)
                if popped:
                    await auto_clean(popped)
                if not check:
                    return await _handle_cb_empty_queue_skip(
                        CallbackQuery, chat_id, buttons, popped
                    )
            except Exception:
                return await _handle_cb_empty_queue_skip(
                    CallbackQuery, chat_id, buttons, popped
                )
        else:
            txt = f"➻ sᴛʀᴇᴀᴍ ʀᴇ-ᴘʟᴀʏᴇᴅ 🎄\n│ \n└ʙʏ : {CallbackQuery.from_user.mention} 🥀"
        await CallbackQuery.answer()
        if not check:
            return await CallbackQuery.message.delete()
        queued = check[0]["file"]
        title = (check[0]["title"]).title()
        user = check[0]["by"]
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
        if "live_" in queued:
            n, link = await YouTube.video(videoid, True)
            if n == 0:
                buttons = admin_markup(chat_id)
                return await CallbackQuery.message.reply_text(
                    f"ᴇʀʀᴏʀ ᴡʜɪʟᴇ ᴄʜᴀɴɢɪɴɢ sᴛʀᴇᴀᴍ ᴛᴏ {title}, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                    reply_markup=InlineKeyboardMarkup(buttons),
                )
            try:
                image = await YouTube.thumbnail(videoid, True)
            except Exception:
                image = None
            try:
                await Anony.skip_stream(chat_id, link, video=status, image=image)
            except Exception:
                buttons = admin_markup(chat_id)
                return await CallbackQuery.message.reply_text(
                    "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                    reply_markup=InlineKeyboardMarkup(buttons),
                )
            button = telegram_markup(chat_id)
            img = await gen_thumb(videoid, user_id, chat_id)
            run = await CallbackQuery.message.reply_photo(
                photo=img,
                caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                reply_markup=InlineKeyboardMarkup(button),
            )
            db[chat_id][0]["mystic"] = run
            db[chat_id][0]["markup"] = "tg"
            await CallbackQuery.edit_message_text(txt)
        elif "vid_" in queued:
            mystic = await CallbackQuery.message.reply_text(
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
            ap_status = await is_autoplay_on(chat_id)
            button = stream_markup(videoid, chat_id, ap_status)
            img = await gen_thumb(videoid, user_id, chat_id)
            run = await CallbackQuery.message.reply_photo(
                photo=img,
                caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                reply_markup=InlineKeyboardMarkup(button),
            )
            db[chat_id][0]["mystic"] = run
            db[chat_id][0]["markup"] = "stream"
            await CallbackQuery.edit_message_text(txt)
            await mystic.delete()
        elif "index_" in queued:
            try:
                await Anony.skip_stream(chat_id, videoid, video=status)
            except Exception:
                buttons = admin_markup(chat_id)
                return await CallbackQuery.message.reply_text(
                    "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                    reply_markup=InlineKeyboardMarkup(buttons),
                )
            button = telegram_markup(chat_id)
            run = await CallbackQuery.message.reply_photo(
                photo=STREAM_IMG_URL,
                caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n❄ **sᴛʀᴇᴀᴍ ᴛʏᴘᴇ :** ʟɪᴠᴇ sᴛʀᴇᴀᴍ [ᴜʀʟ]\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                reply_markup=InlineKeyboardMarkup(button),
            )
            db[chat_id][0]["mystic"] = run
            db[chat_id][0]["markup"] = "tg"
            buttons = admin_markup(chat_id)
            await CallbackQuery.edit_message_text(
                txt, reply_markup=InlineKeyboardMarkup(buttons)
            )
        else:
            if videoid == "telegram":
                image = None
            elif videoid == "soundcloud":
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
                return await CallbackQuery.message.reply_text(
                    "» ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.",
                    reply_markup=InlineKeyboardMarkup(buttons),
                )
            if videoid == "telegram":
                button = telegram_markup(chat_id)
                run = await CallbackQuery.message.reply_photo(
                    photo=TELEGRAM_AUDIO_URL
                    if str(streamtype) == "audio"
                    else TELEGRAM_VIDEO_URL,
                    caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** {title[:23]}\n🕕 **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']}\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                    reply_markup=InlineKeyboardMarkup(button),
                )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "tg"
            elif videoid == "soundcloud":
                button = telegram_markup(chat_id)
                run = await CallbackQuery.message.reply_photo(
                    photo=SOUNCLOUD_IMG_URL
                    if str(streamtype) == "audio"
                    else TELEGRAM_VIDEO_URL,
                    caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** {title[:23]}\n🕕 **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']}\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                    reply_markup=InlineKeyboardMarkup(button),
                )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "tg"
            else:
                ap_status = await is_autoplay_on(chat_id)
                button = stream_markup(videoid, chat_id, ap_status)
                img = await gen_thumb(videoid, user_id, chat_id)
                run = await CallbackQuery.message.reply_photo(
                    photo=img,
                    caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                    reply_markup=InlineKeyboardMarkup(button),
                )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "stream"
        buttons = admin_markup(chat_id)
        await CallbackQuery.edit_message_text(
            txt, reply_markup=InlineKeyboardMarkup(buttons)
        )


async def markup_timer():
    while not await asyncio.sleep(7):
        active_chats = await get_active_chats()
        for chat_id in active_chats:
            try:
                if not await is_music_playing(chat_id):
                    continue
                playing = db.get(chat_id)
                if not playing:
                    continue
                duration_seconds = int(playing[0]["seconds"])
                if duration_seconds == 0:
                    continue
                try:
                    mystic = playing[0]["mystic"]
                    markup = playing[0]["markup"]
                except Exception:
                    continue
                try:
                    check = checker[chat_id][mystic.id]
                    if check is False:
                        continue
                except Exception:
                    pass
                try:
                    ap_status = await is_autoplay_on(chat_id)
                    buttons = (
                        stream_markup_timer(
                            playing[0]["vidid"],
                            chat_id,
                            seconds_to_min(playing[0]["played"]),
                            playing[0]["dur"],
                            ap_status,
                        )
                        if markup == "stream"
                        else telegram_markup_timer(
                            chat_id,
                            seconds_to_min(playing[0]["played"]),
                            playing[0]["dur"],
                        )
                    )
                    await mystic.edit_reply_markup(
                        reply_markup=InlineKeyboardMarkup(buttons)
                    )
                except Exception:
                    continue
            except Exception:
                continue


asyncio.create_task(markup_timer())
