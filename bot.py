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

def send_force_join(chat_id: int, reply_to_message_id=None):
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
    bot.send_message(chat_id, text, reply_markup=markup, reply_to_message_id=reply_to_message_id)

# Bottom Menu Bar (ONLY for Private Chat - will NOT spam groups)
def private_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton(f"📥 {sc('download tiktok')}")
    btn2 = types.KeyboardButton(f"ℹ️ {sc('how to use')}")
    btn3 = types.KeyboardButton(f"👑 {sc('owner & credit')}")
    markup.add(btn1)
    markup.add(btn2, btn3)
    return markup

def get_reply_markup(chat_type: str):
    if chat_type == "private":
        return private_menu_keyboard()
    return types.ReplyKeyboardRemove()

# Set Bot Command Menu (/start, /help, /tt, /credit)
def setup_bot_commands():
    try:
        commands = [
            types.BotCommand("start", "Start the bot"),
            types.BotCommand("help", "Show available commands & guide"),
            types.BotCommand("tt", "Download TikTok video (e.g. /tt link)"),
            types.BotCommand("credit", "Bot owner & developer credit")
        ]
        bot.set_my_commands(commands)
    except Exception as e:
        print(f"Set commands error: {e}")

# /start Command
@bot.message_handler(commands=["start"])
def handle_start(message):
    user_id = message.from_user.id
    first_name = message.from_user.first_name or "User"
    chat_type = message.chat.type

    if not is_subscribed(user_id):
        send_force_join(message.chat.id, message.message_id if chat_type != "private" else None)
        return

    welcome_text = (
        f"<b>👋 {sc('hello')}, {first_name}!</b>\n\n"
        f"🎬 <b>{sc('tiktok no-watermark video downloader')}</b>\n"
        f"{sc('send any public tiktok video link directly, or use')} <code>/help</code> {sc('to see commands.')}\n\n"
        f"⚡ <b>{sc('developed & owned by')}:</b> {OWNER_USERNAME}"
    )
    bot.reply_to(message, welcome_text, reply_markup=get_reply_markup(chat_type))

# /help Command ("Try below commands." + Command List + Inline Buttons)
@bot.message_handler(commands=["help"])
def handle_help(message):
    user_id = message.from_user.id
    chat_type = message.chat.type

    if not is_subscribed(user_id):
        send_force_join(message.chat.id, message.message_id if chat_type != "private" else None)
        return

    help_text = (
        f"<b>Try below commands.</b>\n\n"
        f"<code>/tt &lt;link&gt;</code> - {sc('add video / download tiktok without watermark')}\n"
        f"<code>/start</code> - {sc('start & check bot status')}\n"
        f"<code>/help</code> - {sc('show this command list')}\n"
        f"<code>/credit</code> - {sc('owner & developer info')}\n\n"
        f"💡 <i>{sc('tip: you can also paste any tiktok link directly without a command!')}</i>\n\n"
        f"👑 <b>{sc('owner')}:</b> {OWNER_USERNAME}"
    )

    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_add_vid = types.InlineKeyboardButton(f"🟢 {sc('add video')}", callback_data="prompt_add_video")
    btn_credit = types.InlineKeyboardButton(f"👑 {sc('owner')}", url=f"https://t.me/{OWNER_USERNAME.lstrip('@')}")
    btn_ch = types.InlineKeyboardButton(f"📢 {sc('channel')}", url=CHANNEL_LINK)
    markup.add(btn_add_vid)
    markup.add(btn_credit, btn_ch)

    bot.reply_to(message, help_text, reply_markup=markup)

# /credit Command
@bot.message_handler(commands=["credit"])
def handle_credit(message):
    credit_text = (
        f"<b>👑 {sc('bot owner & developer credit')}</b>\n\n"
        f"🧑‍💻 <b>{sc('owner')}:</b> {OWNER_USERNAME}\n"
        f"📢 <b>{sc('official channel')}:</b> {CHANNEL_USERNAME}\n"
        f"👥 <b>{sc('official group')}:</b> {GROUP_USERNAME}\n\n"
        f"⚡ <i>{sc('powered by')} {OWNER_USERNAME}</i>"
    )
    bot.reply_to(message, credit_text)

# Callback Handler
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    if call.data == "check_sub":
        user_id = call.from_user.id
        if is_subscribed(user_id):
            bot.answer_callback_query(call.id, "✅ Verified! Welcome.")
            try:
                bot.delete_message(call.message.chat.id, call.message.message_id)
            except Exception:
                pass
            bot.send_message(
                call.message.chat.id,
                f"<b>✅ {sc('verification successful!')}</b>\n\n"
                f"{sc('now send any tiktok video link or type')} <code>/help</code>.\n\n"
                f"👑 <b>{sc('owner')}:</b> {OWNER_USERNAME}",
                reply_markup=get_reply_markup(call.message.chat.type)
            )
        else:
            bot.answer_callback_query(
                call.id,
                "❌ আপনি এখনো চ্যানেল এবং গ্রুপ দুটোতেই জয়েন করেননি!",
                show_alert=True
            )
    elif call.data == "prompt_add_video":
        bot.answer_callback_query(call.id, "Send or paste your TikTok link!")
        bot.send_message(
            call.message.chat.id,
            f"🔗 <b>{sc('paste your tiktok video link now!')}</b>\n"
            f"<i>({sc('example')}: <code>/tt https://vt.tiktok.com/xxxx/</code> {sc('or send link directly')})</i>"
        )

# Resolve short links (vt.tiktok.com / vm.tiktok.com)
def resolve_tiktok_url(url: str) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    }
    try:
        resp = requests.head(url, headers=headers, allow_redirects=True, timeout=12)
        if resp.url and "tiktok.com" in resp.url:
            return resp.url
    except Exception:
        pass
    try:
        resp = requests.get(url, headers=headers, allow_redirects=True, timeout=12, stream=True)
        resp.close()
        if resp.url and "tiktok.com" in resp.url:
            return resp.url
    except Exception:
        pass
    return url

def fetch_tiktok_no_wm(raw_url: str):
    clean_url = resolve_tiktok_url(raw_url)
    print(f"Resolved URL: {raw_url} -> {clean_url}")

    # Engine 1: TikWM POST API
    try:
        api_url = "https://www.tikwm.com/api/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        resp = requests.post(api_url, data={"url": clean_url, "hd": 1}, headers=headers, timeout=15).json()
        if resp.get("code") == 0 and resp.get("data"):
            data = resp["data"]
            video_url = data.get("hdplay") or data.get("play") or data.get("wmplay")
            title = data.get("title") or "TikTok Video"
            if video_url:
                if video_url.startswith("/"):
                    video_url = "https://www.tikwm.com" + video_url
                return {"url": video_url, "title": title}
    except Exception as e:
        print(f"TikWM POST error: {e}")

    # Engine 2: TikWM GET API
    try:
        resp = requests.get("https://www.tikwm.com/api/", params={"url": raw_url, "hd": 1}, timeout=15).json()
        if resp.get("code") == 0 and resp.get("data"):
            data = resp["data"]
            video_url = data.get("hdplay") or data.get("play")
            if video_url:
                if video_url.startswith("/"):
                    video_url = "https://www.tikwm.com" + video_url
                return {"url": video_url, "title": data.get("title") or "TikTok Video"}
    except Exception as e:
        print(f"TikWM GET error: {e}")

    # Engine 3: yt-dlp fallback
    try:
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "format": "best[ext=mp4]/best",
            "http_headers": {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(clean_url, download=False)
            if info and info.get("url"):
                return {
                    "url": info.get("url"),
                    "title": info.get("title") or "TikTok Video"
                }
    except Exception as e:
        print(f"yt-dlp error: {e}")

    return None

# Core Video Download & Sender Function
def process_tiktok_download(message, tiktok_url: str):
    user_id = message.from_user.id
    chat_type = message.chat.type

    if not is_subscribed(user_id):
        send_force_join(message.chat.id, message.message_id if chat_type != "private" else None)
        return

    status_msg = bot.reply_to(
        message,
        f"⏳ <b>{sc('fetching video without watermark... please wait.')}</b>"
    )

    result = fetch_tiktok_no_wm(tiktok_url)
    if not result or not result.get("url"):
        bot.edit_message_text(
            f"❌ <b>{sc('failed to download video!')}</b>\n"
            f"<i>{sc('the video may be private, photo-slideshow, deleted, or blocked.')}</i>",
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

        dl_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        with requests.get(video_direct_url, headers=dl_headers, stream=True, timeout=60) as r:
            r.raise_for_status()
            total_bytes = 0
            with open(temp_filename, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)
                        total_bytes += len(chunk)

        file_size_mb = total_bytes / (1024 * 1024)

        if file_size_mb <= 49.5:
            with open(temp_filename, "rb") as video_file:
                bot.send_video(
                    message.chat.id,
                    video_file,
                    caption=caption,
                    supports_streaming=True,
                    reply_to_message_id=message.message_id
                )
            try:
                bot.delete_message(message.chat.id, status_msg.message_id)
            except Exception:
                pass
        else:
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

# /tt Command (Works in both Group & Private)
@bot.message_handler(commands=["tt", "tiktok", "dl"])
def handle_tt_command(message):
    tiktok_regex = r"(https?://(?:www\.|vm\.|vt\.|m\.)?tiktok\.com/[^\s]+)"
    match = re.search(tiktok_regex, message.text or "")
    if not match:
        bot.reply_to(
            message,
            f"🔗 <b>{sc('please provide a tiktok link with the command!')}</b>\n"
            f"<i>{sc('example')}: <code>/tt https://vt.tiktok.com/xxxx/</code></i>"
        )
        return
    process_tiktok_download(message, match.group(1))

# Handle Normal Messages & Links (SILENT on normal group chat!)
@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    user_id = message.from_user.id
    chat_type = message.chat.type
    text = (message.text or "").strip()

    # Private Chat Menu Buttons
    if chat_type == "private":
        if text == f"📥 {sc('download tiktok')}":
            if not is_subscribed(user_id):
                send_force_join(message.chat.id)
                return
            bot.send_message(
                message.chat.id,
                f"🔗 <b>{sc('send your tiktok video link now!')}</b>\n"
                f"<i>({sc('example')}: https://vt.tiktok.com/xxxx/)</i>",
                reply_markup=private_menu_keyboard()
            )
            return

        if text == f"ℹ️ {sc('how to use')}":
            handle_help(message)
            return

        if text == f"👑 {sc('owner & credit')}":
            handle_credit(message)
            return

    # Check if message contains a TikTok URL
    tiktok_regex = r"(https?://(?:www\.|vm\.|vt\.|m\.)?tiktok\.com/[^\s]+)"
    match = re.search(tiktok_regex, text)

    if match:
        process_tiktok_download(message, match.group(1))
        return

    # Silent in groups unless a TikTok link or command is used
    if chat_type == "private":
        bot.send_message(
            message.chat.id,
            f"⚠️ <b>{sc('please send a valid tiktok link or type')} <code>/help</code>.</b>",
            reply_markup=private_menu_keyboard()
        )

if __name__ == "__main__":
    setup_bot_commands()
    threading.Thread(target=run_web, daemon=True).start()
    print("Bot is running...")
    bot.infinity_polling(skip_pending=True)
