import os
import re
import textwrap

import aiofiles
import aiohttp
import numpy as np
from unidecode import unidecode
from PIL import (Image, ImageDraw, ImageEnhance, ImageFilter,
                 ImageFont, ImageOps)
from ytSearch import VideosSearch

from config import YOUTUBE_IMG_URL, LOGGER_ID
from AnonyMusic import app


def changeImageSize(maxWidth, maxHeight, image):
    widthRatio = maxWidth / image.size[0]
    heightRatio = maxHeight / image.size[1]
    newWidth = int(widthRatio * image.size[0])
    newHeight = int(heightRatio * image.size[1])
    newImage = image.resize((newWidth, newHeight))
    return newImage

def clear(text):
    list = text.split(" ")
    title = ""
    for i in list:
        if len(title) + len(i) < 60:        
            title += " " + i
    return title.strip()

async def get_name_pfp(chat_id):
    if str(chat_id).startswith("-100"):
        chat = await app.get_chat(int(chat_id))
        title = chat.title
        try:
            chatpic = await app.download_media(chat.photo.big_file_id, file_name=f"cache/{chat_id}.png")
        except:
            chatpic = await app.download_media((await app.get_chat(LOGGER_ID)).photo.big_file_id, file_name=f"cache/{chat_id}.png")
        return title, chatpic
    else:
        user = await app.get_users(int(chat_id))
        title = user.first_name
        if title == "ㅤ":
            title = user.first_name + " " + (user.last_name or "")
        try:
            chatpic = await app.download_media(user.photo.big_file_id, file_name=f"cache/{chat_id}.png")
        except:
            chatpic = await app.download_media((await app.get_users(app.id)).photo.big_file_id, file_name=f"cache/{chat_id}.png")
        return title, chatpic

async def cut_image(image):
    uimg = Image.open(image).convert("RGB")
    npimg = np.array(uimg)
    alpha = Image.new("L", [640, 640], 0)
    udraw = ImageDraw.Draw(alpha)
    udraw.pieslice([(0, 0), (640, 640)], 0, 360, fill=255, outline="white")
    npalpha = np.array(alpha)
    npimage = np.dstack((npimg, npalpha))
    uimage = Image.fromarray(npimage)
    return uimage.resize((185, 185))


async def gen_thumb(videoid, user_id, chat_id):
    if os.path.isfile(f"cache/{videoid}_{user_id}_{chat_id}.png"):
        return f"cache/{videoid}_{user_id}_{chat_id}.png"

    url = f"https://www.youtube.com/watch?v={videoid}"
    try:
        results = VideosSearch(url, limit=1)
        for result in (await results.next())["result"]:
            try:
                title = result["title"]
                title = re.sub("\W+", " ", title)
                title = title.title()
            except:
                title = "Unsupported Title"
            try:
                duration = result["duration"]
            except:
                duration = "Unknown Mins"
            thumbnail = result["thumbnails"][0]["url"].split("?")[0]
            try:
                views = result["viewCount"]["short"]
            except:
                views = "Unknown Views"
            try:
                channel = result["channel"]["name"]
            except:
                channel = "Unknown Channel"

        async with aiohttp.ClientSession() as session:
            async with session.get(thumbnail) as resp:
                if resp.status == 200:
                    f = await aiofiles.open(
                        f"cache/thumb{videoid}.png", mode="wb"
                    )
                    await f.write(await resp.read())
                    await f.close()

        uname, upic = await get_name_pfp(user_id)
        uimage = await cut_image(upic)
        cname, cpic = await get_name_pfp(chat_id)
        cimage = await cut_image(cpic)

        youtube = Image.open(f"cache/thumb{videoid}.png")
        image1 = changeImageSize(1280, 720, youtube)
        image2 = image1.convert("RGBA")
        background = image2.filter(filter=ImageFilter.BoxBlur(10))
        enhancer = ImageEnhance.Brightness(background)
        background = enhancer.enhance(0.5)
        background.paste(cimage, (65, 250), mask=cimage)
        background.paste(uimage, (1050, 250), mask=uimage)
        draw = ImageDraw.Draw(background)
        arial = ImageFont.truetype("AnonyMusic/assets/font2.ttf", 30)
        font = ImageFont.truetype("AnonyMusic/assets/font.ttf", 30)
        draw.text(
            (1110, 8), "Miss Neha", fill="white", font=arial
        )
        draw.text(
            (55, 440),
            clear(unidecode(cname))[:15],
            (255, 255, 255),
            font=arial,
        )
        draw.text(
            (1040, 440),
            clear(unidecode(uname)),
            (255, 255, 255),
            font=arial,
        )
        draw.text(
            (55, 560),
            f"{channel} | {views[:23]}",
            (255, 255, 255),
            font=arial,
        )
        draw.text(
            (57, 600),
            clear(title),
            (255, 255, 255),
            font=font,
        )
        draw.line(
             [(55, 660), (1220, 660)],
             fill="white",
             width=5,
             joint="curve",
        )
        draw.ellipse(
            [(918, 648), (942, 672)],
            outline="white",
            fill="white",
            width=15,
        )
        draw.text(
            (36, 685),
            "00:00",
            (255, 255, 255),
            font=arial,
        )
        draw.text(
            (1185, 685),
            f"{duration[:23]}",
            (255, 255, 255),
            font=arial,
        )
        try:
            os.remove(f"cache/thumb{videoid}.png")
        except:
            pass
        background.save(f"cache/{videoid}_{user_id}_{chat_id}.png")
        return f"cache/{videoid}_{user_id}_{chat_id}.png"
    except Exception as e:
        print(e)
        return YOUTUBE_IMG_URL

