import sys

from pyrogram import Client

import config

from ..logging import LOGGER

assistants = []
assistantids = []


class Userbot(Client):
    def __init__(self):
        self.one = Client(
            name="AnonyAss1",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING1),
            no_updates=True,
        )
        self.two = Client(
            name="AnonyAss2",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING2),
            no_updates=True,
        )
        self.three = Client(
            name="AnonyAss3",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING3),
            no_updates=True,
        )
        self.four = Client(
            name="AnonyAss4",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING4),
            no_updates=True,
        )
        self.five = Client(
            name="AnonyAss5",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING5),
            no_updates=True,
        )
        self.six = Client(
            name="AnonyAss6",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING6),
            no_updates=True,
        )
        self.seven = Client(
            name="AnonyAss7",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING7),
            no_updates=True,
        )

    async def start(self):
        LOGGER(__name__).info(f"Starting Assistant Clients...")
        if config.STRING1:
            await self.one.start()
            try:
                await self.one.join_chat("DevilsHeavenMF")
                await self.one.join_chat("FallenAssociation")
            except:
                pass
            assistants.append(1)
            try:
                await self.one.send_message(config.LOGGER_ID, "Assistant Started")
            except:
                LOGGER(__name__).error(
                    f"Assistant Account 1 has failed to access the log Group."
                )
                sys.exit()
            get_me = await self.one.get_me()
            self.one.id = get_me.id
            self.one.name = get_me.mention
            self.one.username = get_me.username
            assistantids.append(get_me.id)
            LOGGER(__name__).info(f"Assistant Started as {self.one.name}")
        if config.STRING2:
            await self.two.start()
            try:
                await self.two.join_chat("DevilsHeavenMF")
                await self.two.join_chat("FallenAssociation")
            except:
                pass
            assistants.append(2)
            try:
                await self.two.send_message(config.LOGGER_ID, "Assistant Started")
            except:
                LOGGER(__name__).error(
                    f"Assistant Account 2 has failed to access the log Group."
                )
                sys.exit()
            get_me = await self.two.get_me()
            self.two.id = get_me.id
            self.two.name = get_me.mention
            self.two.username = get_me.username
            assistantids.append(get_me.id)
            LOGGER(__name__).info(f"Assistant Two Started as {self.two.name}")
        if config.STRING3:
            await self.three.start()
            try:
                await self.three.join_chat("DevilsHeavenMF")
                await self.three.join_chat("FallenAssociation")
            except:
                pass
            assistants.append(3)
            try:
                await self.three.send_message(config.LOGGER_ID, "Assistant Started")
            except:
                LOGGER(__name__).error(
                    f"Assistant Account 3 has failed to access the log Group."
                )
                sys.exit()
            get_me = await self.three.get_me()
            self.three.id = get_me.id
            self.three.name = get_me.mention
            self.three.username = get_me.username
            assistantids.append(get_me.id)
            LOGGER(__name__).info(f"Assistant Three Started as {self.three.name}")
        if config.STRING4:
            await self.four.start()
            try:
                await self.four.join_chat("DevilsHeavenMF")
                await self.four.join_chat("FallenAssociation")
            except:
                pass
            assistants.append(4)
            try:
                await self.four.send_message(config.LOGGER_ID, "Assistant Started")
            except:
                LOGGER(__name__).error(
                    f"Assistant Account 4 has failed to access the log Group."
                )
                sys.exit()
            get_me = await self.four.get_me()
            self.four.id = get_me.id
            self.four.name = get_me.mention
            self.four.username = get_me.username
            assistantids.append(get_me.id)
            LOGGER(__name__).info(f"Assistant Four Started as {self.four.name}")
        if config.STRING5:
            await self.five.start()
            try:
                await self.five.join_chat("DevilsHeavenMF")
                await self.five.join_chat("FallenAssociation")
            except:
                pass
            assistants.append(5)
            try:
                await self.five.send_message(config.LOGGER_ID, "Assistant Started")
            except:
                LOGGER(__name__).error(
                    f"Assistant Account 5 has failed to access the log Group."
                )
                sys.exit()
            get_me = await self.five.get_me()
            self.five.id = get_me.id
            self.five.name = get_me.mention
            self.five.username = get_me.username
            assistantids.append(get_me.id)
            LOGGER(__name__).info(f"Assistant Five Started as {self.five.name}")

        if config.STRING6:
            await self.six.start()
            try:
                await self.six.join_chat("DevilsHeavenMF")
                await self.six.join_chat("FallenAssociation")
            except:
                pass
            assistants.append(6)
            try:
                await self.six.send_message(config.LOGGER_ID, "Assistant Started")
            except:
                LOGGER(__name__).error(
                    f"Assistant Account 6 has failed to access the log Group."
                )
                sys.exit()
            get_me = await self.six.get_me()
            self.six.id = get_me.id
            self.six.name = get_me.mention
            self.six.username = get_me.username
            assistantids.append(get_me.id)
            LOGGER(__name__).info(f"Assistant Six Started as {self.six.name}")

        if config.STRING7:
            await self.seven.start()
            try:
                await self.seven.join_chat("DevilsHeavenMF")
                await self.seven.join_chat("FallenAssociation")
            except:
                pass
            assistants.append(7)
            try:
                await self.seven.send_message(config.LOGGER_ID, "Assistant Started")
            except:
                LOGGER(__name__).error(
                    f"Assistant Account 7 has failed to access the log Group."
                )
                sys.exit()
            get_me = await self.seven.get_me()
            self.seven.id = get_me.id
            self.seven.name = get_me.mention
            self.seven.username = get_me.username
            assistantids.append(get_me.id)
            LOGGER(__name__).info(f"Assistant Seven Started as {self.seven.name}")
