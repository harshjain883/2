import sys
import asyncio
import traceback

from functools import wraps
from pyrogram.enums import ParseMode
from pyrogram.errors import MessageIdInvalid, FloodWait, Forbidden, SlowmodeWait, ChatAdminRequired
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from config import LOGGER_ID
from AnonyMusic import app


class AssistantErr(Exception):
    def __init__(self, errr: str):
        super().__init__(errr)


def split_limits(text):
    if len(text) < 2048:
        return [text]

    lines = text.splitlines(True)
    small_msg = ""
    result = []
    for line in lines:
        if len(small_msg) + len(line) < 2048:
            small_msg += line
        else:
            result.append(small_msg)
            small_msg = line

    result.append(small_msg)
    return result


def capture_err(func):
    @wraps(func)
    async def capture(client, message, *args, **kwargs):
        try:
            return await func(client, message, *args, **kwargs)
        except (Forbidden, SlowmodeWait, ChatAdminRequired):
            return await func(client, message, *args, **kwargs)

        try:
            return await func(client, message, *args, **kwargs)
        except (MessageIdInvalid, IndexError):
            pass

        try:
            return await func(client, message, *args, **kwargs)
        except FloodWait as fw:
            await asyncio.sleep(fw.value)
        except Exception as err:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            errors = traceback.format_exception(
                exc_type,
                value=exc_obj,
                tb=exc_tb,
            )
            error_feedback = split_limits(
                "{0} ᴇʀʀᴏʀ ʟᴏɢ\n\n<b>ᴜsᴇʀ ɪᴅ :</b> <code>{1}</code> | {2}\n<b>ᴄʜᴀᴛ ɪᴅ :</b> <code>{3}</code>\n\n<b>ᴛʀɪɢɢᴇʀ :</b> <code>{4}</code>\n\n<b>ᴇʀʀᴏʀ :</b> <pre language='python'>{5}</pre>\n".format(
                    app.name,
                    0 if not message.from_user else message.from_user.id,
                    0 if not message.from_user else message.from_user.mention,
                    0 if not message.chat else message.chat.id,
                    message.text or message.caption,
                    "".join(errors),
                ),
            )
            for x in error_feedback:
                await app.send_message(chat_id=LOGGER_ID, text=x, parse_mode=ParseMode.HTML)
            raise err

    return capture
