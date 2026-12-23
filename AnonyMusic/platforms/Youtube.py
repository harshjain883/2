import asyncio
import logging
import os
import re
import time
from typing import Union

import aiohttp
from pyrogram.enums import MessageEntityType
from pyrogram.types import Message
from py_yt import VideosSearch, Playlist
from ytmusicapi import YTMusic

logger = logging.getLogger(__name__)

API_URL = os.environ.get("SHRUTI_API_URL", "https://api.shrutibots.in").rstrip("/")
API_KEY = os.environ.get("SHRUTI_API_KEY", "ShrutiBotsyvlG2yXlQML0nxYUSFou")

DOWNLOAD_DIR = "downloads"

_SEARCH_CACHE: dict[str, tuple[float, dict]] = {}
_SEARCH_CACHE_TTL = 600  # 10 minutes
_SEARCH_CACHE_MAX = 250


def _env_dir(name: str) -> str:
    value = os.environ.get(name, "").strip()
    return os.path.abspath(os.path.expanduser(value)) if value else ""


AUDIO_DOWNLOAD_PATH = _env_dir("AUDIO_DOWNLOAD_PATH")
VIDEO_DOWNLOAD_PATH = _env_dir("VIDEO_DOWNLOAD_PATH")
AUDIO_EXTENSIONS = ("webm", "m4a", "mp3", "ogg")
VIDEO_EXTENSIONS = ("mp4", "mkv", "webm")


def is_external_path(path) -> bool:
    if not path:
        return False
    full = os.path.abspath(str(path))
    for base in (AUDIO_DOWNLOAD_PATH, VIDEO_DOWNLOAD_PATH):
        if base and full.startswith(base + os.sep):
            return True
    return False


def _find_external(directory: str, video_id: str, extensions, resp=None):
    names = []
    if resp is not None:
        disposition = resp.content_disposition
        if disposition and disposition.filename:
            name = os.path.basename(disposition.filename)
            if name.startswith(video_id + "."):
                names.append(name)
    names.extend(f"{video_id}.{ext}" for ext in extensions)
    for name in names:
        path = os.path.join(directory, name)
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            return path
    return None


def _extract_video_id(link: str) -> str:
    if not link:
        return ""
    s = str(link).strip()
    if re.match(r"^[a-zA-Z0-9_-]{11}$", s):
        return s
    m = re.search(
        r"(?:youtube\.com/(?:[^/]+/.+/|(?:v|e(?:mbed)?)/|shorts/|.*[?&]v=)|youtu\.be/)([a-zA-Z0-9_-]{11})",
        s,
    )
    if m:
        return m.group(1)
    if "v=" in s:
        return s.split("v=")[-1].split("&")[0].strip()
    return s


def time_to_seconds(time_val):
    stringt = str(time_val)
    return sum(int(x) * 60 ** i for i, x in enumerate(reversed(stringt.split(":"))))


def _seconds_to_min(seconds: int) -> str:
    minutes, secs = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


_active_downloads: dict[str, asyncio.Task] = {}


async def _download_media(link: str, kind: str, timeout: int = 45) -> Union[str, None]:
    video_id = _extract_video_id(link)
    if not video_id or len(video_id) < 3:
        logger.warning(f"Invalid video_id extracted from link={link!r}")
        return None

    is_audio = kind == "audio"
    external = AUDIO_DOWNLOAD_PATH if is_audio else VIDEO_DOWNLOAD_PATH
    extensions = AUDIO_EXTENSIONS if is_audio else VIDEO_EXTENSIONS

    if external:
        found = _find_external(external, video_id, extensions)
        if found:
            return found

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    ext = "mp3" if is_audio else "mp4"
    cached_path = os.path.join(DOWNLOAD_DIR, f"{video_id}.{ext}")
    if os.path.exists(cached_path) and os.path.getsize(cached_path) > 1024:
        return cached_path

    dl_key = f"{video_id}_{kind}"
    if dl_key in _active_downloads:
        try:
            return await _active_downloads[dl_key]
        except Exception:
            pass

    async def _do_fetch() -> Union[str, None]:
        tmp_path = f"{cached_path}.{int(time.time() * 1000)}.part"
        for attempt in range(1, 3):
            try:
                client_timeout = aiohttp.ClientTimeout(
                    total=timeout, connect=10, sock_read=30
                )
                async with aiohttp.ClientSession(timeout=client_timeout) as session:
                    async with session.get(
                        f"{API_URL}/download",
                        params={"url": video_id, "type": kind, "api_key": API_KEY},
                    ) as resp:
                        if resp.status != 200:
                            err_body = (await resp.text())[:200]
                            logger.warning(
                                f"API download HTTP {resp.status} for {video_id} ({kind}) [attempt {attempt}]: {err_body!r}"
                            )
                            if attempt < 2:
                                await asyncio.sleep(1.0)
                                continue
                            return None

                        if external:
                            found = _find_external(external, video_id, extensions, resp)
                            if found:
                                return found

                        ctype = (resp.headers.get("Content-Type") or "").lower()
                        if "text/html" in ctype or "application/json" in ctype:
                            err_body = (await resp.text())[:200]
                            logger.warning(
                                f"API returned non-media ({ctype}) for {video_id} [attempt {attempt}]: {err_body!r}"
                            )
                            if attempt < 2:
                                await asyncio.sleep(1.0)
                                continue
                            return None

                        with open(tmp_path, "wb") as f:
                            async for chunk in resp.content.iter_chunked(131072):
                                f.write(chunk)

                if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 1024:
                    os.replace(tmp_path, cached_path)
                    logger.info(f"API download success: {video_id} ({kind}) -> {cached_path}")
                    return cached_path

                logger.warning(f"API returned empty/small file for {video_id} [attempt {attempt}]")
            except Exception as e:
                logger.warning(
                    f"API download failed for {video_id} ({kind}) [attempt {attempt}]: {type(e).__name__}: {e!r}"
                )
            finally:
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass

            if attempt < 2:
                await asyncio.sleep(1.0)

        return None

    task = asyncio.create_task(_do_fetch())
    _active_downloads[dl_key] = task
    try:
        return await task
    finally:
        _active_downloads.pop(dl_key, None)


async def download_song(link: str) -> Union[str, None]:
    return await _download_media(link, "audio", timeout=45)


async def download_video(link: str) -> Union[str, None]:
    return await _download_media(link, "video", timeout=90)


AUTOPLAY_REQUEST_TIMEOUT = 20
AUTOPLAY_MAX_RETRIES = 3
AUTOPLAY_RETRY_DELAY = 1
AUTOPLAY_RETRYABLE_STATUS = (408, 425, 429, 500, 502, 503, 504)


async def get_autoplay(
    video_id: str,
    timeout: int = AUTOPLAY_REQUEST_TIMEOUT,
    retries: int = AUTOPLAY_MAX_RETRIES,
    seed_id: str = None,
) -> list:
    video_id = _extract_video_id(video_id)
    if not video_id or len(video_id) < 3:
        return []

    params = {"video_id": video_id, "api_key": API_KEY}
    if seed_id and seed_id != video_id:
        params["seed_id"] = seed_id

    attempt = 0
    while attempt < retries:
        attempt += 1
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{API_URL}/autoplay",
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=timeout),
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("tracks", [])
                    if resp.status in AUTOPLAY_RETRYABLE_STATUS and attempt < retries:
                        await asyncio.sleep(AUTOPLAY_RETRY_DELAY)
                        continue
                    return []
        except (asyncio.TimeoutError, aiohttp.ClientError):
            if attempt < retries:
                await asyncio.sleep(AUTOPLAY_RETRY_DELAY)
                continue
            return []
        except Exception:
            return []

    return []


class YouTubeAPI:
    def __init__(self):
        self.base = "https://www.youtube.com/watch?v="
        self.regex = r"(?:youtube\.com|youtu\.be)"
        self.status = "https://www.youtube.com/oembed?url="
        self.listbase = "https://youtube.com/playlist?list="
        self.reg = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
        self.ytmusic = YTMusic(location="IN")

    def _extract_vid(self, link: str) -> str:
        return _extract_video_id(link)

    async def _search_one(self, query: str) -> dict:
        cache_key = query.strip().lower()
        now = time.time()
        cached = _SEARCH_CACHE.get(cache_key)
        if cached and (now - cached[0]) < _SEARCH_CACHE_TTL:
            return cached[1]

        def _store(data: dict) -> dict:
            if data and data.get("id"):
                if len(_SEARCH_CACHE) >= _SEARCH_CACHE_MAX:
                    oldest_key = min(_SEARCH_CACHE, key=lambda k: _SEARCH_CACHE[k][0])
                    _SEARCH_CACHE.pop(oldest_key, None)
                _SEARCH_CACHE[cache_key] = (now, data)
                _SEARCH_CACHE[(self.base + data["id"]).lower()] = (now, data)
            return data

        # 1. Try VideosSearch first
        try:
            results = VideosSearch(query, limit=1)
            res = (await results.next()).get("result") or []
            if res:
                r = res[0]
                return _store({
                    "title": r["title"],
                    "duration": r.get("duration") or "0:00",
                    "thumb": r["thumbnails"][0]["url"].split("?")[0],
                    "id": r["id"],
                    "link": r.get("link") or (self.base + r["id"]),
                })
        except Exception:
            pass

        # 2. Fallback to YTMusic search / song info
        try:
            vid = self._extract_vid(query)
            if vid and len(vid) == 11:
                def _ytm_get():
                    return self.ytmusic.get_song(vid)

                info = await asyncio.get_event_loop().run_in_executor(None, _ytm_get)
                vd = info.get("videoDetails", {})
                if vd.get("videoId"):
                    dur_sec = int(vd.get("lengthSeconds") or 0)
                    thumbs = vd.get("thumbnail", {}).get("thumbnails", [])
                    thumb_url = (
                        thumbs[-1]["url"].split("?")[0]
                        if thumbs
                        else f"https://i.ytimg.com/vi/{vd['videoId']}/hqdefault.jpg"
                    )
                    return _store({
                        "title": vd.get("title", "Unknown"),
                        "duration": _seconds_to_min(dur_sec) if dur_sec else "0:00",
                        "thumb": thumb_url,
                        "id": vd["videoId"],
                        "link": self.base + vd["videoId"],
                    })

            def _ytm_search():
                return self.ytmusic.search(query, filter="songs", limit=1) or self.ytmusic.search(
                    query, limit=1
                )

            ytm_res = await asyncio.get_event_loop().run_in_executor(None, _ytm_search)
            for item in ytm_res:
                vid = item.get("videoId")
                if vid:
                    dur_str = item.get("duration") or _seconds_to_min(
                        int(item.get("duration_seconds") or 0)
                    )
                    thumbs = item.get("thumbnails") or []
                    thumb_url = (
                        thumbs[-1]["url"].split("?")[0]
                        if thumbs
                        else f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
                    )
                    return _store({
                        "title": item.get("title", "Unknown"),
                        "duration": dur_str or "0:00",
                        "thumb": thumb_url,
                        "id": vid,
                        "link": self.base + vid,
                    })
        except Exception:
            pass

        return {}

    async def exists(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        return bool(re.search(self.regex, str(link)))

    async def url(self, message_1: Message) -> Union[str, None]:
        messages = [message_1]
        if message_1.reply_to_message:
            messages.append(message_1.reply_to_message)
        for message in messages:
            if message.entities:
                for entity in message.entities:
                    if entity.type == MessageEntityType.URL:
                        text = message.text or message.caption
                        return text[entity.offset : entity.offset + entity.length]
            elif message.caption_entities:
                for entity in message.caption_entities:
                    if entity.type == MessageEntityType.TEXT_LINK:
                        return entity.url
        return None

    async def details(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        data = await self._search_one(link)
        title = data.get("title")
        duration_min = data.get("duration")
        thumbnail = data.get("thumb")
        vidid = data.get("id")
        duration_sec = (
            int(time_to_seconds(duration_min))
            if duration_min and ":" in str(duration_min)
            else 0
        )
        return title, duration_min, duration_sec, thumbnail, vidid

    async def title(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        data = await self._search_one(link)
        return data.get("title")

    async def duration(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        data = await self._search_one(link)
        return data.get("duration")

    async def thumbnail(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        data = await self._search_one(link)
        return data.get("thumb")

    async def video(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        try:
            downloaded_file = await download_video(link)
            if downloaded_file:
                return 1, downloaded_file
            return 0, "Video download failed"
        except Exception as e:
            return 0, f"Video download error: {e}"

    async def playlist(self, link, limit, user_id, videoid: Union[bool, str] = None):
        if videoid:
            link = self.listbase + str(link)
        if "&" in link:
            link = link.split("&")[0]
        try:
            plist = await Playlist.get(link)
        except Exception:
            return []
        videos = (plist or {}).get("videos") or []
        ids = []
        for data in videos[:limit]:
            if not data:
                continue
            vid = data.get("id")
            if vid:
                ids.append(vid)
        return ids

    async def track(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        data = await self._search_one(link)
        track_details = {
            "title": data.get("title"),
            "link": data.get("link"),
            "vidid": data.get("id"),
            "duration_min": data.get("duration"),
            "thumb": data.get("thumb"),
        }
        return track_details, data.get("id")

    async def formats(self, link: str, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        return [], link

    async def slider(self, link: str, query_type: int, videoid: Union[bool, str] = None):
        if videoid:
            link = self.base + str(link)
        if "&" in link:
            link = link.split("&")[0]
        try:
            a = VideosSearch(link, limit=10)
            result = (await a.next()).get("result")
            if result and len(result) > query_type:
                title = result[query_type]["title"]
                duration_min = result[query_type]["duration"]
                vidid = result[query_type]["id"]
                thumbnail = result[query_type]["thumbnails"][0]["url"].split("?")[0]
                return title, duration_min, thumbnail, vidid
        except Exception:
            pass

        def _ytm_slider():
            return self.ytmusic.search(link, filter="songs", limit=10) or self.ytmusic.search(
                link, limit=10
            )

        ytm_res = await asyncio.get_event_loop().run_in_executor(None, _ytm_slider)
        item = ytm_res[query_type]
        vidid = item["videoId"]
        title = item.get("title", "Unknown")
        duration_min = item.get("duration") or _seconds_to_min(
            int(item.get("duration_seconds") or 0)
        )
        thumbs = item.get("thumbnails") or []
        thumbnail = (
            thumbs[-1]["url"].split("?")[0]
            if thumbs
            else f"https://i.ytimg.com/vi/{vidid}/hqdefault.jpg"
        )
        return title, duration_min, thumbnail, vidid

    async def get_related_videos(
        self,
        video_id: str,
        limit: int = 15,
        exclude_ids: set = None,
        seed_id: str = None,
    ) -> list:
        exclude_ids = set(exclude_ids or set())
        exclude_ids.add(video_id)
        if seed_id:
            exclude_ids.add(seed_id)

        seed_info = await self._search_one(self.base + video_id)
        seed_title = (seed_info.get("title") or "").lower()
        seed_core = re.sub(r"\(.*?\)|\[.*?\]|\|.*", "", seed_title).strip()
        seed_words = {
            w
            for w in re.findall(r"[a-z]{4,}", seed_core)
            if w
            not in (
                "song",
                "video",
                "audio",
                "official",
                "full",
                "lyrical",
                "lyrics",
                "music",
                "from",
                "feat",
                "latest",
                "hindi",
                "punjabi",
            )
        }

        raw_tracks = []

        # 1. Priority 1: YTMusic "You Might Also Like"
        try:
            def _ytm_similar():
                wp = self.ytmusic.get_watch_playlist(videoId=video_id, limit=10)
                tracks = []
                rel_id = wp.get("related")
                if rel_id:
                    rel_data = self.ytmusic.get_song_related(rel_id)
                    for section in rel_data:
                        sec_title = (section.get("title") or "").lower()
                        if any(
                            k in sec_title
                            for k in ("like", "similar", "recommend", "song", "track")
                        ):
                            for item in section.get("contents", []):
                                if item.get("videoId"):
                                    tracks.append(item)
                for t in wp.get("tracks", [])[1:]:
                    if t.get("videoId"):
                        tracks.append(t)
                return tracks

            raw_tracks = await asyncio.get_event_loop().run_in_executor(None, _ytm_similar)
        except Exception:
            raw_tracks = []

        # 2. Fallback 2: ShrutiBots API /autoplay
        if not raw_tracks:
            raw_tracks = await get_autoplay(video_id, seed_id=seed_id)

        bad_keywords = (
            "#",
            "virul",
            "viral",
            "shorts",
            "reels",
            "status",
            "whatsapp",
            "style",
            "type beat",
            "mashup",
            "jukebox",
            "nonstop",
            "non-stop",
            "slowed",
            "reverb",
            "8d audio",
            "sped up",
            "ringtone",
            "bgm",
            "saril",
            "serial",
            "1 hour",
            "1hr",
            "loop",
            "live concert",
            "concert",
        )

        formatted = []
        seen_ids = set()
        for item in raw_tracks:
            cid = str(
                item.get("video_id") or item.get("videoId") or item.get("id") or ""
            ).strip()
            if not cid or cid in exclude_ids or cid in seen_ids or len(cid) != 11:
                continue

            title = str(item.get("title") or "").strip()
            if not title:
                try:
                    info = await self._search_one(self.base + cid)
                    title = info.get("title") or ""
                    if info.get("duration") and info.get("duration") != "0:00":
                        item["duration"] = info["duration"]
                except Exception:
                    continue

            if not title:
                continue

            t_low = title.lower()
            if any(bk in t_low for bk in bad_keywords):
                continue

            cand_core = re.sub(r"\(.*?\)|\[.*?\]|\|.*", "", t_low).strip()
            cand_words = {w for w in re.findall(r"[a-z]{4,}", cand_core)}
            if seed_words and cand_words:
                overlap = len(seed_words & cand_words) / max(
                    1, min(len(seed_words), len(cand_words))
                )
                if overlap >= 0.6:
                    continue

            dur_val = (
                item.get("duration")
                or item.get("length")
                or item.get("duration_seconds")
                or ""
            )
            if isinstance(dur_val, (int, float)) and dur_val > 0:
                dur_sec = int(dur_val)
                dur_str = _seconds_to_min(dur_sec)
            elif str(dur_val).isdigit() and int(dur_val) > 0:
                dur_sec = int(dur_val)
                dur_str = _seconds_to_min(dur_sec)
            else:
                dur_str = str(dur_val)
                dur_sec = time_to_seconds(dur_str) if ":" in dur_str else 0

            if dur_sec > 0 and (dur_sec < 90 or dur_sec > 540):
                continue

            seen_ids.add(cid)
            formatted.append(
                {
                    "id": cid,
                    "title": title,
                    "duration": dur_str or "3:30",
                }
            )
            if len(formatted) >= limit:
                break

        return formatted

    async def prefetch(self, vidid: str, video: bool = False):
        try:
            if not vidid:
                return
            link = vidid if "http" in str(vidid) else self.base + str(vidid)
            if video:
                await download_video(link)
            else:
                await download_song(link)
        except Exception:
            pass

    async def download_thumbnail(self, vidid: str, thumbnail: str = None):
        try:
            if not vidid:
                return None
            os.makedirs("cache", exist_ok=True)
            out_path = os.path.join("cache", f"thumb_{vidid}.jpg")
            if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return out_path
            url = thumbnail or f"https://i.ytimg.com/vi/{vidid}/hqdefault.jpg"
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        data = await resp.read()
                        with open(out_path, "wb") as f:
                            f.write(data)
                        return out_path
        except Exception:
            pass
        return None

    async def download(
        self,
        link: str,
        mystic,
        video: Union[bool, str] = None,
        videoid: Union[bool, str] = None,
        songaudio: Union[bool, str] = None,
        songvideo: Union[bool, str] = None,
        format_id: Union[bool, str] = None,
        title: Union[bool, str] = None,
    ):
        if videoid:
            link = self.base + str(link)
        is_video = bool(video or songvideo)
        try:
            if is_video:
                downloaded_file = await download_video(link)
            else:
                downloaded_file = await download_song(link)
            if downloaded_file:
                return downloaded_file, True
            return None, False
        except Exception as e:
            logger.error(f"YouTube.download error: {type(e).__name__}: {e!r}")
            return None, False


YouTube = YouTubeAPI()
