import time

from pyrogram import filters

import config
from AnonyMusic.core.mongo import pymongodb

from .logging import LOGGER

SUDOERS = filters.user()

_boot_ = time.time()


def dbb():
    global db
    db = {}
    LOGGER(__name__).info(f"Database Initialized.")


def sudo():
    global SUDOERS
    OWNER = config.OWNER_ID
    sudoersdb = pymongodb.sudoers
    sudoers = sudoersdb.find_one({"sudo": "sudo"})
    sudoers = [] if not sudoers else sudoers["sudoers"]
    SUDOERS.add(OWNER)
    if OWNER not in sudoers:
        sudoers.append(OWNER)
        sudoersdb.update_one(
            {"sudo": "sudo"},
            {"$set": {"sudoers": sudoers}},
            upsert=True,
        )
    if sudoers:
        for x in sudoers:
            SUDOERS.add(x)
    LOGGER(__name__).info(f"Sudoers Loaded.")
