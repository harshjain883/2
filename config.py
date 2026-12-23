from os import getenv

from dotenv import load_dotenv
from pyrogram import filters

load_dotenv()


API_ID = int(getenv("API_ID", "35304614"))
API_HASH = getenv("API_HASH", "5607bebe7e0fe210300e14549ac85b92")
BOT_TOKEN = getenv("BOT_TOKEN", "7793503005:AAEfpFLBCG5hnwmDO29PtSlMBqgxMDX3fuk")

BOT_NAMES = getenv("BOT_NAMES", "Love383663Bot Miss38939bot").lower()
BOT_USERNAMES = BOT_NAMES.split()
MONGO_DB_URI = getenv("MONGO_DB_URI", "mongodb+srv://musicnew:loveverma83@musicnew.edokwq8.mongodb.net/?appName=musicnew")

ADS_MODE = bool(getenv("ADS_MODE", None))
ASS_AUTO_LEAVE = bool(getenv("ASS_AUTO_LEAVE", None))
DURATION_LIMIT_MIN = int(getenv("DURATION_LIMIT", "99999999"))
SONG_DOWNLOAD_DURATION = int(getenv("SONG_DOWNLOAD_DURATION_LIMIT", "180"))
LOGGER_ID = int(getenv("LOGGER_ID", "-1001652916117"))
OWNER_ID = int(getenv("OWNER_ID", "7854213599"))

HEROKU_APP_NAME = getenv("HEROKU_APP_NAME")
HEROKU_API_KEY = getenv("HEROKU_API_KEY")

UPSTREAM_REPO = getenv(
    "UPSTREAM_REPO",
    "https://github.com/harshjain883/new",
)
UPSTREAM_BRANCH = getenv("UPSTREAM_BRANCH", "master")
GIT_TOKEN = getenv(
    "GIT_TOKEN", None)

SUPPORT_CHAT = getenv("SUPPORT_CHAT", "https://t.me/DevilsHeavenMF")
SUPPORT_CHANNEL = getenv("SUPPORT_CHANNEL", "https://t.me/FallenAssociation")

SPOTIFY_CLIENT_ID = getenv("SPOTIFY_CLIENT_ID", "a8ff19344adb447bb4fe755f6f200a60")
SPOTIFY_CLIENT_SECRET = getenv("SPOTIFY_CLIENT_SECRET", "784a2fbead694c8bb928d499572dc70b")

TG_AUDIO_FILESIZE_LIMIT = int(getenv("TG_AUDIO_FILESIZE_LIMIT", 157286400))
TG_VIDEO_FILESIZE_LIMIT = int(getenv("TG_VIDEO_FILESIZE_LIMIT", 1610612736))

STRING1 = getenv("STRING_SESSION", "BQIatKYAD3sHLQ3Y7n3QFOxM9FO9U8Bo5IDn1ECEVIxGFJDRrgsYzpGXVF21bx817JorkmcUaF-5JLBCw0IjSw02qvVIrjoITeDYBYg1sGxR1okyofE8-zgWzbi9be-vb-s8dZZev4rS8X5OUQmNRdL1WV2tpHVZHl7mxSS9qwvbU9dF_Hy8Ie0rH4lf5ntCw1QTwuGdaaN1v4r38Y3g7ufjZ9eRFhHXjjb5K3O8_b9p2KJg7Tz-LB6wFdJsBmkhnCsDc-6nhr83tzwR099sfaUfJbUMLdDbpN6eXMze6NWYKow29jwNRP-pW1gCWQLqPzEyGsp3P7XEXL4Kwfe4yBIvyFigtwAAAAHnf6uZAA")
STRING2 = getenv("STRING_SESSION2", None)
STRING3 = getenv("STRING_SESSION3", None)
STRING4 = getenv("STRING_SESSION4", None)
STRING5 = getenv("STRING_SESSION5", None)
STRING6 = getenv("STRING_SESSION6", None)
STRING7 = getenv("STRING_SESSION7", None)

BANNED_USERS = filters.user()
YTDOWNLOADER = 1
LOG = 2
adminlist = {}
lyrical = {}
votemode = {}
clean = {}
autoclean = []
confirmer = {}
HELPABLE = {}


START_IMG_URL = getenv("START_IMG_URL", "https://te.legra.ph/file/ba5c631071f91b4807cb9.jpg")
PING_IMG_URL = getenv("PING_IMG_URL", "https://te.legra.ph/file/106feb4f4c4df7a8f57f9.jpg")
PLAYLIST_IMG_URL = "https://te.legra.ph/file/4ec5ae4381dffb039b4ef.jpg"
STATS_IMG_URL = "https://te.legra.ph/file/e906c2def5afe8a9b9120.jpg"
TELEGRAM_AUDIO_URL = "https://te.legra.ph/file/6298d377ad3eb46711644.jpg"
TELEGRAM_VIDEO_URL = "https://te.legra.ph/file/6298d377ad3eb46711644.jpg"
STREAM_IMG_URL = "https://te.legra.ph/file/bd995b032b6bd263e2cc9.jpg"
SOUNCLOUD_IMG_URL = "https://te.legra.ph/file/bb0ff85f2dd44070ea519.jpg"
YOUTUBE_IMG_URL = "https://te.legra.ph/file/6298d377ad3eb46711644.jpg"
SPOTIFY_ARTIST_IMG_URL = "https://te.legra.ph/file/37d163a2f75e0d3b403d6.jpg"
SPOTIFY_ALBUM_IMG_URL = "https://te.legra.ph/file/b35fd1dfca73b950b1b05.jpg"
SPOTIFY_PLAYLIST_IMG_URL = "https://te.legra.ph/file/95b3ca7993bbfaf993dcb.jpg"


def time_to_seconds(time):
    stringt = str(time)
    return sum(int(x) * 60**i for i, x in enumerate(reversed(stringt.split(":"))))


DURATION_LIMIT = int(time_to_seconds(f"{DURATION_LIMIT_MIN}:00"))
SONG_DOWNLOAD_DURATION_LIMIT = int(time_to_seconds(f"{SONG_DOWNLOAD_DURATION}:00"))
