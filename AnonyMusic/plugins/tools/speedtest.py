import asyncio

import speedtest
from pyrogram import filters
from pyrogram.enums import ParseMode

from AnonyMusic import app
from AnonyMusic.misc import SUDOERS


def testspeed(m):
    try:
        test = speedtest.Speedtest()
        test.get_best_server()
        m = m.edit("<b>⇆ ʀᴜɴɴɪɴɢ ᴅᴏᴡɴʟᴏᴀᴅ sᴩᴇᴇᴅᴛᴇsᴛ...</b>")
        test.download()
        m = m.edit("<b>⇆ ʀᴜɴɴɪɴɢ ᴜᴩʟᴏᴀᴅ sᴩᴇᴇᴅᴛᴇsᴛ...</b>")
        test.upload()
        test.results.share()
        result = test.results.dict()
        m = m.edit("<b>↻ sʜᴀʀɪɴɢ sᴩᴇᴇᴅᴛᴇsᴛ ʀᴇsᴜʟᴛs...</b>")
    except Exception as e:
        return m.edit(e)
    return result


@app.on_message(filters.command(["speedtest", "spt"]) & SUDOERS)
async def speedtest_function(client, message):
    m = await message.reply_text("» ʀᴜɴɴɪɴɢ ᴀ sᴘᴇᴇᴅᴛᴇsᴛ...")
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, testspeed, m)
    output = f"""✯ <b>sᴩᴇᴇᴅᴛᴇsᴛ ʀᴇsᴜʟᴛs</b> ✯
    
<u><b>ᴄʟɪᴇɴᴛ :</b></u>
<b>» ɪsᴩ :</b> {result['client']['isp']}
<b>» ᴄᴏᴜɴᴛʀʏ :</b> {result['client']['country']}
  
<u><b>sᴇʀᴠᴇʀ :</b></u>
<b>» ɴᴀᴍᴇ :</b> {result['server']['name']}
<b>» ᴄᴏᴜɴᴛʀʏ :</b> {result['server']['country']}, {result['server']['cc']}
<b>» sᴩᴏɴsᴏʀ :</b> {result['server']['sponsor']}
<b>» ʟᴀᴛᴇɴᴄʏ :</b> {result['server']['latency']}  
<b>» ᴩɪɴɢ :</b> {result['ping']}"""
    msg = await message.reply_photo(
        photo=result["share"],
        caption=output,
        parse_mode=ParseMode.HTML,
    )
    await m.delete()
