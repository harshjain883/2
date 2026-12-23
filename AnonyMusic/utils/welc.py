import numpy as np
from unidecode import unidecode
from PIL import (Image, ImageDraw, ImageEnhance,
                 ImageFont)

from AnonyMusic.core.mongo import mongodb


def clear(text):
    list = text.split(" ")
    title = ""
    for i in list:
        if len(title) + len(i) < 60:        
            title += " " + i
    return title.strip()

async def cut_image(image):
    uimg = Image.open(image).convert("RGB")
    npimg = np.array(uimg)
    alpha = Image.new("L", [640, 640], 0)
    udraw = ImageDraw.Draw(alpha)
    udraw.pieslice([(0, 0), (640, 640)], 0, 360, fill=255, outline="white")
    npalpha = np.array(alpha)
    npimage = np.dstack((npimg, npalpha))
    uimage = Image.fromarray(npimage)
    return uimage.resize((362, 362))


async def gen_welc(user_id, ctitle):
    try:
        welc_img = Image.open("AnonyMusic/assets/welcome.png")
        background = welc_img.convert("RGBA")
        enhancer = ImageEnhance.Brightness(background)
        background = enhancer.enhance(0.5)
        upic = await cut_image(f"cache/{user_id}.png")
        background.paste(upic, (58, 130), mask=upic)
        draw = ImageDraw.Draw(background)
        ufont = ImageFont.truetype("AnonyMusic/assets/font.ttf", 22)
        arial = ImageFont.truetype("AnonyMusic/assets/font.ttf", 60)
        draw.text(
            (170, 522),
            str(user_id),
            fill="grey",
            font=ufont,
        )
        draw.text(
            (690, 380),
            clear(unidecode(ctitle).upper()),
            fill="grey",
            font=arial,
        )
        background.save(f"cache/welc_{user_id}.png")
        return f"cache/welc_{user_id}.png"
    except Exception as e:
        print(e)
        return False

welcomedb = mongodb.welcome




async def get_nowelcome_chats() -> list:
    chats = welcomedb.find({"chat_id": {"$lt": 0}})
    if not chats:
        return []
    chats_list = []
    for chat in await chats.to_list(length=1000000000):
        chats_list.append(chat)
    return chats_list


async def is_welcome(chat_id: int) -> bool:
    chat = await welcomedb.find_one({"chat_id": chat_id})
    if not chat:
        return False
    return True


async def add_welcome(chat_id: int):
    is_added = await is_welcome(chat_id)
    if is_added:
        return
    return await welcomedb.insert_one({"chat_id": chat_id})


async def remove_welcome(chat_id: int):
    is_added = await is_welcome(chat_id)
    if not is_added:
        return
    return await welcomedb.delete_one({"chat_id": chat_id})
