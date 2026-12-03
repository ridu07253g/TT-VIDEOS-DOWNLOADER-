import os
import re
import time
import threading
import requests
import yt_dlp
from flask import Flask
import telebot
from telebot import types

# ================= CONFIGURATION =================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

CHANNEL_USERNAME = "@ridoyxbot3"
GROUP_USERNAME = "@riduu_core"
OWNER_USERNAME = "@riduu69x"

CHANNEL_LINK = "https://t.me/ridoyxbot3"
GROUP_LINK = "https://t.me/riduu_core"
# =================================================

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
app = Flask(__name__)

# Small-caps converter
SMALL_CAPS_MAP = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ"
)

def sc(text: str) -> str:
    return text.translate(SMALL_CAPS_MAP)

# Keep-alive Flask server (Render + UptimeRobot)
@app.route("/")
@app.route("/health")
def home():
    return "TikTok Downloader Bot by @riduu69x is Alive & Running!", 200

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

# Force Join Check
def is_subscribed(user_id: int) -> bool:
    valid_statuses = ["creator", "administrator", "member"]
    try:
        ch_status = bot.get_chat_member(CHANNEL_USERNAME, user_id).status
        gr_status = bot.get_chat_member(GROUP_USERNAME, user_id).status
        return (ch_status in valid_statuses) and (gr_status in valid_statuses)
    except Exception as e:
        print(f"Subscription check error: {e}")
        return False

def send_force_join(chat_id: int):
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_ch = types.InlineKeyboardButton(f"📢 {sc('join channel')}", url=CHANNEL_LINK)
    btn_gr = types.InlineKeyboardButton(f"👥 {sc('join group')}", url=GROUP_LINK)
    btn_chk = types.InlineKeyboardButton(f"✅ {sc('verify & continue')}", callback_data="check_sub")
    markup.add(btn_ch, btn_gr, btn_chk)

    text = (
        f"<b>🔒 {sc('access restricted!')}</b>\n\n"
        f"{sc('to use this bot, you must join our official channel and group first.')}\n\n"
        f"📢 <b>{sc('channel')}:</b> {CHANNEL_USERNAME}\n"
        f"👥 <b>{sc('group')}:</b> {GROUP_USERNAME}\n\n"
        f"<i>{sc('after joining both, click the verify button below.')}</i>\n\n"
        f"👑 <b>{sc('bot owner')}:</b> {OWNER_USERNAME}"
    )
    bot.send_message(chat_id, text, reply_markup=markup)

# Bottom Menu Bar (Reply Keyboard)
def main_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton(f"📥 {sc('download tiktok')}")
    btn2 = types.KeyboardButton(f"ℹ️ {sc('how to use')}")
    btn3 = types.KeyboardButton(f"👑 {sc('owner & credit')}")
    markup.add(btn1)
    markup.add(btn2, btn3)
    return markup

# /start Command
@bot.message_handler(commands=["start"])
def handle_start(message):
    user_id = message.from_user.id
    first_name = message.from_user.first_name or "User"

    if not is_subscribed(user_id):
        send_force_join(message.chat.id)
        return

    welcome_text = (
        f"<b>👋 {sc('hello')}, {first_name}!</b>\n\n"
        f"🎬 <b>{sc('tiktok no-watermark video downloader')}</b>\n"
        f"{sc('send me any public tiktok video link, and i will download it for you without any watermark!')}\n\n"
        f"👇 <i>{sc('use the menu bar below or paste a link directly.')}</i>\n\n"
        f"⚡ <b>{sc('developed & owned by')}:</b> {OWNER_USERNAME}"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu_keyboard())

# Callback for Verify Button
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def callback_check_sub(call):
    user_id = call.from_user.id
    if is_subscribed(user_id):
        bot.answer_callback_query(call.id, "✅ Verified! Welcome.")
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.send_message(
            call.message.chat.id,
            f"<b>✅ {sc('verification successful!')}</b>\n\n"
            f"{sc('now send any tiktok video link to download without watermark.')}\n\n"
            f"👑 <b>{sc('owner')}:</b> {OWNER_USERNAME}",
            reply_markup=main_menu_keyboard()
        )
    else:
        bot.answer_callback_query(
            call.id,
            "❌ আপনি এখনো চ্যানেল এবং গ্রুপ দুটোতেই জয়েন করেননি!",
            show_alert=True
        )

# TikTok Video Fetcher (TikWM API + yt-dlp fallback)
def fetch_tiktok_no_wm(url: str):
    # Method 1: Fast No-Watermark API (TikWM)
    try:
        api_url = "https://www.tikwm.com/api/"
        resp = requests.post(api_url, data={"url": url, "hd": 1}, timeout=15).json()
        if resp.get("code") == 0 and resp.get("data"):
            data = resp["data"]
            video_url = data.get("hdplay") or data.get("play")
            title = data.get("title") or "TikTok Video"
            if video_url:
                return {"url": video_url, "title": title}
    except Exception as e:
        print(f"API fallback triggered: {e}")

    # Method 2: yt-dlp fallback
    try:
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "format": "mp4",
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "url": info.get("url"),
                "title": info.get("title") or "TikTok Video"
            }
    except Exception as e:
        print(f"yt-dlp error: {e}")
        return None

# Handle Menu Buttons & Links
@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    user_id = message.from_user.id
    text = (message.text or "").strip()

    # Check Force Join on every interaction
    if not is_subscribed(user_id):
        send_force_join(message.chat.id)
        return

    # Menu Button 1: Download TikTok
    if text == f"📥 {sc('download tiktok')}":
        bot.send_message(
            message.chat.id,
            f"🔗 <b>{sc('send your tiktok video link now!')}</b>\n"
            f"<i>({sc('example')}: https://vm.tiktok.com/xxxx/)</i>",
            reply_markup=main_menu_keyboard()
        )
        return

    # Menu Button 2: How to Use
    if text == f"ℹ️ {sc('how to use')}":
        help_text = (
            f"<b>📖 {sc('how to use this bot')}:</b>\n\n"
            f"1️⃣ {sc('open tiktok and copy any video link.')}\n"
            f"2️⃣ {sc('paste and send the link here.')}\n"
            f"3️⃣ {sc('wait a few seconds while the bot removes the watermark and sends your video.')}\n\n"
            f"⚠️ <i>{sc('note: private account videos cannot be downloaded.')}</i>\n\n"
            f"👑 <b>{sc('credit')}:</b> {OWNER_USERNAME}"
        )
        bot.send_message(message.chat.id, help_text, reply_markup=main_menu_keyboard())
        return

    # Menu Button 3: Owner & Credit
    if text == f"👑 {sc('owner & credit')}":
        credit_text = (
            f"<b>👑 {sc('bot owner & developer credit')}</b>\n\n"
            f"🧑‍💻 <b>{sc('owner')}:</b> {OWNER_USERNAME}\n"
            f"📢 <b>{sc('official channel')}:</b> {CHANNEL_USERNAME}\n"
            f"👥 <b>{sc('official group')}:</b> {GROUP_USERNAME}\n\n"
            f"⚡ <i>{sc('powered by')} {OWNER_USERNAME}</i>"
        )
        bot.send_message(message.chat.id, credit_text, reply_markup=main_menu_keyboard())
        return

    # Detect TikTok URL
    tiktok_regex = r"(https?://(?:www\.|vm\.|vt\.|m\.)?tiktok\.com/[^\s]+)"
    match = re.search(tiktok_regex, text)

    if not match:
        bot.send_message(
            message.chat.id,
            f"⚠️ <b>{sc('please send a valid tiktok video link!')}</b>\n"
            f"{sc('or use the menu buttons below.')}",
            reply_markup=main_menu_keyboard()
        )
        return

    tiktok_url = match.group(1)
    status_msg = bot.send_message(
        message.chat.id,
        f"⏳ <b>{sc('fetching video without watermark... please wait.')}</b>"
    )

    result = fetch_tiktok_no_wm(tiktok_url)
    if not result or not result.get("url"):
        bot.edit_message_text(
            f"❌ <b>{sc('failed to download video!')}</b>\n"
            f"<i>{sc('the video may be private, deleted, or restricted.')}</i>",
            message.chat.id,
            status_msg.message_id
        )
        return

    video_direct_url = result["url"]
    video_title = result["title"][:120]

    caption = (
        f"✅ <b>{sc('downloaded without watermark')}</b>\n\n"
        f"📝 <b>{sc('title')}:</b> {video_title}\n"
        f"📢 <b>{sc('channel')}:</b> {CHANNEL_USERNAME}\n"
        f"👑 <b>{sc('credit')}:</b> {OWNER_USERNAME}"
    )

    temp_filename = f"/tmp/tiktok_{user_id}_{int(time.time())}.mp4"

    try:
        bot.edit_message_text(
            f"📥 <b>{sc('downloading & uploading to telegram...')}</b>",
            message.chat.id,
            status_msg.message_id
        )

        # Stream download to check file size safely
        with requests.get(video_direct_url, stream=True, timeout=60) as r:
            r.raise_for_status()
            total_bytes = 0
            with open(temp_filename, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)
                        total_bytes += len(chunk)

        file_size_mb = total_bytes / (1024 * 1024)

        # Telegram Bot API direct upload limit is ~50 MB
        if file_size_mb <= 49.5:
            with open(temp_filename, "rb") as video_file:
                bot.send_video(
                    message.chat.id,
                    video_file,
                    caption=caption,
                    supports_streaming=True,
                    reply_markup=main_menu_keyboard()
                )
            bot.delete_message(message.chat.id, status_msg.message_id)
        else:
            # For files larger than 50 MB, provide direct no-watermark download button
            dl_markup = types.InlineKeyboardMarkup()
            dl_markup.add(
                types.InlineKeyboardButton(
                    f"⬇️ {sc('direct download')} ({file_size_mb:.1f} MB)",
                    url=video_direct_url
                )
            )
            bot.edit_message_text(
                f"⚠️ <b>{sc('video size is')} {file_size_mb:.1f} MB</b> "
                f"({sc('exceeds telegram 50mb bot limit')}).\n\n"
                f"👇 {sc('click below to download directly without watermark:')}\n\n"
                f"👑 <b>{sc('credit')}:</b> {OWNER_USERNAME}",
                message.chat.id,
                status_msg.message_id,
                reply_markup=dl_markup
            )

    except Exception as e:
        print(f"Send video error: {e}")
        dl_markup = types.InlineKeyboardMarkup()
        dl_markup.add(types.InlineKeyboardButton(f"⬇️ {sc('download video')}", url=video_direct_url))
        bot.edit_message_text(
            f"⚠️ <b>{sc('direct upload timed out, use the link below:')}</b>\n\n"
            f"👑 <b>{sc('credit')}:</b> {OWNER_USERNAME}",
            message.chat.id,
            status_msg.message_id,
            reply_markup=dl_markup
        )
    finally:
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()
    print("Bot is running...")
    bot.infinity_polling(skip_pending=True)
