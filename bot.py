import asyncio
from pyrogram import Client, filters
from pytgcalls import PyTgCalls
from pytgcalls.types.input_stream import AudioPiped
import yt_dlp

from config import API_ID, API_HASH, BOT_TOKEN, SESSION_STRING

bot = Client("musicbot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
assistant = Client("assistant", api_id=API_ID, api_hash=API_HASH, session_string=SESSION_STRING)

call = PyTgCalls(assistant)

def download_audio(url):
    ydl_opts = {
        'format': 'bestaudio',
        'outtmpl': 'song.mp3',
        'quiet': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return "song.mp3"

@bot.on_message(filters.command("play"))
async def play(_, message):
    if len(message.command) < 2:
        return await message.reply("Usage: /play youtube_link")

    url = message.command[1]
    await message.reply("Downloading...")

    file = download_audio(url)

    chat_id = message.chat.id

    try:
        await call.join_group_call(
            chat_id,
            AudioPiped(file)
        )
        await message.reply("▶️ Playing in VC")
    except Exception as e:
        await message.reply(f"Error: {e}")

@bot.on_message(filters.command("stop"))
async def stop(_, message):
    await call.leave_group_call(message.chat.id)
    await message.reply("⏹ Stopped")

async def main():
    await bot.start()
    await assistant.start()
    await call.start()
    print("Bot Started")
    await idle()

from pyrogram import idle
asyncio.run(main())