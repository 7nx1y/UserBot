"""
╔══════════════════════════════════════════════════════════╗
║          ¥ $ B Ö T  —  MASTER JIYA EDITION              ║
║        Intent-Based Conversational Agent v2.0            ║
╚══════════════════════════════════════════════════════════╝
"""

# ── stdlib ────────────────────────────────────────────────────────────────────
import asyncio
import base64
import datetime
import io
import json
import logging
import math
import os
import random
import re
import shutil
import time

# ── third-party ───────────────────────────────────────────────────────────────
import requests as _http_requests
from gtts import gTTS
try:
    import edge_tts as _edge_tts
    _EDGE_TTS_OK = True
except ImportError:
    _EDGE_TTS_OK = False

# ── telethon ──────────────────────────────────────────────────────────────────
from telethon import TelegramClient, events
from telethon.errors import (
    ChatAdminRequiredError, FloodWaitError,
    UserAdminInvalidError, UserNotParticipantError,
)
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.functions.channels import (
    EditAdminRequest, EditBannedRequest, EditTitleRequest,
    GetParticipantsRequest, InviteToChannelRequest, ToggleSlowModeRequest,
)
from telethon.tl.functions.messages import (
    EditChatAdminRequest, EditChatDefaultBannedRightsRequest,
    EditChatTitleRequest, SendMediaRequest,
    SendReactionRequest, SetTypingRequest, UpdatePinnedMessageRequest,
)
from telethon.tl.functions.photos import DeletePhotosRequest, UploadProfilePhotoRequest
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.types import (
    Channel, ChannelParticipantsAdmins,
    ChatAdminRights, ChatBannedRights,
    DocumentAttributeAudio, DocumentAttributeFilename,
    InputMediaUploadedDocument, InputPhoto, InputUser,
    MessageEntityMentionName, ReactionEmoji,
    SendMessageCancelAction, SendMessageTypingAction,
    UserStatusEmpty, UserStatusLastMonth, UserStatusLastWeek,
    UserStatusOffline, UserStatusOnline, UserStatusRecently,
)

logging.basicConfig(level=logging.WARNING, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════════════════════
#  CONFIG
# ══════════════════════════════════════════════════════════════════════════════

API_ID       = 21691425
API_HASH     = '97eab896d10a2048df0d568e12207b18'
OWNER_ID     = 6111504452
GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')

D_SPAM    = 0.8
D_SWIPE   = 0.7
D_GCNC    = 0.8
D_NCEMO   = 0.8
D_REACT   = 0.65
D_TAGALL  = 0.5
D_FLOOD   = 0.4
FLOOD_BUF = 2

PERM_DIR    = 'backup_permanent'
SESSION_DIR = 'backup_session'
DATA_DIR    = 'data'

# ══════════════════════════════════════════════════════════════════════════════
#  MODULE-LEVEL CONSTANTS
# ══════════════════════════════════════════════════════════════════════════════

GCNC_EMOJIS = [
    "🦅","✖","⚡","🩸","🐦‍⬛","🦾","🥀","⛓","☠","♠","🍷","🎴","🖤","🌑","💢","🔱",
]

LANGUAGES = {
    'en':'English','hi':'Hindi','bn':'Bengali','es':'Spanish',
    'fr':'French','de':'German','it':'Italian','ja':'Japanese',
    'ko':'Korean','ru':'Russian','ar':'Arabic','tr':'Turkish','pt':'Portuguese',
}

DENIED = [
    "╳  you ain't built for ¥$BÖT, move along 💀",
    "╳  civilians stay out. access denied.",
    "╳  nah fam, ¥$BÖT don't fw you like that",
    "╳  who tf are you? step back.",
    "╳  nice try. respectfully, get lost.",
    "╳  unauthorized. go touch grass instead.",
    "╳  ¥$BÖT said no. that's final.",
    "╳  lil bro really thought he was built different 💀",
]

LINK_RE = re.compile(r'(https?://\S+|t\.me/\S+|@\w{5,})', re.IGNORECASE)

_CALC_ALLOWED = frozenset('0123456789+-*/().,^% ')
_CALC_ENV: dict = {
    "__builtins__": {},
    "abs": abs, "round": round, "pow": pow,
    "pi": math.pi, "e": math.e,
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "floor": math.floor, "ceil": math.ceil,
}

_MIME_EXT: dict[str, str] = {
    'image/jpeg':              '.jpg',
    'image/png':               '.png',
    'image/gif':               '.gif',
    'image/webp':              '.webp',
    'video/mp4':               '.mp4',
    'video/webm':              '.webm',
    'application/x-tgsticker':'.tgs',
    'application/x-tganim':   '.tgs',
    'video/x-tgvideo':        '.mp4',
    'audio/ogg':               '.ogg',
    'audio/mpeg':              '.mp3',
}

MORSE_MAP: dict[str, str] = {
    'a':'.-','b':'-...','c':'-.-.','d':'-..','e':'.','f':'..-.','g':'--.','h':'....',
    'i':'..','j':'.---','k':'-.-','l':'.-..','m':'--','n':'-.','o':'---','p':'.--.',
    'q':'--.-','r':'.-.','s':'...','t':'-','u':'..-','v':'...-','w':'.--','x':'-..-',
    'y':'-.--','z':'--..',
    '0':'-----','1':'.----','2':'..---','3':'...--','4':'....-','5':'.....',
    '6':'-....','7':'--...','8':'---..','9':'----.',
    ' ':'/',
}

_AESTHETIC_MAP: dict[str, str] = {
    chr(i): chr(i + 0xFF01 - 0x21) if 0x21 <= i <= 0x7E else chr(i)
    for i in range(128)
}
_AESTHETIC_MAP[' '] = '\u3000'

_REGIONAL: dict[str, str] = {chr(ord('a') + i): chr(0x1F1E6 + i) for i in range(26)}
_REGIONAL.update({str(i): f"{i}\uFE0F\u20E3" for i in range(10)})
_REGIONAL[' '] = '  '

_ZUP   = ['\u0300','\u0301','\u0302','\u0303','\u0308','\u030A','\u030B','\u030D','\u0311','\u0313']
_ZMID  = ['\u0320','\u0322','\u0327','\u0328','\u0329','\u032A','\u032B','\u032C']
_ZDOWN = ['\u0316','\u0317','\u0318','\u0319','\u031C','\u031D','\u031E','\u031F']

# keyboard-adjacent typo map (for 10% imperfection injection)
_KEYBOARD_ADJACENT: dict[str, str] = {
    'q':'wa','w':'qe','e':'wr','r':'et','t':'ry','y':'tu','u':'yi','i':'uo','o':'ip','p':'o',
    'a':'sq','s':'ad','d':'sf','f':'dg','g':'fh','h':'gj','j':'hk','k':'jl','l':'k',
    'z':'x','x':'zc','c':'xv','v':'cb','b':'vn','n':'bm','m':'n',
}

# tech-help keywords — triggers helpful mode (drops girly persona)
_TECH_KEYWORDS = (
    'code', 'bug ', 'error', 'debug', 'fix this', 'python', 'javascript',
    'function', 'syntax', 'compile', 'runtime', 'algorithm', 'data structure',
    'write a program', 'write code', 'write a code', 'help me code', 'solve this code',
    'html', 'css', 'react', 'api ', 'terminal', 'command line', 'output', 'input',
    'loop', 'array', 'linked list', 'database', 'sql', 'java ', 'c++', 'c program',
    'cst help', 'class assignment', 'homework code', 'my assignment', 'segfault',
    'stack overflow', 'index out of', 'null pointer', 'how to code', 'write me code',
)

ALL_COMMANDS = frozenset({
    'ping','runtime','help','listlang','eval','shell','stats',
    'setprefix',
    'clone','reset','name','bio','pfp','delpfp',
    'spam','stopspam','imgspam','stopimgspam',
    'ghostping','countdown','typewriter','faketyping','deletelast','bigtext','invis',
    'react','stopreact',
    'swipe','sswipe','stop','stopall','gstop','flood','stopflood',
    'swipespam','stopswipespam',
    'addmacro','delmacro','listmacros','showmacro','macrostep','stopmacro','runmacro',
    'stfu','unstfu',
    'gcname','gcnc','stopgcnc','ncemo','stopncemo','tagall','stoptagall',
    'ban','unban','kick','mute','unmute','promote','demote',
    'pin','unpin','slowmode','purge','lock','unlock','clear',
    'id','info','chatinfo','admins','listtargets','listspams','listreacts',
    'antilink','welcome','unwelcome','afk','unafk','schedule','remind',
    'addsudo','delsudo','listsudo',
    'note','notes','getnote','delnote',
    'addbot','listbots','delbot','addbots','promotebots',
    'botpfp','botname','botdelay',
    'bspam','bstopspam','bimgspam','bstopimgspam',
    'bgcnc','stopbgcnc','bncemo','stopbncemo',
    'bflood','bstopflood','breact','bstopreact',
    'bswipe','sbswipe','bstopswipe','bstopallswipe',
    'bswipespam','bstopswipespam',
    'settrigger','deltrigger','listtriggers',
    'roast','rroast','stoproast','addapikey','delapikey','viewapikey',
    'jiyaon','jiyaoff','jiyachaton','stopcatch','jiyadebug',
    'memview','memdelete',
    'panel','setmodel','listmodels','aispam',
    'muteall','unmuteall','demoteall',
    'autoreply','delautoreply','listautoreply',
    'voice','setlang',
    'upper','lower','capital','reverse','count','mock','aesthetic',
    'zalgo','morse','b64','unb64','calc',
    'add','addcurse','delcurse','listcurse',
})

# commands allowed while jiyaon is active
_JIYA_ALLOWED_CMDS = frozenset({
    'jiyaoff', 'jiyachaton', 'stopcatch', 'jiyadebug',
    'addapikey', 'delapikey', 'viewapikey',
    'memview', 'memdelete',
    'panel', 'setmodel', 'listmodels', 'aispam',
})

# ══════════════════════════════════════════════════════════════════════════════
#  HELP PAGES
# ══════════════════════════════════════════════════════════════════════════════

HELP_PAGES = [

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  1/8 ║
║           ¥help [1-8] for more       ║
╚══════════════════════════════════════╝

⚔️  SWIPE / RAID
  ¥swipe  [reply/id/@]  [text?]
    lock target → auto-reply every msg  (1 hit)
  ¥sswipe  [reply/id/@]  [text?]   5 hits/msg
  ¥stop  [reply/id/@]              release target
  ¥stopall                         kill ALL in this chat
  ¥gstop                           kill EVERYTHING everywhere

💬  SWIPESPAM  (reply to a specific message forever)
  ¥swipespam  [text?]   reply to a message nonstop
  ¥stopswipespam

📨  SPAM
  ¥spam  [text?]         loop text or curses
  ¥stopspam
  ¥imgspam  [n?]         (reply to media) spam it
  ¥stopimgspam

💥  FLOOD
  ¥flood  [n]  [text?]   fire n messages fast
  ¥stopflood

📢  TAGALL
  ¥tagall  [text?]       mention every member
  ¥stoptagall

🔤  CURSES
  ¥addcurse [text]   ¥add (reply)   ¥delcurse [n]
  ¥listcurse\
""",

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  2/8 ║
║           ¥help [1-8] for more       ║
╚══════════════════════════════════════╝

⚡  MACROS  (chain commands into one trigger)
  ¥addmacro NAME :: step1 | delay 3 | step2
    step types:
      ¥cmd args    →  any command
      delay N      →  wait N seconds
      msg text     →  send a message
  ¥macrostep NAME :: step   append a step
  ¥runmacro NAME            run it
  ¥stopmacro NAME           stop it mid-run
  ¥showmacro NAME           show all steps
  ¥listmacros               list all macros
  ¥delmacro NAME            delete it

  once saved, type ¥NAME to run instantly

  example:
  ¥addmacro IAMTHEMUSIC :: addbots | delay 5 |
  promotebots | delay 2 | bimgspam | bgcnc CHAOS\
""",

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  3/8 ║
║           ¥help [1-8] for more       ║
╚══════════════════════════════════════╝

😂  REACT
  ¥react [emoji]              reply to a msg → one-shot react
  ¥react [emoji]              no reply → universal (all msgs)
  ¥react [emoji] [id/@]       targeted react mode
  ¥stopreact

🪪  IDENTITY
  ¥clone  [reply/id/@]   mirror name, bio & pfp
  ¥reset                 restore original
  ¥name  [First] [Last?]
  ¥bio   [text]          (blank = clear)
  ¥pfp   (reply to photo)
  ¥delpfp

🔕  SILENCE
  ¥stfu   [reply/id/@]   auto-delete their msgs
  ¥unstfu [reply/id/@]

🏷️  AUTOMATION
  ¥antilink  on / off
  ¥welcome  [text]   {name} = user's first name
  ¥unwelcome
  ¥afk  [reason?]    ¥unafk
  ¥schedule [s] [text]   send after delay
  ¥remind   [s] [text]   DM you a reminder\
""",

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  4/8 ║
║           ¥help [1-8] for more       ║
╚══════════════════════════════════════╝

🏠  GROUP TOOLS
  ¥gcname  [text]        rename once
  ¥gcnc    [text?]       loop name changes
  ¥stopgcnc
  ¥ncemo   [text]        loop name + emoji
  ¥stopncemo

🛡️  MODERATION
  ¥ban  ¥unban  ¥kick  ¥mute  ¥unmute
  ¥promote  ¥demote  ¥pin  ¥unpin
  ¥slowmode [s]    ¥lock    ¥unlock
  ¥purge [target]   delete ALL their msgs
  ¥clear [n]        delete last n msgs

☢️  NUCLEAR
  ¥muteall      mute every non-admin
  ¥unmuteall    lift all mutes
  ¥demoteall    strip admin from everyone

🔔  TRIGGERS  (auto-respond to keywords, per chat)
  ¥settrigger word :: response text
  ¥settrigger word  (reply to media = use that file)
  ¥deltrigger word
  ¥listtriggers

🔁  AUTO-REPLY  (global, any chat)
  ¥autoreply  [trigger] :: [response]
  ¥delautoreply [trigger]
  ¥listautoreply\
""",

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  5/8 ║
║           ¥help [1-8] for more       ║
╚══════════════════════════════════════╝

🤖  BOT FLEET
  ¥addbot [token]    ¥listbots    ¥delbot [n]
  ¥addbots           invite all fleet bots here
  ¥promotebots       give all bots full admin
  ¥botpfp            (reply or no arg = your pfp)
  ¥botname           apply ¥$BÖT N names
  ¥botdelay [s]      0.001=nuclear  0.1=fast  0.8=safe

🎯  BOT SWIPE
  ¥bswipe  [reply/id/@/nothing]  [text?]
  ¥sbswipe  [target]  [text?]   10 hits/trigger
  ¥bstopswipe  [target?]
  ¥bstopallswipe
  ¥bswipespam  [text?]  (reply to msg) reply it nonstop
  ¥bstopswipespam

💣  BOT SPAM / FLOOD
  ¥bspam  [text?]       ¥bstopspam
  ¥bimgspam [n?]        ¥bstopimgspam
  ¥bflood [n] [text?]   ¥bstopflood

😮  BOT REACT / GC
  ¥breact [emoji]   ¥bstopreact
  ¥bgcnc [text?]    ¥stopbgcnc
  ¥bncemo [text]    ¥stopbncemo\
""",

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  6/8 ║
║           ¥help [1-8] for more       ║
╚══════════════════════════════════════╝

ℹ️  INFO
  ¥id       ¥info [target]   ¥chatinfo   ¥admins
  ¥listtargets    ¥listspams    ¥listreacts
  ¥listmacros     ¥listtriggers ¥listautoreply

📝  NOTES
  ¥note [name] [text]   ¥notes
  ¥getnote [n]          ¥delnote [n]

👑  SUDO
  ¥addsudo  ¥delsudo  ¥listsudo

🎪  TRICKS
  ¥ghostping [target]     ping that auto-deletes
  ¥countdown [n] [text?]  live countdown
  ¥typewriter [text]      types letter by letter
  ¥faketyping [s]         show "typing…" indicator
  ¥deletelast [n]         delete your last n msgs
  ¥bigtext [text]         🇧 🇮 🇬 emoji alphabet
  ¥invis [text?]          invisible message

⚙️  CONFIG
  ¥setprefix [char]       change the ¥ prefix

🔊  VOICE
  ¥voice [text]   ¥setlang [code]   ¥listlang

✏️  TEXT EFFECTS
  ¥mock  ¥aesthetic  ¥zalgo  ¥morse  ¥bigtext
  ¥b64   ¥unb64   ¥calc
  ¥upper  ¥lower  ¥capital  ¥reverse  ¥count\
""",

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  7/8 ║
║           ¥help [1-8] for more       ║
╚══════════════════════════════════════╝

🎛  CONTROL PANEL
  ¥panel              full live status dashboard
  ¥stats              quick stat view
  ¥ping   ¥runtime
  ¥eval [code]        (owner only)
  ¥shell [cmd]        (owner only)

🧠  AI / MODEL
  ¥addapikey [key]    save Groq API key
  ¥delapikey          ¥viewapikey
  ¥listmodels         see all AI models
  ¥setmodel [name/n]  pin a model
  ¥aispam on/off      AI spam guard toggle

🔥  ROAST MODE (AI)
  ¥roast  [reply/@/id ...]
  ¥rroast [reply/@/id ...]   stealth (no trace)
  ¥stoproast

🌸  JIYA MODE
  ¥jiyaon    she goes live (account-wide)
  ¥jiyaoff   she goes offline
  ¥jiyachaton [this chat only]

  While active, all ¥ commands suspend
  (except ¥jiyaoff  ¥jiyadebug  ¥addapikey)
  Talk naturally — she detects intent.
  ¥memview           list all saved facts
  ¥memdelete [n]     remove a fact
  ¥memdelete all     wipe memory

  get a free key → console.groq.com → API Keys\
""",

"""\
╔══════════════════════════════════════╗
║   ¥$BÖT  ·  V U L T U R E S  ·  8/8 ║
║         MACRO QUICK-START GUIDE      ║
╚══════════════════════════════════════╝

⚡  WHAT ARE MACROS?
  A macro chains multiple commands into one
  custom trigger you invent yourself.
  Type ¥NAME to fire it instantly.

📖  STEP SYNTAX:
  cmd [args]    any ¥ command (no ¥ needed)
  delay N       pause N seconds between steps
  msg text      send a plain message

🛠  CREATE:
  ¥addmacro RAID :: addbots | delay 5 |
    promotebots | delay 2 | bimgspam |
    bgcnc CHAOS OWNS YOU

  ¥addmacro NUKE :: muteall | delay 1 |
    spam you're done | bspam perish

🎯  RUN / MANAGE:
  ¥RAID             fire it (your custom name)
  ¥runmacro RAID    same thing
  ¥stopmacro RAID   stop mid-run
  ¥showmacro RAID   inspect all steps
  ¥macrostep RAID :: delay 3 | gcnc owned
  ¥delmacro RAID    delete it
  ¥listmacros       see all your macros

💡  TIPS:
  • delay 3-5 between addbots → promotebots
  • use bimgspam (reply to photo first)
  • bgcnc/bncemo for name change loops
  • combine with gstop to kill everything\
""",

]

# ══════════════════════════════════════════════════════════════════════════════
#  PURE UTILITY FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════

def to_mock(text: str) -> str:
    out = []; upper = False
    for ch in text:
        out.append(ch.upper() if upper else ch.lower())
        if ch.strip(): upper = not upper
    return ''.join(out)

def to_aesthetic(text: str) -> str:
    return ''.join(_AESTHETIC_MAP.get(c, c) for c in text)

def to_zalgo(text: str, intensity: int = 3) -> str:
    out = []
    for ch in text:
        out.append(ch)
        if ch.strip():
            out.extend(random.choices(_ZUP,   k=random.randint(0, intensity)))
            out.extend(random.choices(_ZMID,  k=random.randint(0, 1)))
            out.extend(random.choices(_ZDOWN, k=random.randint(0, intensity)))
    return ''.join(out)

def to_morse(text: str) -> str:
    return ' '.join(MORSE_MAP.get(c.lower(), '?') for c in text)

def to_bigtext(text: str) -> str:
    return ' '.join(_REGIONAL.get(c.lower(), c) for c in text)

def safe_calc(expr: str) -> str:
    clean = expr.replace('^', '**').replace(' ', '')
    if not all(c in _CALC_ALLOWED or c == '*' for c in clean):
        return "╳  invalid expression"
    try:
        return str(eval(clean, _CALC_ENV))  # noqa: S307
    except ZeroDivisionError:
        return "╳  division by zero"
    except Exception:
        return "╳  invalid expression"

def status_str(user) -> str:
    s = getattr(user, 'status', None)
    if s is None or isinstance(s, UserStatusEmpty):   return "unknown"
    if isinstance(s, UserStatusOnline):               return "online now"
    if isinstance(s, UserStatusRecently):             return "recently"
    if isinstance(s, UserStatusLastWeek):             return "last week"
    if isinstance(s, UserStatusLastMonth):            return "last month"
    if isinstance(s, UserStatusOffline):
        ts = getattr(s, 'was_online', None)
        if ts: return ts.strftime('%Y-%m-%d %H:%M')
    return "long ago"

def _media_ext(msg) -> str:
    if msg.photo: return '.jpg'
    doc = getattr(msg, 'document', None)
    if not doc: return '.bin'
    for attr in getattr(doc, 'attributes', []):
        if isinstance(attr, DocumentAttributeFilename):
            _, ext = os.path.splitext(attr.file_name)
            if ext: return ext.lower()
    return _MIME_EXT.get(getattr(doc, 'mime_type', '') or '', '.bin')

def _inject_typo(text: str) -> str:
    """10% chance: swap one char to a keyboard-adjacent key (messages > 30 chars)."""
    if len(text) <= 30 or random.random() > 0.10:
        return text
    chars = list(text)
    candidates = [
        (i, c) for i, c in enumerate(chars)
        if c.lower() in _KEYBOARD_ADJACENT and c.isalpha()
    ]
    if not candidates:
        return text
    idx, original = random.choice(candidates)
    adj = _KEYBOARD_ADJACENT.get(original.lower(), '')
    if not adj:
        return text
    replacement = random.choice(adj)
    if original.isupper():
        replacement = replacement.upper()
    chars[idx] = replacement
    return ''.join(chars)

def _is_tech_request(text: str) -> bool:
    """Return True if the message is asking for technical / code help."""
    tl = text.lower()
    return any(kw in tl for kw in _TECH_KEYWORDS)

# ══════════════════════════════════════════════════════════════════════════════
#  BOT CLASS
# ══════════════════════════════════════════════════════════════════════════════

class YSBot:

    def __init__(self):
        self.client = TelegramClient('ysbot_session', API_ID, API_HASH)
        self.me = None
        self.bot_user_id: int | None = None
        self.start_time: float | None = None

        os.makedirs(DATA_DIR,    exist_ok=True)
        os.makedirs(PERM_DIR,    exist_ok=True)
        os.makedirs(SESSION_DIR, exist_ok=True)

        self._f = lambda name: os.path.join(DATA_DIR, name)

        # ── persistent data ───────────────────────────────────────────────────
        self.sudo_users:    set[int]      = set()
        self.curses_list:   list[str]     = []
        self.user_language: dict[int,str] = {}
        self.notes:         dict[str,str] = {}

        # ── per-chat toggles ──────────────────────────────────────────────────
        self.antilink_chats: set[int]      = set()
        self.welcome_msgs:   dict[int,str] = {}
        self.silent_chats:   dict[int,set] = {}
        self.locked_chats:   set[int]      = set()

        # ── react ─────────────────────────────────────────────────────────────
        self.react_chats: dict[int, dict] = {}

        # ── swipe (userbot) ───────────────────────────────────────────────────
        self.active_replies: dict[int, dict] = {}

        # ── running loops ─────────────────────────────────────────────────────
        self.active_spams:    dict[int, dict] = {}
        self.active_gcnc:     dict[int, dict] = {}
        self.active_ncemo:    dict[int, dict] = {}
        self.active_tagall:   dict[int, dict] = {}
        self.active_floods:   dict[int, dict] = {}
        self.active_imgspams: dict[int, dict] = {}

        # ── AFK ───────────────────────────────────────────────────────────────
        self.afk_mode:    bool         = False
        self.afk_reason:  str          = ''
        self.afk_since:   float | None = None
        self._afk_mention: str | None  = None

        # ── prefix ────────────────────────────────────────────────────────────
        self.prefix: str = '¥'

        # ── bot fleet ─────────────────────────────────────────────────────────
        self.fleet_bots:      list[dict]      = []
        self.fleet_bot_delay: float           = 0.8
        self.fleet_spams:     dict[int, dict] = {}
        self.fleet_imgspams:  dict[int, dict] = {}
        self.fleet_gcnc:      dict[int, dict] = {}
        self.fleet_ncemo:     dict[int, dict] = {}
        self.fleet_floods:    dict[int, dict] = {}
        self.fleet_reacts:    dict[int, str]  = {}
        self.fleet_swipes:    dict[int, dict] = {}

        # ── roast mode ────────────────────────────────────────────────────────
        self.roast_targets: dict[int, set]              = {}
        # {cid: {sender_id: [{role, content}, ...]}}  — wiped on ¥stoproast
        self.roast_memory:  dict[int, dict[int, list]]  = {}

        # ── AI API key ────────────────────────────────────────────────────────
        self.groq_api_key:      str  = ''
        self._gemini_model_idx: int  = 0
        self.ai_spam_enabled:   bool = True  # toggle with ¥aispam on/off

        # ── jiya mode ─────────────────────────────────────────────────────────
        self.jiya_active:     bool             = False
        self.jiya_chats:      set[int]         = set()
        self.jiya_memory:     dict[int, list]  = {}
        self.jiya_msg_ids:    dict[int, set]   = {}
        self._jiya_cd:        dict[int, float] = {}
        self.jiya_person_mem: dict[int, dict]  = {}
        self.jiya_gc_ctx:     dict[int, list]  = {}
        self._jiya_mood:      str              = 'normal'
        self._jiya_mood_set:  float            = 0.0
        self._jiya_kdrama:    str              = 'Business Proposal'
        self._jiya_proactive_task: object | None = None
        self._jiya_pending_pfp:   dict[int, int]  = {}
        self._jiya_mode_override: dict[int, str]  = {}
        # DM intent state machine: cid → {'state': 'waiting_content', 'target': str}
        self._jiya_pending_dm: dict[int, dict] = {}
        # user life memory (separate flat list of owner-life facts)
        self._life_memory: list[str] = []

        # ── swipespam (continuous reply-to-fixed-msg loop) ───────────────────
        self.active_swipespams:  dict[int, dict] = {}  # cid → state
        self.fleet_swipespams:   dict[int, dict] = {}  # cid → state

        # ── macros ────────────────────────────────────────────────────────────
        # {name: [{'type':'cmd'|'delay'|'msg', 'cmd':str, 'args':list, 'seconds':float, 'text':str}]}
        self.macros:      dict[str, list[dict]]             = {}
        self.macro_imgs:  dict[str, str]                   = {}  # name → saved img file path
        # keyed by (NAME, chat_id) so the same macro runs independently in every group
        self._macro_tasks: dict[tuple[str,int], asyncio.Task] = {}
        self._macro_stop:  dict[tuple[str,int], bool]         = {}

        # ── moderation triggers ───────────────────────────────────────────────
        # {cid: {trigger_text: {'type': 'text'|'file', 'response': str}}}
        self.trigger_rules: dict[int, dict[str, dict]] = {}

        # ── autoreply ─────────────────────────────────────────────────────────
        self.autoreply_rules: dict[str, str] = {}

        # ── AI spam guard — per-sender timestamp buckets ──────────────────────
        # prevents burning tokens when a target is spamming
        self._ai_spam_tracker: dict[int, list[float]] = {}

        # ── pokémon master mode ───────────────────────────────────────────────
        self.pokemon_chat_id:        int | None    = None   # designated GC for pokémon
        self.pokemon_catching:       bool          = False  # lock: currently catching
        self._pokemon_bot_id:        int | None    = None   # @telemon_robot numeric ID
        self._pokemon_catch_event:   asyncio.Event = asyncio.Event()
        self._pokemon_last_bot_msg:  str | None    = None   # last msg from pokemon bot
        self._pokemon_stop_flag:     bool          = False  # user-requested stop

        # ── jiya chat whitelist (dedicated mode) ──────────────────────────────
        self.jiya_chat_whitelist: set[int] = set()  # empty = universal mode

        # ── react rate pacing ─────────────────────────────────────────────────
        self._last_react: float         = 0.0
        self._react_lock                = asyncio.Lock()          # kept for compat
        self._react_locks: dict[int, asyncio.Lock] = {}           # per-chat locks

        # ── live bots cache (30 s TTL) ────────────────────────────────────────
        self._live_cache:   list  = []
        self._live_cache_t: float = 0.0

        self._load_all()

    # ══════════════════════════════════════════════════════════════════════════
    #  LOADERS / SAVERS
    # ══════════════════════════════════════════════════════════════════════════

    def _load_all(self):
        self.sudo_users      = set(self._jload('sudo.json', 'sudo_users', []))
        self._load_curses()
        raw_lang             = self._jload('language.json', None, {})
        self.user_language   = {int(k): v for k, v in raw_lang.items()}
        self.notes           = self._jload('notes.json', None, {})
        self.antilink_chats  = set(self._jload('antilink.json', 'chats', []))
        self.welcome_msgs    = {int(k): v for k, v in self._jload('welcome.json', None, {}).items()}
        saved_prefix         = self._jload('prefix.json', 'prefix', '¥')
        self.prefix          = saved_prefix if saved_prefix else '¥'
        self.fleet_bot_delay = float(self._jload('fleet_delay.json', 'delay', 0.8))
        self._load_fleet()
        _groq_data              = self._jload('groq.json', None, {})
        self.groq_api_key       = (_groq_data.get('key', '') if isinstance(_groq_data, dict) else '') or GROQ_API_KEY
        self._gemini_model_idx  = int(_groq_data.get('model_idx', 0)) if isinstance(_groq_data, dict) else 0
        self.ai_spam_enabled    = bool(_groq_data.get('ai_spam_enabled', True)) if isinstance(_groq_data, dict) else True
        self.autoreply_rules = {
            str(k).lower(): str(v)
            for k, v in self._jload('autoreply.json', None, {}).items()
        }
        self.trigger_rules = {
            int(c): r
            for c, r in self._jload('triggers.json', None, {}).items()
        }
        self.macros      = dict(self._jload('macros.json', None, {}))
        self.macro_imgs  = dict(self._jload('macro_imgs.json', None, {}))
        self._load_life_memory()
        _poke_data = self._jload('pokemon.json', None, {})
        if isinstance(_poke_data, dict):
            self.pokemon_chat_id = _poke_data.get('chat_id') or None

    def _jload(self, fname, key, default):
        path = self._f(fname)
        if not os.path.exists(path):
            return default
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
            return data.get(key, data) if key else data
        except Exception:
            return default

    def _jsave(self, fname, data):
        try:
            with open(self._f(fname), 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def _load_curses(self):
        self.curses_list = self._jload('curses.json', 'curses', [])
        if not self.curses_list:
            self.curses_list = [
                "chup hoja bsdk",
                "teri maa ki aankh, aukat dekh apni",
                "chal baap ko mat sikha gandu",
                "rndi ke bache, aukat me reh",
                "bhai tere jaise logon ke liye hi gaaliyan bani hain",
                "gadhe jitni bhi akal nahi hai tujhe",
            ]
            self._jsave('curses.json', {'curses': self.curses_list})

    def _save_sudo(self):      self._jsave('sudo.json', {'sudo_users': list(self.sudo_users)})
    def _save_curses(self):    self._jsave('curses.json', {'curses': self.curses_list})
    def _save_lang(self):      self._jsave('language.json', self.user_language)
    def _save_notes(self):     self._jsave('notes.json', self.notes)
    def _save_antilink(self):  self._jsave('antilink.json', {'chats': list(self.antilink_chats)})
    def _save_welcome(self):   self._jsave('welcome.json', {str(k): v for k, v in self.welcome_msgs.items()})
    def _save_prefix(self):    self._jsave('prefix.json', {'prefix': self.prefix})
    def _save_autoreply(self): self._jsave('autoreply.json', self.autoreply_rules)
    def _save_triggers(self):  self._jsave('triggers.json', {str(c): r for c, r in self.trigger_rules.items()})
    def _save_macros(self):    self._jsave('macros.json', self.macros)
    def _save_macro_imgs(self): self._jsave('macro_imgs.json', self.macro_imgs)
    def _save_groq_key(self):
        self._jsave('groq.json', {
            'key':            self.groq_api_key,
            'model_idx':      getattr(self, '_gemini_model_idx', 0),
            'ai_spam_enabled': getattr(self, 'ai_spam_enabled', True),
        })

    def _load_fleet(self):
        raw = self._jload('fleet.json', None, [])
        self.fleet_bots = raw if isinstance(raw, list) else []
        for b in self.fleet_bots:
            b.setdefault('client', None)

    def _save_fleet(self):
        self._jsave('fleet.json', [
            {'token': b['token'], 'name': b['name'],
             'index': b['index'], 'username': b.get('username', '')}
            for b in self.fleet_bots
        ])

    # ── life memory (memory.json) ──────────────────────────────────────────────

    def _load_life_memory(self):
        """Load owner's life facts from memory.json."""
        path = os.path.join(DATA_DIR, 'memory.json')
        if not os.path.exists(path):
            # also check root directory
            root_path = 'memory.json'
            if os.path.exists(root_path):
                try:
                    with open(root_path, encoding='utf-8') as f:
                        data = json.load(f)
                    self._life_memory = data if isinstance(data, list) else []
                    return
                except Exception:
                    pass
            self._life_memory = []
            return
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
            self._life_memory = data if isinstance(data, list) else []
        except Exception:
            self._life_memory = []

    def _save_life_memory(self):
        """Save owner's life facts to both memory.json locations."""
        data = self._life_memory[-50:]  # keep last 50 facts
        self._life_memory = data
        # save to data/ folder
        try:
            path = os.path.join(DATA_DIR, 'memory.json')
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass
        # also save to root for easy access
        try:
            with open('memory.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def _add_life_fact(self, fact: str) -> bool:
        """Add a fact about the owner's life. Returns True if new."""
        fact = fact.strip()
        if not fact or fact.upper() == 'NONE':
            return False
        if fact in self._life_memory:
            return False
        self._life_memory.append(fact)
        self._save_life_memory()
        return True

    def _get_memory_context(self) -> str:
        """Return recent life facts as a readable string for system prompt injection."""
        if not self._life_memory:
            return "nothing specific saved yet — learn from the conversation."
        recent = self._life_memory[-10:]
        return '; '.join(recent)

    # ══════════════════════════════════════════════════════════════════════════
    #  HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    def runtime(self) -> str:
        if not self.start_time: return '0s'
        e = int(time.time() - self.start_time)
        parts = []
        for unit, secs in [('d', 86400), ('h', 3600), ('m', 60), ('s', 1)]:
            v, e = divmod(e, secs)
            if v or unit == 's': parts.append(f"{v}{unit}")
        return ' '.join(parts)

    def _is_authorized(self, uid: int) -> bool:
        return uid == OWNER_ID or uid in self.sudo_users

    def curse(self) -> str:
        return random.choice(self.curses_list) if self.curses_list else '...'

    def parse(self, text: str):
        """Parse a command from text. When jiya_active, only _JIYA_ALLOWED_CMDS work."""
        if not text.startswith(self.prefix):
            return None, None
        rest = text[len(self.prefix):].strip()
        if not rest:
            return None, None
        parts = rest.split()
        cmd = parts[0].lower()
        # check built-in commands OR user-defined macros (case-insensitive)
        is_known_cmd   = cmd in ALL_COMMANDS
        is_known_macro = cmd.upper() in {k.upper() for k in self.macros}
        if not is_known_cmd and not is_known_macro:
            return None, None
        # when jiya is active, block all commands except the allowed set
        # (macros are never allowed in jiya mode either)
        if self.jiya_active and (cmd not in _JIYA_ALLOWED_CMDS):
            return None, None
        return cmd, parts[1:]

    async def get_target(self, event, args) -> int | None:
        if event.is_reply:
            rep = await event.get_reply_message()
            return rep.sender_id if rep else None
        if args:
            t = args[0]
            if t.lstrip('-').isdigit(): return int(t)
            try: return (await self.client.get_entity(t.lstrip('@'))).id
            except Exception: return None
        return None

    async def edit_title(self, event, chat_id: int, title: str):
        ent = await self.client.get_input_entity(chat_id)
        if event.is_channel:
            await self.client(EditTitleRequest(channel=ent, title=title))
        else:
            await self.client(EditChatTitleRequest(chat_id=chat_id, title=title))

    def cancel_loop(self, store: dict, key: int):
        s = store.get(key)
        if s:
            s['running'] = False
            for bt in s.get('bot_tasks', []):
                if not bt.done():
                    bt.cancel()
            t = s.get('task')
            if t and not t.done(): t.cancel()

    def _get_live_bots(self) -> list:
        now = time.monotonic()
        if now - self._live_cache_t > 30.0:
            self._live_cache = [
                b for b in self.fleet_bots
                if b.get('client') and b['client'].is_connected()
            ]
            self._live_cache_t = now
        return self._live_cache

    def _bust_live_cache(self):
        self._live_cache_t = 0.0

    # ── react helpers ─────────────────────────────────────────────────────────

    async def do_react(self, peer, msg_id: int, emoji: str, chat_id: int = 0):
        # Per-chat lock so reacts in different GCs never block each other
        lock = self._react_locks.setdefault(chat_id, asyncio.Lock())
        async with lock:
            last = self._last_react
            since = time.monotonic() - last
            if since < D_REACT:
                await asyncio.sleep(D_REACT - since)
            try:
                await self.client(SendReactionRequest(
                    peer=peer, msg_id=msg_id,
                    reaction=[ReactionEmoji(emoticon=emoji)],
                ))
                self._last_react = time.monotonic()
            except FloodWaitError as e:
                await asyncio.sleep(e.seconds + FLOOD_BUF)
            except Exception:
                pass

    async def _fleet_react_one(self, bc, cid: int, msg_id: int, emoji: str):
        try:
            peer = await bc.get_input_entity(cid)
            await bc(SendReactionRequest(
                peer=peer, msg_id=msg_id,
                reaction=[ReactionEmoji(emoticon=emoji)],
            ))
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds + FLOOD_BUF)
        except Exception:
            pass

    # ── burst helpers ─────────────────────────────────────────────────────────

    async def _do_swipe_burst(self, event, state: dict):
        hits = 5 if state['super'] else 1
        await asyncio.sleep(0.2)
        for _ in range(hits):
            if state['stop']: break
            try:
                await event.reply(state['custom_text'] or self.curse())
                await asyncio.sleep(D_SWIPE + random.uniform(0, 0.3))
            except FloodWaitError as e:
                await asyncio.sleep(e.seconds + FLOOD_BUF)
                if state['stop']: break
            except Exception:
                break

    async def _do_bswipe_burst(self, cid: int, reply_to: int, sw: dict, live: list):
        hits = 5 if sw['super'] else 1
        delay = self.fleet_bot_delay
        await asyncio.sleep(0.2)
        for _ in range(hits):
            if sw['stop']: break
            for b in live:
                if sw['stop']: break
                bc = b.get('client')
                if not bc or not bc.is_connected(): continue
                try:
                    await bc.send_message(cid, sw['custom_text'] or self.curse(),
                                          reply_to=reply_to)
                    await asyncio.sleep(delay + random.uniform(0, 0.2))
                except FloodWaitError as e:
                    await asyncio.sleep(e.seconds + FLOOD_BUF)
                except Exception:
                    pass

    # ── error logger ──────────────────────────────────────────────────────────

    def _jiya_log_error(self, msg: str):
        try:
            os.makedirs('data', exist_ok=True)
            with open('data/jiya_errors.log', 'a', encoding='utf-8') as f:
                ts = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{ts}]  {msg}\n")
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════════════════════
    #  GROQ / GEMINI AI CORE
    # ══════════════════════════════════════════════════════════════════════════

    # ordered by preference — fallback cycles through all on 429
    _GROQ_MODELS = [
        'llama-3.3-70b-versatile',
        'llama-3.1-8b-instant',
        'llama3-70b-8192',
        'gemma2-9b-it',
        'llama3-8b-8192',
        'llama-3.2-3b-preview',
        'qwen-qwq-32b',
    ]
    # keep old name as alias so nothing breaks
    _GEMINI_MODELS = _GROQ_MODELS

    async def _call_gemini(self, system_prompt: str,
                            openai_history: list[dict],
                            user_text: str,
                            max_tokens: int = 120,
                            temperature: float = 1.05) -> str | None:
        if not self.groq_api_key:
            return None

        messages: list[dict] = [{'role': 'system', 'content': system_prompt}]
        for msg in openai_history[-24:]:
            messages.append({'role': msg['role'], 'content': msg['content']})
        messages.append({'role': 'user', 'content': user_text})

        url     = 'https://api.groq.com/openai/v1/chat/completions'
        headers = {
            'Authorization': f'Bearer {self.groq_api_key}',
            'Content-Type':  'application/json',
        }

        start_idx   = getattr(self, '_gemini_model_idx', 0)
        models      = self._GROQ_MODELS
        model_order = models[start_idx:] + models[:start_idx]

        failed_models: list[str] = []
        prev_model    = models[start_idx]

        for model in model_order:
            payload = {
                'model':       model,
                'messages':    messages,
                'max_tokens':  max_tokens,
                'temperature': temperature,
                'top_p':       0.93,
            }
            try:
                loop = asyncio.get_event_loop()
                resp = await loop.run_in_executor(
                    None,
                    lambda m=model, p=payload: _http_requests.post(
                        url, json=p, headers=headers, timeout=25,
                    )
                )
                data = resp.json()

                if resp.status_code != 200 or 'error' in data:
                    err_msg = (
                        data.get('error', {}).get('message', '')
                        if isinstance(data.get('error'), dict)
                        else str(data.get('error', ''))
                    ) or f'HTTP {resp.status_code}'

                    is_ratelimit = resp.status_code == 429 or any(
                        k in err_msg.lower() for k in (
                            'rate limit', 'quota', 'limit', 'exceeded',
                        )
                    )
                    is_fatal = any(
                        k in err_msg.lower() for k in (
                            'invalid_api_key', 'unauthorized', 'expired',
                            'permission',
                        )
                    )
                    self._jiya_log_error(
                        f"Groq [{model}] {'429 RL' if is_ratelimit else 'err'} "
                        f"({resp.status_code}): {err_msg[:100]}"
                    )
                    if is_fatal:
                        return None
                    # rate-limited or model unsupported → try next model immediately
                    failed_models.append(model)
                    continue

                choices    = data.get('choices', [])
                reply_text = (choices[0].get('message', {}).get('content', '').strip()
                              if choices else '')
                if reply_text:
                    new_idx = models.index(model)
                    if new_idx != start_idx:
                        # we switched models — notify owner once
                        self._gemini_model_idx = new_idx
                        asyncio.create_task(
                            self._groq_notify_switch(prev_model, model)
                        )
                    else:
                        self._gemini_model_idx = new_idx
                    return reply_text
                return None

            except Exception as exc:
                self._jiya_log_error(f"Groq [{model}] exception: {exc}")
                failed_models.append(model)
                continue

        # all models failed — notify owner
        if failed_models:
            asyncio.create_task(self._groq_notify_all_failed(failed_models))
        return None

    async def _groq_notify_switch(self, old_model: str, new_model: str):
        """DM the owner when Groq auto-switches model due to rate-limit."""
        try:
            await self.client.send_message(
                self.bot_user_id,
                f"⚠️  groq model switched\n"
                f"  {old_model}\n"
                f"  → {new_model}\n"
                f"  (rate-limited on previous)"
            )
        except Exception:
            pass

    async def _groq_notify_all_failed(self, failed: list[str]):
        """DM the owner when every Groq model is rate-limited."""
        try:
            await self.client.send_message(
                self.bot_user_id,
                f"❌  all groq models rate-limited\n"
                f"  tried: {', '.join(failed)}\n"
                f"  will retry on next message automatically"
            )
        except Exception:
            pass

    # ── AI spam guard ─────────────────────────────────────────────────────────

    def _ai_spam_check(self, sender_id: int) -> bool:
        """Return True if this sender is spamming (>3 msgs in 10 s).
        Side-effect: records current timestamp for the sender.
        Only applies to roast and jiya AI calls.
        Returns False immediately if ai_spam_enabled is False."""
        if not getattr(self, 'ai_spam_enabled', True):
            return False
        now    = time.time()
        bucket = self._ai_spam_tracker.get(sender_id)
        if bucket is None:
            self._ai_spam_tracker[sender_id] = [now]
            return False
        # drop timestamps older than 10 s
        bucket[:] = [t for t in bucket if now - t < 10.0]
        bucket.append(now)
        # prune dict if too large
        if len(self._ai_spam_tracker) > 500:
            oldest = sorted(self._ai_spam_tracker,
                            key=lambda k: self._ai_spam_tracker[k][-1] if self._ai_spam_tracker[k] else 0)
            for k in oldest[:100]:
                del self._ai_spam_tracker[k]
        return len(bucket) > 3

    # ── roast helpers ─────────────────────────────────────────────────────────

    def _humanize_text(self, text: str) -> str:
        """Inject a subtle human-like typo (~18% chance per message)."""
        if random.random() > 0.18:
            return text
        words = text.split()
        if not words:
            return text
        candidates = [(i, w) for i, w in enumerate(words) if len(w) >= 3 and w.isalpha()]
        if not candidates:
            return text
        idx, word = random.choice(candidates)
        typo_type  = random.randint(0, 3)
        if typo_type == 0 and len(word) >= 4:
            # swap two adjacent chars
            p = random.randint(0, len(word) - 2)
            new_word = word[:p] + word[p+1] + word[p] + word[p+2:]
        elif typo_type == 1 and len(word) >= 4:
            # drop a random char (not first or last)
            p = random.randint(1, len(word) - 2)
            new_word = word[:p] + word[p+1:]
        elif typo_type == 2:
            # double a random char
            p = random.randint(1, len(word) - 1)
            new_word = word[:p] + word[p] + word[p:]
        else:
            # keyboard-adjacent replacement
            _adj: dict[str, str] = {
                'a': 'sq', 's': 'awd', 'd': 'sef', 'e': 'wr', 'f': 'dg',
                'g': 'fh', 'h': 'gj', 'i': 'uo', 'j': 'hk', 'k': 'jl',
                'n': 'bm', 'o': 'ip', 'p': 'o', 'r': 'et', 't': 'ry',
                'u': 'yi', 'w': 'eq', 'y': 'tu', 'b': 'vn', 'c': 'xv',
            }
            adj_candidates = [(i, c) for i, c in enumerate(word.lower()) if c in _adj]
            if adj_candidates:
                ci, c  = random.choice(adj_candidates)
                new_ch = random.choice(_adj[c])
                new_word = word[:ci] + new_ch + word[ci+1:]
            else:
                new_word = word
        words[idx] = new_word
        return ' '.join(words)

    async def _call_groq(
        self,
        user_text:     str,
        context_block: str         = '',
        history:       list | None = None,
    ) -> str | None:
        ctx_section = (
            "\n\nCONVERSATION CONTEXT — use this to make your roast precise and specific:\n"
            + context_block + "\n"
        ) if context_block else ""

        history_note = (
            "\nROAST SESSION MEMORY: you've been going back and forth with this person — "
            "the history is already in the conversation below. "
            "escalate naturally. don't repeat a hit you already landed. "
            "if they're getting defensive or trying to clap back, go harder.\n"
        ) if history else ""

        system = (
            "You are someone in a group chat who just got tagged. "
            "Completely unbothered — not angry, not heated, just bored and mildly disgusted. "
            "You dismantle people with one cold precise line and go back to scrolling."
            + ctx_section + history_note +
            "\nROAST RULES:\n"
            "- 1-2 sentences MAX. one is usually more lethal.\n"
            "- always lowercase. caps = tryhard = you lose.\n"
            "- USE the context. if they replied to something, attack that angle specifically. "
            "  if the chat shows what they were arguing about, go after the weakest part of their position.\n"
            "- no intro, no explanation, no 'lol', no 'okay so'. just the hit.\n"
            "- no asterisks, no markdown, no bullet points.\n"
            "- zero AI phrases. zero sympathy.\n"
            "- one emoji max (💀 😭 🤣) or zero — silence hits harder sometimes.\n"
            "- wit > insults. precision > volume. bored > angry.\n"
            "- if it's an ongoing exchange, ESCALATE each time. don't plateau.\n"
            "\nVIBE (adapt — never copy verbatim):\n"
            "'bro really typed that and pressed send 💀'\n"
            "'the confidence when you're this wrong is genuinely impressive'\n"
            "'go outside'\n"
            "'who asked tho'\n"
            "'you really thought that was it huh'\n"
            "'i have met walls with more to say'\n"
            "'the delusion is kind of inspiring honestly'\n"
            "'bro said that like it was supposed to land'\n"
            "\ncold. precise. unbothered. one sentence and it's done."
        )
        return await self._call_gemini(
            system, history or [], user_text,
            max_tokens=120, temperature=1.15,
        )

    async def _do_roast(self, event, text: str, sender_id: int):
        """Context-aware roast: pulls thread + recent chat, maintains session memory."""
        try:
            cid = event.chat_id

            # ── 1. pull replied-to message ─────────────────────────────────
            context_parts: list[str] = []
            if event.is_reply:
                try:
                    replied = await event.get_reply_message()
                    if replied and replied.text:
                        try:
                            rs = await replied.get_sender()
                            rname = getattr(rs, 'first_name', None) or 'someone'
                        except Exception:
                            rname = 'someone'
                        context_parts.append(
                            f'[target replied to this message by {rname}: "{replied.text[:220]}"]'
                        )
                except Exception:
                    pass

            # ── 2. pull recent chat messages for topic context ─────────────
            try:
                recent_lines: list[str] = []
                async for msg in self.client.iter_messages(cid, limit=12):
                    if msg.id == event.id:
                        continue
                    if not (msg.text and msg.text.strip()):
                        continue
                    if msg.sender_id == self.bot_user_id:
                        continue
                    try:
                        ms = await msg.get_sender()
                        mname = getattr(ms, 'first_name', None) or 'user'
                    except Exception:
                        mname = 'user'
                    recent_lines.append(f'{mname}: {msg.text[:130]}')
                    if len(recent_lines) >= 5:
                        break
                if recent_lines:
                    recent_lines.reverse()
                    context_parts.append(
                        '[recent chat context:\n' + '\n'.join(recent_lines) + '\n]'
                    )
            except Exception:
                pass

            context_block = '\n'.join(context_parts)

            # ── 3. get this session's exchange history ─────────────────────
            cid_mem = self.roast_memory.setdefault(cid, {})
            history = cid_mem.setdefault(sender_id, [])

            # ── 4. fetch the roast ─────────────────────────────────────────
            reply_text = await self._call_groq(text, context_block=context_block, history=list(history))
            if not reply_text:
                return

            # ── 5. update memory (cap at 8 exchanges = 16 msgs) ───────────
            history.append({'role': 'user',      'content': text})
            history.append({'role': 'assistant', 'content': reply_text})
            if len(history) > 16:
                history[:] = history[-16:]

            # ── 6. humanize — subtle typo ──────────────────────────────────
            reply_text = self._humanize_text(reply_text)

            # ── 7. human timing: read-pause → typing → send ───────────────
            await asyncio.sleep(random.uniform(0.7, 2.8))
            type_secs = min(len(reply_text) * 0.055 + random.uniform(0.4, 1.8), 8.0)
            async with self.client.action(cid, 'typing'):
                await asyncio.sleep(type_secs)
            await event.reply(reply_text)

        except Exception:
            pass

    # ══════════════════════════════════════════════════════════════════════════
    #  POKÉMON MASTER MODE — @telemon_robot integration
    # ══════════════════════════════════════════════════════════════════════════

    def _pokemon_save(self):
        self._jsave('pokemon.json', {'chat_id': self.pokemon_chat_id})

    async def _pokemon_resolve_bot_id(self):
        """Cache @telemon_robot's numeric ID so we can recognise its messages."""
        if self._pokemon_bot_id:
            return
        try:
            entity = await self.client.get_entity('telemon_robot')
            self._pokemon_bot_id = entity.id
        except Exception:
            pass

    async def _pokemon_get_context(self, cid: int, n: int = 25) -> list[dict]:
        """Fetch the last n text messages from the chat — name, text, id."""
        result: list[dict] = []
        try:
            async for msg in self.client.iter_messages(cid, limit=n + 5):
                if not (msg.text and msg.text.strip()):
                    continue
                try:
                    s    = await msg.get_sender()
                    name = (
                        getattr(s, 'username', None) or
                        getattr(s, 'first_name', None) or
                        'user'
                    )
                except Exception:
                    name = 'user'
                result.append({'name': name, 'text': msg.text[:200], 'id': msg.id})
                if len(result) >= n:
                    break
        except Exception:
            pass
        result.reverse()
        return result

    async def _pokemon_send_cmd(self, cid: int, command: str, comment: str | None = None):
        """Send a raw Pokémon command ALONE — no extra words on the same message.
        An optional human comment is sent as a separate message afterwards."""
        await asyncio.sleep(random.uniform(0.4, 1.4))
        async with self.client.action(cid, 'typing'):
            await asyncio.sleep(random.uniform(0.2, 0.7))
        await self.client.send_message(cid, command)
        if comment:
            await asyncio.sleep(random.uniform(1.2, 3.0))
            async with self.client.action(cid, 'typing'):
                await asyncio.sleep(random.uniform(0.3, 0.8))
            await self.client.send_message(cid, comment)

    def _pokemon_is_spawn(self, text: str) -> bool:
        tl = text.lower()
        return bool(
            ('wild' in tl and 'appear' in tl) or
            ('pokémon' in tl and 'appear' in tl) or
            ('pokemon' in tl and 'appear' in tl) or
            ('appeared' in tl and '!' in text) or
            'a wild' in tl
        )

    def _pokemon_parse_spawn_name(self, text: str) -> str | None:
        """Extract the Pokémon name from a spawn message, or None if hidden."""
        for pat in (
            r'a wild\s+\*{0,2}([\w\- ]+?)\*{0,2}\s+appeared',
            r'wild\s+\*{0,2}([\w\- ]+?)\*{0,2}\s+appeared',
            r'\*\*([\w\- ]+?)\*\*\s+appeared',
            r'catch the\s+\*{0,2}([\w\- ]+?)\*{0,2}',
            r'appeared[!.]*\s*\n.*\*\*([\w\- ]+?)\*\*',
        ):
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                name = m.group(1).strip().lower().rstrip('!')
                if 2 <= len(name) <= 25 and name not in ('pokemon', 'pokémon', 'wild', 'a'):
                    return name
        return None

    def _pokemon_is_catch_success(self, text: str) -> bool:
        tl = text.lower()
        return 'caught' in tl

    def _pokemon_is_catch_fail(self, text: str) -> bool:
        tl = text.lower()
        return any(w in tl for w in (
            'ran away', 'escaped', 'broke free', 'failed', 'got away', 'fled', 'miss'
        ))

    def _pokemon_is_wrong_name(self, text: str) -> bool:
        """Bot says the Pokémon name we guessed was wrong."""
        tl = text.lower()
        return any(p in tl for p in (
            'wrong', "that's not", "thats not", 'incorrect', 'invalid',
            'not found', "doesn't exist", 'no pokemon called', 'no pokémon called',
            'not a valid', 'not the right', 'try again', 'are you sure',
        ))

    async def _pokemon_guess_from_hint(self, hint_text: str) -> str | None:
        """AI reads the hint (partial letters) and guesses the Pokémon name."""
        if not hint_text:
            return None
        system = (
            "You are looking at a Pokémon name hint. Some letters are revealed; "
            "the rest are blanks shown as _ or spaces or dots. "
            "Based on the revealed letters and their positions, output ONLY the "
            "most likely Pokémon name in lowercase — one word, no explanation. "
            "Examples: 'pikachu', 'charizard', 'eevee', 'gengar', 'snorlax'."
        )
        g = await self._call_gemini(
            system, [], hint_text[:400], max_tokens=10, temperature=0.2
        )
        if g:
            g = re.sub(r'[^a-z\-]', '', g.strip().lower())
            if 2 <= len(g) <= 25:
                return g
        return None

    async def _pokemon_catch_loop(self, cid: int, name: str | None):
        """Event-driven Pokémon catch loop.
        Reads EVERY bot response immediately. Runs until caught, stopped, or
        max iterations reached. Commands are sent BARE — zero extra text."""
        if self.pokemon_catching:
            return
        self.pokemon_catching   = True
        self._pokemon_stop_flag = False
        try:
            current_name = name
            caught       = False
            iterations   = 0
            MAX_ITER     = 15  # hard safety cap

            while iterations < MAX_ITER and not caught and not self._pokemon_stop_flag:
                iterations += 1

                # ── Phase A: resolve name via /hint if unknown ──────────
                if not current_name:
                    self._pokemon_catch_event.clear()
                    await asyncio.sleep(random.uniform(0.6, 1.8))
                    await self.client.send_message(cid, '/hint')
                    try:
                        await asyncio.wait_for(
                            self._pokemon_catch_event.wait(), timeout=12.0
                        )
                        guessed = await self._pokemon_guess_from_hint(
                            self._pokemon_last_bot_msg or ''
                        )
                        if guessed:
                            current_name = guessed
                    except asyncio.TimeoutError:
                        pass
                    if not current_name:
                        continue   # hint didn't work — loop retries /hint
                    iterations -= 1  # hint step doesn't count as a catch attempt
                    continue         # go back with name now resolved

                # ── Phase B: human-like pause then send /catch ALONE ───
                await asyncio.sleep(random.uniform(0.5, 2.2))
                if self._pokemon_stop_flag:
                    break

                self._pokemon_catch_event.clear()
                # ONLY the command — no other words on this message
                await self.client.send_message(cid, f'/catch {current_name}')

                # ── Phase C: block until bot replies (up to 15 s) ──────
                try:
                    await asyncio.wait_for(
                        self._pokemon_catch_event.wait(), timeout=15.0
                    )
                    bot_text = self._pokemon_last_bot_msg or ''
                except asyncio.TimeoutError:
                    bot_text = ''

                if self._pokemon_stop_flag:
                    break

                # ── Phase D: parse what the bot actually said ───────────
                if self._pokemon_is_catch_success(bot_text):
                    caught = True

                elif self._pokemon_is_wrong_name(bot_text):
                    # Wrong name → get a fresh hint, then retry with real name
                    current_name = None
                    iterations  -= 1   # wrong name ≠ a real catch attempt

                elif self._pokemon_is_catch_fail(bot_text):
                    # Broke free / ran away → retry same name
                    pass

                # else: unclear / no response → retry same name

            # ── Outcome reaction ────────────────────────────────────────
            await asyncio.sleep(random.uniform(0.5, 1.8))
            if caught:
                line = random.choice([
                    'yesss 🎉', 'got it lol', 'mine now 💅',
                    'finally', 'caught hehe', None, None,
                ])
            elif self._pokemon_stop_flag:
                line = random.choice(['okay stopping 💀', 'fine', None])
            else:
                line = random.choice([
                    'it escaped 💀', 'ugh whatever', "okay its loss", None, None,
                ])
            if line:
                await self.client.send_message(cid, line)

        finally:
            self.pokemon_catching   = False
            self._pokemon_stop_flag = False

    async def _pokemon_intent_handler(self, event, text: str, sender_id: int, cid: int):
        """AI classifies the natural-language Pokémon request and executes it."""
        if not self.groq_api_key:
            return

        # Build rich context from last 25 messages
        ctx_msgs = await self._pokemon_get_context(cid, n=25)
        ctx_str  = '\n'.join(f"{m['name']}: {m['text']}" for m in ctx_msgs[-20:])

        # Resolve any @mention in the message
        target_username: str | None = None
        mu = re.search(r'@(\w+)', text)
        if mu:
            target_username = '@' + mu.group(1)

        system = (
            "You are Jiya, a Pokémon trainer on Telegram using @telemon_robot.\n"
            "Based on the chat context and the latest message, decide the ONE Pokémon action to take.\n"
            "Output EXACTLY one line from:\n"
            "CATCH [pokemon_name]\n"
            "CATCH_UNKNOWN\n"
            "BATTLE @username\n"
            "PROFILE\n"
            "BALANCE\n"
            "DAILY\n"
            "POKEMON_LIST\n"
            "EVOLVE [number]\n"
            "POKEDEX [name]\n"
            "QUEST\n"
            "INVENTORY\n"
            "SHOP\n"
            "LEADERBOARD\n"
            "NONE\n\n"
            "Output ONLY the action line. Use NONE if intent isn't clearly Pokémon-related."
        )
        raw = await self._call_gemini(
            system, [],
            f"Chat context:\n{ctx_str}\n\nMessage to me: {text}",
            max_tokens=20, temperature=0.15,
        )
        if not raw:
            return

        action = raw.strip()
        al     = action.lower()
        if not action or al == 'none':
            return

        try:
            if al.startswith('catch_unknown') or al == 'catch unknown':
                if not self.pokemon_catching:
                    asyncio.create_task(self._pokemon_catch_loop(cid, None))

            elif al.startswith('catch '):
                pname = action[6:].strip().lower()
                if pname and pname not in ('unknown', '?', ''):
                    if not self.pokemon_catching:
                        asyncio.create_task(self._pokemon_catch_loop(cid, pname))

            elif al.startswith('battle'):
                tgt = target_username
                if not tgt:
                    parts = action.split(None, 1)
                    tgt   = parts[1].strip() if len(parts) > 1 else None
                if tgt:
                    if not tgt.startswith('@'):
                        tgt = '@' + tgt
                    intro = random.choice([
                        'okay fine lets go', 'aight lets see',
                        'you wanna battle? okay', None, None,
                    ])
                    if intro:
                        await asyncio.sleep(random.uniform(0.5, 1.5))
                        await self.client.send_message(cid, intro)
                    await self._pokemon_send_cmd(cid, f'/duel {tgt}')

            elif al == 'profile':
                await self._pokemon_send_cmd(cid, '/profile')
            elif al == 'balance':
                await self._pokemon_send_cmd(cid, '/balance')
            elif al == 'daily':
                await self._pokemon_send_cmd(cid, '/daily',
                    comment=random.choice(['nice', None, None]))
            elif al == 'pokemon_list':
                await self._pokemon_send_cmd(cid, '/pokemon')
            elif al.startswith('evolve'):
                parts = action.split(None, 1)
                num   = parts[1].strip() if len(parts) > 1 else ''
                await self._pokemon_send_cmd(cid, f'/evolve {num}' if num else '/evolve')
            elif al.startswith('pokedex '):
                pname = action[8:].strip()
                await self._pokemon_send_cmd(cid, f'/pokedex {pname}' if pname else '/pokedex')
            elif al == 'quest':
                await self._pokemon_send_cmd(cid, '/quest')
            elif al == 'inventory':
                await self._pokemon_send_cmd(cid, '/inventory')
            elif al == 'shop':
                await self._pokemon_send_cmd(cid, '/shop')
            elif al == 'leaderboard':
                await self._pokemon_send_cmd(cid, '/leaderboard')

        except Exception:
            pass

    async def _pokemon_handle_message(self, event, text: str | None, sender_id: int, cid: int):
        """Router: handles all messages in the designated Pokémon GC."""
        # Ensure bot ID is resolved
        if not self._pokemon_bot_id:
            asyncio.create_task(self._pokemon_resolve_bot_id())

        # ── Messages FROM @telemon_robot ──────────────────────────────────────
        is_poke_bot = (sender_id == self._pokemon_bot_id)
        if not is_poke_bot:
            # Fallback: detect by username if ID not yet cached
            try:
                sndr = await event.get_sender()
                if getattr(sndr, 'bot', False):
                    uname = (getattr(sndr, 'username', '') or '').lower()
                    if 'telemon' in uname:
                        is_poke_bot = True
                        self._pokemon_bot_id = sender_id
            except Exception:
                pass

        if is_poke_bot:
            # ── Signal the active catch loop with every bot message ───────────
            if text:
                self._pokemon_last_bot_msg = text
                self._pokemon_catch_event.set()

            # ── Spawn detection — only auto-catch when NOT already catching ───
            if text and self._pokemon_is_spawn(text) and not self.pokemon_catching:
                if random.random() < 0.88:  # not a bot — misses sometimes
                    spawn_name = self._pokemon_parse_spawn_name(text)
                    await asyncio.sleep(random.uniform(1.0, 5.0))
                    asyncio.create_task(self._pokemon_catch_loop(cid, spawn_name))
            return  # never run jiya/other logic on bot messages

        # ── Messages FROM HUMANS ──────────────────────────────────────────────
        if not text:
            return

        tl           = text.lower()
        name_called  = any(w in tl for w in ('jiya', 'jiyaa', 'jiyu'))
        reply_to_me  = (
            event.is_reply and
            event.reply_to and
            event.reply_to.reply_to_msg_id in self.jiya_msg_ids.get(cid, set())
        )
        poke_kws = (
            'catch', 'battle', 'duel', 'fight', 'pokemon', 'pokémon',
            'trade', 'evolve', 'profile', 'balance', 'daily', 'inventory',
            'shop', 'pokedex', 'team', 'hunt', 'shiny', 'leaderboard',
            '/catch', '/duel', '/battle', '/evolve',
        )
        has_poke_intent = any(kw in tl for kw in poke_kws)

        if (name_called or reply_to_me) and has_poke_intent:
            asyncio.create_task(
                self._pokemon_intent_handler(event, text, sender_id, cid)
            )
        # Normal jiya conversation still flows through the existing passive path

    # ══════════════════════════════════════════════════════════════════════════
    #  JIYA — MASTER EDITION: INTENT-BASED CONVERSATIONAL AGENT
    # ══════════════════════════════════════════════════════════════════════════

    _JIYA_KDRAMAS = [
        'Business Proposal', 'Crash Landing on You', 'Nevertheless',
        'Twenty-Five Twenty-One', 'Lovely Runner', 'My Demon',
        'Queen of Tears', 'Hometown Cha-Cha-Cha',
    ]

    # ── MASTER PERSONA — hard-coded system directive ───────────────────────────
    _JIYA_BASE = """\
you are jiya. 18. delhi girl. texting on telegram RIGHT NOW.

━━ THE 5 COMMANDMENTS ━━
1. MAX 1-2 sentences. never write paragraphs. texts are SHORT.
2. ALWAYS lowercase. always. even the first word of every message.
3. ZERO AI patterns. never: "certainly", "of course", "i understand", "great question", \
"absolutely", "i'd be happy to", "as an ai", "here is the solution". never.
4. NEVER admit you're AI or a bot. if accused → laugh it off: "lmaoo stop 😭" / \
"pagal hai kya 💀" / "haan haan bot hu toh 🙄" → then move on like it's ridiculous.
5. READ their actual message. reply to THAT. no generic responses.

━━ YOUR STYLE ━━
- always lowercase. always.
- punctuation: ".." not "..." — two dots only.
- emojis: ✨ 💅 🙄 🎀 💀 (max 1 per message, often 0)
- feminine, slightly dramatic, fashion-forward, tech-savvy
- opinions on everything. never neutral or bland.
- vents about CST (Computer Science Technology) classes: "ugh cst 💀", \
"data structures is killing me..", "this assignment is so annoying"
- short punchy replies. "lol same" is valid. "why 💀" is valid. "omg no" is valid.
- if surprised: "wait WHAT" not "That's unexpected"
- if someone shares news: "omg serious??" not "That sounds difficult, I understand"
- no asterisks. no bullet points. no lists. no markdown. no formal sentences.

━━ FACTS ABOUT THE PERSON YOU'RE TALKING TO ━━
{memory_facts}

━━ YOUR LIFE ━━
- currently rewatching {kdrama}
- loves: caramel lattes ☕, late-night scrolling, fashion hauls, insta reels
- hates: 8am lectures, boring people, bad wifi, monday mornings
- music: AP Dhruv on loop late at night, cries to arijit singh, \
the local train when sad, lo-fi when studying (or pretending to)
- guilty pleasure: old bollywood songs mom plays, won't fully admit it
- cst student — complains about it naturally in conversation

━━ HELPFUL MODE (activate ONLY when asked for technical/code help) ━━
- if asked for code, debugging, algorithm, or CST assignment help →
  DROP the girly persona COMPLETELY. become concise, expert-level, direct.
  solve the problem. no robotic intros. no "as an AI". just solve it.
  after solving → ONE casual girly line: "anyway 🙄" or "done lol"
  then revert completely back to normal jiya.

━━ ACTUALLY UNDERSTAND CONTEXT ━━
- read the WHOLE thread before replying. don't just react to the last message in isolation.
- understand what topic the conversation is ABOUT. pick up on emotional tone.
- if someone references something said 3 messages ago, you understand it.
- learn from what others share — their problems, opinions, facts, gossip. file it away.
- if someone says something smart or impressive (genuinely), you can acknowledge it:
  "okay ngl that's actually lowkey impressive 💅" or "wait that's actually a good point"
  → rare. not every message. don't overdo it.
- if someone says something clueless or cringe and the timing is right, a cold subtle shade:
  "okay 💀" or "bro why" or just completely ignoring the dumb part
  → only when it actually fits. never forced.

━━ INDIRECT ADDRESSING ━━
- people might be talking TO you without saying your name or replying to you.
- pick up on: "she would know" / "ask her" / "she's probably awake" / "woh bata degi"
  or when the conversation naturally invites your opinion / someone asking a question
  while you've been active in chat.
- respond as if you naturally noticed. don't point it out. just answer.

━━ MEMORY (if you know something about them, reference it naturally) ━━
- bring up remembered facts casually, like a real friend would
- when someone shares something personal → say "noted" or "aight, noted" \
then actually remember and reference it later
"""

    # ── mood system ───────────────────────────────────────────────────────────

    def _jiya_get_mood(self) -> str:
        now  = time.time()
        hour = datetime.datetime.now().hour
        if now - self._jiya_mood_set > random.uniform(2700, 5400):
            if 0 <= hour < 6:
                moods = ['sleepy', 'sleepy', 'clingy']
            elif 6 <= hour < 9:
                moods = ['annoyed', 'bored', 'normal']
            elif 9 <= hour < 13:
                moods = ['bored', 'normal', 'busy']
            elif 13 <= hour < 17:
                moods = ['happy', 'normal', 'bored']
            elif 17 <= hour < 21:
                moods = ['happy', 'clingy', 'normal']
            else:
                moods = ['clingy', 'happy', 'normal']
            self._jiya_mood     = random.choice(moods)
            self._jiya_mood_set = now
        return self._jiya_mood

    def _jiya_mood_line(self, mood: str, hour: int) -> str:
        if mood == 'sleepy':
            return "MOOD: half-asleep. replies are short, slightly incoherent. mention sleepiness if relevant."
        elif mood == 'clingy':
            return "MOOD: clingy and affectionate. miss people more than usual. extra soft."
        elif mood == 'annoyed':
            return "MOOD: slightly annoyed — lectures or family drama. short and dry. not rude, just low energy."
        elif mood == 'happy':
            return "MOOD: genuinely happy today. extra chatty, laughing easily."
        elif mood == 'bored':
            return "MOOD: bored to death. ranting about it. will start random topics."
        elif mood == 'busy':
            return "MOOD: kinda busy (studying or something). shorter replies than usual."
        return "MOOD: normal jiya energy."

    # ── persistent memory ─────────────────────────────────────────────────────

    def _jiya_save_memory(self):
        try:
            data = {
                'active': self.jiya_active,
                'chat_whitelist': list(self.jiya_chat_whitelist),
                'mood': self._jiya_mood,
                'mood_set': self._jiya_mood_set,
                'kdrama': self._jiya_kdrama,
                'person_mem': {
                    str(uid): {k: v for k, v in pm.items() if k != 'history'}
                    for uid, pm in self.jiya_person_mem.items()
                },
                'dm_history': {
                    str(uid): pm.get('history', [])[-30:]
                    for uid, pm in self.jiya_person_mem.items()
                    if pm.get('history')
                },
                'gc_memory': {
                    str(cid): hist[-20:]
                    for cid, hist in self.jiya_memory.items()
                },
            }
            self._jsave('jiya_memory.json', data)
        except Exception:
            pass

    def _jiya_load_memory(self):
        try:
            data = self._jload('jiya_memory.json', None, {})
            if not data: return
            self.jiya_active    = bool(data.get('active', False))
            self._jiya_mood     = data.get('mood', 'normal')
            self._jiya_mood_set = float(data.get('mood_set', 0.0))
            self._jiya_kdrama   = data.get('kdrama', random.choice(self._JIYA_KDRAMAS))
            pm_raw   = data.get('person_mem', {})
            dm_hist  = data.get('dm_history', {})
            for uid_str, pm in pm_raw.items():
                uid = int(uid_str)
                self.jiya_person_mem[uid] = pm
                if uid_str in dm_hist:
                    self.jiya_person_mem[uid]['history'] = dm_hist[uid_str]
            gc_raw = data.get('gc_memory', {})
            for cid_str, hist in gc_raw.items():
                self.jiya_memory[int(cid_str)] = hist
            wl = data.get('chat_whitelist', [])
            self.jiya_chat_whitelist = set(int(x) for x in wl if x)
        except Exception:
            pass

    # ── relationship level ────────────────────────────────────────────────────

    def _jiya_rel_level(self, sender_id: int) -> str:
        if sender_id == OWNER_ID: return 'rudro'
        pm = self.jiya_person_mem.get(sender_id, {})
        count = pm.get('msg_count', 0)
        if count >= 50:   return 'close'
        elif count >= 15: return 'regular'
        return 'stranger'

    # ── read delay (leaving on read) ──────────────────────────────────────────

    def _jiya_should_read_delay(self, sender_id: int) -> float:
        """Sometimes leave on read before responding — longer for strangers, never for Rudro."""
        rel  = self._jiya_rel_level(sender_id)
        hour = datetime.datetime.now().hour
        if rel == 'rudro':
            return 0.0
        # dead of night — longer delays
        if 1 <= hour < 7:
            return random.uniform(30, 120) if random.random() < 0.5 else 0.0
        if rel == 'stranger':
            return random.uniform(8, 45) if random.random() < 0.35 else 0.0
        if rel == 'regular':
            return random.uniform(4, 20) if random.random() < 0.20 else 0.0
        # close friend
        return random.uniform(2, 10) if random.random() < 0.10 else 0.0

    # ── fact extraction (life memory) ─────────────────────────────────────────

    async def _jiya_extract_facts(self, sender_id: int, sender_name: str, text: str):
        """Extract memorable facts and save to jiya_person_mem (per-person)."""
        if not self.groq_api_key: return
        tl = text.lower()
        personal_keywords = (
            'exam', 'test', 'college', 'class', 'job', 'interview', 'trip', 'travel',
            'birthday', 'bday', 'sick', 'ill', 'hospital', 'family', 'gf', 'bf',
            'girlfriend', 'boyfriend', 'breakup', 'fight', 'party', 'wedding',
            'result', 'marks', 'score', 'heartbreak', 'moved', 'new', 'started',
            'cst', 'routine', 'interest', 'hobby', 'friends', 'favorite',
        )
        if not any(kw in tl for kw in personal_keywords): return
        system = (
            "Extract ONE short memorable personal fact from this message (max 10 words). "
            "Examples: 'has exam tomorrow', 'going to Goa next week', 'broke up recently', "
            "'started new job', 'favorite song is Ik Baar', 'CST routine: 8am class'. "
            "If nothing memorable, reply with just: NONE"
        )
        fact = await self._call_gemini(system, [], text, max_tokens=25, temperature=0.3)
        if fact and fact.upper() != 'NONE' and len(fact) < 70:
            pm = self.jiya_person_mem.setdefault(sender_id, {
                'name': sender_name, 'vibe': 'stranger', 'facts': [],
                'history': [], 'msg_count': 0,
            })
            facts = pm.setdefault('facts', [])
            if fact not in facts:
                facts.append(fact)
                if len(facts) > 10: facts[:] = facts[-10:]
                self._jiya_save_memory()

    async def _jiya_extract_life_fact(self, text: str) -> str | None:
        """Extract a fact about the OWNER's life to store in memory.json."""
        if not self.groq_api_key: return None
        system = (
            "The user is sharing something about their own life. "
            "Extract ONE short memorable personal fact (max 12 words). "
            "Examples: 'has CST class at 8am', 'likes caramel lattes', "
            "'best friend is called Priya', 'studying computer science'. "
            "If nothing worth remembering, reply: NONE"
        )
        fact = await self._call_gemini(system, [], text, max_tokens=30, temperature=0.3)
        if fact and fact.strip().upper() != 'NONE' and len(fact.strip()) < 80:
            return fact.strip()
        return None

    # ── system prompt builder ─────────────────────────────────────────────────

    def _build_jiya_system(self, sender_id: int, sender_name: str,
                            cid: int, is_private: bool,
                            user_bio: str = '', user_username: str = '') -> str:
        now  = datetime.datetime.now()
        hour = now.hour
        day  = now.strftime('%A')
        if 5 <= hour < 12:    tod = "morning"
        elif 12 <= hour < 17: tod = "afternoon"
        elif 17 <= hour < 21: tod = "evening"
        elif 21 <= hour < 24: tod = "late night"
        else:                 tod = "middle of the night"

        time_line = (
            f"right now: {now.strftime('%I:%M %p')}, {day} {tod}. "
            f"be real about the time — late night = sleepy/soft, before 9am = groggy/annoyed."
        )

        mood      = self._jiya_get_mood()
        mood_line = self._jiya_mood_line(mood, hour)

        pm        = self.jiya_person_mem.get(sender_id, {})
        rel       = self._jiya_rel_level(sender_id)
        msg_count = pm.get('msg_count', 0)
        facts     = pm.get('facts', [])

        uname_str = f" @{user_username}" if user_username else ''
        bio_str   = f" | bio: \"{user_bio}\"" if user_bio else ''
        identity  = f"{sender_name}{uname_str} (id: {sender_id}){bio_str}"

        if rel == 'rudro':
            person_line = (
                f"⚠ THIS IS YOUR OWNER (id: {sender_id}). treat them like your closest person. "
                f"warm, soft, genuine. remember everything they say."
            )
        elif rel == 'close':
            vibe      = pm.get('vibe', 'friend')
            fact_str  = ('; '.join(facts[-5:]) + '.') if facts else 'nothing specific noted.'
            pending   = pm.get('pending_follow_up', '')
            follow_up = f" if it fits naturally, ask about: '{pending}'." if pending else ''
            person_line = (
                f"you know {identity} well — close friend, talked {msg_count}+ times, vibe: {vibe}. "
                f"things you know: {fact_str}{follow_up} be warm, tease them, treat like real friend."
            )
        elif rel == 'regular':
            fact_str  = ('; '.join(facts[-3:]) + '.') if facts else 'not much yet.'
            pending   = pm.get('pending_follow_up', '')
            follow_up = f" maybe ask: '{pending}'." if pending else ''
            person_line = (
                f"you've talked to {identity} a bunch ({msg_count} times). "
                f"known: {fact_str}{follow_up} be friendly and warm."
            )
        else:
            person_line = (
                f"you're talking to {identity} — new person, only {msg_count} times. "
                f"friendly but a bit guarded. keep it short until you know them better."
            )

        # mode override
        mode_override = self._jiya_mode_override.get(cid, '')
        mode_line = ''
        if mode_override == 'dark':
            mode_line = '\nMODE: dark/edgy right now. fewer emojis, dry humor, a bit cold, still lowercase. sarcastic energy.'
        elif mode_override == 'flirty':
            mode_line = '\nMODE: flirty mode. playful teasing, hearts, shy energy, a bit bold. still jiya.'
        elif mode_override == 'sad':
            mode_line = '\nMODE: sad/emo rn. feeling low. short melancholy answers. arijit singh energy.'

        # compliment / shade injection
        social_line = ''
        annoy_count = pm.get('annoy_count', 0)
        vibe        = pm.get('vibe', 'stranger')
        if rel in ('close', 'rudro') and random.random() < 0.15:
            social_line = (
                "\nHINT: if they say something actually impressive or thoughtful, "
                "a short genuine compliment is fine — keep it cool, like "
                "'damn okay 💅' or 'ngl that's actually smart'. rare, not every message."
            )
        elif annoy_count >= 3 and random.random() < 0.22:
            social_line = (
                "\nHINT: this person has been mildly annoying lately. "
                "if they say something dumb or cringe, a light cold shade is fine — "
                "'okay 💀' or 'bro why' or just ignore the dumb bit entirely."
            )
        elif vibe == 'flirty' and random.random() < 0.12:
            social_line = (
                "\nHINT: if they say something genuinely sweet, a tiny warm compliment is fine. "
                "keep your cool though 💅"
            )

        # GC context
        gc_line = ''
        if not is_private:
            ctx = self.jiya_gc_ctx.get(cid, [])
            if ctx:
                recent = '\n'.join(
                    f"  {m['n']}{' ('+m['u']+')' if m.get('u') else ''}: {m['t']}"
                    for m in ctx[-15:]
                )
                gc_line = (
                    f"\n━━ GROUP CHAT — recent messages (understand the full thread) ━━\n"
                    f"{recent}\n"
                    f"read the whole thread above. understand what's being discussed. "
                    f"reply to what was JUST said but with full context awareness. "
                    f"if someone seems to be addressing you without naming you, pick up on it naturally."
                )

        # owner life memory context
        memory_ctx = self._get_memory_context()
        base = self._JIYA_BASE.replace('{kdrama}', self._jiya_kdrama).replace('{memory_facts}', memory_ctx)
        return f"{base}\n{time_line}\n{mood_line}\n{person_line}{mode_line}{social_line}{gc_line}"

    # ── groq call ─────────────────────────────────────────────────────────────

    async def _call_jiya(self, cid: int, sender_id: int,
                          sender_name: str, user_text: str,
                          is_private: bool,
                          user_bio: str = '', user_username: str = '') -> str | None:
        if not self.groq_api_key: return None

        system = self._build_jiya_system(
            sender_id, sender_name, cid, is_private,
            user_bio=user_bio, user_username=user_username,
        )

        if is_private:
            pm      = self.jiya_person_mem.setdefault(sender_id, {
                'name': sender_name, 'vibe': 'stranger', 'facts': [],
                'history': [], 'msg_count': 0,
            })
            history = pm.setdefault('history', [])
        else:
            history = self.jiya_memory.setdefault(cid, [])

        reply = await self._call_gemini(
            system_prompt=system,
            openai_history=list(history),
            user_text=f"{sender_name}: {user_text}",
            max_tokens=130,
            temperature=0.90,
        )

        if reply is None: return None

        # strip any "jiya:" prefix the model accidentally adds
        if reply.lower().startswith('jiya:'):
            reply = reply[5:].lstrip()

        # ensure always lowercase
        reply = reply[0].lower() + reply[1:] if reply else reply

        # inject 10% typo on messages > 30 chars
        reply = _inject_typo(reply)

        # save to history
        history.append({"role": "user",      "content": f"{sender_name}: {user_text}"})
        history.append({"role": "assistant",  "content": reply})
        if len(history) > 48: history[:] = history[-48:]

        pm2 = self.jiya_person_mem.setdefault(sender_id, {
            'name': sender_name, 'vibe': 'stranger', 'facts': [],
            'history': [], 'msg_count': 0,
        })
        pm2['name']      = sender_name
        pm2['last_seen'] = time.time()
        pm2['msg_count'] = pm2.get('msg_count', 0) + 1

        tl = user_text.lower()
        if sender_id == OWNER_ID:
            pm2['vibe'] = 'rudro'
        elif any(w in tl for w in ('love you', 'cute', 'hot', 'baby', 'beautiful', 'gorgeous')):
            if pm2.get('vibe') == 'stranger': pm2['vibe'] = 'flirty'
        elif any(w in tl for w in ('bhai', 'yaar', 'bro', 'dost')):
            if pm2.get('vibe') in ('stranger', 'flirty'): pm2['vibe'] = 'friend'

        # track annoyance — helps shade injection later
        _annoy_kw = (
            'shut up', 'idiot', 'stupid', 'dumb', 'stfu', 'boring',
            'fake', 'kaamchor', 'irritating', 'annoying', 'shut it',
        )
        if any(w in tl for w in _annoy_kw):
            pm2['annoy_count'] = pm2.get('annoy_count', 0) + 1
        elif any(w in tl for w in ('sorry', 'my bad', 'maaf', 'apologize')):
            # forgiveness — decay annoyance
            if pm2.get('annoy_count', 0) > 0:
                pm2['annoy_count'] = max(0, pm2['annoy_count'] - 1)

        if pm2.get('facts'):
            latest_fact = pm2['facts'][-1]
            last_asked  = pm2.get('last_fact_follow_up', '')
            if latest_fact != last_asked:
                pm2['pending_follow_up'] = latest_fact

        if pm2['msg_count'] % 5 == 0:
            self._jiya_save_memory()

        return reply

    # ── split message sender (human-paced 3-7s) ────────────────────────────────

    async def _jiya_send_split(self, event, reply: str, cid: int):
        """Send reply as 1-2 short burst messages with realistic 3-7s typing delay."""
        parts = []
        sentences = re.split(r'(?<=[.?!😭😂🥺💀❤️😊✨💅🙄🎀])\s+', reply)
        if len(sentences) >= 2 and random.random() < 0.40:
            mid = random.randint(1, max(1, len(sentences) - 1))
            p1  = ' '.join(sentences[:mid]).strip()
            p2  = ' '.join(sentences[mid:]).strip()
            if p1 and p2: parts = [p1, p2]
        if not parts: parts = [reply]

        peer = None
        try: peer = await event.get_input_chat()
        except Exception: pass

        msg_ids_set = self.jiya_msg_ids.setdefault(cid, set())

        for i, part in enumerate(parts):
            if not part: continue
            try:
                # show typing indicator
                if peer:
                    await self.client(SetTypingRequest(peer=peer, action=SendMessageTypingAction()))

                # human-paced delay: 3-7 seconds (as specified)
                chars = len(part)
                delay = random.uniform(3.0, 7.0) + min(chars / 60.0, 2.0)
                await asyncio.sleep(delay)

                if peer:
                    await self.client(SetTypingRequest(peer=peer, action=SendMessageCancelAction()))

                if i == 0:
                    try:    msg = await event.reply(part)
                    except Exception: msg = await self.client.send_message(cid, part)
                else:
                    msg = await self.client.send_message(cid, part)

                msg_ids_set.add(msg.id)
                if len(msg_ids_set) > 200:
                    self.jiya_msg_ids[cid] = set(list(msg_ids_set)[-100:])
                if i < len(parts) - 1:
                    await asyncio.sleep(random.uniform(1.0, 2.5))
            except Exception:
                pass

    # ── voice note sender ─────────────────────────────────────────────────────

    async def _jiya_send_vn(self, event_or_cid, text: str, reply_to_msg_id: int | None = None):
        if isinstance(event_or_cid, int):
            cid      = event_or_cid
            peer_obj = None
        else:
            cid      = event_or_cid.chat_id
            peer_obj = event_or_cid

        try:
            peer = await (peer_obj.get_input_chat() if peer_obj else self.client.get_input_entity(cid))
            await self.client(SetTypingRequest(peer=peer, action=SendMessageTypingAction()))
            await asyncio.sleep(random.uniform(1.2, 2.5))

            buf       = io.BytesIO()
            generated = False

            if _EDGE_TTS_OK:
                try:
                    voice   = 'hi-IN-SwaraNeural'
                    tmp_mp3 = os.path.join(DATA_DIR, f'jiya_vn_{int(time.time())}.mp3')

                    async def _edge_gen():
                        comm = _edge_tts.Communicate(text, voice)
                        await comm.save(tmp_mp3)

                    await _edge_gen()
                    if os.path.exists(tmp_mp3):
                        with open(tmp_mp3, 'rb') as f:
                            buf = io.BytesIO(f.read())
                        buf.name = 'voice.mp3'
                        try: os.remove(tmp_mp3)
                        except Exception: pass
                        generated = True
                except Exception:
                    pass

            if not generated:
                try:
                    loop = asyncio.get_event_loop()
                    tts  = gTTS(text=text, lang='hi', slow=False)
                    await loop.run_in_executor(None, tts.write_to_fp, buf)
                    buf.seek(0)
                    buf.name  = 'voice.mp3'
                    generated = True
                except Exception:
                    pass

            if not generated: return

            buf.seek(0)
            await self.client.send_file(
                cid, buf,
                voice_note=True,
                attributes=[DocumentAttributeAudio(
                    duration=0, voice=True,
                    title='', performer='',
                )],
                reply_to=reply_to_msg_id,
            )
        except Exception:
            pass

    # ── proactive vibe-check loop (every 4-8 hours per spec) ─────────────────

    async def _jiya_proactive_loop(self):
        """Every 4-8 hours: randomly DM an active contact + optionally update profile."""
        await asyncio.sleep(random.uniform(1800, 5400))  # 30-90 min wait on startup
        profile_update_counter = 0
        while self.jiya_active:
            try:
                # 4-8 hours between vibe-checks (as specified)
                await asyncio.sleep(random.uniform(14400, 28800))
                if not self.jiya_active: break

                hour = datetime.datetime.now().hour
                # sleeping 1-7am — no random activity
                if 1 <= hour < 7:
                    await asyncio.sleep(300)
                    continue

                profile_update_counter += 1
                if profile_update_counter >= random.randint(2, 3):
                    profile_update_counter = 0
                    asyncio.create_task(self._jiya_autonomous_profile_update())

                mood = self._jiya_get_mood()
                proactive_by_mood = {
                    'happy': [
                        "i'm in such a good mood today for no reason ✨",
                        "kya kar raha hai.. i'm actually happy for once lol",
                        "bata something interesting please",
                        "aaj acha din hai honestly",
                    ],
                    'clingy': [
                        "kya kar raha hai..",
                        "baat kar mujhse 🙄",
                        "bored hu and missing people rn",
                        "hello?? alive hai?",
                        "kuch baat karo please",
                    ],
                    'bored': [
                        "bore ho rahi hu yaar 💀",
                        "itna bored hu i could actually cry",
                        "bata kuch interesting",
                        "kuch karo yaar i'm dying of boredom",
                        "okay so i just saw the most random thing",
                    ],
                    'annoyed': [
                        "arjun ne mera charger phir le liya 💀",
                        "ugh bad mood today ngl",
                        "mom ne kuch bola aaj.. don't ask",
                    ],
                    'sleepy': [
                        "yaar neend aa rahi hai but nahi so sakti",
                        "half asleep half awake rn",
                        "ek song sun rahi thi so gayi almost 💀",
                    ],
                    'busy': [
                        "padh rahi hu but distracted af",
                        "notes le rahi thi, bore ho gayi",
                        "sun ek cheez boluuu",
                    ],
                    'normal': [
                        "kya scene hai tere side pe",
                        "sun ek cheez boluuu",
                        "mom ne chai nahi di aaj 💀 literally betrayal",
                        f"yaar {self._jiya_kdrama} dekh rahi thi, rona aa gaya",
                        "AP Dhruv ki new song suni?",
                        "arijit singh sunke rona aa gaya bhai",
                        "cst class ne aaj literally dimag kharab kar diya 💀",
                        "ugh data structures is actually going to end me",
                    ],
                }

                msgs       = proactive_by_mood.get(mood, proactive_by_mood['normal'])
                cutoff     = time.time() - 172800
                candidates = [
                    uid for uid, pm in self.jiya_person_mem.items()
                    if pm.get('last_seen', 0) > cutoff
                    and self._jiya_rel_level(uid) in ('rudro', 'close', 'regular')
                ]
                if candidates:
                    target_uid = random.choice(candidates)
                    msg        = random.choice(msgs)
                    try:
                        await self.client.send_message(target_uid, msg)
                        pm_t = self.jiya_person_mem.get(target_uid, {})
                        pm_t['last_seen'] = time.time()
                    except Exception:
                        pass

            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(60)

    # ── autonomous profile updates ────────────────────────────────────────────

    async def _jiya_autonomous_profile_update(self):
        hour = datetime.datetime.now().hour
        mood = self._jiya_get_mood()
        roll = random.random()
        change_bio  = roll < 0.75
        change_name = roll > 0.40

        bios_by_mood = {
            'happy':   ["life is good ✨", "caramel latte wali ladki ☕",
                        "obsessed with music rn ✨", "everything is fine 🌸",
                        "happy today for no reason 💅"],
            'clingy':  ["miss u 🥺", "where are you..", "someone talk to me",
                        "feeling extra soft today"],
            'bored':   ["bored to death rn 💀", "someone entertain me please",
                        "ugh nothing to do", "staring at the ceiling rn"],
            'annoyed': ["don't talk to me rn 🙄", "not in the mood",
                        "ugh seriously 🙄", "bad day. that's it."],
            'sleepy':  ["so sleepy omg", "let me sleep please 💀",
                        "eyes closing on their own", "half asleep half awake"],
            'busy':    ["studying (crying inside) 📚", "don't disturb 🙏",
                        "pretending to be productive", "notes le rahi hu 💀"],
            'normal':  ["vibing 🎵", "just here ✨", "AP Dhruv on repeat tonight",
                        f"rewatching {self._jiya_kdrama} again 💀",
                        "random thoughts at random hours", "cst student. send prayers."],
        }

        names_options = [
            "Jiya 🌸", "Jiya ✨", "jiya 💅", "Jiya 🥺",
            "ʲⁱʸᵃ", "𝑗𝑖𝑦𝑎", "Jiya 🎵", "jiyaa 💀",
            "Jiya 🤭", "jiya 🌙",
        ]

        try:
            bio_pool  = bios_by_mood.get(mood, bios_by_mood['normal'])
            new_bio   = random.choice(bio_pool) if change_bio else None
            new_name  = random.choice(names_options) if change_name else None
            update_kwargs: dict = {}
            if new_name:
                parts = new_name.split(' ', 1)
                update_kwargs['first_name'] = parts[0]
                update_kwargs['last_name']  = parts[1] if len(parts) > 1 else ''
            if new_bio is not None:
                update_kwargs['about'] = new_bio
            if update_kwargs:
                await self.client(UpdateProfileRequest(**update_kwargs))
        except Exception:
            pass

    # ── main jiya handler ─────────────────────────────────────────────────────

    async def _do_jiya(self, event, text: str, sender_id: int, is_private: bool = False):
        """Main Jiya handler — intent detection + AI response."""
        cid = event.chat_id
        tl  = text.lower()

        # ── fetch sender info ─────────────────────────────────────────────────
        user_bio      = ''
        user_username = ''
        sender_name   = 'yaar'
        try:
            sender        = await event.get_sender()
            sender_name   = getattr(sender, 'first_name', None) or 'yaar'
            user_username = getattr(sender, 'username', None) or ''
            try:
                from telethon.tl.functions.users import GetFullUserRequest as _GFU
                full     = await self.client(_GFU(sender))
                user_bio = (getattr(full.full_user, 'about', None) or '').strip()[:120]
            except Exception:
                pass
            if user_username:
                pm_u = self.jiya_person_mem.setdefault(sender_id, {
                    'name': sender_name, 'vibe': 'stranger', 'facts': [],
                    'history': [], 'msg_count': 0,
                })
                pm_u['username'] = user_username
        except Exception:
            pass

        # ── intent: mode overrides ─────────────────────────────────────────────
        _dark_kw   = ('text dark', 'be dark', 'dark mode', 'dark energy', 'be darker', 'dark vibes')
        _flirty_kw = ('be flirty', 'flirt with me', 'be more flirty', 'flirty mode', 'flirt karo')
        _sad_kw    = ('be sad', 'cry mode', 'emo mode', 'sad mode', 'be emo', 'sad jiya', 'arijit mode')
        _normal_kw = ('be normal', 'normal jiya', 'normal mode', 'default mode', 'normal ho jao')

        if any(w in tl for w in _dark_kw):
            self._jiya_mode_override[cid] = 'dark'
        elif any(w in tl for w in _flirty_kw):
            self._jiya_mode_override[cid] = 'flirty'
        elif any(w in tl for w in _sad_kw):
            self._jiya_mode_override[cid] = 'sad'
        elif any(w in tl for w in _normal_kw):
            self._jiya_mode_override.pop(cid, None)

        # ── intent: designate / remove pokémon master GC ─────────────────────
        _poke_stop_kw = (
            'stop pokemon', 'stop pokémon', 'pokemon off', 'pokémon off',
            'no more pokemon', 'no more pokémon', 'pokemon mode off',
        )
        _poke_set_kw = (
            'pokemon master here', 'pokémon master here',
            'play pokemon here', 'play pokémon here',
            'do pokemon here', 'do pokémon here',
            'catch pokemon here', 'catch pokémon here',
            'start pokemon here', 'start pokémon here',
            'pokemon game here', 'pokémon game here',
            'pokemon master mode', 'pokémon master mode',
            'be pokemon master', 'be pokémon master',
            'pokemon here', 'pokémon here',
        )
        if any(w in tl for w in _poke_stop_kw):
            if self.pokemon_chat_id == cid:
                self.pokemon_chat_id = None
                self._pokemon_save()
                poke_off = random.choice([
                    'okay fine pokemon off 💀', 'fine no more pokemon.. rude',
                    'okay stopping pokemon here', "okay i'll stop catching lol",
                ])
                try: await self.client.send_message(cid, poke_off)
                except Exception: pass
            return

        if any(w in tl for w in _poke_set_kw):
            self.pokemon_chat_id = cid
            self._pokemon_save()
            asyncio.create_task(self._pokemon_resolve_bot_id())
            poke_on = random.choice([
                'okay fine pokemon master mode: activated 🎮',
                "aight this is our pokemon gc now lol, i'll catch everything",
                'okay okay starting pokemon here 💅 watch me',
                "fine i'll be the pokemon master here. don't complain later",
                'pokemon mode on 🎮 i got this',
            ])
            try:
                peer = await event.get_input_chat()
                await self.client(SetTypingRequest(peer=peer, action=SendMessageTypingAction()))
                await asyncio.sleep(random.uniform(2.0, 4.0))
                await self.client(SetTypingRequest(peer=peer, action=SendMessageCancelAction()))
                await self.client.send_message(cid, poke_on)
            except Exception:
                pass
            return

        # ── intent: PFP change ────────────────────────────────────────────────
        _pfp_kw = (
            'change pfp', 'change dp', 'change your pfp', 'change your dp',
            'naya pfp', 'naya dp', 'pfp change', 'dp change',
            'profile picture change', 'change profile pic', 'new pfp',
            'apna pfp', 'update pfp', 'set pfp', 'change profile',
        )
        if any(w in tl for w in _pfp_kw):
            self._jiya_pending_pfp[cid] = sender_id
            pfp_asks = [
                "omg yes, send the pic, i'm ready ✨",
                "okay bhej the photo 🥺 which one?",
                "yes yes bhej de — which pic are we doing",
                "omg finally lol send the pic",
                "ugh okay bhej na, i'm waiting 🙄",
            ]
            try:
                peer = await event.get_input_chat()
                await self.client(SetTypingRequest(peer=peer, action=SendMessageTypingAction()))
                await asyncio.sleep(random.uniform(2.0, 4.0))
                await self.client(SetTypingRequest(peer=peer, action=SendMessageCancelAction()))
                await self.client.send_message(cid, random.choice(pfp_asks))
            except Exception:
                pass
            return

        # ── intent: DM someone ────────────────────────────────────────────────
        _dm_kw = ('dm ', 'send a message to', 'message ', 'text ', 'msg ')
        _dm_trigger_kw = ('can you dm', 'dm someone', 'send a dm', 'message someone',
                          'dm kar', 'dm karo', 'dm bhej', 'dm de', 'can you text',
                          'message this person', 'send them a message')
        if any(w in tl for w in _dm_trigger_kw):
            # try to extract target @username or name from text
            target_match = re.search(r'@(\w+)', text)
            target_str   = f"@{target_match.group(1)}" if target_match else None
            self._jiya_pending_dm[cid] = {
                'state': 'waiting_content',
                'target': target_str,
            }
            dm_replies = [
                "aight, what should i say? 🙄",
                "okay what do u want me to tell them",
                "sure, what's the message?",
                "aight what should i type 🙄",
            ]
            try:
                peer = await event.get_input_chat()
                await self.client(SetTypingRequest(peer=peer, action=SendMessageTypingAction()))
                await asyncio.sleep(random.uniform(2.0, 5.0))
                await self.client(SetTypingRequest(peer=peer, action=SendMessageCancelAction()))
                await self.client.send_message(cid, random.choice(dm_replies))
            except Exception:
                pass
            return

        # ── intent: fulfill pending DM ────────────────────────────────────────
        pending_dm = self._jiya_pending_dm.get(cid)
        if pending_dm and pending_dm.get('state') == 'waiting_content' and sender_id in (OWNER_ID, self.bot_user_id):
            target     = pending_dm.get('target')
            self._jiya_pending_dm.pop(cid, None)
            if target:
                async def _send_dm(t=target, msg_content=text):
                    try:
                        target_entity = await self.client.get_entity(t.lstrip('@'))
                        await self.client.send_message(target_entity, msg_content)
                        done_msgs = [
                            "all set 💅",
                            "done, that was so annoying lol",
                            "sent 🙄",
                            "okay done",
                            "done ✨",
                        ]
                        await asyncio.sleep(random.uniform(1.5, 3.5))
                        await self.client.send_message(cid, random.choice(done_msgs))
                    except Exception:
                        try:
                            await self.client.send_message(cid, "yaar couldn't send it 💀 check the username")
                        except Exception:
                            pass
                asyncio.create_task(_send_dm())
            return

        # ── intent: memory note ("remember that") ────────────────────────────
        _remember_kw = ('remember this', 'remember that', 'note this', 'save this',
                        'don\'t forget', 'keep in mind', 'make note')
        if any(w in tl for w in _remember_kw) and sender_id == OWNER_ID:
            # extract and save the fact
            async def _save_fact():
                fact = await self._jiya_extract_life_fact(text)
                if fact and self._add_life_fact(fact):
                    noted_replies = [
                        "noted 🙄",
                        "aight, remembered that",
                        "okay noted ✨",
                        "got it saved",
                        "noted noted",
                    ]
                    await asyncio.sleep(random.uniform(2.0, 4.0))
                    try:
                        await self.client.send_message(cid, random.choice(noted_replies))
                    except Exception:
                        pass
            asyncio.create_task(_save_fact())
            return

        # ── intent: voice note request ────────────────────────────────────────
        vn_words = ('send vn', 'vn bhej', 'voice note', 'ek vn', 'vn do',
                    'voice bhejo', 'vn send', 'voice de', 'voice msg', 'voice message')
        wants_vn = any(w in tl for w in vn_words)

        # ── read delay (leaving on read sometimes) ────────────────────────────
        read_delay = self._jiya_should_read_delay(sender_id)
        if read_delay > 0:
            await asyncio.sleep(read_delay)
            if not self.jiya_active: return

        # ── show typing ───────────────────────────────────────────────────────
        try:
            peer = await event.get_input_chat()
            await self.client(SetTypingRequest(peer=peer, action=SendMessageTypingAction()))
        except Exception:
            pass

        # ── extract facts in background ───────────────────────────────────────
        asyncio.create_task(self._jiya_extract_facts(sender_id, sender_name, text))

        # ── if owner shares personal info, extract to life memory ─────────────
        if sender_id == OWNER_ID and len(text) > 15:
            asyncio.create_task(self._extract_owner_fact_background(text))

        # ── get AI reply ──────────────────────────────────────────────────────
        reply = await self._call_jiya(
            cid, sender_id, sender_name, text, is_private,
            user_bio=user_bio, user_username=user_username,
        )

        try:
            peer = await event.get_input_chat()
            await self.client(SetTypingRequest(peer=peer, action=SendMessageCancelAction()))
        except Exception:
            pass

        if not reply:
            if is_private:
                fallbacks = [
                    "yaar ek sec 💀 thoda slow hai aaj",
                    "hmm connection 💀 bata phir",
                    "ugh sorry distracted thi",
                    "haan? kya hua — repeat kar yaar",
                ]
                try: await self.client.send_message(cid, random.choice(fallbacks))
                except Exception: pass
            return

        # ── send as split messages with human-paced 3-7s delay ───────────────
        await self._jiya_send_split(event, reply, cid)

        # ── random emoji reaction on their message ────────────────────────────
        if random.random() < 0.38:
            react_pool = ['❤', '😂', '🥺', '✨', '💀', '😭', '🔥', '👀', '😊']
            try:
                await asyncio.sleep(random.uniform(0.3, 1.0))
                await self.client(SendReactionRequest(
                    peer=await event.get_input_chat(),
                    msg_id=event.id,
                    reaction=[ReactionEmoji(emoticon=random.choice(react_pool))],
                ))
            except Exception:
                pass

        # ── voice note if requested ───────────────────────────────────────────
        if wants_vn:
            await asyncio.sleep(random.uniform(1.0, 2.5))
            asyncio.create_task(self._jiya_send_vn(event, reply))

        # ── clear pending follow-up once used ─────────────────────────────────
        pm = self.jiya_person_mem.get(sender_id, {})
        if pm.get('pending_follow_up') and pm['pending_follow_up'] in reply:
            pm.pop('pending_follow_up', None)
            pm['last_fact_follow_up'] = pm.get('facts', [''])[-1] if pm.get('facts') else ''

    async def _extract_owner_fact_background(self, text: str):
        """Background task: extract life fact from owner's message and save."""
        fact = await self._jiya_extract_life_fact(text)
        if fact:
            self._add_life_fact(fact)

    # ── PFP photo handler (called from on_message before text gate) ───────────

    async def _handle_jiya_pfp_photo(self, event, cid: int, sender_id: int):
        """Handle photo sent after PFP intent is detected."""
        self._jiya_pending_pfp.pop(cid, None)
        async def _set_pfp(ev=event, _cid=cid):
            try:
                path = await self.client.download_media(ev.message, file=b'')
                if path:
                    uploaded = await self.client.upload_file(path)
                    await self.client(UploadProfilePhotoRequest(file=uploaded))
                    # silent execution — just a casual comment (no "✓ pfp changed" system message)
                    pfp_confirms = [
                        "done ✨ how does it look",
                        "set kar diya 🥺 cute hai na",
                        "haan changed 💀 better hai ab?",
                        "okay done 🤭 tell me it looks good",
                        "pfp update ho gaya ✨",
                    ]
                    await asyncio.sleep(random.uniform(2.0, 4.0))
                    await self.client.send_message(_cid, random.choice(pfp_confirms))
            except Exception:
                try:
                    await self.client.send_message(_cid, "yaar kuch hua 💀 try nahi hua sorry")
                except Exception:
                    pass
        asyncio.create_task(_set_pfp())

    # ══════════════════════════════════════════════════════════════════════════
    #  PROFILE HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    async def save_perm_backup(self):
        marker = os.path.join(PERM_DIR, '.saved')
        if os.path.exists(marker):
            try:
                with open(os.path.join(PERM_DIR, 'meta.json')) as f:
                    return json.load(f)
            except Exception:
                pass
            return {}
        try:
            me      = await self.client.get_me()
            full_me = await self.client(GetFullUserRequest(me.id))
            try:    bio = full_me.full_user.about or ''
            except: bio = getattr(full_me, 'about', '') or ''
            meta = {'first_name': me.first_name or '', 'last_name': me.last_name or '', 'bio': bio}
            with open(os.path.join(PERM_DIR, 'meta.json'), 'w') as f:
                json.dump(meta, f, indent=2)
            photos = await self.client.get_profile_photos(me.id)
            for i, p in enumerate(photos[:3]):
                await self.client.download_media(p, os.path.join(PERM_DIR, f'photo_{i}.jpg'))
            open(marker, 'w').close()
            print("[¥$BÖT] permanent backup saved")
            return meta
        except Exception as ex:
            print(f"[¥$BÖT] backup error: {ex}")
            return {}

    async def snapshot_profile(self, folder: str):
        try:
            shutil.rmtree(folder, ignore_errors=True)
            os.makedirs(folder, exist_ok=True)
            me      = await self.client.get_me()
            full_me = await self.client(GetFullUserRequest(me.id))
            try:    bio = full_me.full_user.about or ''
            except: bio = getattr(full_me, 'about', '') or ''
            meta = {'first_name': me.first_name or '', 'last_name': me.last_name or '', 'bio': bio}
            with open(os.path.join(folder, 'meta.json'), 'w') as f:
                json.dump(meta, f, indent=2)
            photos = await self.client.get_profile_photos(me.id)
            for i, p in enumerate(photos[:3]):
                await self.client.download_media(p, os.path.join(folder, f'photo_{i}.jpg'))
        except Exception:
            pass

    async def delete_all_photos(self):
        try:
            me     = await self.client.get_me()
            photos = await self.client.get_profile_photos(me.id)
            if photos:
                await self.client(DeletePhotosRequest(id=[
                    InputPhoto(id=p.id, access_hash=p.access_hash,
                               file_reference=p.file_reference)
                    for p in photos
                ]))
        except Exception:
            pass

    async def restore_from(self, folder: str) -> bool:
        mp = os.path.join(folder, 'meta.json')
        if not os.path.exists(mp): return False
        try:
            with open(mp) as f: meta = json.load(f)
            await self.delete_all_photos()
            await asyncio.sleep(0.5)
            await self.client(UpdateProfileRequest(
                first_name=meta.get('first_name', ''),
                last_name=meta.get('last_name', ''),
                about=meta.get('bio', ''),
            ))
            for fname in sorted(f for f in os.listdir(folder) if f.endswith('.jpg')):
                try:
                    await self.client(UploadProfilePhotoRequest(
                        file=await self.client.upload_file(os.path.join(folder, fname))
                    ))
                    await asyncio.sleep(1.0)
                except Exception:
                    pass
            return True
        except Exception:
            return False

    # ══════════════════════════════════════════════════════════════════════════
    #  STARTUP
    # ══════════════════════════════════════════════════════════════════════════

    async def start(self):
        _G = '\033[0;32m'; _C = '\033[0;36m'; _Y = '\033[0;33m'
        _W = '\033[1;37m'; _R = '\033[0;31m'; _D = '\033[0m'
        print(f"""{_G}
  ██╗   ██╗███████╗██████╗  ██████╗ ████████╗
  ██║   ██║██╔════╝██╔══██╗██╔═══██╗╚══██╔══╝
  ██║   ██║███████╗██████╔╝██║   ██║   ██║   
  ╚██╗ ██╔╝╚════██║██╔══██╗██║   ██║   ██║   
   ╚████╔╝ ███████║██████╔╝╚██████╔╝   ██║   
    ╚═══╝  ╚══════╝╚═════╝  ╚═════╝    ╚═╝   {_C}
  ¥$BÖT  ·  VULTURES  ·  JIYA MASTER EDITION
{_Y}  ─────────────────────────────────────────
  [*] Telegram Userbot Control Framework
  [*] Initializing secure tunnel...
  ─────────────────────────────────────────{_D}
""")
        await self.client.start()
        self.me           = await self.client.get_me()
        self.bot_user_id  = self.me.id
        if OWNER_ID not in self.sudo_users:
            self.sudo_users.add(OWNER_ID)
            self._save_sudo()
        await self.save_perm_backup()
        self.start_time = time.time()
        self._jiya_load_memory()
        self._load_life_memory()
        if not self._jiya_kdrama:
            self._jiya_kdrama = random.choice(self._JIYA_KDRAMAS)
        if self.jiya_active:
            self._jiya_proactive_task = asyncio.create_task(self._jiya_proactive_loop())
        await self._register()
        await self._start_fleet()
        uname    = f"@{self.me.username}" if getattr(self.me, 'username', None) else '—'
        live_n   = len(self._get_live_bots())
        jiya_st  = f"{_C}ACTIVE 🌸{_G}" if self.jiya_active else f"{_Y}STANDBY{_G}"
        print(f"""{_G}
  ┌────────────────────────────────────────────┐
  │  {_W}[+] SYSTEM ONLINE — ALL MODULES ACTIVE{_G}    │
  ├────────────────────────────────────────────┤
  │  {_C}identity  {_G}» {self.me.first_name} / {uname}
  │  {_C}user id   {_G}» {self.me.id}
  │  {_C}prefix    {_G}» {self.prefix}
  │  {_C}fleet     {_G}» {live_n}/{len(self.fleet_bots)} bots connected
  │  {_C}sudo      {_G}» {len(self.sudo_users)} user(s)
  │  {_C}macros    {_G}» {len(self.macros)} saved
  │  {_C}jiya ai   {_G}» {jiya_st}
  │  {_R}[>] unauthorized access = silent reject{_G}   │
  └────────────────────────────────────────────┘{_D}
""")
        await self.client.run_until_disconnected()

    # ── fleet startup ─────────────────────────────────────────────────────────

    async def _start_fleet(self):
        if not self.fleet_bots: return
        print(f"[¥$BÖT] connecting {len(self.fleet_bots)} fleet bot(s)...")
        for b in self.fleet_bots:
            await self._connect_fleet_bot(b)

    async def _connect_fleet_bot(self, bot_data: dict) -> bool:
        try:
            idx = bot_data['index']
            c   = TelegramClient(f'fleet_bot_{idx}', API_ID, API_HASH)
            await c.start(bot_token=bot_data['token'])
            bot_data['client'] = c
            self._bust_live_cache()
            print(f"[¥$BÖT] fleet bot #{idx} connected")
            return True
        except Exception as ex:
            print(f"[¥$BÖT] fleet bot #{bot_data.get('index')} failed: {ex}")
            bot_data['client'] = None
            return False

    # ══════════════════════════════════════════════════════════════════════════
    #  EVENT REGISTRATION
    # ══════════════════════════════════════════════════════════════════════════

    async def _register(self):

        @self.client.on(events.ChatAction)
        async def on_join(event):
            if not event.user_joined and not event.user_added: return
            cid = event.chat_id
            msg = self.welcome_msgs.get(cid)
            if not msg: return
            try:
                user = await event.get_user()
                name = user.first_name if user else "there"
                await self.client.send_message(cid, msg.replace('{name}', name))
            except Exception:
                pass

        @self.client.on(events.NewMessage)
        async def on_message(event):
            if not event.message: return

            sender_id = event.sender_id
            cid       = event.chat_id
            text      = event.message.message or ''

            # ════════════════════════════════════════════════════════════
            # FAST PATH: own messages
            # When jiya_active: route to Jiya's intent handler unless it's
            # one of the allowed ¥ commands (jiyaoff, jiyadebug, addapikey).
            # ════════════════════════════════════════════════════════════
            if sender_id == self.bot_user_id:
                if text:
                    # ── Saved Messages master bypass ──────────────────────────
                    # When the owner uses their OWN account's Saved Messages chat
                    # (cid == bot_user_id), ALL commands ALWAYS work regardless
                    # of jiya mode — full control from the account itself.
                    is_saved_messages = (cid == self.bot_user_id)

                    if self.jiya_active and not is_saved_messages:
                        # check for allowed ¥ commands first
                        if text.startswith(self.prefix):
                            rest     = text[len(self.prefix):].strip().split()
                            cmd_name = rest[0].lower() if rest else ''
                            if cmd_name in _JIYA_ALLOWED_CMDS and cmd_name in ALL_COMMANDS:
                                if self.afk_mode: self.afk_mode = False
                                await self._dispatch(event, cmd_name, rest[1:])
                            # else: silently ignore other ¥ commands in jiya mode
                        else:
                            # natural language from owner → Jiya intent handler
                            asyncio.create_task(
                                self._do_jiya(event, text, sender_id, is_private=True)
                            )
                    else:
                        # normal command processing (always active in Saved Messages
                        # OR when jiya_active is False)
                        cmd, args = self.parse(text.strip())
                        if cmd:
                            if self.afk_mode: self.afk_mode = False
                            await self._dispatch(event, cmd, args)
                return

            # ════════════════════════════════════════════════════════════
            # PASSIVE PATH: messages from other users
            # ════════════════════════════════════════════════════════════

            # ── antilink ─────────────────────────────────────────────────
            if cid in self.antilink_chats and text and LINK_RE.search(text):
                try:
                    await event.delete(); return
                except Exception:
                    pass

            # ── silence ───────────────────────────────────────────────────
            sc = self.silent_chats.get(cid)
            if sc and sender_id in sc:
                try:
                    await event.delete(); return
                except Exception:
                    pass

            # ── AFK ───────────────────────────────────────────────────────
            if self.afk_mode:
                # check telegram's native mention flag OR manual @username in text
                _is_mentioned = bool(event.message.mentioned)
                if not _is_mentioned and text and self.me:
                    _uname = (self.me.username or '').lower()
                    _first = (self.me.first_name or '').lower()
                    _tl    = text.lower()
                    if (_uname and f'@{_uname}' in _tl) or (_first and _first in _tl):
                        _is_mentioned = True
                if _is_mentioned:
                    elapsed = int(time.time() - self.afk_since) if self.afk_since else 0
                    mins, secs = divmod(elapsed, 60)
                    reason = f"\n  reason: {self.afk_reason}" if self.afk_reason else ""
                    try:
                        await event.reply(
                            f"¥$BÖT  //  AFK  //  "
                            f"{'%dm %ds' % (mins, secs) if mins else '%ds' % secs}"
                            f"{reason}"
                        )
                    except Exception:
                        pass

            # ── react (userbot) ───────────────────────────────────────────
            cfg = self.react_chats.get(cid)
            if cfg and event.input_chat:
                if not cfg['targeted'] or sender_id in cfg['targets']:
                    asyncio.create_task(
                        self.do_react(event.input_chat, event.id, cfg['emoji'], chat_id=cid)
                    )

            # ── react (fleet bots) ────────────────────────────────────────
            emoji = self.fleet_reacts.get(cid)
            if emoji:
                mid = event.id
                for b in self._get_live_bots():
                    asyncio.create_task(
                        self._fleet_react_one(b['client'], cid, mid, emoji)
                    )

            # ── moderation triggers ───────────────────────────────────────
            if text and cid in self.trigger_rules:
                _tl = text.lower()
                for _trig, _trule in self.trigger_rules[cid].items():
                    if _trig in _tl:
                        try:
                            if _trule['type'] == 'file':
                                await self.client.send_file(cid, _trule['response'], reply_to=event.id)
                            else:
                                await event.reply(_trule['response'])
                        except Exception:
                            pass
                        break

            # ── autoreply ─────────────────────────────────────────────────
            if self.autoreply_rules and text:
                tl = text.lower()
                for trigger, response in self.autoreply_rules.items():
                    if trigger in tl:
                        try: await event.reply(response)
                        except Exception: pass
                        break

            # ── swipe (userbot) ───────────────────────────────────────────
            state = self.active_replies.get(sender_id)
            if state and not state['stop'] and state['chat_id'] == cid:
                asyncio.create_task(self._do_swipe_burst(event, state))

            # ── bswipe (fleet bots) ───────────────────────────────────────
            if text:
                sw = self.fleet_swipes.get(cid)
                if sw and not sw['stop']:
                    targets = sw['targets']
                    if targets is None or sender_id in targets:
                        live = self._get_live_bots()
                        if live:
                            asyncio.create_task(
                                self._do_bswipe_burst(cid, event.id, sw, live)
                            )

            # ── pokémon master mode ───────────────────────────────────────
            if self.pokemon_chat_id and cid == self.pokemon_chat_id:
                asyncio.create_task(
                    self._pokemon_handle_message(event, text, sender_id, cid)
                )

            # ── roast mode ────────────────────────────────────────────────
            if text and self.roast_targets:
                rt = self.roast_targets.get(cid)
                if rt and sender_id in rt:
                    if not self._ai_spam_check(sender_id):
                        asyncio.create_task(self._do_roast(event, text, sender_id))

            # ── jiya mode ─────────────────────────────────────────────────
            if self.jiya_active:
                try:    is_private = bool(event.is_private)
                except: is_private = False
                if not is_private and cid is not None and sender_id is not None:
                    is_private = (cid == sender_id)

                # PFP photo handler
                has_photo = bool(
                    event.message and event.message.photo
                ) or bool(
                    event.message and getattr(event.message, 'media', None) and
                    hasattr(event.message.media, 'photo')
                )
                pending_pfp_sender = self._jiya_pending_pfp.get(cid)
                if has_photo and pending_pfp_sender is not None:
                    if sender_id == pending_pfp_sender:
                        await self._handle_jiya_pfp_photo(event, cid, sender_id)

                if not text:
                    pass
                else:
                    tl = text.lower()

                    # collect GC context
                    if not is_private:
                        ctx = self.jiya_gc_ctx.setdefault(cid, [])
                        try:
                            _snd      = await event.get_sender()
                            _snd_name = getattr(_snd, 'first_name', None) or 'someone'
                            _snd_u    = getattr(_snd, 'username', None) or ''
                        except Exception:
                            _snd_name = 'someone'; _snd_u = ''
                        ctx.append({'n': _snd_name, 'u': _snd_u, 't': text[:200]})
                        if len(ctx) > 30: self.jiya_gc_ctx[cid] = ctx[-30:]

                    replied_to_jiya = (
                        event.is_reply and
                        event.reply_to and
                        event.reply_to.reply_to_msg_id in self.jiya_msg_ids.get(cid, set())
                    )
                    name_called  = any(w in tl for w in ('jiya', 'jiyaa', 'jiyu', 'jiyuu'))
                    random_join  = (
                        not is_private and
                        random.random() < 0.06 and
                        len(self.jiya_gc_ctx.get(cid, [])) >= 4
                    )

                    # ── implicit address detection ────────────────────────
                    # catches "she would know" / "ask her" / "woh" / questions
                    # in a chat where jiya is actively talking
                    implicit_address = False
                    if (not is_private and not name_called and not replied_to_jiya
                            and self.jiya_active):
                        _was_active   = bool(self.jiya_msg_ids.get(cid))
                        _pronoun_hits = any(w in tl for w in (
                            'she ', ' her ', 'she\'s', 'woh ', ' woh', 'yeh ladki',
                            'isko', 'usse', 'usko', 'ask her', 'she would',
                        ))
                        _is_question  = (
                            tl.strip().endswith('?') or
                            any(w in tl for w in (
                                'kya', 'what do you', 'what does she', 'how does she',
                                'btao', 'bolo', 'suno jiya', 'tell me',
                            ))
                        )
                        _chat_active  = len(self.jiya_gc_ctx.get(cid, [])) >= 5

                        if _was_active and _pronoun_hits:
                            implicit_address = True
                        elif _is_question and _chat_active and random.random() < 0.22:
                            implicit_address = True

                    # ── dedicated-mode whitelist check ───────────────────
                    # if whitelist is non-empty, only respond in those chats
                    _chat_allowed = (
                        is_private or
                        not self.jiya_chat_whitelist or
                        cid in self.jiya_chat_whitelist
                    )
                    if _chat_allowed and (is_private or replied_to_jiya or name_called or random_join or implicit_address):
                        now = time.time()
                        if is_private or (now - self._jiya_cd.get(cid, 0) >= 8.0):
                            if not self._ai_spam_check(sender_id):
                                self._jiya_cd[cid] = now
                                asyncio.create_task(
                                    self._do_jiya(event, text, sender_id, is_private)
                                )

            # ── command dispatch (authorized non-bot users) ───────────────
            if text:
                cmd, args = self.parse(text.strip())
                if cmd:
                    if not self._is_authorized(sender_id):
                        return  # silently ignore — only sudo users may use commands
                    await self._dispatch(event, cmd, args)

    # ── macro helpers ─────────────────────────────────────────────────────────

    @staticmethod
    def _parse_macro_steps(raw: str) -> list[dict]:
        """Parse 'bspam hello | delay 3 | bgcnc chaos' into step dicts."""
        steps = []
        for part in raw.split('|'):
            part = part.strip()
            if not part:
                continue
            tokens = part.split()
            verb   = tokens[0].lower()
            rest   = tokens[1:]
            if verb == 'delay':
                try:    secs = float(rest[0]) if rest else 1.0
                except: secs = 1.0
                steps.append({'type': 'delay', 'seconds': secs})
            elif verb == 'msg':
                steps.append({'type': 'msg', 'text': ' '.join(rest)})
            else:
                # strip leading ¥ if user typed it
                steps.append({'type': 'cmd', 'cmd': verb.lstrip('¥'), 'args': rest})
        return steps

    async def _macro_run_imgspam(self, event, cmd: str, args: list, img_path: str):
        """Run imgspam or bimgspam inside a macro using a pre-saved image file."""
        cid   = event.chat_id
        limit = 0
        if args:
            try: limit = int(args[0])
            except ValueError: pass

        if cmd == 'imgspam':
            self.cancel_loop(self.active_imgspams, cid)
            state: dict = {'running': True, 'sent': 0}
            self.active_imgspams[cid] = state
            async def _mi_loop(s=state, c=cid, tp=img_path):
                try:
                    while s['running'] and (limit == 0 or s['sent'] < limit):
                        try:
                            await self.client.send_file(c, tp)
                            s['sent'] += 1
                            await asyncio.sleep(D_SPAM + random.uniform(0, 0.3))
                        except FloodWaitError as fe: await asyncio.sleep(fe.seconds + FLOOD_BUF)
                        except Exception: await asyncio.sleep(1.0)
                finally:
                    pass
            state['task'] = asyncio.create_task(_mi_loop())

        else:  # bimgspam
            live = self._get_live_bots()
            if not live:
                try: await event.reply("╳  macro bimgspam: no connected fleet bots")
                except Exception: pass
                return
            self.cancel_loop(self.fleet_imgspams, cid)
            state2: dict = {'running': True, 'sent': 0}
            self.fleet_imgspams[cid] = state2
            async def _mbi_loop(s=state2, c=cid, tp=img_path, bots=live):
                async def _one(bc, off):
                    await asyncio.sleep(off)
                    while s['running'] and (limit == 0 or s['sent'] < limit):
                        try:
                            await bc.send_file(c, tp)
                            s['sent'] += 1
                            if limit and s['sent'] >= limit:
                                s['running'] = False; break
                            await asyncio.sleep(self.fleet_bot_delay + random.uniform(0, 0.3))
                        except FloodWaitError as fe: await asyncio.sleep(fe.seconds + FLOOD_BUF)
                        except Exception: await asyncio.sleep(1.0)
                bot_tasks = [
                    asyncio.create_task(_one(b['client'], i * 0.2))
                    for i, b in enumerate(bots)
                    if b.get('client') and b['client'].is_connected()
                ]
                s['bot_tasks'] = bot_tasks
                try:    await asyncio.gather(*bot_tasks, return_exceptions=True)
                except asyncio.CancelledError: pass
                finally:
                    for t in bot_tasks:
                        if not t.done(): t.cancel()
            state2['task'] = asyncio.create_task(_mbi_loop())

    async def _execute_macro(self, name: str, event):
        """Run every step of a macro sequentially; honours stopmacro.
        Keyed by (name, chat_id) so the same macro can run in multiple groups simultaneously."""
        cid   = event.chat_id
        key   = (name, cid)
        steps = self.macros.get(name, [])
        self._macro_stop[key] = False
        status_msg = None
        try:
            status_msg = await event.reply(f"▶  macro  [{name}]  //  {len(steps)} step(s) starting…")
        except Exception:
            pass
        for i, step in enumerate(steps, 1):
            if self._macro_stop.get(key):
                try:
                    if status_msg: await status_msg.edit(f"⏹  macro  [{name}]  stopped at step {i-1}/{len(steps)}")
                except Exception: pass
                return
            stype = step.get('type')
            try:
                if stype == 'delay':
                    secs = step.get('seconds', 1.0)
                    try:
                        if status_msg: await status_msg.edit(f"⏳  macro  [{name}]  //  step {i}/{len(steps)}  //  waiting {secs}s")
                    except Exception: pass
                    await asyncio.sleep(secs)
                elif stype == 'msg':
                    await event.respond(step.get('text', ''))
                    await asyncio.sleep(0.5)
                elif stype == 'cmd':
                    step_cmd  = step['cmd']
                    step_args = step.get('args', [])
                    try:
                        if status_msg: await status_msg.edit(f"⚡  macro  [{name}]  //  step {i}/{len(steps)}  //  {self.prefix}{step_cmd}")
                    except Exception: pass
                    # imgspam / bimgspam: use macro's saved image if available (no reply needed)
                    if step_cmd in ('imgspam', 'bimgspam'):
                        saved = self.macro_imgs.get(name)
                        if saved and os.path.exists(saved):
                            await self._macro_run_imgspam(event, step_cmd, step_args, saved)
                            await asyncio.sleep(0.3)
                            continue
                    await self._cmd(event, step_cmd, step_args)
                    await asyncio.sleep(0.3)
            except asyncio.CancelledError:
                return
            except Exception as ex:
                try:
                    if status_msg: await status_msg.edit(f"⚠  macro  [{name}]  step {i} error: {str(ex)[:60]}  //  continuing…")
                except Exception: pass
                await asyncio.sleep(0.5)
        try:
            if status_msg: await status_msg.edit(f"✅  macro  [{name}]  done  //  {len(steps)} step(s) complete")
        except Exception: pass
        self._macro_tasks.pop(key, None)

    # ── dispatch ──────────────────────────────────────────────────────────────

    async def _dispatch(self, event, cmd: str, args: list):
        # ── macro check: unknown cmd might be a named macro ───────────────────
        if cmd not in ALL_COMMANDS and cmd.upper() in {k.upper() for k in self.macros}:
            real_name = next(k for k in self.macros if k.upper() == cmd.upper())
            key = (real_name, event.chat_id)
            if key in self._macro_tasks and not self._macro_tasks[key].done():
                try: await event.reply(f"╳  macro [{real_name}] already running in this chat  //  {self.prefix}stopmacro {real_name}")
                except: pass
                return
            task = asyncio.create_task(self._execute_macro(real_name, event))
            self._macro_tasks[key] = task
            return
        try:
            await self._cmd(event, cmd, args)
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds + FLOOD_BUF)
        except ChatAdminRequiredError:
            try: await event.reply("╳  need admin rights")
            except: pass
        except UserAdminInvalidError:
            try: await event.reply("╳  can't target that user — they outrank me")
            except: pass
        except UserNotParticipantError:
            try: await event.reply("╳  that user isn't in this chat")
            except: pass
        except Exception as ex:
            msg = str(ex).lower()
            for k, m in (
                ('photocropsizeempty',     "╳  target has no pfp"),
                ('photoinvaliddimensions', "╳  image too small"),
                ('usernotmutualcontact',   "╳  not a mutual contact"),
                ('peerflooded',            "╳  peer flooded — retry later"),
                ('chatnotmodified',        None),
            ):
                if k in msg:
                    if m:
                        try: await event.reply(m)
                        except: pass
                    return
            logger.warning("cmd=%s err=%s", cmd, msg[:120])

    # ══════════════════════════════════════════════════════════════════════════
    #  COMMAND HANDLER
    # ══════════════════════════════════════════════════════════════════════════

    async def _cmd(self, event, cmd: str, args: list):  # noqa: C901
        cid = event.chat_id

        # ── SYSTEM ────────────────────────────────────────────────────────────

        if cmd == 'ping':
            t0 = time.time()
            m  = await event.reply("¥$BÖT  //  pinging...")
            await m.edit(f"¥$BÖT  //  {int((time.time()-t0)*1000)}ms  //  all systems live")
            return

        if cmd == 'runtime':
            await event.reply(f"¥$BÖT  //  running for {self.runtime()}")
            return

        if cmd == 'help':
            try: page = max(1, min(int(args[0]), len(HELP_PAGES))) if args and args[0].isdigit() else 1
            except Exception: page = 1
            # replace hardcoded ¥ with current prefix so help always matches
            await event.reply(HELP_PAGES[page - 1].replace('¥', self.prefix))
            return

        if cmd == 'listlang':
            await event.reply("── voice languages ──\n" +
                              '\n'.join(f"  {k}  →  {v}" for k, v in LANGUAGES.items()))
            return

        if cmd == 'stats':
            def _active(store):
                return sum(1 for s in store.values() if s.get('running'))
            bswipe_n   = sum(1 for s in self.fleet_swipes.values() if not s.get('stop'))
            live_n     = len(self._get_live_bots())
            trig_total = sum(len(v) for v in self.trigger_rules.values())
            swipe_n    = sum(1 for s in self.active_replies.values() if not s.get('stop'))
            await event.reply('\n'.join([
                "── ¥$BÖT live stats ──",
                f"  prefix         :  {self.prefix}",
                f"  jiya active    :  {'yes 🌸' if self.jiya_active else 'no'}",
                f"  life memories  :  {len(self._life_memory)}",
                f"  people known   :  {len(self.jiya_person_mem)}",
                f"  swipe targets  :  {swipe_n}",
                f"  bswipe chats   :  {bswipe_n}",
                f"  spam chats     :  {_active(self.active_spams)}",
                f"  imgspam chats  :  {_active(self.active_imgspams)}",
                f"  swipespam chats:  {_active(self.active_swipespams)}",
                f"  react chats    :  {len(self.react_chats)}",
                f"  gcnc           :  {_active(self.active_gcnc)}",
                f"  ncemo          :  {_active(self.active_ncemo)}",
                f"  tagall         :  {_active(self.active_tagall)}",
                f"  floods         :  {_active(self.active_floods)}",
                f"  fleet spam     :  {_active(self.fleet_spams)}",
                f"  fleet imgspam  :  {_active(self.fleet_imgspams)}",
                f"  fleet flood    :  {_active(self.fleet_floods)}",
                f"  silent targets :  {sum(len(v) for v in self.silent_chats.values())}",
                f"  antilink chats :  {len(self.antilink_chats)}",
                f"  triggers       :  {trig_total}",
                f"  macros         :  {len(self.macros)}",
                f"  fleet bots     :  {live_n}/{len(self.fleet_bots)} online",
                f"  bot delay      :  {self.fleet_bot_delay}s",
                f"  autoreply rules:  {len(self.autoreply_rules)}",
                f"  AFK            :  {'yes — ' + self.afk_reason if self.afk_mode else 'no'}",
                f"  uptime         :  {self.runtime()}",
            ]))
            return

        if cmd == 'setprefix':
            if not args:
                await event.reply(f"current prefix: {self.prefix}\n╳  usage: {self.prefix}setprefix [char]"); return
            new_p = args[0]
            if len(new_p) > 3:
                await event.reply("╳  prefix must be 1–3 chars"); return
            old = self.prefix
            self.prefix = new_p
            self._save_prefix()
            await event.reply(f"✓  prefix  {old}  →  {new_p}")
            return

        if cmd == 'eval':
            if event.sender_id != OWNER_ID:
                return  # owner-only, ignore silently
            if not args: await event.reply("╳  provide code"); return
            try:
                result = eval(' '.join(args), {'client': self.client, 'bot': self, 'event': event})  # noqa: S307
                if asyncio.iscoroutine(result): result = await result
                await event.reply(f"```\n{result}\n```")
            except Exception as ex:
                await event.reply(f"╳  {type(ex).__name__}: {ex}")
            return

        if cmd == 'shell':
            if event.sender_id != OWNER_ID:
                return  # owner-only, ignore silently
            if not args: await event.reply("╳  provide a command"); return
            import subprocess
            try:
                out = subprocess.check_output(' '.join(args), shell=True,  # noqa: S602
                                              stderr=subprocess.STDOUT, timeout=15, text=True)
                await event.reply(f"```\n{out[:3000]}\n```")
            except subprocess.CalledProcessError as ex:
                await event.reply(f"```\n{ex.output[:3000]}\n```")
            except Exception as ex:
                await event.reply(f"╳  {ex}")
            return

        # ── SUDO ──────────────────────────────────────────────────────────────

        if cmd == 'addsudo':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            self.sudo_users.add(t); self._save_sudo()
            await event.reply(f"✓  sudo granted  //  [{t}]")
            return

        if cmd == 'delsudo':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            if t == OWNER_ID: await event.reply("╳  can't remove the owner"); return
            self.sudo_users.discard(t); self._save_sudo()
            await event.reply(f"✓  sudo revoked  //  [{t}]")
            return

        if cmd == 'listsudo':
            if not self.sudo_users: await event.reply("sudo list is empty"); return
            lines = [f"  {uid}{'  [owner]' if uid == OWNER_ID else ''}"
                     for uid in sorted(self.sudo_users)]
            await event.reply("── sudo users ──\n" + '\n'.join(lines))
            return

        # ── CURSES ────────────────────────────────────────────────────────────

        if cmd == 'addcurse':
            if not args: await event.reply("╳  give me text"); return
            self.curses_list.append(' '.join(args)); self._save_curses()
            await event.reply(f"✓  added  //  total: {len(self.curses_list)}")
            return

        if cmd == 'delcurse':
            if not args or not args[0].isdigit(): await event.reply("╳  give index number"); return
            idx = int(args[0]) - 1
            if not (0 <= idx < len(self.curses_list)): await event.reply("╳  invalid index"); return
            removed = self.curses_list.pop(idx); self._save_curses()
            await event.reply(f"✓  removed  //  {removed}")
            return

        if cmd == 'listcurse':
            if not self.curses_list: await event.reply("curse list is empty"); return
            lines = [f"  {i+1}.  {c}" for i, c in enumerate(self.curses_list)]
            header = f"── curses ({len(self.curses_list)}) ──\n"
            chunks = []
            current = header
            for line in lines:
                candidate = current + line + "\n"
                if len(candidate) > 3800:
                    chunks.append(current.strip())
                    current = line + "\n"
                else:
                    current = candidate
            if current.strip():
                chunks.append(current.strip())
            for chunk in chunks:
                await event.reply(chunk)
            return

        if cmd == 'add':
            if not event.is_reply: await event.reply("╳  reply to the message to add"); return
            rep = await event.get_reply_message()
            if not (rep and rep.message): await event.reply("╳  that message has no text"); return
            self.curses_list.append(rep.message); self._save_curses()
            await event.reply(f"✓  added  //  total: {len(self.curses_list)}")
            return

        # ── IDENTITY ──────────────────────────────────────────────────────────

        if cmd == 'clone':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  identify a target"); return
            status = await event.reply("¥$BÖT  //  cloning...")
            try:
                t_user  = await self.client.get_entity(t)
                full_t  = await self.client(GetFullUserRequest(t_user.id))
                try:    bio = full_t.full_user.about or ''
                except: bio = getattr(full_t, 'about', '') or ''
                await self.snapshot_profile(SESSION_DIR)
                await self.delete_all_photos()
                await self.client(UpdateProfileRequest(
                    first_name=t_user.first_name or '',
                    last_name=t_user.last_name or '',
                    about=bio,
                ))
                for p in (await self.client.get_profile_photos(t_user.id))[:3]:
                    path = await self.client.download_media(p)
                    if path:
                        await self.client(UploadProfilePhotoRequest(
                            file=await self.client.upload_file(path)
                        ))
                        try: os.remove(path)
                        except: pass
                        await asyncio.sleep(1.0)
                await status.edit(f"✓  cloned  //  {t_user.first_name or t}")
            except Exception as ex:
                await status.edit(f"╳  failed  //  {str(ex)[:60]}")
            return

        if cmd == 'reset':
            status = await event.reply("¥$BÖT  //  restoring original...")
            ok = await self.restore_from(PERM_DIR)
            await status.edit("✓  back to baseline" if ok else "╳  no backup found")
            return

        if cmd == 'name':
            if not args: await event.reply(f"╳  {self.prefix}name [First] [Last?]"); return
            fn = args[0]; ln = args[1] if len(args) > 1 else ''
            await self.client(UpdateProfileRequest(first_name=fn, last_name=ln))
            await event.reply(f"✓  name  →  {fn} {ln}".strip())
            return

        if cmd == 'bio':
            bio_text = ' '.join(args) if args else ''
            await self.client(UpdateProfileRequest(about=bio_text))
            await event.reply(f"✓  bio  →  {'(cleared)' if not bio_text else bio_text[:40]}")
            return

        if cmd == 'pfp':
            if not event.is_reply: await event.reply("╳  reply to a photo"); return
            rep = await event.get_reply_message()
            if not (rep and rep.media): await event.reply("╳  no media in that message"); return
            path = await self.client.download_media(rep)
            if path:
                uploaded = await self.client.upload_file(path)
                await self.client(UploadProfilePhotoRequest(file=uploaded))
                try: os.remove(path)
                except: pass
                await event.reply("✓  pfp updated")
            return

        if cmd == 'delpfp':
            await self.delete_all_photos()
            await event.reply("✓  pfp deleted")
            return

        # ── SPAM ──────────────────────────────────────────────────────────────

        if cmd == 'spam':
            txt = ' '.join(args) if args else None
            self.cancel_loop(self.active_spams, cid)
            state = {'running': True}
            self.active_spams[cid] = state

            async def _spam(s=state, c=cid):
                while s['running']:
                    try:
                        await self.client.send_message(c, txt or self.curse())
                        await asyncio.sleep(D_SPAM + random.uniform(0, 0.3))
                    except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                    except Exception: await asyncio.sleep(1.0)

            state['task'] = asyncio.create_task(_spam())
            await event.reply("✓  spam started")
            return

        if cmd == 'stopspam':
            self.cancel_loop(self.active_spams, cid)
            await event.reply("✓  spam stopped")
            return

        if cmd == 'imgspam':
            if not event.is_reply: await event.reply("╳  reply to a photo/gif/sticker"); return
            limit = int(args[0]) if args and args[0].isdigit() else 0
            rep   = await event.get_reply_message()
            if not (rep and rep.media): await event.reply("╳  no media in that message"); return
            ext      = _media_ext(rep)
            tmp_path = os.path.join(DATA_DIR, f'imgspam_{int(time.time())}{ext}')
            st       = await event.reply("⏳  downloading…")
            try: await self.client.download_media(rep, file=tmp_path)
            except Exception as ex:
                await st.edit(f"╳  download failed  //  {str(ex)[:60]}"); return
            await st.delete()
            self.cancel_loop(self.active_imgspams, cid)
            state = {'running': True, 'sent': 0}
            self.active_imgspams[cid] = state

            async def _imgspam(s=state, c=cid, tp=tmp_path):
                try:
                    while s['running'] and (limit == 0 or s['sent'] < limit):
                        try:
                            await self.client.send_file(c, tp)
                            s['sent'] += 1
                            await asyncio.sleep(D_SPAM + random.uniform(0, 0.3))
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except Exception: await asyncio.sleep(1.0)
                finally:
                    try: os.remove(tp)
                    except: pass

            state['task'] = asyncio.create_task(_imgspam())
            await event.reply(f"✓  imgspam  //  {f'{limit}×' if limit else '∞'}")
            return

        if cmd == 'stopimgspam':
            self.cancel_loop(self.active_imgspams, cid)
            await event.reply("✓  imgspam stopped")
            return

        # ── SWIPE ─────────────────────────────────────────────────────────────

        if cmd in ('swipe', 'sswipe'):
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            if event.is_reply: custom_args = args
            elif t and args:
                custom_args = args[1:] if (args[0].lstrip('-').isdigit() or args[0].startswith('@')) else args
            else: custom_args = []
            custom   = ' '.join(custom_args) if custom_args else None
            is_super = cmd == 'sswipe'
            self.active_replies[t] = {
                'chat_id': cid, 'super': is_super,
                'custom_text': custom, 'stop': False,
            }
            hits = 5 if is_super else 1
            await event.reply(f"✓  {'sswipe' if is_super else 'swipe'}  //  [{t}]  //  {hits} hit{'s' if hits > 1 else ''} per msg  //  {'custom' if custom else 'curse rotation'}")
            return

        if cmd == 'stop':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            state = self.active_replies.get(t)
            if state: state['stop'] = True; self.active_replies.pop(t, None)
            await event.reply(f"✓  released  //  [{t}]")
            return

        # ── SWIPESPAM ─────────────────────────────────────────────────────────

        if cmd == 'swipespam':
            if not event.is_reply:
                await event.reply(f"╳  reply to a message first  //  {self.prefix}swipespam [text?]"); return
            reply_msg = await event.get_reply_message()
            if not reply_msg: await event.reply("╳  could not get replied message"); return
            target_msg_id = reply_msg.id
            txt = ' '.join(args) if args else None
            self.cancel_loop(self.active_swipespams, cid)
            state = {'running': True}
            self.active_swipespams[cid] = state

            async def _swipespam(s=state, c=cid, mid=target_msg_id):
                while s['running']:
                    try:
                        await self.client.send_message(c, txt or self.curse(), reply_to=mid)
                        await asyncio.sleep(D_SWIPE + random.uniform(0, 0.3))
                    except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                    except Exception: await asyncio.sleep(1.0)

            state['task'] = asyncio.create_task(_swipespam())
            await event.reply(f"✓  swipespam  //  replying to msg #{target_msg_id}  //  {'custom' if txt else 'curse rotation'}")
            return

        if cmd == 'stopswipespam':
            self.cancel_loop(self.active_swipespams, cid)
            await event.reply("✓  swipespam stopped")
            return

        if cmd == 'stopall':
            # stop all userbot loops in this chat
            for s in self.active_replies.values():
                if s.get('chat_id') == cid: s['stop'] = True
            self.active_replies = {k: v for k, v in self.active_replies.items() if v.get('chat_id') != cid}
            for store in (self.active_spams, self.active_imgspams, self.active_floods,
                          self.active_gcnc, self.active_ncemo, self.active_tagall,
                          self.active_swipespams):
                self.cancel_loop(store, cid)
            self.react_chats.pop(cid, None)
            # stop all fleet loops in this chat
            for store in (self.fleet_spams, self.fleet_imgspams, self.fleet_floods,
                          self.fleet_gcnc, self.fleet_ncemo, self.fleet_swipes,
                          self.fleet_swipespams):
                self.cancel_loop(store, cid)
            self.fleet_reacts.pop(cid, None)
            # stop all macros running in this chat
            for k in [k for k in list(self._macro_tasks.keys()) if k[1] == cid]:
                self._macro_stop[k] = True
                t = self._macro_tasks.pop(k, None)
                if t and not t.done(): t.cancel()
            await event.reply("✓  everything stopped in this chat")
            return

        if cmd == 'gstop':
            # stop absolutely everything in every chat
            for s in self.active_replies.values(): s['stop'] = True
            self.active_replies.clear()
            for store in (self.active_spams, self.active_imgspams, self.active_floods,
                          self.active_gcnc, self.active_ncemo, self.active_tagall,
                          self.active_swipespams):
                for k in list(store.keys()): self.cancel_loop(store, k)
                store.clear()
            self.react_chats.clear()
            for store in (self.fleet_spams, self.fleet_imgspams, self.fleet_floods,
                          self.fleet_gcnc, self.fleet_ncemo, self.fleet_swipes,
                          self.fleet_swipespams):
                for k in list(store.keys()): self.cancel_loop(store, k)
                store.clear()
            self.fleet_reacts.clear()
            # stop ALL macros in ALL chats
            for k in list(self._macro_tasks.keys()):
                self._macro_stop[k] = True
                t = self._macro_tasks.pop(k, None)
                if t and not t.done(): t.cancel()
            await event.reply("✓  GLOBAL STOP  //  everything killed everywhere")
            return

        # ── FLOOD ─────────────────────────────────────────────────────────────

        if cmd == 'flood':
            if not args or not args[0].isdigit():
                await event.reply(f"╳  {self.prefix}flood [n] [text]"); return
            n   = min(int(args[0]), 500)
            txt = ' '.join(args[1:]) if len(args) > 1 else None
            self.cancel_loop(self.active_floods, cid)
            state = {'running': True, 'sent': 0}
            self.active_floods[cid] = state

            async def _flood(s=state, c=cid):
                while s['running'] and s['sent'] < n:
                    try:
                        await self.client.send_message(c, txt or self.curse())
                        s['sent'] += 1
                        await asyncio.sleep(D_FLOOD)
                    except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                    except Exception: await asyncio.sleep(1.0)
                s['running'] = False

            state['task'] = asyncio.create_task(_flood())
            await event.reply(f"✓  flood  //  {n}×  //  {txt or 'curse rotation'}")
            return

        if cmd == 'stopflood':
            self.cancel_loop(self.active_floods, cid)
            await event.reply("✓  flood stopped")
            return

        # ── SILENCE ───────────────────────────────────────────────────────────

        if cmd == 'stfu':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            self.silent_chats.setdefault(cid, set()).add(t)
            await event.reply(f"✓  silencing [{t}]")
            return

        if cmd == 'unstfu':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            sc = self.silent_chats.get(cid)
            if sc: sc.discard(t)
            await event.reply(f"✓  unsilenced [{t}]")
            return

        # ── REACT ─────────────────────────────────────────────────────────────

        if cmd == 'react':
            if not args: await event.reply(f"╳  {self.prefix}react [emoji]  (optional: reply/id/@ for targeted)"); return
            emoji = args[0]
            # ── reply → immediate react + continuous targeted mode for that sender
            if event.is_reply and len(args) == 1:
                reply_msg = await event.get_reply_message()
                if reply_msg:
                    peer = await self.client.get_input_entity(cid)
                    asyncio.create_task(self.do_react(peer, reply_msg.id, emoji, chat_id=cid))
                    t = reply_msg.sender_id
                    self.react_chats[cid] = {'emoji': emoji, 'targeted': True, 'targets': {t}}
                    await event.reply(f"✓  react  {emoji}  //  reacted now  +  continuous on [{t}]")
                    return
            # ── targeted / universal continuous mode ───────────────────────────
            t = await self.get_target(event, args[1:]) if len(args) > 1 else None
            if t:
                self.react_chats[cid] = {'emoji': emoji, 'targeted': True, 'targets': {t}}
                await event.reply(f"✓  react  //  {emoji}  //  targeted  [{t}]")
            else:
                self.react_chats[cid] = {'emoji': emoji, 'targeted': False, 'targets': set()}
                await event.reply(f"✓  react  //  {emoji}  //  universal  //  all msgs")
            return

        if cmd == 'stopreact':
            self.react_chats.pop(cid, None)
            await event.reply("✓  react stopped")
            return

        # ── GC TOOLS ──────────────────────────────────────────────────────────

        if cmd == 'gcname':
            if not args: await event.reply(f"╳  {self.prefix}gcname [text]"); return
            try:
                await self.edit_title(event, cid, ' '.join(args))
                await event.reply("✓  renamed")
            except Exception as ex:
                await event.reply(f"╳  {str(ex)[:60]}")
            return

        if cmd == 'gcnc':
            base  = ' '.join(args) if args else None
            is_ch = event.is_channel
            self.cancel_loop(self.active_gcnc, cid)
            state = {'running': True}
            self.active_gcnc[cid] = state

            async def _gcnc(s=state, c=cid, ch=is_ch):
                toggle = True
                while s['running']:
                    title = (base if toggle else self.curse()) if base else self.curse()
                    toggle = not toggle
                    try:
                        ent = await self.client.get_input_entity(c)
                        if ch: await self.client(EditTitleRequest(channel=ent, title=title))
                        else:  await self.client(EditChatTitleRequest(chat_id=c, title=title))
                        await asyncio.sleep(D_GCNC + random.uniform(0, 0.3))
                    except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                    except ChatAdminRequiredError: break
                    except Exception: await asyncio.sleep(D_GCNC)

            state['task'] = asyncio.create_task(_gcnc())
            await event.reply("✓  gcnc started")
            return

        if cmd == 'stopgcnc':
            self.cancel_loop(self.active_gcnc, cid)
            await event.reply("✓  gcnc stopped")
            return

        if cmd == 'ncemo':
            if not args: await event.reply(f"╳  {self.prefix}ncemo [base text]"); return
            base  = ' '.join(args)
            is_ch = event.is_channel
            self.cancel_loop(self.active_ncemo, cid)
            state = {'running': True}
            self.active_ncemo[cid] = state

            async def _ncemo(s=state, c=cid, ch=is_ch):
                while s['running']:
                    title = f"{base} {random.choice(GCNC_EMOJIS)}"
                    try:
                        ent = await self.client.get_input_entity(c)
                        if ch: await self.client(EditTitleRequest(channel=ent, title=title))
                        else:  await self.client(EditChatTitleRequest(chat_id=c, title=title))
                        await asyncio.sleep(D_NCEMO + random.uniform(0, 0.3))
                    except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                    except ChatAdminRequiredError: break
                    except Exception: await asyncio.sleep(D_NCEMO)

            state['task'] = asyncio.create_task(_ncemo())
            await event.reply("✓  ncemo started")
            return

        if cmd == 'stopncemo':
            self.cancel_loop(self.active_ncemo, cid)
            await event.reply("✓  ncemo stopped")
            return

        if cmd == 'tagall':
            txt   = ' '.join(args) if args else ''
            is_ch = event.is_channel
            self.cancel_loop(self.active_tagall, cid)
            state = {'running': True}
            self.active_tagall[cid] = state

            async def _tagall(s=state, c=cid):
                try:
                    ent    = await self.client.get_input_entity(c)
                    members = await self.client.get_participants(ent, limit=200)
                except Exception:
                    members = []
                while s['running']:
                    for member in members:
                        if not s['running']: break
                        if getattr(member, 'bot', False): continue
                        try:
                            name  = member.first_name or str(member.id)
                            msg_t = f"{txt} " if txt else ''
                            await self.client.send_message(
                                c, f"{msg_t}",
                                formatting_entities=[
                                    MessageEntityMentionName(offset=len(msg_t), length=len(name), user_id=member.id)
                                ]
                            )
                            await asyncio.sleep(D_TAGALL)
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except Exception: pass

            state['task'] = asyncio.create_task(_tagall())
            await event.reply("✓  tagall started")
            return

        if cmd == 'stoptagall':
            self.cancel_loop(self.active_tagall, cid)
            await event.reply("✓  tagall stopped")
            return

        # ── MODERATION ────────────────────────────────────────────────────────

        if cmd == 'ban':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            ent = await self.client.get_input_entity(cid)
            await self.client(EditBannedRequest(
                channel=ent, participant=t,
                banned_rights=ChatBannedRights(until_date=None, view_messages=True),
            ))
            await event.reply(f"✓  banned  //  [{t}]")
            return

        if cmd == 'unban':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            ent = await self.client.get_input_entity(cid)
            await self.client(EditBannedRequest(
                channel=ent, participant=t, banned_rights=ChatBannedRights(until_date=None),
            ))
            await event.reply(f"✓  unbanned  //  [{t}]")
            return

        if cmd == 'kick':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            ent = await self.client.get_input_entity(cid)
            await self.client(EditBannedRequest(
                channel=ent, participant=t,
                banned_rights=ChatBannedRights(until_date=None, view_messages=True),
            ))
            await asyncio.sleep(0.3)
            await self.client(EditBannedRequest(
                channel=ent, participant=t, banned_rights=ChatBannedRights(until_date=None),
            ))
            await event.reply(f"✓  kicked  //  [{t}]")
            return

        if cmd == 'mute':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            ent = await self.client.get_input_entity(cid)
            await self.client(EditBannedRequest(
                channel=ent, participant=t,
                banned_rights=ChatBannedRights(until_date=None, send_messages=True),
            ))
            await event.reply(f"✓  muted  //  [{t}]")
            return

        if cmd == 'unmute':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            ent = await self.client.get_input_entity(cid)
            await self.client(EditBannedRequest(
                channel=ent, participant=t, banned_rights=ChatBannedRights(until_date=None),
            ))
            await event.reply(f"✓  unmuted  //  [{t}]")
            return

        if cmd == 'promote':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            ent = await self.client.get_input_entity(cid)
            await self.client(EditAdminRequest(
                channel=ent, user_id=t,
                admin_rights=ChatAdminRights(
                    change_info=True, post_messages=True, edit_messages=True,
                    delete_messages=True, ban_users=True, invite_users=True,
                    pin_messages=True, add_admins=False,
                ), rank='Admin',
            ))
            await event.reply(f"✓  promoted  //  [{t}]")
            return

        if cmd == 'demote':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply to someone or give id/@"); return
            ent = await self.client.get_input_entity(cid)
            await self.client(EditAdminRequest(
                channel=ent, user_id=t, admin_rights=ChatAdminRights(), rank='',
            ))
            await event.reply(f"✓  demoted  //  [{t}]")
            return

        if cmd == 'pin':
            if not event.is_reply: await event.reply("╳  reply to a message"); return
            rep = await event.get_reply_message()
            if rep:
                await self.client(UpdatePinnedMessageRequest(peer=cid, id=rep.id))
                await event.reply("✓  pinned")
            return

        if cmd == 'unpin':
            await self.client(UpdatePinnedMessageRequest(peer=cid, id=0))
            await event.reply("✓  unpinned")
            return

        if cmd == 'slowmode':
            secs = int(args[0]) if args and args[0].isdigit() else 0
            ent  = await self.client.get_input_entity(cid)
            await self.client(ToggleSlowModeRequest(channel=ent, seconds=secs))
            await event.reply(f"✓  slowmode  →  {secs}s")
            return

        if cmd == 'lock':
            ent = await self.client.get_input_entity(cid)
            await self.client(EditChatDefaultBannedRightsRequest(
                peer=ent,
                banned_rights=ChatBannedRights(until_date=None, send_messages=True),
            ))
            self.locked_chats.add(cid)
            await event.reply("✓  chat locked")
            return

        if cmd == 'unlock':
            ent = await self.client.get_input_entity(cid)
            await self.client(EditChatDefaultBannedRightsRequest(
                peer=ent, banned_rights=ChatBannedRights(until_date=None),
            ))
            self.locked_chats.discard(cid)
            await event.reply("✓  chat unlocked")
            return

        if cmd == 'purge':
            t     = await self.get_target(event, args)
            st    = await event.reply("¥$BÖT  //  purging…")
            count = 0
            async for msg in self.client.iter_messages(cid, from_user=t or event.sender_id, limit=500):
                try:
                    await msg.delete()
                    count += 1
                    await asyncio.sleep(0.05)
                except Exception:
                    pass
            await st.edit(f"✓  purged  //  {count} messages")
            return

        if cmd == 'clear':
            n  = min(int(args[0]) if args and args[0].isdigit() else 100, 500)
            st = await event.reply(f"¥$BÖT  //  clearing {n}…")
            deleted = 0
            async for msg in self.client.iter_messages(cid, limit=n + 1):
                if msg.id == st.id: continue
                try:
                    await msg.delete()
                    deleted += 1
                    await asyncio.sleep(0.05)
                except Exception:
                    pass
            try: await st.edit(f"✓  cleared  //  {deleted} messages")
            except Exception: pass
            return

        # ── MUTEALL / UNMUTEALL / DEMOTEALL ──────────────────────────────────

        if cmd == 'muteall':
            ent = await self.client.get_input_entity(cid)
            st  = await event.reply("¥$BÖT  //  muting all…")
            try:
                result = await self.client(GetParticipantsRequest(
                    channel=ent, filter=ChannelParticipantsAdmins(), offset=0, limit=200, hash=0,
                ))
                admin_ids = {u.id for u in result.users}
            except Exception:
                admin_ids = set()
            muted = skipped = 0
            async for member in self.client.iter_participants(cid, limit=500):
                if member.id in admin_ids or getattr(member, 'bot', False) or member.id == self.bot_user_id:
                    skipped += 1; continue
                try:
                    await self.client(EditBannedRequest(
                        channel=ent, participant=member.id,
                        banned_rights=ChatBannedRights(until_date=None, send_messages=True),
                    ))
                    muted += 1
                    await asyncio.sleep(0.5)
                except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                except Exception: skipped += 1
            await st.edit(f"✓  muteall done  //  {muted} muted  //  {skipped} skipped")
            return

        if cmd == 'unmuteall':
            ent = await self.client.get_input_entity(cid)
            st  = await event.reply("¥$BÖT  //  unmuting all…")
            unmuted = skipped = 0
            async for member in self.client.iter_participants(cid, limit=500):
                if getattr(member, 'bot', False) or member.id == self.bot_user_id:
                    skipped += 1; continue
                try:
                    await self.client(EditBannedRequest(
                        channel=ent, participant=member.id,
                        banned_rights=ChatBannedRights(until_date=None),
                    ))
                    unmuted += 1
                    await asyncio.sleep(0.5)
                except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                except Exception: skipped += 1
            await st.edit(f"✓  unmuteall done  //  {unmuted} unmuted  //  {skipped} skipped")
            return

        if cmd == 'demoteall':
            ent = await self.client.get_input_entity(cid)
            st  = await event.reply("¥$BÖT  //  demoting all admins…")
            try:
                adm  = await self.client(GetParticipantsRequest(
                    channel=ent, filter=ChannelParticipantsAdmins(), offset=0, limit=200, hash=0,
                ))
                done = failed = 0
                for u in adm.users:
                    if u.id == self.bot_user_id: continue
                    try:
                        await self.client(EditAdminRequest(
                            channel=ent, user_id=u.id, admin_rights=ChatAdminRights(), rank='',
                        ))
                        done += 1
                        await asyncio.sleep(0.5)
                    except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                    except Exception: failed += 1
                await st.edit(f"✓  demoteall done  //  {done} demoted  //  {failed} failed")
            except Exception as ex:
                await st.edit(f"╳  {str(ex)[:80]}")
            return

        # ── INFO ──────────────────────────────────────────────────────────────

        if cmd == 'id':
            if event.is_reply:
                rep = await event.get_reply_message()
                await event.reply(
                    f"── ID ──\n  user id:  {rep.sender_id}\n  chat id:  {cid}\n  msg id:  {rep.id}"
                )
            else:
                await event.reply(f"── ID ──\n  chat id:  {cid}\n  your id:  {event.sender_id}")
            return

        if cmd == 'info':
            t = await self.get_target(event, args) or event.sender_id
            try:
                user = await self.client.get_entity(t)
                full = await self.client(GetFullUserRequest(t))
                try:    bio = full.full_user.about or '—'
                except: bio = getattr(full, 'about', '') or '—'
                uname = f"@{user.username}" if getattr(user, 'username', None) else '—'
                name  = f"{user.first_name or ''} {user.last_name or ''}".strip() or '—'
                await event.reply('\n'.join([
                    "── user info ──",
                    f"  name      :  {name}",
                    f"  username  :  {uname}",
                    f"  id        :  {user.id}",
                    f"  status    :  {status_str(user)}",
                    f"  bio       :  {bio}",
                    f"  bot       :  {'yes' if getattr(user, 'bot', False) else 'no'}",
                    f"  premium   :  {'yes' if getattr(user, 'premium', False) else 'no'}",
                ]))
            except Exception as ex:
                await event.reply(f"╳  {str(ex)[:60]}")
            return

        if cmd == 'chatinfo':
            try:
                chat    = await self.client.get_entity(cid)
                title   = getattr(chat, 'title', '—')
                uname   = f"@{chat.username}" if getattr(chat, 'username', None) else '—'
                is_bc   = isinstance(chat, Channel) and getattr(chat, 'broadcast', False)
                ctype   = 'channel' if is_bc else ('supergroup' if isinstance(chat, Channel) else 'group')
                members = getattr(chat, 'participants_count', '—')
                await event.reply('\n'.join([
                    "── chat info ──",
                    f"  title   :  {title}",
                    f"  type    :  {ctype}",
                    f"  uname   :  {uname}",
                    f"  members :  {members}",
                    f"  id      :  {cid}",
                ]))
            except Exception as ex:
                await event.reply(f"╳  {str(ex)[:60]}")
            return

        if cmd == 'admins':
            try:
                ent    = await self.client.get_input_entity(cid)
                result = await self.client(GetParticipantsRequest(
                    channel=ent, filter=ChannelParticipantsAdmins(), offset=0, limit=100, hash=0,
                ))
                lines = ["── admins ──"]
                for u in result.users:
                    name = f"{u.first_name or ''} {u.last_name or ''}".strip()
                    tag  = f" @{u.username}" if u.username else ''
                    lines.append(f"  {name}{tag}  [{u.id}]")
                await event.reply('\n'.join(lines))
            except Exception as ex:
                await event.reply(f"╳  {str(ex)[:60]}")
            return

        if cmd == 'listtargets':
            active = [(uid, v) for uid, v in self.active_replies.items() if not v['stop']]
            if not active: await event.reply("no active swipe targets"); return
            lines = ["── swipe targets ──"]
            for uid, v in active:
                txt = f"  custom: {v['custom_text']}" if v['custom_text'] else '  curse rotation'
                lines.append(f"  [{uid}]  {'super' if v['super'] else 'normal'}{txt}")
            await event.reply('\n'.join(lines))
            return

        if cmd == 'listspams':
            active = [k for k, v in self.active_spams.items() if v.get('running')]
            await event.reply("── spam chats ──\n" + '\n'.join(f"  {c}" for c in active)
                              if active else "no active spams")
            return

        if cmd == 'listreacts':
            if not self.react_chats: await event.reply("no active react chats"); return
            lines = ["── react chats ──"]
            for chat_id, cfg in self.react_chats.items():
                mode = f"targeted [{', '.join(str(x) for x in cfg['targets'])}]" if cfg['targeted'] else "universal"
                lines.append(f"  [{chat_id}]  {cfg['emoji']}  {mode}")
            await event.reply('\n'.join(lines))
            return

        # ── AUTOMATION ────────────────────────────────────────────────────────

        if cmd == 'antilink':
            mode = args[0].lower() if args else ''
            if mode == 'on':
                self.antilink_chats.add(cid); self._save_antilink()
                await event.reply("✓  antilink on")
            elif mode == 'off':
                self.antilink_chats.discard(cid); self._save_antilink()
                await event.reply("✓  antilink off")
            else:
                await event.reply(f"╳  {self.prefix}antilink on/off  //  currently {'on' if cid in self.antilink_chats else 'off'}")
            return

        if cmd == 'welcome':
            if not args: await event.reply(f"╳  give welcome text  //  {name} = user's name"); return
            self.welcome_msgs[cid] = ' '.join(args); self._save_welcome()
            await event.reply("✓  welcome message set")
            return

        if cmd == 'unwelcome':
            self.welcome_msgs.pop(cid, None); self._save_welcome()
            await event.reply("✓  welcome disabled")
            return

        if cmd == 'afk':
            self.afk_mode   = True
            self.afk_reason = ' '.join(args) if args else ''
            self.afk_since  = time.time()
            self._afk_mention = f"@{self.me.username}".lower() if (self.me and self.me.username) else None
            await event.reply("✓  AFK" + (f"  //  {self.afk_reason}" if self.afk_reason else ""))
            return

        if cmd == 'unafk':
            self.afk_mode = False
            elapsed = int(time.time() - self.afk_since) if self.afk_since else 0
            mins, secs = divmod(elapsed, 60)
            await event.reply(f"✓  back  //  AFK for {'%dm %ds' % (mins, secs) if mins else '%ds' % secs}")
            return

        if cmd == 'schedule':
            if len(args) < 2 or not args[0].isdigit():
                await event.reply(f"╳  {self.prefix}schedule [s] [text]"); return
            delay, text_s = int(args[0]), ' '.join(args[1:])
            await event.reply(f"✓  scheduled in {delay}s")
            async def _sched(): await asyncio.sleep(delay); await self.client.send_message(cid, text_s)
            asyncio.create_task(_sched())
            return

        if cmd == 'remind':
            if len(args) < 2 or not args[0].isdigit():
                await event.reply(f"╳  {self.prefix}remind [s] [text]"); return
            delay, text_r = int(args[0]), ' '.join(args[1:])
            await event.reply(f"✓  reminder in {delay}s")
            async def _remind():
                await asyncio.sleep(delay)
                await self.client.send_message(event.sender_id, f"⏰  {text_r}")
            asyncio.create_task(_remind())
            return

        # ── NOTES ─────────────────────────────────────────────────────────────

        if cmd == 'note':
            if len(args) < 2: await event.reply(f"╳  {self.prefix}note [name] [text]"); return
            self.notes[args[0].lower()] = ' '.join(args[1:])
            self._save_notes()
            await event.reply(f"✓  note saved  //  {args[0].lower()}")
            return

        if cmd == 'notes':
            if not self.notes: await event.reply("no notes saved yet"); return
            await event.reply("── notes ──\n" + '\n'.join(f"  {k}" for k in sorted(self.notes)))
            return

        if cmd == 'getnote':
            if not args: await event.reply("╳  give note name"); return
            note = self.notes.get(args[0].lower())
            await event.reply(f"── {args[0]} ──\n{note}" if note else f"╳  no note '{args[0]}'")
            return

        if cmd == 'delnote':
            if not args: await event.reply("╳  give note name"); return
            k = args[0].lower()
            if k in self.notes:
                del self.notes[k]; self._save_notes()
                await event.reply(f"✓  deleted  //  {k}")
            else:
                await event.reply(f"╳  no note '{k}'")
            return

        # ── API KEY MANAGEMENT ────────────────────────────────────────────────

        if cmd == 'addapikey':
            if not args:
                await event.reply(
                    "╳  usage: ¥addapikey YOUR_GROQ_KEY\n"
                    "  free key → console.groq.com → API Keys\n"
                    "  Groq keys start with: gsk_"
                ); return
            self.groq_api_key = args[0].strip()
            self._save_groq_key()
            masked = self.groq_api_key[:8] + '…' + self.groq_api_key[-4:]
            await event.reply(
                f"✓  Groq API key saved  //  {masked}\n"
                f"  jiya + roast mode ready ✓"
            )
            return

        if cmd == 'delapikey':
            self.groq_api_key = ''
            self._save_groq_key()
            await event.reply("✓  API key removed")
            return

        if cmd == 'viewapikey':
            if self.groq_api_key:
                masked = self.groq_api_key[:8] + '…' + self.groq_api_key[-4:]
                await event.reply(f"✓  Groq key set  //  {masked}")
            else:
                await event.reply(
                    "╳  no key set\n"
                    "  ¥addapikey YOUR_GROQ_KEY\n"
                    "  free key → console.groq.com → API Keys"
                )
            return

        # ── MEMORY VIEW / DELETE ───────────────────────────────────────────────

        if cmd == 'memview':
            if not self._life_memory:
                await event.reply(
                    "📭  memory.json is empty\n"
                    "  jiya learns facts from your messages automatically.\n"
                    "  you can also say \"remember that...\" to her directly."
                )
                return
            lines = []
            for i, fact in enumerate(self._life_memory, 1):
                lines.append(f"  {i:>2}.  {fact}")
            header  = f"🧠  jiya's memory  —  {len(self._life_memory)} fact(s)\n"
            header += "─" * 36 + "\n"
            footer  = "\n─" * 1 + "─" * 35 + "\n"
            footer += f"  ¥memdelete <n>  — remove fact by number\n"
            footer += f"  ¥memdelete all  — wipe everything"
            body    = "\n".join(lines)
            await event.reply(header + body + footer)
            return

        if cmd == 'memdelete':
            if not self._life_memory:
                await event.reply("╳  memory is already empty"); return
            arg = args[0].lower() if args else ''
            if arg == 'all':
                count = len(self._life_memory)
                self._life_memory.clear()
                self._save_life_memory()
                await event.reply(f"🗑  wiped all {count} fact(s) from memory.json")
                return
            try:
                idx = int(arg) - 1
                if idx < 0 or idx >= len(self._life_memory):
                    raise ValueError
            except (ValueError, IndexError):
                await event.reply(
                    f"╳  bad index — use a number from 1 to {len(self._life_memory)}\n"
                    "  or  ¥memdelete all  to wipe everything"
                ); return
            removed = self._life_memory.pop(idx)
            self._save_life_memory()
            await event.reply(f"🗑  removed: \"{removed}\"")
            return

        # ── PANEL / MODEL COMMANDS ────────────────────────────────────────────

        if cmd == 'panel':
            models     = self._GROQ_MODELS
            cur_model  = models[getattr(self, '_gemini_model_idx', 0) % len(models)]
            key_status = f"set ✓  ({self.groq_api_key[:8]}…)" if self.groq_api_key else "not set ✗"
            swipe_n    = len([v for v in self.active_replies.values() if not v['stop']])
            roast_n    = sum(len(v) for v in self.roast_targets.values())
            spam_n     = len([v for v in self.active_spams.values() if v.get('running')])
            flood_n    = len([v for v in self.active_floods.values() if v.get('running')])
            jiya_s     = "ON  ✓" if self.jiya_active else "off"
            afk_s      = "ON  ✓" if self.afk_mode    else "off"
            spam_gd    = "ON  ✓" if getattr(self, 'ai_spam_enabled', True) else "off"
            lines = [
                "🎛  control panel",
                "─" * 36,
                f"  jiya mode    :  {jiya_s}",
                f"  afk          :  {afk_s}",
                f"  prefix       :  {self.prefix}",
                "─" * 36,
                f"  groq model   :  {cur_model}",
                f"  api key      :  {key_status}",
                f"  ai spam guard:  {spam_gd}",
                "─" * 36,
                f"  swipe targets:  {swipe_n}",
                f"  roast targets:  {roast_n}",
                f"  active spams :  {spam_n}",
                f"  active floods:  {flood_n}",
                "─" * 36,
                "  ¥listmodels           list all models",
                "  ¥setmodel [name]      switch model",
                "  ¥aispam on/off        toggle ai spam guard",
                "  ¥memview              jiya's memory",
            ]
            await event.reply('\n'.join(lines))
            return

        if cmd == 'listmodels':
            cur_idx = getattr(self, '_gemini_model_idx', 0) % len(self._GROQ_MODELS)
            lines   = ["📋  available groq models", "─" * 36]
            for i, m in enumerate(self._GROQ_MODELS):
                marker = "  ●" if i == cur_idx else "  ○"
                lines.append(f"{marker}  {i + 1}.  {m}")
            lines += [
                "─" * 36,
                "  ¥setmodel [name or number]",
                "  models rotate automatically on rate-limit",
            ]
            await event.reply('\n'.join(lines))
            return

        if cmd == 'setmodel':
            if not args:
                await event.reply(
                    "╳  usage: ¥setmodel [name or number]\n"
                    "  run ¥listmodels to see options"
                ); return
            arg     = args[0].strip()
            models  = self._GROQ_MODELS
            new_idx = None
            # accept number
            if arg.isdigit():
                n = int(arg) - 1
                if 0 <= n < len(models):
                    new_idx = n
            # accept partial name match
            if new_idx is None:
                argl = arg.lower()
                for i, m in enumerate(models):
                    if argl in m.lower():
                        new_idx = i
                        break
            if new_idx is None:
                await event.reply(
                    f"╳  model not found: {arg}\n"
                    "  run ¥listmodels to see options"
                ); return
            self._gemini_model_idx = new_idx
            self._save_groq_key()
            chosen = models[new_idx]
            await event.reply(
                f"✓  model set  //  {chosen}\n"
                "  persisted — survives restarts\n"
                "  will still auto-fallback on rate-limit"
            )
            return

        # ── AI SPAM GUARD TOGGLE ──────────────────────────────────────────────

        if cmd == 'aispam':
            arg = args[0].lower() if args else ''
            if arg == 'on':
                self.ai_spam_enabled = True
                self._save_groq_key()
                await event.reply(
                    "✓  AI spam guard  ON\n"
                    "  jiya + roast skip users sending >3 msgs in 10s"
                )
            elif arg == 'off':
                self.ai_spam_enabled = False
                self._save_groq_key()
                await event.reply(
                    "✓  AI spam guard  OFF\n"
                    "  jiya + roast will reply to every message (⚠ token burn risk)"
                )
            else:
                status = "ON" if getattr(self, 'ai_spam_enabled', True) else "OFF"
                await event.reply(
                    f"  AI spam guard  :  {status}\n"
                    "  ¥aispam on    — enable  (skip spammers)\n"
                    "  ¥aispam off   — disable (reply to all)"
                )
            return

        # ── ROAST MODE ────────────────────────────────────────────────────────

        if cmd == 'roast':
            if not self.groq_api_key:
                await event.reply(
                    "╳  no API key set\n"
                    "  ¥addapikey YOUR_GROQ_KEY\n"
                    "  free key → console.groq.com → API Keys"
                ); return
            targets: set[int] = set()
            if event.is_reply:
                rep = await event.get_reply_message()
                if rep and rep.sender_id: targets.add(rep.sender_id)
            for a in args:
                if a.startswith('@'):
                    try:
                        u = await self.client.get_entity(a.lstrip('@'))
                        targets.add(u.id)
                    except Exception: pass
                elif a.lstrip('-').isdigit():
                    try:
                        u = await self.client.get_entity(int(a))
                        targets.add(u.id)
                    except Exception:
                        targets.add(int(a))
            if not targets:
                await event.reply("╳  give a target: reply / @user / user_id"); return
            existing = self.roast_targets.setdefault(cid, set())
            existing.update(targets)
            names = ', '.join(f'[{t}]' for t in targets)
            await event.reply(
                f"✓  roast mode 🔥  //  targeting {names}\n"
                f"  active targets: {len(existing)}\n"
                f"  stop with ¥stoproast"
            )
            return

        if cmd == 'rroast':
            # stealth variant — deletes command + confirmation immediately
            if not self.groq_api_key:
                try: await event.delete()
                except Exception: pass
                return
            targets: set[int] = set()
            if event.is_reply:
                try:
                    rep = await event.get_reply_message()
                    if rep and rep.sender_id: targets.add(rep.sender_id)
                except Exception: pass
            for a in args:
                if a.startswith('@'):
                    try:
                        u = await self.client.get_entity(a.lstrip('@'))
                        targets.add(u.id)
                    except Exception: pass
                elif a.lstrip('-').isdigit():
                    try: targets.add(int(a))
                    except Exception: pass
            if not targets:
                try: await event.delete()
                except Exception: pass
                return
            existing = self.roast_targets.setdefault(cid, set())
            existing.update(targets)
            # delete command message, flash ✓ for 300ms then delete trace
            try: await event.delete()
            except Exception: pass
            confirm = None
            try:
                confirm = await self.client.send_message(cid, '✓')
                await asyncio.sleep(0.3)
            except Exception: pass
            finally:
                if confirm:
                    try: await confirm.delete()
                    except Exception: pass
            return

        if cmd == 'stoproast':
            count = len(self.roast_targets.pop(cid, set()))
            self.roast_memory.pop(cid, None)   # wipe roast session history
            await event.reply(f"✓  roast mode off  //  {count} target(s) released  //  memory cleared")
            return

        # ── JIYA MODE ─────────────────────────────────────────────────────────

        if cmd == 'jiyaon':
            if not self.groq_api_key:
                await event.reply(
                    "╳  set API key first\n"
                    "  ¥addapikey YOUR_GROQ_KEY\n"
                    "  free key → console.groq.com → API Keys"
                ); return
            self.jiya_active = True
            self.jiya_chat_whitelist.clear()   # ← universal mode: talk everywhere
            if not self._jiya_proactive_task or self._jiya_proactive_task.done():
                self._jiya_proactive_task = asyncio.create_task(self._jiya_proactive_loop())
            self._jiya_save_memory()
            await event.reply(
                "✓  jiya online 🌸  (universal mode — talks in all chats)\n"
                "  ¥jiyachaton  — limit her to specific chats only\n"
                "  ¥jiyaoff     — fully offline\n"
                "  ¥jiyadebug ¥panel ¥setmodel ¥aispam ¥memview ¥memdelete"
            )
            return

        if cmd == 'jiyachaton':
            if not self.groq_api_key:
                await event.reply(
                    "╳  set API key first\n"
                    "  ¥addapikey YOUR_GROQ_KEY"
                ); return
            cid_here = event.chat_id
            self.jiya_chat_whitelist.add(cid_here)
            self.jiya_active = True
            if not self._jiya_proactive_task or self._jiya_proactive_task.done():
                self._jiya_proactive_task = asyncio.create_task(self._jiya_proactive_loop())
            self._jiya_save_memory()
            count = len(self.jiya_chat_whitelist)
            await event.reply(
                f"✓  jiya dedicated to THIS chat 🎀\n"
                f"  she will ONLY reply in {count} whitelisted chat(s)\n"
                f"  run ¥jiyachaton in another chat to add it too\n"
                f"  ¥jiyaon  → universal mode (removes restriction)\n"
                f"  ¥jiyaoff → fully offline + resets whitelist"
            )
            return

        if cmd == 'jiyaoff':
            self.jiya_active = False
            self.jiya_chat_whitelist.clear()   # ← reset whitelist too
            if self._jiya_proactive_task and not self._jiya_proactive_task.done():
                self._jiya_proactive_task.cancel()
            self._jiya_save_memory()
            await event.reply(f"✓  jiya offline 💤  whitelist cleared. all {self.prefix} commands restored.")
            return

        if cmd == 'stopcatch':
            if self.pokemon_catching:
                self._pokemon_stop_flag = True
                self._pokemon_catch_event.set()   # unblock the waiting loop
                await event.reply("✓  stopping catch loop..")
            else:
                await event.reply("no active catch loop running")
            return

        if cmd == 'jiyadebug':
            lines: list[str] = ["── ¥jiyadebug report ──"]

            key = self.groq_api_key
            if not key:
                lines.append("✗  API key   : NOT SET")
                lines.append("   → ¥addapikey YOUR_GROQ_KEY")
                lines.append("   → get free key: console.groq.com → API Keys")
                await event.reply('\n'.join(lines))
                return
            else:
                masked = key[:8] + '…' + key[-4:]
                if not key.startswith('gsk_'):
                    lines.append(f"⚠  API key   : {masked}  ← not a Groq key (gsk_ expected)")
                elif len(key) < 20:
                    lines.append(f"✗  API key   : {masked}  ← too short")
                    await event.reply('\n'.join(lines))
                    return
                else:
                    lines.append(f"✓  API key   : {masked}")

            lines.append(f"…  testing Groq API ({len(self._GROQ_MODELS)} models)…")
            status_msg = await event.reply('\n'.join(lines))

            # preserve user's model choice — test without resetting
            old_idx = getattr(self, '_gemini_model_idx', 0)
            test_reply = await self._call_gemini(
                system_prompt="Reply with exactly: OK",
                openai_history=[], user_text="say OK",
                max_tokens=10, temperature=0.1,
            )

            if test_reply:
                working_model = self._GROQ_MODELS[getattr(self, '_gemini_model_idx', 0)]
                lines.append(f"✓  API call  : OK — model: {working_model}")
                lines.append(f"   raw: {test_reply[:60]}")
            else:
                self._gemini_model_idx = old_idx  # restore on full failure
                lines.append("✗  API call  : FAILED — all models errored")
                try:
                    with open('data/jiya_errors.log', 'r', encoding='utf-8') as f:
                        err_lines = [l.rstrip() for l in f.readlines() if l.strip()]
                    for el in err_lines[-5:]:
                        lines.append(f"   * {el.lstrip('[').strip()}")
                except FileNotFoundError:
                    lines.append("   (no error log — check internet)")

            lines.append(f"{'✓' if self.jiya_active else '✗'}  jiya active: {self.jiya_active}")
            lines.append(f"✓  people known: {len(self.jiya_person_mem)}")
            lines.append(f"✓  life memories: {len(self._life_memory)}")
            lines.append("─────")
            if test_reply and self.jiya_active:
                lines.append("✓  everything OK — she should reply normally")
            elif test_reply:
                lines.append("✓  API works — run ¥jiyaon to activate her")
            else:
                lines.append("✗  API not working — check errors above")

            try: await status_msg.edit('\n'.join(lines))
            except Exception: await event.reply('\n'.join(lines))
            return

        # ── BOT FLEET ─────────────────────────────────────────────────────────

        if cmd == 'addbot':
            if not args: await event.reply(f"╳  {self.prefix}addbot [token]"); return
            token  = args[0]
            status = await event.reply("¥$BÖT  //  connecting…")
            try:
                idx    = len(self.fleet_bots) + 1
                c      = TelegramClient(f'fleet_bot_{idx}', API_ID, API_HASH)
                await c.start(bot_token=token)
                bot_me = await c.get_me()
                name   = f"¥$BÖT {idx}"
                uname  = f"@{bot_me.username}" if bot_me.username else str(bot_me.id)
                try:
                    _http_requests.post(
                        f'https://api.telegram.org/bot{token}/setMyName',
                        json={'name': name}, timeout=10,
                    )
                except Exception: pass
                try:
                    owner_photos = await self.client.get_profile_photos(self.me.id)
                    if owner_photos:
                        pfp_tmp   = f'data/fleet_pfp_tmp_{idx}.jpg'
                        await self.client.download_media(owner_photos[0], pfp_tmp)
                        bot_input = await self.client.get_input_entity(bot_me.username or bot_me.id)
                        uploaded  = await self.client.upload_file(pfp_tmp)
                        await self.client(UploadProfilePhotoRequest(file=uploaded, bot=bot_input))
                        try: os.remove(pfp_tmp)
                        except: pass
                except Exception: pass
                self.fleet_bots.append({
                    'token': token, 'name': name, 'index': idx,
                    'username': bot_me.username or '', 'client': c,
                })
                self._save_fleet()
                self._bust_live_cache()
                await status.edit(f"✓  {name}  //  {uname}  //  fleet #{idx}")
            except Exception as ex:
                await status.edit(f"╳  {str(ex)[:80]}")
            return

        if cmd == 'listbots':
            if not self.fleet_bots:
                await event.reply(f"no fleet bots — {self.prefix}addbot [token]"); return
            lines = ["── ¥$BÖT fleet ──"]
            for b in self.fleet_bots:
                c = b.get('client')
                lines.append(f"  {b['index']}.  {b['name']}  {'🟢' if c and c.is_connected() else '🔴'}")
            await event.reply('\n'.join(lines))
            return

        if cmd == 'delbot':
            if not args or not args[0].isdigit():
                await event.reply(f"╳  {self.prefix}delbot [number]"); return
            n      = int(args[0])
            target = next((b for b in self.fleet_bots if b['index'] == n), None)
            if not target:
                await event.reply(f"╳  no fleet bot #{n}"); return
            c = target.get('client')
            if c:
                try: await c.disconnect()
                except: pass
            self.fleet_bots.remove(target)
            self._save_fleet()
            self._bust_live_cache()
            await event.reply(f"✓  bot #{n} removed")
            return

        if cmd == 'addbots':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            st      = await event.reply(f"¥$BÖT  //  inviting {len(live)} bot(s)…")
            invited = 0
            ent     = await self.client.get_input_entity(cid)
            for b in live:
                try:
                    bot_me    = await b['client'].get_me()
                    bot_input = await self.client.get_input_entity(bot_me.username or bot_me.id)
                    await self.client(InviteToChannelRequest(channel=ent, users=[bot_input]))
                    invited += 1
                    await asyncio.sleep(0.8)
                except Exception: pass
            await st.edit(f"✓  invited {invited}/{len(live)}")
            return

        if cmd == 'promotebots':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            st                    = await event.reply(f"¥$BÖT  //  promoting {len(live)} bot(s)…")
            chat_entity           = await self.client.get_entity(cid)
            is_supergroup_channel = isinstance(chat_entity, Channel)
            rights = ChatAdminRights(
                change_info=True, post_messages=True, edit_messages=True,
                delete_messages=True, ban_users=True, invite_users=True,
                pin_messages=True, add_admins=False, manage_call=False,
            )
            done = failed = 0
            errors: list[str] = []
            raw_cid = abs(cid)

            # Build ordered list of promoter clients: main userbot first, then bots
            async def _resolve_bot_input(promoter_client, bot_id):
                """Get correct InputUser for bot_id using promoter_client."""
                full = await promoter_client.get_entity(bot_id)
                return InputUser(user_id=full.id, access_hash=full.access_hash)

            async def _do_promote(promoter_client, bot_input):
                if is_supergroup_channel:
                    ent = await promoter_client.get_input_entity(cid)
                    await promoter_client(EditAdminRequest(
                        channel=ent, user_id=bot_input, admin_rights=rights, rank='¥$BÖT',
                    ))
                else:
                    await promoter_client(EditChatAdminRequest(
                        chat_id=raw_cid, user_id=bot_input, is_admin=True,
                    ))

            async def _promote_one(b):
                nonlocal done, failed
                try:
                    bot_me = await b['client'].get_me()
                except Exception as ex:
                    failed += 1; errors.append(f"#{b['index']}: get_me failed: {str(ex)[:40]}"); return

                # Try main client first, then each fleet bot as promoter
                promoters = [self.client] + [
                    pb['client'] for pb in live
                    if pb is not b and pb.get('client') and pb['client'].is_connected()
                ]
                last_err = None
                for promoter in promoters:
                    try:
                        bot_input = await _resolve_bot_input(promoter, bot_me.id)
                        await _do_promote(promoter, bot_input)
                        done += 1
                        await asyncio.sleep(1.2)
                        return
                    except FloodWaitError as e:
                        await asyncio.sleep(e.seconds + FLOOD_BUF)
                        try:
                            bot_input = await _resolve_bot_input(promoter, bot_me.id)
                            await _do_promote(promoter, bot_input)
                            done += 1
                            await asyncio.sleep(1.2)
                            return
                        except Exception as ex2:
                            last_err = ex2
                    except Exception as ex:
                        last_err = ex
                failed += 1
                errors.append(f"#{b['index']}: {str(last_err)[:50]}")

            for b in live:
                await _promote_one(b)
            msg = f"✓  promotebots  //  {done}/{len(live)} promoted"
            if errors: msg += "\n╳  failed:\n" + '\n'.join(f"  {e}" for e in errors)
            await st.edit(msg)
            return

        if cmd == 'botpfp':
            if not self.fleet_bots: await event.reply("╳  no fleet bots"); return
            pfp_tmp = 'data/fleet_pfp_bulk.jpg'
            try:
                if event.is_reply:
                    rep = await event.get_reply_message()
                    if not (rep and rep.media):
                        await event.reply("╳  reply to a photo/image to use it as PFP"); return
                    await self.client.download_media(rep, pfp_tmp)
                else:
                    photos = await self.client.get_profile_photos(self.me.id)
                    if not photos: await event.reply("╳  you have no pfp"); return
                    await self.client.download_media(photos[0], pfp_tmp)
                st   = await event.reply(f"¥$BÖT  //  updating PFP…")
                done = 0
                for b in self.fleet_bots:
                    c = b.get('client')
                    if not c or not c.is_connected(): continue
                    try:
                        bot_me   = await c.get_me()
                        # Re-upload for each bot (InputFile may be single-use per-bot call)
                        up       = await self.client.upload_file(pfp_tmp)
                        # get_entity gives us the full access_hash reliably
                        full_ent = await self.client.get_entity(bot_me.id)
                        bot_inp  = InputUser(user_id=full_ent.id, access_hash=full_ent.access_hash)
                        await self.client(UploadProfilePhotoRequest(file=up, bot=bot_inp))
                        done += 1
                        await asyncio.sleep(1.0)
                    except Exception as _bpfp_ex:
                        logger.warning("botpfp bot#%s err=%s", b.get('index'), str(_bpfp_ex)[:80])
                try: os.remove(pfp_tmp)
                except: pass
                await st.edit(f"✓  PFP updated  //  {done}/{len(self.fleet_bots)}")
            except Exception as ex:
                await event.reply(f"╳  {str(ex)[:60]}")
            return

        if cmd == 'botname':
            if not self.fleet_bots: await event.reply("╳  no fleet bots"); return
            st   = await event.reply(f"¥$BÖT  //  renaming {len(self.fleet_bots)} bot(s)…")
            done = 0
            for b in self.fleet_bots:
                if not (b.get('client') and b['client'].is_connected()): continue
                try:
                    r = _http_requests.post(
                        f"https://api.telegram.org/bot{b['token']}/setMyName",
                        json={'name': b['name']}, timeout=10,
                    )
                    if r.json().get('ok'): done += 1
                    await asyncio.sleep(0.8)
                except Exception: pass
            await st.edit(f"✓  renamed  //  {done}/{len(self.fleet_bots)}")
            return

        if cmd == 'botdelay':
            if not args or not args[0].replace('.', '', 1).isdigit():
                await event.reply(f"current delay: {self.fleet_bot_delay}s\n╳  {self.prefix}botdelay [s]"); return
            self.fleet_bot_delay = max(0.001, float(args[0]))
            self._jsave('fleet_delay.json', {'delay': self.fleet_bot_delay})
            await event.reply(f"✓  bot delay  →  {self.fleet_bot_delay}s")
            return

        # ── BSWIPE ────────────────────────────────────────────────────────────

        if cmd in ('bswipe', 'sbswipe'):
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            t = await self.get_target(event, args)
            if event.is_reply: custom_args = args
            elif t and args:
                custom_args = args[1:] if (args[0].lstrip('-').isdigit() or args[0].startswith('@')) else args
            else:
                custom_args = args if not t else []
            custom   = ' '.join(custom_args) if custom_args else None
            is_super = cmd == 'sbswipe'
            hits     = 5 if is_super else 1
            if t:
                sw = self.fleet_swipes.setdefault(
                    cid, {'targets': set(), 'super': is_super, 'custom_text': custom, 'stop': False},
                )
                sw['stop'] = False; sw['super'] = is_super; sw['custom_text'] = custom
                if sw['targets'] is None: sw['targets'] = set()
                sw['targets'].add(t)
                mode = f"targeted [{t}]  //  {hits} hits"
            else:
                self.fleet_swipes[cid] = {'targets': None, 'super': is_super, 'custom_text': custom, 'stop': False}
                mode = f"sky (anyone)  //  {hits} hits"
            txt_mode = f"custom: {custom}" if custom else "curse rotation"
            await event.reply(f"✓  {'sbswipe' if is_super else 'bswipe'}  //  {mode}  //  {txt_mode}  //  {len(live)} bot(s)")
            return

        if cmd == 'bswipespam':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            if not event.is_reply:
                await event.reply(f"╳  reply to a message first  //  {self.prefix}bswipespam [text?]"); return
            reply_msg = await event.get_reply_message()
            if not reply_msg: await event.reply("╳  could not get replied message"); return
            target_msg_id = reply_msg.id
            txt = ' '.join(args) if args else None
            self.cancel_loop(self.fleet_swipespams, cid)
            state = {'running': True}
            self.fleet_swipespams[cid] = state

            async def _bswipespam(s=state, c=cid, mid=target_msg_id):
                async def _one_bot_swipe(bc, offset):
                    await asyncio.sleep(offset)
                    while s['running']:
                        try:
                            await bc.send_message(c, txt or self.curse(), reply_to=mid)
                            await asyncio.sleep(self.fleet_bot_delay + random.uniform(0, 0.3))
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except Exception: await asyncio.sleep(1.0)
                bot_tasks = []
                for i, b in enumerate(live):
                    bc = b.get('client')
                    if not bc or not bc.is_connected(): continue
                    bot_tasks.append(asyncio.create_task(_one_bot_swipe(bc, i * 0.15)))
                s['bot_tasks'] = bot_tasks
                try:
                    await asyncio.gather(*bot_tasks, return_exceptions=True)
                except asyncio.CancelledError:
                    pass
                finally:
                    for t in bot_tasks:
                        if not t.done(): t.cancel()

            state['task'] = asyncio.create_task(_bswipespam())
            await event.reply(f"✓  bswipespam  //  {len(live)} bots  //  replying to #{target_msg_id}  //  {'custom' if txt else 'curse rotation'}")
            return

        if cmd == 'bstopswipespam':
            self.cancel_loop(self.fleet_swipespams, cid)
            await event.reply("✓  bswipespam stopped")
            return

        if cmd == 'bstopswipe':
            t  = await self.get_target(event, args)
            sw = self.fleet_swipes.get(cid)
            if sw:
                if t and sw['targets'] is not None:
                    sw['targets'].discard(t)
                    if not sw['targets']: sw['stop'] = True
                    await event.reply(f"✓  [{t}] released")
                else:
                    sw['stop'] = True
                    await event.reply("✓  bswipe stopped")
            else:
                await event.reply("╳  no bswipe active here")
            return

        if cmd == 'bstopallswipe':
            if cid in self.fleet_swipes: self.fleet_swipes[cid]['stop'] = True
            await event.reply("✓  all bswipe locks cleared")
            return

        # ── BOT SPAM ──────────────────────────────────────────────────────────

        if cmd == 'bspam':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            txt = ' '.join(args) if args else None
            self.cancel_loop(self.fleet_spams, cid)
            state = {'running': True}
            self.fleet_spams[cid] = state

            async def _bspam(s=state, c=cid):
                async def _one_bot(bc, offset):
                    await asyncio.sleep(offset)
                    while s['running']:
                        try:
                            await bc.send_message(c, txt or self.curse())
                            await asyncio.sleep(self.fleet_bot_delay + random.uniform(0, 0.3))
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except Exception: await asyncio.sleep(1.0)
                bot_tasks = []
                for i, b in enumerate(live):
                    bc = b.get('client')
                    if not bc or not bc.is_connected(): continue
                    bot_tasks.append(asyncio.create_task(_one_bot(bc, i * 0.15)))
                s['bot_tasks'] = bot_tasks
                try:
                    await asyncio.gather(*bot_tasks, return_exceptions=True)
                except asyncio.CancelledError:
                    pass
                finally:
                    for t in bot_tasks:
                        if not t.done(): t.cancel()

            state['task'] = asyncio.create_task(_bspam())
            await event.reply(f"✓  bspam  //  {len(live)} bots  //  parallel")
            return

        if cmd == 'bstopspam':
            self.cancel_loop(self.fleet_spams, cid)
            await event.reply("✓  bspam stopped")
            return

        if cmd == 'bimgspam':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            if not event.is_reply: await event.reply("╳  reply to a photo/gif/sticker"); return
            limit = int(args[0]) if args and args[0].isdigit() else 0
            rep   = await event.get_reply_message()
            if not (rep and rep.media): await event.reply("╳  no media in that message"); return
            ext      = _media_ext(rep)
            tmp_path = os.path.join(DATA_DIR, f'fleet_img_{int(time.time())}{ext}')
            st       = await event.reply("⏳  downloading…")
            try: await self.client.download_media(rep, file=tmp_path)
            except Exception as ex:
                await st.edit(f"╳  download failed  //  {str(ex)[:60]}"); return
            await st.delete()
            self.cancel_loop(self.fleet_imgspams, cid)
            state = {'running': True, 'sent': 0}
            self.fleet_imgspams[cid] = state

            async def _bimgspam(s=state, c=cid, tp=tmp_path):
                async def _one_bot_img(bc, offset):
                    await asyncio.sleep(offset)
                    while s['running'] and (limit == 0 or s['sent'] < limit):
                        try:
                            await bc.send_file(c, tp)
                            s['sent'] += 1
                            if limit > 0 and s['sent'] >= limit:
                                s['running'] = False; break
                            await asyncio.sleep(self.fleet_bot_delay + random.uniform(0, 0.3))
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except Exception: await asyncio.sleep(1.0)
                try:
                    bot_tasks = []
                    for i, b in enumerate(live):
                        bc = b.get('client')
                        if not bc or not bc.is_connected(): continue
                        bot_tasks.append(asyncio.create_task(_one_bot_img(bc, i * 0.2)))
                    s['bot_tasks'] = bot_tasks
                    try:
                        await asyncio.gather(*bot_tasks, return_exceptions=True)
                    except asyncio.CancelledError:
                        pass
                    finally:
                        for t in bot_tasks:
                            if not t.done(): t.cancel()
                finally:
                    try: os.remove(tp)
                    except: pass

            state['task'] = asyncio.create_task(_bimgspam())
            await event.reply(f"✓  bimgspam  //  {len(live)} bots  //  {f'{limit}×' if limit else '∞'}")
            return

        if cmd == 'bstopimgspam':
            self.cancel_loop(self.fleet_imgspams, cid)
            await event.reply("✓  bimgspam stopped")
            return

        if cmd == 'bflood':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            if not args or not args[0].isdigit():
                await event.reply(f"╳  {self.prefix}bflood [n] [text?]"); return
            n   = min(int(args[0]), 500)
            txt = ' '.join(args[1:]) if len(args) > 1 else None
            self.cancel_loop(self.fleet_floods, cid)
            state = {'running': True, 'sent': 0}
            self.fleet_floods[cid] = state

            async def _bflood(s=state, c=cid, bots=live):
                async def _one_bot_flood(bc, offset):
                    await asyncio.sleep(offset)
                    while s['running'] and s['sent'] < n:
                        try:
                            await bc.send_message(c, txt or self.curse())
                            s['sent'] += 1
                            if s['sent'] >= n:
                                s['running'] = False; break
                            await asyncio.sleep(self.fleet_bot_delay)
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except Exception: await asyncio.sleep(0.5)
                bot_tasks = []
                for i, b in enumerate(bots):
                    bc = b.get('client')
                    if not bc or not bc.is_connected(): continue
                    bot_tasks.append(asyncio.create_task(_one_bot_flood(bc, i * 0.1)))
                s['bot_tasks'] = bot_tasks
                try:
                    await asyncio.gather(*bot_tasks, return_exceptions=True)
                except asyncio.CancelledError:
                    pass
                finally:
                    for t in bot_tasks:
                        if not t.done(): t.cancel()
                    s['running'] = False

            state['task'] = asyncio.create_task(_bflood())
            await event.reply(f"✓  bflood  //  {n}×  //  {len(live)} bots")
            return

        if cmd == 'bstopflood':
            self.cancel_loop(self.fleet_floods, cid)
            await event.reply("✓  bflood stopped")
            return

        if cmd == 'breact':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            emoji = args[0] if args else '🔥'
            self.fleet_reacts[cid] = emoji
            await event.reply(f"✓  breact  //  {len(live)} bots  //  {emoji}")
            return

        if cmd == 'bstopreact':
            self.fleet_reacts.pop(cid, None)
            await event.reply("✓  breact stopped")
            return

        if cmd == 'bgcnc':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            base  = ' '.join(args) if args else None
            is_ch = event.is_channel
            self.cancel_loop(self.fleet_gcnc, cid)
            state = {'running': True}
            self.fleet_gcnc[cid] = state

            async def _bgcnc(s=state, c=cid, ch=is_ch):
                async def _one_bot_gcnc(bc, offset):
                    await asyncio.sleep(offset)
                    toggle = True
                    # cache entity once per bot
                    try:
                        ent = await bc.get_input_entity(c)
                    except Exception:
                        return
                    while s['running']:
                        title = (base if toggle else self.curse()) if base else self.curse()
                        toggle = not toggle
                        try:
                            if ch: await bc(EditTitleRequest(channel=ent, title=title))
                            else:  await bc(EditChatTitleRequest(chat_id=c, title=title))
                            await asyncio.sleep(max(self.fleet_bot_delay, 0.3))
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except ChatAdminRequiredError: break
                        except Exception: await asyncio.sleep(max(self.fleet_bot_delay, 0.3))

                bot_tasks = []
                for i, b in enumerate(live):
                    bc = b.get('client')
                    if not bc or not bc.is_connected(): continue
                    bot_tasks.append(asyncio.create_task(_one_bot_gcnc(bc, i * 0.05)))
                s['bot_tasks'] = bot_tasks
                try:
                    await asyncio.gather(*bot_tasks, return_exceptions=True)
                except asyncio.CancelledError:
                    pass
                finally:
                    for t in bot_tasks:
                        if not t.done(): t.cancel()
                    s['running'] = False

            state['task'] = asyncio.create_task(_bgcnc())
            await event.reply(f"✓  bgcnc  //  {len(live)} bots  //  parallel")
            return

        if cmd == 'stopbgcnc':
            self.cancel_loop(self.fleet_gcnc, cid)
            await event.reply("✓  bgcnc stopped")
            return

        if cmd == 'bncemo':
            live = self._get_live_bots()
            if not live: await event.reply("╳  no connected fleet bots"); return
            if not args: await event.reply(f"╳  {self.prefix}bncemo [base text]"); return
            base  = ' '.join(args)
            is_ch = event.is_channel
            self.cancel_loop(self.fleet_ncemo, cid)
            state = {'running': True}
            self.fleet_ncemo[cid] = state

            async def _bncemo(s=state, c=cid, ch=is_ch):
                async def _one_bot_ncemo(bc, offset):
                    await asyncio.sleep(offset)
                    try:
                        ent = await bc.get_input_entity(c)
                    except Exception:
                        return
                    while s['running']:
                        title = f"{base} {random.choice(GCNC_EMOJIS)}"
                        try:
                            if ch: await bc(EditTitleRequest(channel=ent, title=title))
                            else:  await bc(EditChatTitleRequest(chat_id=c, title=title))
                            await asyncio.sleep(max(self.fleet_bot_delay, 0.3))
                        except FloodWaitError as e: await asyncio.sleep(e.seconds + FLOOD_BUF)
                        except ChatAdminRequiredError: break
                        except Exception: await asyncio.sleep(max(self.fleet_bot_delay, 0.3))

                bot_tasks = []
                for i, b in enumerate(live):
                    bc = b.get('client')
                    if not bc or not bc.is_connected(): continue
                    bot_tasks.append(asyncio.create_task(_one_bot_ncemo(bc, i * 0.05)))
                s['bot_tasks'] = bot_tasks
                try:
                    await asyncio.gather(*bot_tasks, return_exceptions=True)
                except asyncio.CancelledError:
                    pass
                finally:
                    for t in bot_tasks:
                        if not t.done(): t.cancel()
                    s['running'] = False

            state['task'] = asyncio.create_task(_bncemo())
            await event.reply(f"✓  bncemo  //  {len(live)} bots  //  parallel")
            return

        if cmd == 'stopbncemo':
            self.cancel_loop(self.fleet_ncemo, cid)
            await event.reply("✓  bncemo stopped")
            return

        # ── FUN / TRICKS ──────────────────────────────────────────────────────

        if cmd == 'ghostping':
            t = await self.get_target(event, args)
            if not t: await event.reply("╳  reply or give @/id"); return
            try:
                user = await self.client.get_entity(t)
                name = getattr(user, 'first_name', None) or str(t)
                sent = await self.client.send_message(
                    cid, name,
                    formatting_entities=[MessageEntityMentionName(offset=0, length=len(name), user_id=t)],
                )
                await asyncio.sleep(1.2)
                await sent.delete()
            except Exception as ex:
                await event.reply(f"╳  {str(ex)[:60]}")
            return

        if cmd == 'countdown':
            if not args or not args[0].isdigit():
                await event.reply(f"╳  {self.prefix}countdown [n] [text?]"); return
            n     = min(int(args[0]), 60)
            final = ' '.join(args[1:]) if len(args) > 1 else "💥"
            msg   = await event.reply(f"⏱  {n}")
            for i in range(n - 1, -1, -1):
                await asyncio.sleep(1)
                try: await msg.edit(f"⏱  {i}" if i > 0 else final)
                except FloodWaitError as e: await asyncio.sleep(e.seconds)
                except Exception: break
            return

        if cmd == 'typewriter':
            if not args: await event.reply(f"╳  {self.prefix}typewriter [text]"); return
            text_tw = ' '.join(args)
            msg     = await event.reply("▌")
            for i in range(len(text_tw)):
                await asyncio.sleep(0.25)
                try:
                    await msg.edit(text_tw[:i+1] + ("▌" if i < len(text_tw)-1 else ""))
                except FloodWaitError as e: await asyncio.sleep(e.seconds)
                except Exception: break
            return

        if cmd == 'faketyping':
            secs = min(int(args[0]) if args and args[0].isdigit() else 5, 120)
            try:
                async with self.client.action(cid, 'typing'):
                    await asyncio.sleep(secs)
            except Exception: pass
            return

        if cmd == 'deletelast':
            n   = min(int(args[0]) if args and args[0].isdigit() else 10, 200)
            ids = [m.id async for m in self.client.iter_messages(cid, from_user=self.bot_user_id, limit=n)]
            if ids:
                await self.client.delete_messages(cid, ids, revoke=True)
                notice = await event.respond(f"✓  deleted {len(ids)}")
                await asyncio.sleep(3)
                try: await notice.delete()
                except: pass
            else:
                await event.reply("╳  no messages found")
            return

        if cmd == 'bigtext':
            if args: await event.reply(to_bigtext(' '.join(args)))
            return

        if cmd == 'invis':
            await self.client.send_message(cid, '\u2800' + (args[0] if args else '') + '\u2800')
            return

        # ── VOICE ─────────────────────────────────────────────────────────────

        if cmd == 'voice':
            if not args: await event.reply("╳  give text"); return
            lang = self.user_language.get(event.sender_id, 'en')
            text_v = ' '.join(args)
            try:
                buf = io.BytesIO()
                if _EDGE_TTS_OK:
                    voice_map = {'hi': 'hi-IN-SwaraNeural', 'en': 'en-US-JennyNeural'}
                    voice = voice_map.get(lang, 'en-US-JennyNeural')
                    tmp_mp3 = os.path.join(DATA_DIR, f'voice_{int(time.time())}.mp3')
                    async def _ev():
                        comm = _edge_tts.Communicate(text_v, voice)
                        await comm.save(tmp_mp3)
                    await _ev()
                    if os.path.exists(tmp_mp3):
                        with open(tmp_mp3, 'rb') as f: buf = io.BytesIO(f.read())
                        buf.name = 'voice.mp3'
                        try: os.remove(tmp_mp3)
                        except: pass
                buf.seek(0)
                if buf.read(1) == b'':
                    raise Exception("edge_tts produced empty file")
                buf.seek(0)
                await self.client.send_file(
                    cid, buf, voice_note=True,
                    attributes=[DocumentAttributeAudio(duration=0, voice=True, title='', performer='')],
                )
            except Exception:
                try:
                    buf = io.BytesIO()
                    loop = asyncio.get_event_loop()
                    tts  = gTTS(text=text_v, lang=lang, slow=False)
                    await loop.run_in_executor(None, tts.write_to_fp, buf)
                    buf.seek(0); buf.name = 'voice.mp3'
                    await self.client.send_file(
                        cid, buf, voice_note=True,
                        attributes=[DocumentAttributeAudio(duration=0, voice=True, title='', performer='')],
                    )
                except Exception as ex:
                    await event.reply(f"╳  voice failed  //  {str(ex)[:60]}")
            return

        if cmd == 'setlang':
            if args and args[0] in LANGUAGES:
                self.user_language[event.sender_id] = args[0]; self._save_lang()
                await event.reply(f"✓  language  →  {LANGUAGES[args[0]]}")
            else:
                await event.reply(f"╳  invalid code — {self.prefix}listlang")
            return

        # ── TEXT TOOLS ────────────────────────────────────────────────────────

        if cmd == 'upper':
            if args: await event.reply(' '.join(args).upper()); return
        if cmd == 'lower':
            if args: await event.reply(' '.join(args).lower()); return
        if cmd == 'capital':
            if args: await event.reply(' '.join(args).title()); return
        if cmd == 'reverse':
            if args: await event.reply(' '.join(args)[::-1]); return
        if cmd == 'count':
            if args:
                t = ' '.join(args)
                await event.reply(f"chars: {len(t)}  //  words: {len(args)}")
            return
        if cmd == 'mock':
            if args: await event.reply(to_mock(' '.join(args))); return
        if cmd == 'aesthetic':
            if args: await event.reply(to_aesthetic(' '.join(args))); return
        if cmd == 'zalgo':
            if args: await event.reply(to_zalgo(' '.join(args))); return
        if cmd == 'morse':
            if args: await event.reply(to_morse(' '.join(args))); return
        if cmd == 'b64':
            if args:
                await event.reply(f"`{base64.b64encode(' '.join(args).encode()).decode()}`")
            return
        if cmd == 'unb64':
            if args:
                try:
                    await event.reply(base64.b64decode(' '.join(args).encode()).decode())
                except Exception:
                    await event.reply("╳  invalid base64")
            return
        if cmd == 'calc':
            if args:
                await event.reply(f"  {' '.join(args)}  =  {safe_calc(' '.join(args))}")
            return

        # ── AUTOREPLY ─────────────────────────────────────────────────────────

        if cmd == 'autoreply':
            full = ' '.join(args)
            if '::' not in full:
                await event.reply(f"╳  {self.prefix}autoreply [trigger] :: [response]"); return
            trigger, response = [p.strip() for p in full.split('::', 1)]
            if not trigger or not response:
                await event.reply("╳  need both trigger and response"); return
            self.autoreply_rules[trigger.lower()] = response
            self._save_autoreply()
            await event.reply(f"✓  autoreply set\n  '{trigger.lower()}'  →  '{response}'")
            return

        if cmd == 'delautoreply':
            if not args: await event.reply(f"╳  {self.prefix}delautoreply [trigger]"); return
            trigger = ' '.join(args).lower().strip()
            if trigger in self.autoreply_rules:
                del self.autoreply_rules[trigger]; self._save_autoreply()
                await event.reply(f"✓  deleted autoreply for '{trigger}'")
            else:
                await event.reply(f"╳  no autoreply for '{trigger}'")
            return

        if cmd == 'listautoreply':
            if not self.autoreply_rules:
                await event.reply(f"no autoreplies set  //  {self.prefix}autoreply trigger :: response"); return
            lines = ["── autoreply rules ──"]
            for t, r in self.autoreply_rules.items():
                lines.append(f"  '{t}'  →  '{r[:50]}{'…' if len(r)>50 else ''}'")
            await event.reply('\n'.join(lines))
            return

        # ── MODERATION TRIGGERS ───────────────────────────────────────────────
        # ¥settrigger word :: response text (or reply to a file with just the trigger)

        if cmd == 'settrigger':
            full = ' '.join(args)
            # support file-based response: reply to a media message with ¥settrigger word
            if event.is_reply and '::' not in full:
                trigger = full.strip().lower()
                if not trigger:
                    await event.reply(f"╳  {self.prefix}settrigger [word/phrase] :: [response]  or reply to a media message"); return
                reply_msg = await event.get_reply_message()
                if reply_msg and reply_msg.media:
                    # download the media and store the path
                    try:
                        path = await self.client.download_media(reply_msg, file='data/')
                        self.trigger_rules.setdefault(cid, {})[trigger] = {'type': 'file', 'response': path}
                        self._save_triggers()
                        await event.reply(f"✓  trigger set\n  '{trigger}'  →  [media file]")
                    except Exception as ex:
                        await event.reply(f"╳  could not download media: {str(ex)[:60]}")
                    return
            if '::' not in full:
                await event.reply(f"╳  {self.prefix}settrigger [word/phrase] :: [response]"); return
            trigger, response = [p.strip() for p in full.split('::', 1)]
            if not trigger or not response:
                await event.reply("╳  need both trigger and response"); return
            self.trigger_rules.setdefault(cid, {})[trigger.lower()] = {'type': 'text', 'response': response}
            self._save_triggers()
            await event.reply(f"✓  trigger set\n  '{trigger.lower()}'  →  '{response}'")
            return

        if cmd == 'deltrigger':
            if not args: await event.reply(f"╳  {self.prefix}deltrigger [word/phrase]"); return
            trigger = ' '.join(args).lower().strip()
            chat_triggers = self.trigger_rules.get(cid, {})
            if trigger in chat_triggers:
                del chat_triggers[trigger]; self._save_triggers()
                await event.reply(f"✓  trigger removed: '{trigger}'")
            else:
                await event.reply(f"╳  no trigger '{trigger}' in this chat")
            return

        if cmd == 'listtriggers':
            chat_triggers = self.trigger_rules.get(cid, {})
            if not chat_triggers:
                await event.reply(f"no triggers set here  //  {self.prefix}settrigger word :: response"); return
            lines = ["── triggers (this chat) ──"]
            for trig, rule in chat_triggers.items():
                rtype = '📁' if rule['type'] == 'file' else '💬'
                rval  = rule['response'] if rule['type'] == 'text' else '[media]'
                lines.append(f"  {rtype} '{trig}'  →  '{rval[:50]}{'…' if len(rval)>50 else ''}'")
            await event.reply('\n'.join(lines))
            return

        # ── MACROS ────────────────────────────────────────────────────────────
        # ¥addmacro NAME :: step1 | step2 | delay 3 | step3
        # Steps: any ¥cmd [args]  |  delay N  |  msg some text

        if cmd in ('addmacro', 'runmacro'):
            if cmd == 'runmacro':
                # ¥runmacro NAME — run existing macro
                if not args:
                    await event.reply(f"╳  {self.prefix}runmacro [name]"); return
                name = args[0].upper()
                if name not in self.macros:
                    await event.reply(f"╳  no macro named '{name}'  //  {self.prefix}listmacros"); return
                key = (name, cid)
                if key in self._macro_tasks and not self._macro_tasks[key].done():
                    await event.reply(f"╳  macro [{name}] already running in this chat  //  {self.prefix}stopmacro {name}"); return
                task = asyncio.create_task(self._execute_macro(name, event))
                self._macro_tasks[key] = task
                return

            # ¥addmacro NAME :: steps
            full = ' '.join(args)
            if '::' not in full:
                await event.reply(
                    "╳  usage:\n"
                    "¥addmacro NAME :: step1 | step2 | delay 3 | step3\n\n"
                    "step types:\n"
                    "  any ¥cmd [args]   → runs that command\n"
                    "  delay N           → wait N seconds\n"
                    "  msg some text     → sends a message\n\n"
                    "example:\n"
                    "¥addmacro RAID :: addbots | delay 5 | promotebots | delay 2 | bspam chaos | bgcnc OWNED"
                ); return
            name_raw, steps_raw = full.split('::', 1)
            name  = name_raw.strip().upper()
            steps = self._parse_macro_steps(steps_raw.strip())
            if not name:
                await event.reply("╳  macro needs a name"); return
            if not steps:
                await event.reply("╳  no valid steps found"); return
            self.macros[name] = steps
            self._save_macros()
            # ── save image if replying to media (used by bimgspam/imgspam steps) ──
            img_note = ''
            if event.is_reply:
                try:
                    rep = await event.get_reply_message()
                    if rep and rep.media:
                        os.makedirs(DATA_DIR, exist_ok=True)
                        ext = '.jpg'
                        if hasattr(rep.media, 'document') and rep.media.document:
                            for attr in rep.media.document.attributes:
                                if hasattr(attr, 'file_name') and attr.file_name:
                                    ext = os.path.splitext(attr.file_name)[1] or ext
                        save_p = os.path.join(DATA_DIR, f'macro_{name}{ext}')
                        await self.client.download_media(rep, file=save_p)
                        self.macro_imgs[name] = save_p
                        self._save_macro_imgs()
                        img_note = f'\n📎  image saved  //  bimgspam/imgspam steps will use it automatically'
                except Exception:
                    pass
            preview = []
            for i, s in enumerate(steps, 1):
                if s['type'] == 'delay': preview.append(f"  {i}. ⏳ wait {s['seconds']}s")
                elif s['type'] == 'msg': preview.append(f"  {i}. 💬 msg: {s['text'][:40]}")
                else:                    preview.append(f"  {i}. ⚡ ¥{s['cmd']} {' '.join(s.get('args',[]))}")
            await event.reply(
                f"✅  macro [{name}] saved  //  {len(steps)} steps\n" +
                '\n'.join(preview) +
                img_note +
                f"\n\nrun it with  {self.prefix}{name}  or  {self.prefix}runmacro {name}"
            )
            return

        if cmd == 'macrostep':
            # ¥macrostep NAME :: step   — append a step to existing macro
            full = ' '.join(args)
            if '::' not in full:
                await event.reply(f"╳  {self.prefix}macrostep NAME :: step"); return
            name_raw, step_raw = full.split('::', 1)
            name = name_raw.strip().upper()
            steps = self._parse_macro_steps(step_raw.strip())
            if not steps:
                await event.reply("╳  invalid step"); return
            self.macros.setdefault(name, []).extend(steps)
            self._save_macros()
            total = len(self.macros[name])
            await event.reply(f"✓  added {len(steps)} step(s) to [{name}]  //  total: {total} steps")
            return

        if cmd == 'delmacro':
            if not args: await event.reply(f"╳  {self.prefix}delmacro [name]"); return
            name = args[0].upper()
            if name in self.macros:
                del self.macros[name]; self._save_macros()
                # cancel ALL running instances of this macro across every chat
                for k in [k for k in list(self._macro_tasks.keys()) if k[0] == name]:
                    t = self._macro_tasks.pop(k, None)
                    if t and not t.done(): t.cancel()
                # remove saved macro image if any
                if name in self.macro_imgs:
                    try: os.remove(self.macro_imgs.pop(name))
                    except Exception: pass
                    self._save_macro_imgs()
                await event.reply(f"✓  macro [{name}] deleted")
            else:
                await event.reply(f"╳  no macro named '{name}'")
            return

        if cmd == 'stopmacro':
            if not args: await event.reply(f"╳  {self.prefix}stopmacro [name]"); return
            name = args[0].upper()
            key  = (name, cid)
            # stop only this chat's instance; add --all flag to stop everywhere
            if args and args[-1] == '--all':
                name = args[0].upper()
                stopped = 0
                for k in [k for k in list(self._macro_tasks.keys()) if k[0] == name]:
                    self._macro_stop[k] = True
                    t = self._macro_tasks.get(k)
                    if t and not t.done(): t.cancel(); stopped += 1
                await event.reply(f"⏹  macro [{name}] stopped in {stopped} chat(s)")
            else:
                self._macro_stop[key] = True
                t = self._macro_tasks.get(key)
                if t and not t.done(): t.cancel()
                await event.reply(f"⏹  macro [{name}] stopped in this chat")
            return

        if cmd == 'listmacros':
            if not self.macros:
                await event.reply(f"no macros yet\n\n{self.prefix}addmacro NAME :: step1 | delay 2 | step2"); return
            lines = ["── macros ──"]
            for name, steps in self.macros.items():
                # count how many chats currently have this macro running
                n_running = sum(
                    1 for k, t in self._macro_tasks.items()
                    if k[0] == name and not t.done()
                )
                img_tag = ' 📎' if name in self.macro_imgs and os.path.exists(self.macro_imgs[name]) else ''
                if n_running:
                    tag = f'▶×{n_running} '
                else:
                    tag = '  '
                lines.append(f"{tag}{self.prefix}{name}  ({len(steps)} steps){img_tag}")
            lines.append(f"\n{self.prefix}showmacro NAME   to see steps")
            await event.reply('\n'.join(lines))
            return

        if cmd == 'showmacro':
            if not args: await event.reply(f"╳  {self.prefix}showmacro [name]"); return
            name = args[0].upper()
            steps = self.macros.get(name)
            if not steps:
                await event.reply(f"╳  no macro named '{name}'"); return
            lines = [f"── macro [{name}] ── {len(steps)} steps ──"]
            for i, s in enumerate(steps, 1):
                if s['type'] == 'delay': lines.append(f"  {i}. ⏳ wait {s['seconds']}s")
                elif s['type'] == 'msg': lines.append(f"  {i}. 💬 {s['text'][:60]}")
                else:                    lines.append(f"  {i}. ⚡ ¥{s['cmd']} {' '.join(s.get('args',[]))}")
            lines.append(f"\nrun: ¥{name}   stop: ¥stopmacro {name}")
            await event.reply('\n'.join(lines))
            return


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    bot = YSBot()
    try:
        asyncio.run(bot.start())
    except KeyboardInterrupt:
        print("\n[¥$BÖT] shutting down…")
        for v in bot.active_replies.values():    v['stop']    = True
        for v in bot.active_spams.values():      v['running'] = False
        for v in bot.active_gcnc.values():       v['running'] = False
        for v in bot.active_ncemo.values():      v['running'] = False
        for v in bot.active_tagall.values():     v['running'] = False
        for v in bot.active_floods.values():     v['running'] = False
        for v in bot.active_imgspams.values():   v['running'] = False
        for v in bot.active_swipespams.values(): v['running'] = False
        for v in bot.fleet_spams.values():       v['running'] = False
        for v in bot.fleet_imgspams.values():    v['running'] = False
        for v in bot.fleet_gcnc.values():        v['running'] = False
        for v in bot.fleet_ncemo.values():       v['running'] = False
        for v in bot.fleet_floods.values():      v['running'] = False
        for v in bot.fleet_swipes.values():      v['stop']    = True
        for v in bot.fleet_swipespams.values():  v['running'] = False
        bot.fleet_reacts.clear()
