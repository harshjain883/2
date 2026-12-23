import asyncio
import os
import re
import time
from os import path
from typing import Union

from pyrogram import Client
from pyrogram.types import InlineKeyboardMarkup

from pytgcalls import PyTgCalls
from pytgcalls import filters as fl
from pytgcalls.types import StreamEnded
from pytgcalls.types import (
    AudioQuality,
    VideoQuality,
    MediaStream,
    Update,
    ChatUpdate,
)

try:
    from ntgcalls import TelegramServerError
except ImportError:
    TelegramServerError = Exception

import config
from AnonyMusic import LOGGER, YouTube, app
from AnonyMusic.misc import db
from AnonyMusic.utils.database import (
    add_active_chat,
    add_active_video_chat,
    autoplay_off,
    get_loop,
    group_assistant,
    is_active_video_chat,
    is_autoplay_on,
    music_on,
    remove_active_chat,
    remove_active_video_chat,
    set_loop,
)
from AnonyMusic.utils.exceptions import AssistantErr
from AnonyMusic.utils.formatters import check_duration, seconds_to_min, speed_converter, time_to_seconds
from AnonyMusic.utils.inline.play import stream_markup, telegram_markup
from AnonyMusic.utils.stream.autoclear import auto_clean
from AnonyMusic.utils.stream.queue import put_queue
from AnonyMusic.utils.thumbnails import gen_thumb


MAX_AUTOPLAY_SKIPS = 6


def _normalize_title(title: str) -> str:
    clean = re.sub(r"\(.*?\)|\[.*?\]|\|.*", "", str(title or "").lower())
    clean = re.sub(r"[^a-z0-9\s]", "", clean)
    return " ".join(clean.split())


def _build_stream(link: str, video: bool = False, ffmpeg_parameters: str = None) -> MediaStream:
    if video:
        if ffmpeg_parameters:
            return MediaStream(
                link,
                audio_parameters=AudioQuality.STUDIO,
                video_parameters=VideoQuality.SD_480p,
                ffmpeg_parameters=ffmpeg_parameters,
            )
        return MediaStream(
            link,
            audio_parameters=AudioQuality.STUDIO,
            video_parameters=VideoQuality.SD_480p,
        )
    if ffmpeg_parameters:
        return MediaStream(
            link,
            audio_parameters=AudioQuality.STUDIO,
            video_flags=MediaStream.Flags.IGNORE,
            ffmpeg_parameters=ffmpeg_parameters,
        )
    return MediaStream(
        link,
        audio_parameters=AudioQuality.STUDIO,
        video_flags=MediaStream.Flags.IGNORE,
    )


async def _clear_(chat_id: int) -> None:
    db[chat_id] = []
    await remove_active_video_chat(chat_id)
    await remove_active_chat(chat_id)


ENABLE_NO_LISTENER: bool = False
_listener_tasks: dict = {}


async def _no_listener_checker(self, client, chat_id: int, delay: int = 60):
    if not ENABLE_NO_LISTENER:
        return

    await asyncio.sleep(delay)
    while True:
        try:
            if chat_id not in db or not db.get(chat_id):
                break

            from AnonyMusic.core.userbot import assistantids
            participants = await client.get_participants(chat_id)
            real_listeners = [
                p for p in participants
                if p.user_id not in assistantids
            ]

            if not real_listeners:
                await app.send_message(
                    chat_id,
                    f"➻ **ɴᴏ ᴏɴᴇ ᴡᴀs ʟɪsᴛᴇɴɪɴɢ...** 🥺\n\n"
                    f"ɪ ʟᴇғᴛ ᴛʜᴇ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ʙᴇᴄᴀᴜsᴇ ᴇᴠᴇʀʏᴏɴᴇ ʟᴇғᴛ. "
                    f"ᴩʟᴀʏ ᴀ sᴏɴɢ ᴀɴʏᴛɪᴍᴇ ᴛᴏ ʙʀɪɴɢ ᴍᴇ ʙᴀᴄᴋ ! 🎵🥀",
                )
                await _clear_(chat_id)
                await autoplay_off(chat_id)
                try:
                    await client.leave_call(chat_id)
                except Exception:
                    pass
                break

        except Exception:
            pass

        await asyncio.sleep(delay)

    _listener_tasks.pop(chat_id, None)


def _start_listener_check(self, client, chat_id: int):
    if not ENABLE_NO_LISTENER:
        return

    existing = _listener_tasks.get(chat_id)
    if existing and not existing.done():
        existing.cancel()
    task = asyncio.create_task(
        _no_listener_checker(self, client, chat_id)
    )
    _listener_tasks[chat_id] = task


def _stop_listener_check(chat_id: int):
    task = _listener_tasks.pop(chat_id, None)
    if task and not task.done():
        task.cancel()


class Call(PyTgCalls):

    def __init__(self):
        self._chat_locks: dict[int, asyncio.Lock] = {}
        self._last_end_ts: dict[int, float] = {}
        self._last_play_ts: dict[int, float] = {}
        self._autoplay_skip_count: dict[int, int] = {}

        self.userbot1 = Client(name="AnonyAss1", api_id=config.API_ID, api_hash=config.API_HASH, session_string=str(config.STRING1))
        self.one   = PyTgCalls(self.userbot1, cache_duration=240)
        self.userbot2 = Client(name="AnonyAss2", api_id=config.API_ID, api_hash=config.API_HASH, session_string=str(config.STRING2))
        self.two   = PyTgCalls(self.userbot2, cache_duration=240)
        self.userbot3 = Client(name="AnonyAss3", api_id=config.API_ID, api_hash=config.API_HASH, session_string=str(config.STRING3))
        self.three = PyTgCalls(self.userbot3, cache_duration=240)
        self.userbot4 = Client(name="AnonyAss4", api_id=config.API_ID, api_hash=config.API_HASH, session_string=str(config.STRING4))
        self.four  = PyTgCalls(self.userbot4, cache_duration=240)
        self.userbot5 = Client(name="AnonyAss5", api_id=config.API_ID, api_hash=config.API_HASH, session_string=str(config.STRING5))
        self.five  = PyTgCalls(self.userbot5, cache_duration=240)
        self.userbot6 = Client(name="AnonyAss6", api_id=config.API_ID, api_hash=config.API_HASH, session_string=str(config.STRING6))
        self.six   = PyTgCalls(self.userbot6, cache_duration=240)
        self.userbot7 = Client(name="AnonyAss7", api_id=config.API_ID, api_hash=config.API_HASH, session_string=str(config.STRING7))
        self.seven = PyTgCalls(self.userbot7, cache_duration=240)

    def _get_lock(self, chat_id: int) -> asyncio.Lock:
        lock = self._chat_locks.get(chat_id)
        if lock is None:
            lock = asyncio.Lock()
            self._chat_locks[chat_id] = lock
        return lock

    def _mark_played(self, chat_id: int, vidid: str, title: str = ""):
        if not vidid or vidid in ("telegram", "soundcloud"):
            return
        played_set = getattr(self, f"played_vids_{chat_id}", None)
        if played_set is None:
            played_set = set()
            setattr(self, f"played_vids_{chat_id}", played_set)
        played_set.add(str(vidid).strip())
        setattr(self, f"last_vid_{chat_id}", str(vidid).strip())

        if title:
            norm = _normalize_title(title)
            if norm:
                played_titles = getattr(self, f"played_titles_{chat_id}", None)
                if played_titles is None:
                    played_titles = set()
                    setattr(self, f"played_titles_{chat_id}", played_titles)
                played_titles.add(norm)

    def _get_played_set(self, chat_id: int) -> set:
        return getattr(self, f"played_vids_{chat_id}", set())

    def _get_played_titles(self, chat_id: int) -> set:
        return getattr(self, f"played_titles_{chat_id}", set())

    def _reset_autoplay_state(self, chat_id: int):
        setattr(self, f"played_vids_{chat_id}", set())
        setattr(self, f"played_titles_{chat_id}", set())
        setattr(self, f"last_vid_{chat_id}", None)
        setattr(self, f"initial_seed_{chat_id}", None)
        self._autoplay_skip_count[chat_id] = 0

    async def pause_stream(self, chat_id: int):
        assistant = await group_assistant(self, chat_id)
        await assistant.pause(chat_id)

    async def resume_stream(self, chat_id: int):
        assistant = await group_assistant(self, chat_id)
        await assistant.resume(chat_id)

    async def stop_stream(self, chat_id: int):
        assistant = await group_assistant(self, chat_id)
        try:
            _stop_listener_check(chat_id)
            self._reset_autoplay_state(chat_id)
            await autoplay_off(chat_id)
            await _clear_(chat_id)
            await assistant.leave_call(chat_id)
        except Exception:
            pass

    async def stop_stream_force(self, chat_id: int):
        clients = [
            (config.STRING1, self.one), (config.STRING2, self.two),
            (config.STRING3, self.three), (config.STRING4, self.four),
            (config.STRING5, self.five), (config.STRING6, self.six),
            (config.STRING7, self.seven),
        ]
        for string, client in clients:
            if string:
                try:
                    await client.leave_call(chat_id)
                except Exception:
                    pass
        try:
            self._reset_autoplay_state(chat_id)
            await autoplay_off(chat_id)
            await _clear_(chat_id)
        except Exception:
            pass

    async def speedup_stream(self, chat_id: int, file_path, speed, playing):
        assistant = await group_assistant(self, chat_id)
        if str(speed) != str("1.0"):
            base = path.basename(file_path)
            chatdir = os.path.join(os.getcwd(), "playback", str(speed))
            if not os.path.isdir(chatdir):
                os.makedirs(chatdir)
            out = path.join(chatdir, base)
            if not path.isfile(out):
                vs = {"0.5": 2.0, "0.75": 1.35, "1.5": 0.68, "2.0": 0.5}.get(str(speed), 1.0)
                proc = await asyncio.create_subprocess_shell(
                    cmd=(f"ffmpeg -i {file_path} -filter:v setpts={vs}*PTS -filter:a atempo={speed} {out}"),
                    stdin=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                await proc.communicate()
        else:
            out = file_path
        dur = await asyncio.get_event_loop().run_in_executor(None, check_duration, out)
        dur = int(dur)
        played, con_seconds = speed_converter(playing[0]["played"], speed)
        duration = seconds_to_min(dur)
        video = True if playing[0]["streamtype"] == "video" else False
        stream = _build_stream(out, video=video, ffmpeg_parameters=f"-ss {played} -to {duration}")
        if str(db[chat_id][0]["file"]) == str(file_path):
            self._last_play_ts[chat_id] = time.monotonic()
            await assistant.play(chat_id, stream)
        else:
            raise AssistantErr("AYOOOOO NOOB")
        if str(db[chat_id][0]["file"]) == str(file_path):
            exis = (playing[0]).get("old_dur")
            if not exis:
                db[chat_id][0]["old_dur"] = db[chat_id][0]["dur"]
                db[chat_id][0]["old_second"] = db[chat_id][0]["seconds"]
            db[chat_id][0]["played"] = con_seconds
            db[chat_id][0]["dur"] = duration
            db[chat_id][0]["seconds"] = dur
            db[chat_id][0]["speed_path"] = out
            db[chat_id][0]["speed"] = speed

    async def force_stop_stream(self, chat_id: int, skip_autoplay: bool = False):
        assistant = await group_assistant(self, chat_id)
        try:
            check = db.get(chat_id)
            if check:
                popped = check.pop(0)
                if popped:
                    _vid = popped.get("vidid", "")
                    _t   = popped.get("title", "")
                    if _vid and _vid not in ("telegram", "soundcloud"):
                        self._mark_played(chat_id, _vid, _t)
        except Exception:
            pass

        # If Autoplay is ON and queue is now empty, play next autoplay track (skip when forceplaying a user track)
        if not skip_autoplay and await is_autoplay_on(chat_id) and not db.get(chat_id):
            skips = self._autoplay_skip_count.get(chat_id, 0) + 1
            self._autoplay_skip_count[chat_id] = skips
            if skips <= MAX_AUTOPLAY_SKIPS:
                last_vidid = getattr(self, f"last_vid_{chat_id}", None)
                if last_vidid:
                    last_user    = getattr(self, f"last_user_{chat_id}",    app.name)
                    last_user_id = getattr(self, f"last_user_id_{chat_id}", 0)
                    LOGGER(__name__).info(f"[Autoplay] skip {skips}/{MAX_AUTOPLAY_SKIPS} in chat {chat_id}")
                    return await self.trigger_autoplay(assistant, chat_id, last_vidid, last_user, last_user_id)
            else:
                LOGGER(__name__).info(f"[Autoplay] max skips ({MAX_AUTOPLAY_SKIPS}) reached in chat {chat_id}, ending stream")

        if not skip_autoplay:
            self._reset_autoplay_state(chat_id)
            await autoplay_off(chat_id)
        await remove_active_video_chat(chat_id)
        await remove_active_chat(chat_id)
        try:
            await assistant.leave_call(chat_id)
        except Exception:
            pass

    async def skip_stream(self, chat_id: int, link: str, video: Union[bool, str] = None, image: Union[bool, str] = None):
        assistant = await group_assistant(self, chat_id)
        # User-queued track is playing now, reset autoplay skip streak
        self._autoplay_skip_count[chat_id] = 0
        stream = _build_stream(link, video=bool(video))
        self._last_play_ts[chat_id] = time.monotonic()
        await assistant.play(chat_id, stream)

    async def seek_stream(self, chat_id, file_path, to_seek, duration, mode):
        assistant = await group_assistant(self, chat_id)
        video = True if mode == "video" else False
        stream = _build_stream(file_path, video=video, ffmpeg_parameters=f"-ss {to_seek} -to {duration}")
        self._last_play_ts[chat_id] = time.monotonic()
        await assistant.play(chat_id, stream)

    async def stream_call(self, link):
        assistant = await group_assistant(self, config.LOGGER_ID)
        await assistant.play(config.LOGGER_ID, _build_stream(link, video=False))
        await asyncio.sleep(1.0)
        await assistant.leave_call(config.LOGGER_ID)

    # ─────────────────────────────────────────────────────────────────────────
    #  AUTOPLAY
    # ─────────────────────────────────────────────────────────────────────────

    async def _autoplay_enqueue_bg(self, chat_id: int, vidid: str, title: str = ""):
        self._mark_played(chat_id, vidid, title)
        
    async def trigger_autoplay(self, client, chat_id: int, seed_vidid: str, last_user: str = "", last_user_id: int = 0):
        LOGGER(__name__).info(f"[Autoplay] trigger for chat {chat_id}, seed {seed_vidid}")
        requested_by    = last_user or app.name
        requested_by_id = last_user_id or 0
        try:
            if db.get(chat_id):
                return

            self._mark_played(chat_id, seed_vidid)
            played_set    = self._get_played_set(chat_id)
            played_titles = self._get_played_titles(chat_id)

            is_video   = await is_active_video_chat(chat_id)
            streamtype = "video" if is_video else "audio"

            # Har baar current/last played song (seed_vidid) ke related tracks fetch karega
            related = await YouTube.get_related_videos(
                seed_vidid,
                limit=15,
                exclude_ids=played_set,
                seed_id=seed_vidid,
            )

            chosen = None
            for cand in related:
                cid = str(cand.get("id") or cand.get("videoId") or cand.get("vidid") or "").strip()
                if not cid or cid in played_set:
                    continue

                cand_title = cand.get("title", "Unknown")
                norm_cand  = _normalize_title(cand_title)
                if norm_cand and norm_cand in played_titles:
                    continue

                dur_val = cand.get("duration") or cand.get("length") or cand.get("duration_min") or ""
                if isinstance(dur_val, (int, float)):
                    dur_sec = int(dur_val)
                    dur_str = seconds_to_min(dur_sec)
                else:
                    dur_str = str(dur_val)
                    dur_sec = time_to_seconds(dur_str) if ":" in dur_str else (int(dur_str) if dur_str.isdigit() else 0)
                    if ":" not in dur_str and dur_sec > 0:
                        dur_str = seconds_to_min(dur_sec)

                if dur_sec > 0:
                    if dur_sec < 45 or dur_sec > 540:
                        continue
                    if dur_sec > config.DURATION_LIMIT:
                        continue

                chosen = {
                    "id": cid,
                    "title": cand_title,
                    "duration": dur_str or "0:00",
                }
                break

            if not chosen:
                LOGGER(__name__).warning(f"[Autoplay] no fresh music tracks found for {seed_vidid}, turning autoplay OFF")
                self._reset_autoplay_state(chat_id)
                await autoplay_off(chat_id)
                await _clear_(chat_id)
                _stop_listener_check(chat_id)
                try:
                    await client.leave_call(chat_id)
                except Exception:
                    pass
                return

            first_id     = chosen["id"]
            title        = chosen.get("title", "Unknown")
            duration_min = chosen.get("duration") or "0:00"

            self._mark_played(chat_id, first_id, title)
            LOGGER(__name__).info(f"[Autoplay] downloading exact track: {title} ({first_id})")

            (file_path, direct), img = await asyncio.gather(
                YouTube.download(first_id, None, videoid=True, video=bool(is_video)),
                gen_thumb(first_id, requested_by_id, chat_id),
            )
            if not file_path:
                LOGGER(__name__).error(f"[Autoplay] download failed: {first_id}")
                self._reset_autoplay_state(chat_id)
                await autoplay_off(chat_id)
                await _clear_(chat_id)
                try:
                    await client.leave_call(chat_id)
                except Exception:
                    pass
                return

            if db.get(chat_id):
                LOGGER(__name__).info(f"[Autoplay] user track queued during download, skipping autoplay track {first_id}")
                self._autoplay_skip_count[chat_id] = 0
                return

            file_key = file_path if direct else f"vid_{first_id}"
            db[chat_id] = []
            await put_queue(
                chat_id,
                chat_id,
                file_key,
                title,
                duration_min,
                requested_by,
                first_id,
                requested_by_id,
                streamtype,
            )

            if db.get(chat_id):
                db[chat_id][0]["is_autoplay"] = True

            stream_obj = _build_stream(file_path, video=bool(is_video))

            try:
                self._last_play_ts[chat_id] = time.monotonic()
                await client.play(chat_id, stream_obj)
            except Exception as e:
                LOGGER(__name__).error(f"[Autoplay] client.play() failed: {e}")
                self._reset_autoplay_state(chat_id)
                await autoplay_off(chat_id)
                await _clear_(chat_id)
                return

            await add_active_chat(chat_id)
            await music_on(chat_id)
            if is_video:
                await add_active_video_chat(chat_id)
            _start_listener_check(self, client, chat_id)

            LOGGER(__name__).info(f"[Autoplay] now playing: {title} ({first_id})")
            try:
                ap_status = await is_autoplay_on(chat_id)
                button = stream_markup(first_id, chat_id, ap_status)
                run = await app.send_photo(
                    chat_id,
                    photo=img,
                    caption=(
                        f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n"
                        f"✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{first_id})\n"
                        f"⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {duration_min} ᴍɪɴᴜᴛᴇs\n"
                        f"🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {requested_by}"
                    ),
                    reply_markup=InlineKeyboardMarkup(button),
                )
                if db.get(chat_id):
                    db[chat_id][0]["mystic"] = run
                    db[chat_id][0]["markup"] = "stream"
            except Exception as e:
                LOGGER(__name__).warning(f"[Autoplay] card failed: {e}")

        except Exception as e:
            LOGGER(__name__).error(f"[Autoplay] trigger_autoplay crashed: {e}")
            try:
                self._reset_autoplay_state(chat_id)
                await autoplay_off(chat_id)
                await _clear_(chat_id)
            except Exception:
                pass
                

    # ─────────────────────────────────────────────────────────────────────────
    #  join_call
    # ─────────────────────────────────────────────────────────────────────────

    async def join_call(
        self,
        chat_id: int,
        original_chat_id: int,
        link,
        video: Union[bool, str] = None,
        image: Union[bool, str] = None,
    ):
        assistant = await group_assistant(self, chat_id)
        self._autoplay_skip_count[chat_id] = 0
        stream = _build_stream(link, video=bool(video))
        try:
            self._last_play_ts[chat_id] = time.monotonic()
            await assistant.play(chat_id, stream)
        except TelegramServerError:
            raise AssistantErr(
                "**ᴛᴇʟᴇɢʀᴀᴍ sᴇʀᴠᴇʀ ᴇʀʀᴏʀ**\n\nᴛᴇʟᴇɢʀᴀᴍ ɪs ʜᴀᴠɪɴɢ sᴏᴍᴇ ɪɴᴛᴇʀɴᴀʟ ᴘʀᴏʙʟᴇᴍs, ᴘʟᴇᴀsᴇ ᴛʀʏ ᴘʟᴀʏ ᴀɢᴀɪɴ ᴏʀ ʀᴇsᴛᴀʀᴛ ᴛʜᴇ ᴠɪᴅᴇᴏᴄʜᴀᴛ ᴏғ ʏᴏᴜʀ ɢʀᴏᴜᴘ."
            )
        except Exception as e:
            err_msg = str(e).lower()
            if "not found" in err_msg or "no active" in err_msg:
                raise AssistantErr(
                    "**ɴᴏ ᴀᴄᴛɪᴠᴇ ᴠɪᴅᴇᴏ ᴄʜᴀᴛ ғᴏᴜɴᴅ.**\n\nᴘʟᴇᴀsᴇ sᴛᴀʀᴛ ᴠɪᴅᴇᴏᴄʜᴀᴛ ɪɴ ʏᴏᴜʀ ɢʀᴏᴜᴩ ᴀɴᴅ ᴘʟᴀʏ ᴀɢᴀɪɴ..."
                )
            else:
                LOGGER(__name__).error(f"Failed to join call: {e}")
                raise AssistantErr(
                    f"**ᴀssɪsᴛᴀɴᴛ ғᴀɪʟᴇᴅ ᴛᴏ ᴊᴏɪɴ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ.**\n\n**ʀᴇᴀsᴏɴ:** `{e}`\n\nᴘʟᴇᴀsᴇ ᴍᴀᴋᴇ sᴜʀᴇ ᴠᴏɪᴄᴇᴄʜᴀᴛ ɪs ᴏᴩᴇɴ ᴀɴᴅ ᴛʀʏ ᴀɢᴀɪɴ."
                )
        await add_active_chat(chat_id)
        await music_on(chat_id)
        if video:
            await add_active_video_chat(chat_id)
        _start_listener_check(self, assistant, chat_id)

    # ─────────────────────────────────────────────────────────────────────────
    #  change_stream  —  fires on every stream-end event (natural end)
    # ─────────────────────────────────────────────────────────────────────────

    async def change_stream(self, client, chat_id):
        now = time.monotonic()
        if now - self._last_play_ts.get(chat_id, 0.0) < 2.0:
            return
        if now - self._last_end_ts.get(chat_id, 0.0) < 2.0:
            return
        self._last_end_ts[chat_id] = now

        async with self._get_lock(chat_id):
            check = db.get(chat_id)
            popped = None
            loop = await get_loop(chat_id)

            if check is None:
                try:
                    self._reset_autoplay_state(chat_id)
                    await autoplay_off(chat_id)
                    await client.leave_call(chat_id)
                except Exception:
                    pass
                return

            try:
                if loop == 0:
                    popped = check.pop(0) if check else None
                else:
                    loop = loop - 1
                    await set_loop(chat_id, loop)

                if popped:
                    # Song finished naturally (not skipped), reset consecutive skip counter
                    self._autoplay_skip_count[chat_id] = 0
                    _vid = popped.get("vidid", "")
                    _t   = popped.get("title", "")
                    if _vid and _vid not in ("telegram", "soundcloud"):
                        self._mark_played(chat_id, _vid, _t)
                    _by  = popped.get("by", "")
                    _uid = popped.get("user_id", 0)
                    if _by and "Autoplay" not in str(_by):
                        setattr(self, f"last_user_{chat_id}",    _by)
                        setattr(self, f"last_user_id_{chat_id}", _uid)
                    await auto_clean(popped)

                if not check:
                    if await is_autoplay_on(chat_id):
                        last_vidid = getattr(self, f"last_vid_{chat_id}", None)
                        LOGGER(__name__).info(f"[Stream] queue empty, autoplay seed={last_vidid}")
                        if last_vidid:
                            last_user    = getattr(self, f"last_user_{chat_id}",    app.name)
                            last_user_id = getattr(self, f"last_user_id_{chat_id}", 0)
                            return await self.trigger_autoplay(client, chat_id, last_vidid, last_user, last_user_id)
                    self._reset_autoplay_state(chat_id)
                    await autoplay_off(chat_id)
                    await _clear_(chat_id)
                    _stop_listener_check(chat_id)
                    return await client.leave_call(chat_id)

            except Exception as e:
                LOGGER(__name__).error(f"[Stream] change_stream error: {e}")
                try:
                    self._reset_autoplay_state(chat_id)
                    await autoplay_off(chat_id)
                    await _clear_(chat_id)
                    _stop_listener_check(chat_id)
                    return await client.leave_call(chat_id)
                except Exception:
                    return

            # User-queued song is next, reset skip streak
            self._autoplay_skip_count[chat_id] = 0

            queued           = check[0]["file"]
            title            = (check[0]["title"]).title()
            user             = check[0]["by"]
            original_chat_id = check[0]["chat_id"]
            streamtype       = check[0]["streamtype"]
            videoid          = check[0]["vidid"]
            user_id          = check[0]["user_id"]

            if videoid and videoid not in ("telegram", "soundcloud"):
                self._mark_played(chat_id, videoid, title)
                setattr(self, f"initial_seed_{chat_id}", str(videoid).strip())

            db[chat_id][0]["played"] = 0
            exis = (check[0]).get("old_dur")
            if exis:
                db[chat_id][0]["dur"]        = exis
                db[chat_id][0]["seconds"]    = check[0]["old_second"]
                db[chat_id][0]["speed_path"] = None
                db[chat_id][0]["speed"]      = 1.0

            video = True if str(streamtype) == "video" else False

            if "live_" in queued:
                n, link = await YouTube.video(videoid, True)
                if n == 0:
                    return await app.send_message(original_chat_id, text="ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.")
                stream = _build_stream(link, video=video)
                try:
                    self._last_play_ts[chat_id] = time.monotonic()
                    await client.play(chat_id, stream)
                except Exception:
                    return await app.send_message(original_chat_id, text="ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.")
                img    = await gen_thumb(videoid, user_id, original_chat_id)
                button = telegram_markup(chat_id)
                run = await app.send_photo(
                    original_chat_id, photo=img,
                    caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                    reply_markup=InlineKeyboardMarkup(button),
                )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "tg"

            elif "vid_" in queued:
                try:
                    (file_path, direct), img = await asyncio.gather(
                        YouTube.download(
                            videoid, None, videoid=True,
                            video=video,
                        ),
                        gen_thumb(videoid, user_id, original_chat_id),
                    )
                except Exception:
                    return await app.send_message(original_chat_id, text="ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.", disable_web_page_preview=True)
                if not file_path:
                    return await app.send_message(original_chat_id, text="ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.", disable_web_page_preview=True)

                stream = _build_stream(file_path, video=video)
                try:
                    self._last_play_ts[chat_id] = time.monotonic()
                    await client.play(chat_id, stream)
                except Exception:
                    return await app.send_message(original_chat_id, text="ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.")

                ap_status = await is_autoplay_on(chat_id)
                button = stream_markup(videoid, chat_id, ap_status)
                run = await app.send_photo(
                    original_chat_id, photo=img,
                    caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                    reply_markup=InlineKeyboardMarkup(button),
                )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "stream"

            elif "index_" in queued:
                stream = _build_stream(videoid, video=video)
                try:
                    self._last_play_ts[chat_id] = time.monotonic()
                    await client.play(chat_id, stream)
                except Exception:
                    return await app.send_message(original_chat_id, text="ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.")
                button = telegram_markup(chat_id)
                run = await app.send_photo(
                    original_chat_id, photo=config.STREAM_IMG_URL,
                    caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n❄ **sᴛʀᴇᴀᴍ ᴛʏᴘᴇ :** ʟɪᴠᴇ sᴛʀᴇᴀᴍ [ᴜʀʟ]\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                    reply_markup=InlineKeyboardMarkup(button),
                )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "tg"

            else:
                stream = _build_stream(queued, video=video)
                try:
                    self._last_play_ts[chat_id] = time.monotonic()
                    await client.play(chat_id, stream)
                except Exception:
                    return await app.send_message(original_chat_id, text="ғᴀɪʟᴇᴅ ᴛᴏ sᴡɪᴛᴄʜ sᴛʀᴇᴀᴍ, ᴘʟᴇᴀsᴇ ᴜsᴇ /skip ᴛᴏ ᴄʜᴀɴɢᴇ ᴛʜᴇ ᴛʀᴀᴄᴋ ᴀɢᴀɪɴ.")

                if videoid == "telegram":
                    button = telegram_markup(chat_id)
                    run = await app.send_photo(
                        original_chat_id,
                        photo=config.TELEGRAM_AUDIO_URL if str(streamtype) == "audio" else config.TELEGRAM_VIDEO_URL,
                        caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** {title[:23]}\n🕕 **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']}\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                    db[chat_id][0]["mystic"] = run
                    db[chat_id][0]["markup"] = "tg"
                elif videoid == "soundcloud":
                    button = telegram_markup(chat_id)
                    run = await app.send_photo(
                        original_chat_id, photo=config.SOUNCLOUD_IMG_URL,
                        caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** {title[:23]}\n🕕 **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']}\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                    db[chat_id][0]["mystic"] = run
                    db[chat_id][0]["markup"] = "tg"
                else:
                    img       = await gen_thumb(videoid, user_id, original_chat_id)
                    ap_status = await is_autoplay_on(chat_id)
                    button    = stream_markup(videoid, chat_id, ap_status)
                    run = await app.send_photo(
                        original_chat_id, photo=img,
                        caption=f"➻ **sᴛᴀʀᴛᴇᴅ sᴛʀᴇᴀᴍɪɴɢ**\n\n✨ **ᴛɪᴛʟᴇ :** [{title[:23]}](https://t.me/{app.username}?start=info_{videoid})\n⏱ **ᴅᴜʀᴀᴛɪᴏɴ :** {check[0]['dur']} ᴍɪɴᴜᴛᴇs\n🥀 **ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ :** {user}",
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                    db[chat_id][0]["mystic"] = run
                    db[chat_id][0]["markup"] = "stream"

    async def ping(self):
        pings = []
        clients = [self.one, self.two, self.three, self.four, self.five, self.six, self.seven]
        configs = [config.STRING1, config.STRING2, config.STRING3, config.STRING4, config.STRING5, config.STRING6, config.STRING7]
        for conf, client in zip(configs, clients):
            if conf:
                if getattr(client, "ping", None):
                    pings.append(client.ping)
        return str(round(sum(pings) / len(pings), 3)) if pings else "0"

    async def start(self):
        LOGGER(__name__).info("Starting PyTgCalls Client...\n")
        clients = [
            (config.STRING1, self.one), (config.STRING2, self.two),
            (config.STRING3, self.three), (config.STRING4, self.four),
            (config.STRING5, self.five), (config.STRING6, self.six),
            (config.STRING7, self.seven),
        ]
        for string, client in clients:
            if string:
                await client.start()

    async def decorators(self):
        @self.one.on_update(fl.chat_update(ChatUpdate.Status.KICKED | ChatUpdate.Status.LEFT_GROUP | ChatUpdate.Status.CLOSED_VOICE_CHAT))
        @self.two.on_update(fl.chat_update(ChatUpdate.Status.KICKED | ChatUpdate.Status.LEFT_GROUP | ChatUpdate.Status.CLOSED_VOICE_CHAT))
        @self.three.on_update(fl.chat_update(ChatUpdate.Status.KICKED | ChatUpdate.Status.LEFT_GROUP | ChatUpdate.Status.CLOSED_VOICE_CHAT))
        @self.four.on_update(fl.chat_update(ChatUpdate.Status.KICKED | ChatUpdate.Status.LEFT_GROUP | ChatUpdate.Status.CLOSED_VOICE_CHAT))
        @self.five.on_update(fl.chat_update(ChatUpdate.Status.KICKED | ChatUpdate.Status.LEFT_GROUP | ChatUpdate.Status.CLOSED_VOICE_CHAT))
        async def stream_services_handler(client, update: Update):
            await self.stop_stream(update.chat_id)

        @self.one.on_update(fl.stream_end())
        @self.two.on_update(fl.stream_end())
        @self.three.on_update(fl.stream_end())
        @self.four.on_update(fl.stream_end())
        @self.five.on_update(fl.stream_end())
        async def stream_end_handler1(client: PyTgCalls, update: StreamEnded):
            await self.change_stream(client, update.chat_id)
            if str(type(update).__name__) == "UpdatedGroupCallParticipant":
                from AnonyMusic.core.userbot import assistantids
                try:
                    if update.participant.user_id in assistantids and update.participant.muted_by_admin:
                        playing = db.get(update.chat_id)
                        if not playing or db[update.chat_id][0]["played"] < 15:
                            return
                        await self.stop_stream(update.chat_id)
                        msg = (
                            f"{app.name} ᴀssɪsᴛᴀɴᴛ ɪs ᴍᴜᴛᴇᴅ ᴏɴ ᴠɪᴅᴇᴏᴄʜᴀᴛ.\n\n"
                            f"Tʀʏɪɴɢ ᴛᴏ ᴇɴᴅ sᴛʀᴇᴀᴍ ᴀɴᴅ ʟᴇᴀᴠɪɴɢ ᴠɪᴅᴇᴏᴄʜᴀᴛ ɪɴ 𝟹 sᴇᴄᴏɴᴅs."
                        )
                        return await app.send_message(update.chat_id, msg)
                except Exception:
                    pass


Anony = Call()
