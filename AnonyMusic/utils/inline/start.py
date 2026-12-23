from pyrogram.types import InlineKeyboardButton

import config
from AnonyMusic import app


def start_panel():
    buttons = [
        [
            InlineKeyboardButton(
                text="Aᴅᴅ ᴍᴇ",
                url=f"https://t.me/{app.username}?startgroup=true",
            ),
            InlineKeyboardButton(text="Sᴜᴘᴘᴏʀᴛ", url=config.SUPPORT_CHAT),
        ],
    ]
    return buttons


def new_gp_panel():
    buttons = [
        [
            InlineKeyboardButton(
                text="Aᴅᴅ ᴍᴇ ɪɴ ʏᴏᴜʀ ɢʀᴏᴜᴘ",
                url=f"https://t.me/{app.username}?startgroup=true",
            ),
        ],
        [
            InlineKeyboardButton(
                text="Sᴜᴘᴘᴏʀᴛ",
                url=config.SUPPORT_CHAT,
            ),
            InlineKeyboardButton(text="Cʜᴀɴɴᴇʟ", url=config.SUPPORT_CHANNEL),
        ],
    ]
    return buttons


def private_panel():
    buttons = [
        [
            InlineKeyboardButton(
                text="Aᴅᴅ ᴍᴇ ɪɴ ʏᴏᴜʀ ɢʀᴏᴜᴘ",
                url=f"https://t.me/{app.username}?startgroup=True",
            )
        ],
        [InlineKeyboardButton(text="Hᴇʟᴘ & Cᴏᴍᴍᴀɴᴅs", callback_data="help_menu")],
        [
            InlineKeyboardButton(text="Aʙᴏᴜᴛ", callback_data="Anony about"),
            InlineKeyboardButton(text="Sᴜᴘᴘᴏʀᴛ", callback_data="support"),
        ],
        [
            InlineKeyboardButton(text="Sᴏᴜʀᴄᴇ ᴄᴏᴅᴇ", callback_data="Anony source"),
        ],
    ]
    return buttons
