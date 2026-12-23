from AnonyMusic.core.bot import AnonyBot
from AnonyMusic.core.dir import dirr
from AnonyMusic.core.userbot import Userbot
from AnonyMusic.misc import dbb, sudo

from .logging import LOGGER

dirr()
dbb()
sudo()

app = AnonyBot()
userbot = Userbot()

from .platforms import *

YouTube = YouTubeAPI()
Carbon = CarbonAPI()
Spotify = SpotifyAPI()
Apple = AppleAPI()
Resso = RessoAPI()
SoundCloud = SoundAPI()
Telegram = TeleAPI()
