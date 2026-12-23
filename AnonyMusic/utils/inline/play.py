import math

from pyrogram.types import InlineKeyboardButton

import config
from AnonyMusic.utils.database import is_autoplay_on
from AnonyMusic.utils.formatters import time_to_seconds


def autoplay_slider_btn(chat_id, is_on=True):
    if is_on:
        return InlineKeyboardButton(
            text="ᴀᴜᴛᴏᴘʟᴀʏ ━━━● ᴏɴ",
            callback_data=f"stream_ap_toggle|{chat_id}",
        )
    return InlineKeyboardButton(
        text="ᴀᴜᴛᴏᴘʟᴀʏ ●━━━ ᴏғғ",
        callback_data=f"stream_ap_toggle|{chat_id}",
    )


def queue_markup(videoid, chat_id):
    buttons = [
        [
            InlineKeyboardButton(
                text="ᴘʟᴀʏɴᴏᴡ",
                callback_data=f"ForcePlayNow {videoid}|{chat_id}",
            ),
            InlineKeyboardButton(
                text=" ᴄʟᴏsᴇ ",
                callback_data="close",
            ),
        ],
    ]
    return buttons


async def track_markup(videoid, user_id, chat_id, channel, fplay):
    is_on = await is_autoplay_on(chat_id)
    autoplay_text = "Autoplay: ON ✅" if is_on else "Autoplay: OFF ❌"
    buttons = [
        [
            InlineKeyboardButton(
                text="ᴀᴜᴅɪᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|a|{channel}|{fplay}",
            ),
            InlineKeyboardButton(
                text="ᴠɪᴅᴇᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|v|{channel}|{fplay}",
            ),
        ],
        [
            InlineKeyboardButton(
                text=autoplay_text,
                callback_data=f"toggle_autoplay_menu|{videoid}",
            ),
        ],
        [
            InlineKeyboardButton(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {videoid}|{user_id}",
            )
        ],
    ]
    return buttons


def stream_markup_timer(videoid, chat_id, played, dur, autoplay_status=True):
    played_sec = time_to_seconds(played)
    duration_sec = time_to_seconds(dur)
    percentage = (played_sec / duration_sec) * 100 if duration_sec > 0 else 0
    ded = math.floor(percentage)
    if 0 < ded <= 10:
        bar = "◉—————————"
    elif 10 < ded < 20:
        bar = "—◉————————"
    elif 20 <= ded < 30:
        bar = "——◉———————"
    elif 30 <= ded < 40:
        bar = "———◉——————"
    elif 40 <= ded < 50:
        bar = "————◉—————"
    elif 50 <= ded < 60:
        bar = "—————◉————"
    elif 60 <= ded < 70:
        bar = "——————◉———"
    elif 70 <= ded < 80:
        bar = "———————◉——"
    elif 80 <= ded < 95:
        bar = "————————◉—"
    else:
        bar = "—————————◉"

    buttons = [
        [
            InlineKeyboardButton(
                text=f"{played} {bar} {dur}",
                callback_data="GetTimer",
            )
        ],
        [
            autoplay_slider_btn(chat_id, autoplay_status),
        ],
        [
            InlineKeyboardButton(text="▷", callback_data=f"ADMIN Resume|{chat_id}"),
            InlineKeyboardButton(text="II", callback_data=f"ADMIN Pause|{chat_id}"),
            InlineKeyboardButton(text="↻", callback_data=f"ADMIN Replay|{chat_id}"),
            InlineKeyboardButton(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}"),
            InlineKeyboardButton(text="▢", callback_data=f"ADMIN Stop|{chat_id}"),
        ],
    ]
    return buttons


def stream_markup(videoid, chat_id, autoplay_status=True):
    buttons = [
        [
            autoplay_slider_btn(chat_id, autoplay_status),
        ],
        [
            InlineKeyboardButton(text="▷", callback_data=f"ADMIN Resume|{chat_id}"),
            InlineKeyboardButton(text="II", callback_data=f"ADMIN Pause|{chat_id}"),
            InlineKeyboardButton(text="↻", callback_data=f"ADMIN Replay|{chat_id}"),
            InlineKeyboardButton(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}"),
            InlineKeyboardButton(text="▢", callback_data=f"ADMIN Stop|{chat_id}"),
        ],
    ]
    return buttons


def telegram_markup_timer(chat_id, played, dur):
    played_sec = time_to_seconds(played)
    duration_sec = time_to_seconds(dur)
    percentage = (played_sec / duration_sec) * 100 if duration_sec > 0 else 0
    ded = math.floor(percentage)
    if 0 < ded <= 10:
        bar = "◉—————————"
    elif 10 < ded < 20:
        bar = "—◉————————"
    elif 20 <= ded < 30:
        bar = "——◉———————"
    elif 30 <= ded < 40:
        bar = "———◉——————"
    elif 40 <= ded < 50:
        bar = "————◉—————"
    elif 50 <= ded < 60:
        bar = "—————◉————"
    elif 60 <= ded < 70:
        bar = "——————◉———"
    elif 70 <= ded < 80:
        bar = "———————◉——"
    elif 80 <= ded < 95:
        bar = "————————◉—"
    else:
        bar = "—————————◉"
    buttons = [
        [
            InlineKeyboardButton(
                text=f"{played} {bar} {dur}",
                callback_data="GetTimer",
            )
        ],
        [
            InlineKeyboardButton(text="▷", callback_data=f"ADMIN Resume|{chat_id}"),
            InlineKeyboardButton(text="II", callback_data=f"ADMIN Pause|{chat_id}"),
            InlineKeyboardButton(text="↻", callback_data=f"ADMIN Replay|{chat_id}"),
            InlineKeyboardButton(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}"),
            InlineKeyboardButton(text="▢", callback_data=f"ADMIN Stop|{chat_id}"),
        ],
    ]
    return buttons


def telegram_markup(chat_id):
    buttons = [
        [
            InlineKeyboardButton(text="▷", callback_data=f"ADMIN Resume|{chat_id}"),
            InlineKeyboardButton(text="II", callback_data=f"ADMIN Pause|{chat_id}"),
            InlineKeyboardButton(text="↻", callback_data=f"ADMIN Replay|{chat_id}"),
            InlineKeyboardButton(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}"),
            InlineKeyboardButton(text="▢", callback_data=f"ADMIN Stop|{chat_id}"),
        ],
    ]
    return buttons


def playlist_markup(videoid, user_id, ptype, channel, fplay):
    buttons = [
        [
            InlineKeyboardButton(
                text="ᴀᴜᴅɪᴏ",
                callback_data=f"AnonyPlaylists {videoid}|{user_id}|{ptype}|a|{channel}|{fplay}",
            ),
            InlineKeyboardButton(
                text="ᴠɪᴅᴇᴏ",
                callback_data=f"AnonyPlaylists {videoid}|{user_id}|{ptype}|v|{channel}|{fplay}",
            ),
        ],
        [
            InlineKeyboardButton(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {videoid}|{user_id}",
            ),
        ],
    ]
    return buttons


def livestream_markup(videoid, user_id, mode, channel, fplay):
    buttons = [
        [
            InlineKeyboardButton(
                text="ʟɪᴠᴇ sᴛʀᴇᴀᴍ",
                callback_data=f"LiveStream {videoid}|{user_id}|{mode}|{channel}|{fplay}",
            ),
        ],
        [
            InlineKeyboardButton(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {videoid}|{user_id}",
            ),
        ],
    ]
    return buttons


def slider_markup(videoid, user_id, query, query_type, channel, fplay):
    query = query[:20]
    buttons = [
        [
            InlineKeyboardButton(
                text="ᴀᴜᴅɪᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|a|{channel}|{fplay}",
            ),
            InlineKeyboardButton(
                text="ᴠɪᴅᴇᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|v|{channel}|{fplay}",
            ),
        ],
        [
            InlineKeyboardButton(
                text="◁",
                callback_data=f"slider B|{query_type}|{query}|{user_id}|{channel}|{fplay}",
            ),
            InlineKeyboardButton(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {query}|{user_id}",
            ),
            InlineKeyboardButton(
                text="▷",
                callback_data=f"slider F|{query_type}|{query}|{user_id}|{channel}|{fplay}",
            ),
        ],
    ]
    return buttons


def botplaylist_markup():
    buttons = [
        [
            InlineKeyboardButton(
                text="sᴜᴘᴘᴏʀᴛ 🥀",
                url=config.SUPPORT_CHAT,
            ),
            InlineKeyboardButton(text="✯ ᴄʟᴏsᴇ ✯", callback_data="close"),
        ],
    ]
    return buttons
