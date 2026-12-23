from typing import Union

from pyrogram.types import InlineKeyboardButton


def setting_markup():
    buttons = [
        [
            InlineKeyboardButton(text="Aᴜᴛʜ ᴜsᴇʀs", callback_data="AU"),
            InlineKeyboardButton(text="Pʟᴀʏ ᴍᴏᴅᴇ", callback_data="PM"),
        ],
        [
            InlineKeyboardButton(text="Vᴏᴛɪɴɢ ᴍᴏᴅᴇ", callback_data="VM"),
        ],
        [
            InlineKeyboardButton(text="ᴄʟᴏsᴇ", callback_data="close"),
        ],
    ]
    return buttons


def vote_mode_markup(current, mode: Union[bool, str] = None):
    buttons = [
        [
            InlineKeyboardButton(text="Vᴏᴛɪɴɢ ᴍᴏᴅᴇ ➜", callback_data="VOTEANSWER"),
            InlineKeyboardButton(
                text="ᴏɴ" if mode == True else "ᴏғғ",
                callback_data="VOMODECHANGE",
            ),
        ],
        [
            InlineKeyboardButton(text="-2", callback_data="FERRARIUDTI M"),
            InlineKeyboardButton(
                text=f"ᴄᴜʀʀᴇɴᴛ : {current}",
                callback_data="ANSWERVOMODE",
            ),
            InlineKeyboardButton(text="+2", callback_data="FERRARIUDTI A"),
        ],
        [
            InlineKeyboardButton(
                text="ʙᴀᴄᴋ",
                callback_data="settings_helper",
            ),
            InlineKeyboardButton(text="ᴄʟᴏsᴇ", callback_data="close"),
        ],
    ]
    return buttons


def auth_users_markup(status: Union[bool, str] = None):
    buttons = [
        [
            InlineKeyboardButton(text="Aᴜᴛʜ ᴜsᴇʀs ➜", callback_data="AUTHANSWER"),
            InlineKeyboardButton(
                text="ᴀᴅᴍɪɴs" if status == True else "ᴇᴠᴇʀʏᴏɴᴇ",
                callback_data="AUTH",
            ),
        ],
        [
            InlineKeyboardButton(text="Aᴜᴛʜ ᴜsᴇʀs", callback_data="AUTHLIST"),
        ],
        [
            InlineKeyboardButton(
                text="ʙᴀᴄᴋ",
                callback_data="settings_helper",
            ),
            InlineKeyboardButton(text="ᴄʟᴏsᴇ", callback_data="close"),
        ],
    ]
    return buttons


def playmode_users_markup(
    Direct: Union[bool, str] = None,
    Group: Union[bool, str] = None,
    Playtype: Union[bool, str] = None,
):
    buttons = [
        [
            InlineKeyboardButton(text="Sᴇᴀʀᴄʜ ᴍᴏᴅᴇ ➜", callback_data="SEARCHANSWER"),
            InlineKeyboardButton(
                text="ᴅɪʀᴇᴄᴛ" if Direct == True else "ɪɴʟɪɴᴇ",
                callback_data="MODECHANGE",
            ),
        ],
        [
            InlineKeyboardButton(text="Aᴅᴍɪɴ ᴄᴍᴅs ➜", callback_data="AUTHANSWER"),
            InlineKeyboardButton(
                text="ᴀᴅᴍɪɴs" if Group == True else "ᴇᴠᴇʀʏᴏɴᴇ",
                callback_data="CHANNELMODECHANGE",
            ),
        ],
        [
            InlineKeyboardButton(text="Pʟᴀʏ ᴛʏᴘᴇ ➜", callback_data="PLAYTYPEANSWER"),
            InlineKeyboardButton(
                text="ᴀᴅᴍɪɴs" if Playtype == True else "ᴇᴠᴇʀʏᴏɴᴇ",
                callback_data="PLAYTYPECHANGE",
            ),
        ],
        [
            InlineKeyboardButton(
                text="ʙᴀᴄᴋ",
                callback_data="settings_helper",
            ),
            InlineKeyboardButton(text="ᴄʟᴏsᴇ", callback_data="close"),
        ],
    ]
    return buttons
