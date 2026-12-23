import inspect
import math

from pyrogram.types import InlineKeyboardButton

import config
from AnonyMusic.utils.database import is_autoplay_on
from AnonyMusic.utils.formatters import time_to_seconds

_BTN_SUPPORTS_STYLE = "style" in inspect.signature(InlineKeyboardButton.__init__).parameters


def _btn(text, callback_data=None, url=None, style=None):
    kwargs = {"text": text}
    if callback_data is not None:
        kwargs["callback_data"] = callback_data
    if url is not None:
        kwargs["url"] = url
    if style and _BTN_SUPPORTS_STYLE:
        kwargs["style"] = style
    return InlineKeyboardButton(**kwargs)


def autoplay_slider_btn(chat_id, is_on=True):
    if is_on:
        return _btn(
            text="ᴀᴜᴛᴏᴘʟᴀʏ ━━━● ᴏɴ",
            callback_data=f"stream_ap_toggle|{chat_id}",
            style="success",
        )
    return _btn(
        text="ᴀᴜᴛᴏᴘʟᴀʏ ●━━━ ᴏғғ",
        callback_data=f"stream_ap_toggle|{chat_id}",
        style="danger",
    )


def queue_markup(videoid, chat_id):
    buttons = [
        [
            _btn(
                text="ᴘʟᴀʏɴᴏᴡ",
                callback_data=f"ForcePlayNow {videoid}|{chat_id}",
                style="success",
            ),
            _btn(
                text=" ᴄʟᴏsᴇ ",
                callback_data="close",
                style="danger",
            ),
        ],
    ]
    return buttons


async def track_markup(videoid, user_id, chat_id, channel, fplay):
    is_on = await is_autoplay_on(chat_id)
    autoplay_text = "Autoplay: ON ✅" if is_on else "Autoplay: OFF ❌"
    buttons = [
        [
            _btn(
                text="ᴀᴜᴅɪᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|a|{channel}|{fplay}",
                style="success",
            ),
            _btn(
                text="ᴠɪᴅᴇᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|v|{channel}|{fplay}",
                style="primary",
            ),
        ],
        [
            _btn(
                text=autoplay_text,
                callback_data=f"toggle_autoplay_menu|{videoid}",
                style="success" if is_on else "danger",
            ),
            _btn(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {videoid}|{user_id}",
                style="danger",
            ),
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
            _btn(
                text=f"{played} {bar} {dur}",
                callback_data="GetTimer",
            )
        ],
        [
            _btn(text="▷", callback_data=f"ADMIN Resume|{chat_id}", style="success"),
            _btn(text="II", callback_data=f"ADMIN Pause|{chat_id}", style="primary"),
            _btn(text="↻", callback_data=f"ADMIN Replay|{chat_id}", style="primary"),
            _btn(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}", style="primary"),
            _btn(text="▢", callback_data=f"ADMIN Stop|{chat_id}", style="danger"),
        ],
        [
            autoplay_slider_btn(chat_id, autoplay_status),
        ],
    ]
    return buttons


def stream_markup(videoid, chat_id, autoplay_status=True):
    buttons = [
        [
            _btn(text="▷", callback_data=f"ADMIN Resume|{chat_id}", style="success"),
            _btn(text="II", callback_data=f"ADMIN Pause|{chat_id}", style="primary"),
            _btn(text="↻", callback_data=f"ADMIN Replay|{chat_id}", style="primary"),
            _btn(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}", style="primary"),
            _btn(text="▢", callback_data=f"ADMIN Stop|{chat_id}", style="danger"),
        ],
        [
            autoplay_slider_btn(chat_id, autoplay_status),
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
            _btn(
                text=f"{played} {bar} {dur}",
                callback_data="GetTimer",
            )
        ],
        [
            _btn(text="▷", callback_data=f"ADMIN Resume|{chat_id}", style="success"),
            _btn(text="II", callback_data=f"ADMIN Pause|{chat_id}", style="primary"),
            _btn(text="↻", callback_data=f"ADMIN Replay|{chat_id}", style="primary"),
            _btn(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}", style="primary"),
            _btn(text="▢", callback_data=f"ADMIN Stop|{chat_id}", style="danger"),
        ],
    ]
    return buttons


def telegram_markup(chat_id):
    buttons = [
        [
            _btn(text="▷", callback_data=f"ADMIN Resume|{chat_id}", style="success"),
            _btn(text="II", callback_data=f"ADMIN Pause|{chat_id}", style="primary"),
            _btn(text="↻", callback_data=f"ADMIN Replay|{chat_id}", style="primary"),
            _btn(text="‣‣I", callback_data=f"ADMIN Skip|{chat_id}", style="primary"),
            _btn(text="▢", callback_data=f"ADMIN Stop|{chat_id}", style="danger"),
        ],
    ]
    return buttons


def playlist_markup(videoid, user_id, ptype, channel, fplay):
    buttons = [
        [
            _btn(
                text="ᴀᴜᴅɪᴏ",
                callback_data=f"AnonyPlaylists {videoid}|{user_id}|{ptype}|a|{channel}|{fplay}",
                style="success",
            ),
            _btn(
                text="ᴠɪᴅᴇᴏ",
                callback_data=f"AnonyPlaylists {videoid}|{user_id}|{ptype}|v|{channel}|{fplay}",
                style="primary",
            ),
        ],
        [
            _btn(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {videoid}|{user_id}",
                style="danger",
            ),
        ],
    ]
    return buttons


def livestream_markup(videoid, user_id, mode, channel, fplay):
    buttons = [
        [
            _btn(
                text="ʟɪᴠᴇ sᴛʀᴇᴀᴍ",
                callback_data=f"LiveStream {videoid}|{user_id}|{mode}|{channel}|{fplay}",
                style="success",
            ),
            _btn(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {videoid}|{user_id}",
                style="danger",
            ),
        ],
    ]
    return buttons


def slider_markup(videoid, user_id, query, query_type, channel, fplay):
    query = query[:20]
    buttons = [
        [
            _btn(
                text="ᴀᴜᴅɪᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|a|{channel}|{fplay}",
                style="success",
            ),
            _btn(
                text="ᴠɪᴅᴇᴏ",
                callback_data=f"MusicStream {videoid}|{user_id}|v|{channel}|{fplay}",
                style="primary",
            ),
        ],
        [
            _btn(
                text="◁",
                callback_data=f"slider B|{query_type}|{query}|{user_id}|{channel}|{fplay}",
                style="primary",
            ),
            _btn(
                text="✯ ᴄʟᴏsᴇ ✯",
                callback_data=f"forceclose {query}|{user_id}",
                style="danger",
            ),
            _btn(
                text="▷",
                callback_data=f"slider F|{query_type}|{query}|{user_id}|{channel}|{fplay}",
                style="primary",
            ),
        ],
    ]
    return buttons


def botplaylist_markup():
    buttons = [
        [
            _btn(
                text="sᴜᴘᴘᴏʀᴛ 🥀",
                url=config.SUPPORT_CHAT,
                style="primary",
            ),
            _btn(text="✯ ᴄʟᴏsᴇ ✯", callback_data="close", style="danger"),
        ],
    ]
    return buttons
