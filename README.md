<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:000000,100:1a1a2e&height=200&section=header&text=%C2%A5%24B%C3%96T&fontSize=80&fontColor=ffffff&fontAlignY=38&desc=Intent-Based%20Conversational%20Telegram%20Userbot%20v2.0&descAlignY=60&descColor=aaaaaa" width="100%"/>

<br/>

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Telethon](https://img.shields.io/badge/Telethon-1.35%2B-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://github.com/LonamiWebs/Telethon)
[![Groq](https://img.shields.io/badge/Groq-LLaMA%203-F55036?style=for-the-badge&logo=meta&logoColor=white)](https://groq.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-7nx1y-black?style=for-the-badge&logo=github)](https://github.com/7nx1y)
[![Telegram](https://img.shields.io/badge/Telegram-@liwisolos-blue?style=for-the-badge&logo=telegram)](https://t.me/liwisolos)

<br/>

[![Version](https://img.shields.io/badge/Version-2.0-brightgreen?style=flat-square)](https://github.com/7nx1y/ysbotv2)
[![Commands](https://img.shields.io/badge/Commands-100%2B-orange?style=flat-square)](#command-reference)
[![Platform](https://img.shields.io/badge/Platform-Telegram-2CA5E0?style=flat-square&logo=telegram)](https://telegram.org)
[![Status](https://img.shields.io/badge/Status-Active-success?style=flat-square)](https://github.com/7nx1y/ysbotv2)

</div>

---

## Table of Contents

- [What is ¥$BÖT](#what-is-böt)
- [Feature Overview](#feature-overview)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Hosting Guide](#hosting-guide)
  - [Local Machine](#local-machine)
  - [VPS Linux (Recommended)](#vps-linux-recommended)
  - [Termux Android](#termux-android)
  - [Railway](#railway)
  - [Replit](#replit)
- [Getting Your Credentials](#getting-your-credentials)
- [First Run and Login](#first-run-and-login)
- [Command Reference](#command-reference)
  - [System](#system)
  - [Identity](#identity)
  - [Spam and Flood](#spam-and-flood)
  - [Swipe](#swipe)
  - [React](#react)
  - [Group Tools](#group-tools)
  - [Moderation](#moderation)
  - [Bot Fleet](#bot-fleet)
  - [AI Features](#ai-features)
  - [Macros](#macros)
  - [Automation](#automation)
  - [Tricks and Utilities](#tricks-and-utilities)
  - [Text Effects](#text-effects)
  - [Voice](#voice)
  - [Notes](#notes)
  - [Sudo](#sudo)
  - [Curses List](#curses-list)
- [AI and Groq Setup](#ai-and-groq-setup)
- [Bot Fleet Setup](#bot-fleet-setup)
- [Data and Persistence](#data-and-persistence)
- [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Disclaimer](#disclaimer)

---

## What is ¥$BÖT

> **¥$BÖT** is a powerful, intent-based Telegram **userbot** built on top of [Telethon](https://github.com/LonamiWebs/Telethon). It runs as *your* Telegram account — not a bot token — giving it full access to group management, messaging, and automation tools that regular bots cannot access.

It ships with **100+ commands** across categories including AI conversation, group automation, bot fleet control, spam/flood, identity cloning, voice synthesis, text effects, macros, moderation, and much more — all triggered by a customizable prefix (default `¥`).

**GitHub:** [7nx1y](https://github.com/7nx1y)  
**Support / Contact:** [@liwisolos](https://t.me/liwisolos) on Telegram

---

## Feature Overview

| Category | What it does |
|---|---|
| 🤖 **Jiya AI Mode** | Full conversational AI persona powered by Groq (LLaMA 3) with per-user memory, personality, and life context |
| 🔥 **Roast Mode** | AI-powered continuous roast sessions with conversation memory |
| 📣 **Spam / Flood** | Text spam, image spam, flood bursts — userbot and fleet |
| 🔁 **Swipe** | Auto-reply to a specific user on every message, normal and super (5x) mode |
| 😂 **React** | Auto-react with any emoji to all messages or a targeted user |
| 📋 **Macros** | Chain commands, delays, and messages into a single trigger keyword |
| 🤖 **Bot Fleet** | Manage multiple bot tokens — spam, flood, react, gcnc, swipe through all simultaneously |
| 🪪 **Identity Clone** | Mirror another user's name, bio, and profile pictures |
| 🏠 **Group Tools** | Rename groups, cycle names/emojis on a loop (GCNC / NCEMO), tag everyone |
| 🛡️ **Full Moderation** | Ban, unban, kick, mute, promote, demote, pin, purge, clear, slowmode, lock/unlock |
| ☢️ **Nuclear** | Mute all, unmute all, demote all with one command |
| 🔔 **Triggers** | Per-chat keyword auto-response (text or media) |
| 🔁 **Auto-Reply** | Global keyword response rules across all chats |
| 📝 **Notes** | Save and retrieve personal notes anywhere |
| 🔊 **Voice / TTS** | Convert text to voice messages — gTTS and edge-tts (20+ languages) |
| ✏️ **Text Effects** | Mock, aesthetic, zalgo, morse, bigtext, base64, calculator, reverse, and more |
| 👑 **Sudo Users** | Grant other accounts access to your bot |
| ⚙️ **Customizable** | Change the command prefix, AFK mode, schedules, reminders |

---

## Requirements

- **Python 3.11 or higher** (3.12 recommended)
- A **Telegram account** — the bot acts as your account
- **Telegram API credentials** — `API_ID` and `API_HASH` from [my.telegram.org](https://my.telegram.org)
- *(Optional)* **Groq API key** for AI features — free at [console.groq.com](https://console.groq.com)
- *(Optional)* Bot tokens if you want to use the **Bot Fleet** feature

---

## Installation

### Step 1 — Clone the repository

```bash
git clone https://github.com/7nx1y/ysbotv2.git
cd ysbotv2
```

### Step 2 — Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate       # Linux / macOS
venv\Scripts\activate.bat      # Windows
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Set your credentials

Open `main.py` and fill in the config block near the top:

```python
API_ID       = YOUR_API_ID_HERE          # integer from my.telegram.org
API_HASH     = 'YOUR_API_HASH_HERE'      # string from my.telegram.org
OWNER_ID     = YOUR_TELEGRAM_USER_ID     # your numeric Telegram ID
GROQ_API_KEY = 'YOUR_GROQ_KEY_HERE'      # optional — enables AI features
```

### Step 5 — Run

```bash
python main.py
```

On the **first run** Telethon will ask for your phone number and a login code sent to your Telegram app. After logging in once, a `ysbot_session.session` file is saved and future runs start instantly.

---

## Configuration

The config block at the top of `main.py` controls all global settings:

```python
API_ID       = 21691425         # from my.telegram.org
API_HASH     = 'your_api_hash'  # from my.telegram.org
OWNER_ID     = 6111504452       # your Telegram user ID (not username)
GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')  # optional — enables AI features

# Rate-limit delays in seconds — reduce for speed, increase for safety
D_SPAM    = 0.8   # delay between spam messages
D_SWIPE   = 0.7   # delay between swipe replies
D_GCNC    = 0.8   # delay between group name changes
D_NCEMO   = 0.8   # delay between name+emoji cycles
D_REACT   = 0.65  # delay between reactions
D_TAGALL  = 0.5   # delay between tag-all mentions
D_FLOOD   = 0.4   # delay between flood messages
FLOOD_BUF = 2     # extra seconds added after a FloodWait error
```

> ⚠️ Do not lower delays too aggressively. Telegram will rate-limit your account and you may receive a temporary ban.

---

## Hosting Guide

### Local Machine

The simplest option. Just run `python main.py` in a terminal. The bot stays alive as long as the terminal is open.

To keep it running in the background on Linux or macOS:

```bash
screen -S ysbot
python main.py
# Press Ctrl+A then D to detach. Reattach with: screen -r ysbot
```

---

### VPS Linux (Recommended)

A cheap VPS (Hetzner CX22 ~€4/mo, DigitalOcean $4/mo, or Oracle Free Tier) gives you 24/7 uptime.

**Install Python on Ubuntu or Debian:**

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3.11 python3.11-venv python3-pip git -y
```

**Clone and set up:**

```bash
git clone https://github.com/7nx1y/ysbotv2.git
cd ysbotv2
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
nano main.py   # set API_ID, API_HASH, OWNER_ID
```

> ℹ️ **First-time login must be done interactively.** If your VPS has no TTY (e.g. running headless), log in locally first to generate `ysbot_session.session`, then upload that file to your VPS alongside `main.py`.

**Keep it alive 24/7 with systemd:**

```bash
sudo nano /etc/systemd/system/ysbot.service
```

Paste the following (replace `YOUR_USER` and the path):

```ini
[Unit]
Description=¥$BÖT Telegram Userbot
After=network.target

[Service]
Type=simple
User=YOUR_USER
WorkingDirectory=/home/YOUR_USER/ysbotv2
ExecStart=/home/YOUR_USER/ysbotv2/venv/bin/python main.py
Restart=on-failure
RestartSec=10s
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable ysbot
sudo systemctl start ysbot
sudo systemctl status ysbot
```

View live logs:

```bash
journalctl -u ysbot -f
```

---

### Termux Android

Run the bot directly on your Android phone — no VPS needed.

> Get Termux from **F-Droid**, not the Play Store (the Play Store version is outdated): https://f-droid.org/en/packages/com.termux/

```bash
pkg update && pkg upgrade -y
pkg install python git -y

git clone https://github.com/7nx1y/ysbotv2.git
cd ysbotv2
pip install -r requirements.txt

nano main.py   # set API_ID, API_HASH, OWNER_ID
python main.py
```

To keep it running when Termux is in the background, disable battery optimization for Termux in Android Settings, or install **Termux:Boot** from F-Droid.

---

### Railway

[Railway](https://railway.app) has a free tier and simple GitHub deploys.

1. Fork this repository to your GitHub account
2. Go to [railway.app](https://railway.app) and create a new project
3. Click **Deploy from GitHub repo** and select your fork
4. Under **Variables**, add: `API_ID`, `API_HASH`, `OWNER_ID`, `GROQ_API_KEY` (optional)
5. Upload your `ysbot_session.session` file via Railway's file browser
6. Set the start command to: `python main.py`

> ℹ️ Generate `ysbot_session.session` locally first by logging in, then upload it to Railway.

---

### Replit

1. Import this repo into Replit
2. In the **Secrets** tab add `GROQ_API_KEY`
3. Edit `main.py` to set `API_ID`, `API_HASH`, and `OWNER_ID`
4. Upload `ysbot_session.session` via the file tree
5. Click **Run**

> ⚠️ Replit's free tier sleeps after inactivity. Use [UptimeRobot](https://uptimerobot.com) to ping your repl URL every 5 minutes.

---

## Getting Your Credentials

**API_ID and API_HASH:**

1. Go to [https://my.telegram.org](https://my.telegram.org)
2. Log in with your Telegram phone number
3. Click **API development tools**
4. Fill in any app name (e.g. "MyBot") and click **Create application**
5. Copy your **App api_id** (integer) and **App api_hash** (string)

**OWNER_ID (your numeric Telegram user ID — not your username):**

- Message [@userinfobot](https://t.me/userinfobot) on Telegram — it replies with your numeric ID
- Or use [@getidsbot](https://t.me/getidsbot)

**GROQ_API_KEY (optional — for AI features):**

1. Go to [https://console.groq.com](https://console.groq.com)
2. Sign up (free, no credit card needed)
3. Navigate to **API Keys** and create a new key — it looks like `gsk_...`

---

## First Run and Login

```bash
python main.py
```

You will see:

```
Please enter your phone (or bot token): +1234567890
Please enter the code you received: 12345
```

Enter your phone number with country code, then the code sent to your Telegram app. If 2FA is enabled you will also be asked for your password.

After login:
- A `ysbot_session.session` file is created in the working directory
- The bot runs silently from now on
- Send `¥ping` from your account in any chat to confirm it is alive

> 🔒 Keep `ysbot_session.session` private. Anyone with this file can act as your Telegram account.

---

## Command Reference

All commands use the prefix `¥` by default. Change it with `¥setprefix [char]`.

---

### System

| Command | Description |
|---|---|
| `¥ping` | Check if the bot is alive — shows response time |
| `¥runtime` | Show how long the bot has been running |
| `¥stats` | Full live dashboard of all active loops, targets, and counts |
| `¥panel` | Comprehensive status panel including AI model status |
| `¥help [1-8]` | Show help pages (8 pages total) |
| `¥listlang` | List available TTS language codes |
| `¥setprefix [char]` | Change the command prefix (e.g. `¥setprefix !`) |
| `¥eval [code]` | Execute Python code and return the result |
| `¥shell [cmd]` | Run a shell command and return output |

---

### Identity

| Command | Description |
|---|---|
| `¥clone [reply/id/@]` | Clone another user's name, bio, and profile pictures |
| `¥reset` | Restore your original name, bio, and photos |
| `¥name [First] [Last?]` | Change your display name |
| `¥bio [text]` | Change your bio (leave blank to clear) |
| `¥pfp` | Reply to a photo to set it as your profile picture |
| `¥delpfp` | Delete your current profile picture |

---

### Spam and Flood

| Command | Description |
|---|---|
| `¥spam [text?]` | Repeatedly send a message (or a random curse) in the current chat |
| `¥stopspam` | Stop the spam loop |
| `¥imgspam [n?]` | Send random images repeatedly (n = images per burst) |
| `¥stopimgspam` | Stop image spam |
| `¥flood [n] [text?]` | Fire n messages as fast as possible |
| `¥stopflood` | Stop the flood |
| `¥stopall` | Stop ALL active spam/flood/swipe loops across all chats |
| `¥gstop` | Stop all loops in the current chat only |

Bot Fleet variants: `¥bspam`, `¥bstopspam`, `¥bimgspam`, `¥bstopimgspam`, `¥bflood`, `¥bstopflood`

---

### Swipe

Swipe automatically replies to a target user every time they send a message.

| Command | Description |
|---|---|
| `¥swipe [reply/id/@]` | Start swipe on a target (1 reply per message) |
| `¥sswipe [reply/id/@]` | Super swipe — 5 replies per message |
| `¥stop [reply/id/@]` | Stop swiping a specific target |
| `¥swipespam [text?]` | Reply to the replied message non-stop |
| `¥stopswipespam` | Stop swipe spam |

Bot Fleet variants: `¥bswipe`, `¥sbswipe`, `¥bstopswipe`, `¥bstopallswipe`, `¥bswipespam`, `¥bstopswipespam`

---

### React

| Command | Description |
|---|---|
| `¥react [emoji]` | Reply to a message to react once. No reply = react to ALL messages in this chat |
| `¥react [emoji] [id/@]` | React to every message from a specific user |
| `¥stopreact` | Stop all reacts in the current chat |

Bot Fleet variant: `¥breact [emoji]`, `¥bstopreact`

---

### Group Tools

| Command | Description |
|---|---|
| `¥gcname [text]` | Rename the group chat |
| `¥gcnc [text?]` | Loop group name changes continuously |
| `¥stopgcnc` | Stop group name cycling |
| `¥ncemo [text]` | Loop name + random emoji combinations |
| `¥stopncemo` | Stop name+emoji cycling |
| `¥tagall [text?]` | Mention every member of the group |
| `¥stoptagall` | Stop tagall |

Bot Fleet variants: `¥bgcnc`, `¥stopbgcnc`, `¥bncemo`, `¥stopbncemo`

---

### Moderation

All moderation commands work via reply, user ID, or @username.

| Command | Description |
|---|---|
| `¥ban` | Ban a user from the group |
| `¥unban` | Unban a user |
| `¥kick` | Kick a user (they can rejoin) |
| `¥mute` | Mute a user (no send permissions) |
| `¥unmute` | Unmute a user |
| `¥promote` | Give a user admin rights |
| `¥demote` | Remove a user's admin rights |
| `¥pin` | Pin the replied-to message |
| `¥unpin` | Unpin the current pinned message |
| `¥slowmode [s]` | Enable slow mode with N seconds between messages |
| `¥lock` | Lock the group so no one can send messages |
| `¥unlock` | Unlock the group |
| `¥purge [target]` | Delete ALL messages from a specific user in this chat |
| `¥clear [n]` | Delete your last n messages |
| `¥muteall` | Mute every non-admin member |
| `¥unmuteall` | Lift all mutes |
| `¥demoteall` | Remove admin from every admin except yourself |

---

### Bot Fleet

Control multiple Telegram bot tokens simultaneously as a coordinated swarm.

| Command | Description |
|---|---|
| `¥addbot [token]` | Add a bot token to the fleet |
| `¥listbots` | List all fleet bots and their connection status |
| `¥delbot [n]` | Remove bot number n from the fleet |
| `¥addbots` | Invite all fleet bots to the current group |
| `¥promotebots` | Give all fleet bots full admin rights |
| `¥botpfp` | Set fleet bots' profile picture (reply or your own) |
| `¥botname` | Apply ¥$BÖT-style names to all fleet bots |
| `¥botdelay [s]` | Set delay between fleet actions — `0.001` nuclear / `0.1` fast / `0.8` safe |

Fleet action commands: `¥bspam` `¥bflood` `¥bswipe` `¥sbswipe` `¥bswipespam` `¥breact` `¥bgcnc` `¥bncemo` `¥bimgspam` and their matching stop commands.

---

### AI Features

AI features require a Groq API key. See [AI and Groq Setup](#ai-and-groq-setup).

**Jiya Mode — AI Persona**

Jiya is a conversational AI persona with memory, personality, and context awareness powered by Groq LLaMA 3.

| Command | Description |
|---|---|
| `¥jiyaon` | Enable Jiya globally across all chats |
| `¥jiyachaton` | Enable Jiya only in the current chat |
| `¥jiyaoff` | Disable Jiya |
| `¥stopcatch` | Stop catching messages in the current chat |
| `¥jiyadebug` | Show Jiya's debug and status panel |
| `¥memview` | View Jiya's memory and the people she knows |
| `¥memdelete` | Clear Jiya's memories |
| `¥aispam on/off` | Toggle AI-generated text in spam mode |

**Roast Mode**

| Command | Description |
|---|---|
| `¥roast [reply/id/@]` | Start roasting a user continuously with AI memory |
| `¥rroast [reply/id/@]` | Rapid roast — immediate, shorter hits |
| `¥stoproast [reply/id/@]` | Stop roasting a user |

**Groq model management**

| Command | Description |
|---|---|
| `¥addapikey [key]` | Save or update your Groq API key |
| `¥delapikey` | Remove your Groq API key |
| `¥viewapikey` | Show the currently saved key (masked) |
| `¥listmodels` | Show all available LLaMA models and which is active |
| `¥setmodel [n]` | Switch to model number n |
| `¥panel` | Full AI and bot status panel with live model test |

**Supported models (auto-fallback on rate limit):**
- `llama-3.3-70b-versatile` — default, best quality
- `llama-3.1-8b-instant`
- `llama3-70b-8192`
- `gemma2-9b-it`
- `llama3-8b-8192`
- `llama-3.2-3b-preview`
- `qwen-qwq-32b`

---

### Macros

Macros chain multiple commands and messages into a single trigger word.

| Command | Description |
|---|---|
| `¥addmacro NAME :: step1 \| delay 3 \| step2` | Create a macro — steps separated by `\|` |
| `¥macrostep NAME :: step` | Append a step to an existing macro |
| `¥runmacro NAME` | Run a macro manually |
| `¥stopmacro NAME` | Stop a running macro |
| `¥showmacro NAME` | Display all steps of a macro |
| `¥listmacros` | List all saved macros |
| `¥delmacro NAME` | Delete a macro |
| `¥NAME` | Once saved, type the macro name as a command to run it instantly |

**Step types:**
- `¥command args` — run any bot command
- `delay N` — wait N seconds
- `msg some text` — send a plain message

**Example:**
```
¥addmacro CHAOS :: bspam | delay 5 | bgcnc CHAOS | delay 2 | bimgspam
```
Then trigger it instantly with `¥CHAOS`.

---

### Automation

**Triggers (per-chat)**

| Command | Description |
|---|---|
| `¥settrigger word :: response` | When "word" is sent in this chat, auto-reply with response |
| `¥settrigger word` | Reply to a media message to use that media as the response |
| `¥deltrigger word` | Remove a trigger |
| `¥listtriggers` | List all triggers in the current chat |

**Auto-Reply (global)**

| Command | Description |
|---|---|
| `¥autoreply [trigger] :: [response]` | Global auto-reply rule across all chats |
| `¥delautoreply [trigger]` | Remove an auto-reply rule |
| `¥listautoreply` | List all auto-reply rules |

**Other Automation**

| Command | Description |
|---|---|
| `¥antilink on/off` | Auto-delete messages containing links in the current chat |
| `¥welcome [text]` | Set a welcome message for new members (`{name}` = user's name) |
| `¥unwelcome` | Remove the welcome message |
| `¥afk [reason?]` | Set AFK mode — auto-replies when you are mentioned |
| `¥unafk` | Disable AFK mode |
| `¥schedule [s] [text]` | Send a message after N seconds |
| `¥remind [s] [text]` | DM yourself a reminder after N seconds |
| `¥stfu [reply/id/@]` | Auto-delete every message from a specific user |
| `¥unstfu [reply/id/@]` | Stop auto-deleting their messages |

---

### Tricks and Utilities

| Command | Description |
|---|---|
| `¥ghostping [target]` | Ping someone then instantly delete the notification |
| `¥countdown [n] [text?]` | Live countdown from n to 0, editing the same message |
| `¥typewriter [text]` | Types the message letter-by-letter in real time |
| `¥faketyping [s]` | Show the typing indicator for N seconds |
| `¥deletelast [n]` | Delete your last N messages in the chat |
| `¥bigtext [text]` | Convert text to regional indicator emoji alphabet |
| `¥invis [text?]` | Send an invisible message using zero-width characters |
| `¥id` | Show the chat ID and your user ID |
| `¥info [target]` | Full user info — ID, username, status, bio |
| `¥chatinfo` | Info about the current chat |
| `¥admins` | List all admins in the current group |
| `¥listtargets` | Show all active swipe targets |
| `¥listspams` | Show all active spam loops |
| `¥listreacts` | Show all active react modes |

---

### Text Effects

All text effects work by replying to a message or passing text as an argument.

| Command | Description |
|---|---|
| `¥mock [text]` | MoCkInG sPoNgEbOb CaSe |
| `¥aesthetic [text]` | Ａｅｓｔｈｅｔｉｃ ｆｕｌｌｗｉｄｔｈ text |
| `¥zalgo [text]` | Z̷a̵l̸g̸o̶ glitch effect |
| `¥morse [text]` | Convert to Morse code |
| `¥bigtext [text]` | Regional indicator emoji alphabet |
| `¥b64 [text]` | Base64 encode |
| `¥unb64 [text]` | Base64 decode |
| `¥calc [expr]` | Calculator — supports `sqrt`, `sin`, `pi`, `e`, and more |
| `¥upper [text]` | UPPERCASE |
| `¥lower [text]` | lowercase |
| `¥capital [text]` | Title Case |
| `¥reverse [text]` | txeT desreveR |
| `¥count [text]` | Count characters and words |

---

### Voice

| Command | Description |
|---|---|
| `¥voice [text]` | Convert text to a voice message (edge-tts if available, falls back to gTTS) |
| `¥setlang [code]` | Set TTS language (e.g. `en`, `hi`, `ja`, `ar`) |
| `¥listlang` | Show all supported language codes |

Supported languages: English, Hindi, Bengali, Spanish, French, German, Italian, Japanese, Korean, Russian, Arabic, Turkish, Portuguese, and more via edge-tts.

---

### Notes

| Command | Description |
|---|---|
| `¥note [name] [text]` | Save a note |
| `¥notes` | List all saved notes |
| `¥getnote [name]` | Retrieve a note |
| `¥delnote [name]` | Delete a note |

---

### Sudo

Sudo users can trigger your bot's commands from their own account.

| Command | Description |
|---|---|
| `¥addsudo [reply/id/@]` | Grant a user sudo access |
| `¥delsudo [reply/id/@]` | Revoke sudo access |
| `¥listsudo` | List all current sudo users |

---

### Curses List

The curses list is the default text pool used by spam and swipe when no custom text is provided.

| Command | Description |
|---|---|
| `¥addcurse [text]` | Add a line to the curses list |
| `¥add` | Reply to any message to add its text |
| `¥delcurse [n]` | Delete curse number n |
| `¥listcurse` | Show all saved curses |

---

## AI and Groq Setup

1. Go to [https://console.groq.com](https://console.groq.com) and sign up (free, no credit card)
2. Create an API key under **API Keys**
3. Add it using one of these methods:

**Option A — In the bot (persists across restarts):**
```
¥addapikey gsk_your_key_here
```

**Option B — Environment variable:**
```bash
export GROQ_API_KEY=gsk_your_key_here
```

**Option C — Directly in main.py:**
```python
GROQ_API_KEY = 'gsk_your_key_here'
```

After adding the key, verify it works:
```
¥panel
```

The panel tests the connection and shows which model is active. If one model hits the rate limit, the bot automatically falls back to the next one in the list.

---

## Bot Fleet Setup

1. Create bots via [@BotFather](https://t.me/botfather) — `/newbot` for each one
2. Copy each token
3. Add them:

```
¥addbot 1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ
¥addbot 9876543210:ZYXwvuTSRqpONMlkJIHgfEDCBA
```

4. Invite them and promote them in a group:

```
¥addbots
¥promotebots
```

5. Use fleet commands: `¥bspam`, `¥bflood`, `¥bgcnc`, etc.

Set bot speed:
```
¥botdelay 0.8    ← safe (default)
¥botdelay 0.1    ← fast
¥botdelay 0.001  ← nuclear
```

---

## Data and Persistence

All persistent data is stored in the `data/` directory as JSON files:

| File | Contains |
|---|---|
| `data/curses.json` | Curses list |
| `data/sudo.json` | Sudo user IDs |
| `data/notes.json` | Personal notes |
| `data/language.json` | Per-user TTS language preferences |
| `data/groq.json` | Groq API key and current model index |
| `data/macros.json` | Saved macros |
| `data/triggers.json` | Per-chat trigger rules |
| `data/autoreply.json` | Global auto-reply rules |
| `data/antilink.json` | Antilink-enabled chat IDs |
| `data/welcome.json` | Welcome messages |
| `data/prefix.json` | Current command prefix |
| `data/jiya_memory.json` | Jiya AI conversation history |
| `data/jiya_persons.json` | People Jiya remembers |
| `data/jiya_life.json` | Jiya's life memory |
| `data/fleet_bots.json` | Bot token fleet |

Backup directories:
- `backup_permanent/` — your original profile saved before any clone
- `backup_session/` — profile snapshot before each identity operation

To migrate to a new server, copy the entire project folder including `data/`, `backup_permanent/`, `backup_session/`, and `ysbot_session.session`.

---

## Environment Variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Groq API key for AI features |

`API_ID`, `API_HASH`, and `OWNER_ID` must be set directly in `main.py`.

---

## Troubleshooting

**`ModuleNotFoundError: No module named 'telethon'`**
```bash
pip install -r requirements.txt
```
Make sure you're using the correct Python and that your virtual environment is active.

---

**`AuthKeyError` or session issues**

Delete `ysbot_session.session` and run `main.py` again to log in fresh.

---

**`FloodWaitError: A wait of X seconds is required`**

Telegram is rate-limiting your account. The bot will automatically wait and resume. If this happens frequently, increase `D_SPAM`, `D_FLOOD`, etc. in the config.

---

**Bot stops responding or crashes silently**

If running with systemd, view logs:
```bash
journalctl -u ysbot -n 100 --no-pager
```

---

**`ChatAdminRequiredError` on moderation commands**

You need to be a group admin to use moderation commands.

---

**Voice messages fail**

Install ffmpeg:
```bash
sudo apt install ffmpeg -y   # Ubuntu / Debian
pkg install ffmpeg -y        # Termux
```

---

**Jiya or AI does not respond**

1. Check the key is set: `¥viewapikey`
2. Test with `¥panel`
3. Try switching models: `¥setmodel 2`

---

## FAQ

**Q: Is this a bot token bot or a userbot?**
A: It is a **userbot** — it runs as your own Telegram account using the MTProto API, not a bot token. This is why it can do things regular bots cannot.

**Q: Can I get banned for using this?**
A: Telegram prohibits spam and mass automation. Use responsibly. Running spam and flood loops aggressively is the most likely way to trigger an account restriction. The built-in delays help but are not a guarantee.

**Q: Does it work in private chats?**
A: Yes. Most commands work in both private chats and groups. Group-specific commands only make sense in groups.

**Q: Can multiple people use it?**
A: The owner has full access. Add trusted users with `¥addsudo` — they can run commands from their own accounts in any chat the bot is present in.

**Q: How do I update?**
A: `git pull origin main` then restart the bot.

**Q: The ¥ prefix is hard to type.**
A: Change it: `¥setprefix !` — then use `!help`, `!spam`, etc.

---

## Disclaimer

> ⚠️ This project is provided for educational purposes only.
>
> The author ([7nx1y](https://github.com/7nx1y)) is not responsible for any misuse, account bans, violations of Telegram's Terms of Service, or any other consequences resulting from the use of this software.
>
> By using ¥$BÖT you agree that you will not use it to spam, harass, or abuse other users, you accept full responsibility for your own Telegram account, and you have read [Telegram's Terms of Service](https://telegram.org/tos).
>
> Use at your own risk.

---

<div align="center">

**Made with 🖤 by [7nx1y](https://github.com/7nx1y)**  
**Support and contact: [@liwisolos](https://t.me/liwisolos) on Telegram**

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:1a1a2e,100:000000&height=100&section=footer" width="100%"/>

</div>
