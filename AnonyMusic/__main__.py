import asyncio
import importlib
import sys

from pyrogram import idle
from pytgcalls.exceptions import NoActiveGroupCall

import config
from config import HELPABLE
from AnonyMusic import LOGGER, app, userbot
from AnonyMusic.core.call import Anony
from AnonyMusic.plugins import ALL_MODULES
from AnonyMusic.utils.autofix_reporter import (
    install_global_error_handlers,
    report_crash_to_github,
)
from AnonyMusic.utils.database import get_banned_users, get_gbanned


async def init():
    global HELPABLE
    # Activate global uncaught & asyncio error reporting
    install_global_error_handlers()

    if (
        not config.STRING1
        and not config.STRING2
        and not config.STRING3
        and not config.STRING4
        and not config.STRING5
    ):
        LOGGER("AnonyMusic").error(
            "No Assistant Clients Vars Defined!.. Exiting Process."
        )
        return
    try:
        users = await get_gbanned()
        for user_id in users:
            config.BANNED_USERS.add(user_id)
        users = await get_banned_users()
        for user_id in users:
            config.BANNED_USERS.add(user_id)
    except:
        pass
    await app.start()
    for all_module in ALL_MODULES:
        try:
            imported_module = importlib.import_module("AnonyMusic.plugins" + all_module)
        except Exception:
            report_crash_to_github(
                *sys.exc_info(),
                context=f"Plugin Import Crash: AnonyMusic.plugins{all_module}",
            )
            raise
        if hasattr(imported_module, "__MODULE__") and imported_module.__MODULE__:
            imported_module.__MODULE__ = imported_module.__MODULE__
            if hasattr(imported_module, "__HELP__") and imported_module.__HELP__:
                HELPABLE[
                    imported_module.__MODULE__.replace(" ", "_").lower()
                ] = imported_module
    LOGGER("AnonyMusic.plugins").info("Successfully Imported Modules.")
    await userbot.start()
    await Anony.start()
    await Anony.decorators()
    try:
        await Anony.stream_call(
            "https://te.legra.ph/file/f697ec286ea0621eb60a5.mp4"
        )
    except NoActiveGroupCall:
        LOGGER("AnonyMusic").error(
            "[ERROR] - \n\nPlease turn on your Logger Group's Voice Call."
        )
        sys.exit()
    except:
        pass
    LOGGER("AnonyMusic").info("AnonyMusic Bot Started Successfully")
    await idle()


if __name__ == "__main__":
    try:
        asyncio.get_event_loop().run_until_complete(init())
    except Exception:
        report_crash_to_github(*sys.exc_info(), context="Bot Startup / Main Loop Crash")
        raise
    LOGGER("AnonyMusic").info("Stopping AnonyMusic Bot! GoodBye")
