<div align="center">

# 🎬 ᴛɪᴋᴛᴏᴋ ɴᴏ-ᴡᴀᴛᴇʀᴍᴀʀᴋ ᴅᴏᴡɴʟᴏᴀᴅᴇʀ ʙᴏᴛ

**A fast, lightweight Telegram Bot to download public TikTok videos without any watermark, complete with Force-Join verification, bottom Reply Keyboard menu, and 24/7 Render + UptimeRobot support.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Telegram](https://img.shields.io/badge/Telegram-Bot%20API-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![Render](https://img.shields.io/badge/Deploy-Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://render.com/)

---

### 👨‍💻 ᴅᴇᴠᴇʟᴏᴘᴇᴅ & ᴍᴀɪɴᴛᴀɪɴᴇᴅ ʙʏ [**RIDOY CODEXZZ (@riduu69x)**](https://t.me/riduu69x)

</div>

---

## ✨ ᴋᴇʏ ꜰᴇᴀᴛᴜʀᴇs

* 🚫 **ɴᴏ-ᴡᴀᴛᴇʀᴍᴀʀᴋ ʜᴅ ᴅᴏᴡɴʟᴏᴀᴅs:** Fetches clean, watermark-free TikTok videos using dual-engine extraction (`TikWM API` + `yt-dlp` fallback).
* 📦 **ʟᴀʀɢᴇ ꜰɪʟᴇ sᴜᴘᴘᴏʀᴛ:** Automatically sends videos ≤ 50 MB directly in Telegram chat and generates a direct high-speed download button for larger files.
* 🔒 **ꜰᴏʀᴄᴇ-ᴊᴏɪɴ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ:** Ensures users join both the official channel and group before accessing bot features.
* 🎛️ **ɪɴᴛᴇʀᴀᴄᴛɪᴠᴇ ᴍᴇɴᴜ ʙᴀʀ:** Built-in bottom Reply Keyboard (`📥 ᴅᴏᴡɴʟᴏᴀᴅ ᴛɪᴋᴛᴏᴋ`, `ℹ️ ʜᴏᴡ ᴛᴏ ᴜsᴇ`, `👑 ᴏᴡɴᴇʀ & ᴄʀᴇᴅɪᴛ`) with stylized small-caps UI.
* 🌐 **24/7 ᴋᴇᴇᴘ-ᴀʟɪᴠᴇ sᴇʀᴠᴇʀ:** Includes a lightweight Flask web server (`/` & `/health`) tailored for Render Web Services and UptimeRobot monitoring.

---

## 📁 ᴘʀᴏᴊᴇᴄᴛ sᴛʀᴜᴄᴛᴜʀᴇ

```text
tiktok-downloader-bot/
├── bot.py              # Main Telegram bot & Flask keep-alive server
├── requirements.txt    # Python dependencies
├── Procfile            # Render startup command
└── README.md           # Project documentation
```

---

## ⚙️ ᴇɴᴠɪʀᴏɴᴍᴇɴᴛ ᴠᴀʀɪᴀʙʟᴇs

Since the channel, group, and owner details are already pre-configured inside `bot.py`, you only need to set **one** environment variable on Render:

| Variable Key | Value Description | Required |
| :--- | :--- | :---: |
| `BOT_TOKEN` | Your Telegram Bot API Token from [@BotFather](https://t.me/BotFather) | ✅ Yes |

> **Pre-configured Details in `bot.py`:**
> * **Official Channel:** `@ridoyxbot3`
> * **Official Group:** `@riduu_core`
> * **Owner Credit:** `@riduu69x`

---

## 🚀 ᴅᴇᴘʟᴏʏᴍᴇɴᴛ ɢᴜɪᴅᴇ (ʀᴇɴᴅᴇʀ + ᴜᴘᴛɪᴍᴇʀᴏʙᴏᴛ)

### 1️⃣ Admin Setup (Mandatory)
Add your Telegram bot as an **Administrator** in both:
* Channel: [@ridoyxbot3](https://t.me/ridoyxbot3)
* Group: [@riduu_core](https://t.me/riduu_core)

*(Required so the bot can verify user membership status.)*

### 2️⃣ Deploy on Render
1. Push all files (`bot.py`, `requirements.txt`, `Procfile`, `README.md`) to your GitHub repository.
2. Go to [Render Dashboard](https://dashboard.render.com/) → **New +** → **Web Service**.
3. Connect your GitHub repository and configure:
   * **Runtime:** `Python 3`
   * **Build Command:** `pip install -r requirements.txt`
   * **Start Command:** `python bot.py`
4. Go to the **Environment** tab and add:
   * Key: `BOT_TOKEN` | Value: `your_telegram_bot_token`
5. Click **Create Web Service** and copy your live `.onrender.com` URL.

### 3️⃣ Keep Alive 24/7 with UptimeRobot
1. Open [UptimeRobot](https://uptimerobot.com/) → **Add New Monitor**.
2. Set **Monitor Type** to `HTTP(s)`.
3. Paste your Render URL (e.g., `https://your-service-name.onrender.com`).
4. Set monitoring interval to **5 minutes** and save.

---

<div align="center">

**⚡ ᴘᴏᴡᴇʀᴇᴅ ʙʏ [@riduu69x](https://t.me/riduu69x) • ᴄʜᴀɴɴᴇʟ: [@ridoyxbot3](https://t.me/ridoyxbot3) • ɢʀᴏᴜᴘ: [@riduu_core](https://t.me/riduu_core)**

</div>
