#Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ
import asyncio
import os
import time
import json
import random
import re
import glob
from datetime import datetime, timezone, timedelta
from typing import Dict, Set, Optional, Tuple, List
from io import BytesIO
import requests
import qrcode
from gtts import gTTS
import yt_dlp
from telethon import TelegramClient, events, functions, types
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError, RPCError

BASE_DIR = os.getcwd()

DOWNLOAD_PATH = os.path.join(BASE_DIR, "downloads")
os.makedirs(DOWNLOAD_PATH, exist_ok=True)

TEMP_PATH = os.path.join(BASE_DIR, "temp")
os.makedirs(TEMP_PATH, exist_ok=True)

# ────────────────────────────────────────────────
#                 USERBOT CONFIG
# ────────────────────────────────────────────────
API_ID = 31257273
API_HASH = "95ce86c6bea6792fe57f6fcfc02a6ef4"

API_PAIRS: List[Tuple[int, str]] = [
    (API_ID, API_HASH),
]

OWNER_ID = 8688472279
SESSION = "anand_userbot"
MAX_FLEET_ACCOUNTS = 300

bot = TelegramClient(
    SESSION,
    API_ID,
    API_HASH,
    auto_reconnect=True,
    connection_retries=10,
    retry_delay=3
)

# ────────────────────────────────────────────────
#                 STORAGE FILES
# ────────────────────────────────────────────────
ADMINS_FILE = "admins.json"
NOTES_FILE = "notes.json"
BANNER_FILE = "banner_msg_id.txt"
SAFE_FILE = "safe_users.json"
SAFE_NAMES_FILE = "safe_names.json"
FLEET_FILE = "fleet_accounts.json"

# ────────────────────────────────────────────────
#          MULTI-ACCOUNT FLEET ENGINE STATE
# ────────────────────────────────────────────────
FLEET_CLIENTS: Dict[int, TelegramClient] = {}
FLEET_META: Dict[int, dict] = {}
_PENDING_DIRECT_LOGINS: Dict[int, dict] = {}

# ────────────────────────────────────────────────
#                 CLONE ENGINE STATE
# ────────────────────────────────────────────────
CLONE_ACTIVE: bool = False
LAST_CLONE_ID: Optional[int] = None

CLONE_DATA: Dict[str, Optional[object]] = {
    "name": None,
    "last": None,
    "username": None,
    "bio": None,
    "photo_bytes": None,
}

# ────────────────────────────────────────────────
#                 RUNTIME STATE
# ────────────────────────────────────────────────
admins: Set[int] = set()
notes: Dict[int, str] = {}
safe_users: Set[int] = set()
safe_names: Set[str] = set()

menu_banner_msg: Optional[tuple] = None
auto_react_emoji: Optional[str] = None

muted_users: Set[int] = set()
global_muted: Set[int] = set()

reply_users: Set[int] = set()
rr_users: Set[int] = set()
flag_users: Set[int] = set()
hrr_users: Set[int] = set()
replygod_users: Set[int] = set()

anandslide_users: Dict[int, Set[str]] = {}
sliderspam_chats: Dict[int, str] = {}
replyanand_users: Dict[int, Dict[str, object]] = {}

spray_tasks: Dict[Tuple[int, int], asyncio.Task] = {}
custom_spam_tasks: Dict[Tuple[int, int], asyncio.Task] = {}
spam_name_tasks: Dict[Tuple[int, int], asyncio.Task] = {}
name_change_tasks: Dict[Tuple[int, int], asyncio.Task] = {}
_TASK_SEQ: int = 0

# Pacing controls tuned for simultaneous multi-command long-text spam & fast NC
_CLIENT_CHAT_LOCKS: Dict[tuple, asyncio.Lock] = {}
_LAST_SEND_TS: Dict[tuple, float] = {}
_FLOOD_UNTIL: Dict[tuple, float] = {}
_NC_LAST_TS: Dict[tuple, float] = {}
_NC_FLOOD_UNTIL: Dict[tuple, float] = {}

MIN_CLIENT_GAP = 0.35
SLIDE_GAP = 0.35
SPAM_GAP = 1.6
SPRAY_DELAY = 1.8
NC_PER_CLIENT_GAP = 0.25
NAME_CHANGE_COOLDOWN = 0.2

IST_TZ = timezone(timedelta(hours=5, minutes=30))

# FRR1 .. FRR10 state
FRR_SLOTS_MAX = 10
FRR_DELAY = 1.8
frr_slots: Dict[tuple, dict] = {}
frr_tasks: Dict[tuple, asyncio.Task] = {}

group_locks: Set[int] = set()

# ────────────────────────────────────────────────
#       EXTERNAL USERBOT SAFE SHIELD STATE
# ────────────────────────────────────────────────
EXTERNAL_SAFE_SHIELD: Dict[int, Dict[str, object]] = {}

START_TIME = time.time()

# ────────────────────────────────────────────────
#                 BOT ADD ENGINE
# ────────────────────────────────────────────────
ADD_BOTS_LIST = [
    'f4x_an4nd1_bot', 'f4x_an4nd2_bot', 'f4x_an4nd3_bot', 'f4x_an4nd4_bot', 'f4x_an4nd5_bot',
    'f4x_an4nd6_bot', 'f4x_an4nd7_bot', 'f4x_an4nd8_bot', 'f4x_an4nd9_bot', 'f4x_an4nd10_bot',
]

ANAND_KENG_BOT = [
    'anandkeng1_bot', 'anandkeng2_bot', 'anandkeng3_bot', 'anandkeng4_bot', 'anandkeng5_bot',
    'anandkeng6_bot', 'anandkeng7_bot', 'anandkeng8_bot', 'anandkeng9_bot', 'anandkeng10_bot',
]


# ────────────────────────────────────────────────
#                 FASTGC ENGINE STATE
# ────────────────────────────────────────────────
FASTGC_STATE: Dict[str, Optional[object]] = {
    "active": False,
    "template": None,
    "task": None,
    "chat_id": None,
}

GC_FAST_INTERVAL = 4

GC_FAST_EMOJIS = [
    "❤️", "🧡", "💛", "💚", "💙", "💜",
    "🖤", "🤍", "🤎", "🩷", "🩵", "🩶",
    "💖", "💘", "💝", "💗", "💓", "💞",
    "💕", "💟", "❣️", "❤️‍🔥", "❤️‍🩹"
]

NAME_TAGS = [
    "⚡", "🔥", "👑", "🖤", "⚔️", "💫", "🔱", "🌪️", "💥", "亗"
]

# ────────────────────────────────────────────────
#                   HELPERS
# ────────────────────────────────────────────────
def get_ist_now_str(fmt: str = "%I:%M:%S %p") -> str:
    return datetime.now(IST_TZ).strftime(fmt)


def _get_api_pair(slot: int = 0) -> Tuple[int, str]:
    if API_PAIRS:
        idx = max(0, int(slot)) % len(API_PAIRS)
        aid, ahash = API_PAIRS[idx]
        if aid and ahash:
            return int(aid), str(ahash)
    return int(API_ID), str(API_HASH)


def _next_task_id() -> int:
    global _TASK_SEQ
    _TASK_SEQ += 1
    return _TASK_SEQ


def _client_key(client: TelegramClient, chat_id: int) -> tuple:
    return (id(client), int(chat_id))


def _get_client_chat_lock(client: TelegramClient, chat_id: int) -> asyncio.Lock:
    key = _client_key(client, chat_id)
    lock = _CLIENT_CHAT_LOCKS.get(key)
    if lock is None:
        lock = asyncio.Lock()
        _CLIENT_CHAT_LOCKS[key] = lock
    return lock


async def _pace_client_chat(client: TelegramClient, chat_id: int, min_gap: float = MIN_CLIENT_GAP):
    key = _client_key(client, chat_id)
    now = time.monotonic()

    flood_until = _FLOOD_UNTIL.get(key, 0.0)
    if flood_until > now:
        await asyncio.sleep(min(flood_until - now, 60.0))
        now = time.monotonic()

    last_ts = _LAST_SEND_TS.get(key, 0.0)
    wait_for = (last_ts + min_gap) - now
    if wait_for > 0:
        await asyncio.sleep(wait_for)

    _LAST_SEND_TS[key] = time.monotonic()


async def throttled_send(
    client: TelegramClient,
    chat_id: int,
    text: str,
    reply_to: Optional[int] = None,
    min_gap: float = MIN_CLIENT_GAP
):
    safe_text = (text or "")[:4000]
    if not safe_text:
        return None

    async with _get_client_chat_lock(client, int(chat_id)):
        for _ in range(3):
            await _pace_client_chat(client, int(chat_id), min_gap=min_gap)
            try:
                target_peer = await client.get_input_entity(chat_id)
                if reply_to:
                    return await client.send_message(target_peer, safe_text, reply_to=reply_to)
                return await client.send_message(target_peer, safe_text)
            except FloodWaitError as fw:
                wait_s = max(1, int(fw.seconds))
                print(f"[FLOODWAIT] Chat {chat_id} -> waiting {wait_s}s and retrying")
                _FLOOD_UNTIL[_client_key(client, int(chat_id))] = time.monotonic() + wait_s + 1.5
                await asyncio.sleep(min(wait_s + 1.5, 60))
            except Exception as e:
                print(f"[SEND ERR] {type(e).__name__}: {str(e)[:60]}")
                return None
        return None


async def throttled_forward(
    client: TelegramClient,
    chat_id: int,
    src_chat_id: int,
    src_msg_id: int,
    fallback_text: str = "",
    min_gap: float = SPAM_GAP
):
    async with _get_client_chat_lock(client, int(chat_id)):
        for _ in range(3):
            await _pace_client_chat(client, int(chat_id), min_gap=min_gap)
            try:
                dst_peer = await client.get_input_entity(chat_id)
                src_peer = await client.get_input_entity(src_chat_id)
                return await client.forward_messages(dst_peer, src_msg_id, from_peer=src_peer)
            except FloodWaitError as fw:
                wait_s = max(1, int(fw.seconds))
                print(f"[FWD FLOODWAIT] Chat {chat_id} -> waiting {wait_s}s and retrying")
                _FLOOD_UNTIL[_client_key(client, int(chat_id))] = time.monotonic() + wait_s + 1.5
                await asyncio.sleep(min(wait_s + 1.5, 60))
            except Exception as e:
                print(f"[FWD ERR] {type(e).__name__}: {str(e)[:60]}")
                if fallback_text:
                    try:
                        dst_peer = await client.get_input_entity(chat_id)
                        return await client.send_message(dst_peer, fallback_text[:4000])
                    except Exception:
                        return None
                return None
        return None


def load_admins():
    global admins
    try:
        if not os.path.isfile(ADMINS_FILE):
            admins = set()
            return
        with open(ADMINS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        clean = set()
        if isinstance(data, list):
            for x in data:
                try:
                    clean.add(int(x))
                except Exception:
                    continue
        admins = clean
    except Exception as e:
        print(f"[LOAD ADMINS ERROR] {str(e)[:80]}")
        admins = set()


def save_admins():
    try:
        tmp = sorted(set(int(x) for x in admins))
        with open(ADMINS_FILE, "w", encoding="utf-8") as f:
            json.dump(tmp, f, indent=2)
    except Exception as e:
        print(f"[SAVE ADMINS ERROR] {str(e)[:80]}")


def load_safe_users():
    global safe_users
    try:
        if not os.path.isfile(SAFE_FILE):
            safe_users = set()
            return
        with open(SAFE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        clean = set()
        if isinstance(data, list):
            for x in data:
                try:
                    clean.add(int(x))
                except Exception:
                    continue
        safe_users = clean
    except Exception as e:
        print(f"[LOAD SAFE ERROR] {str(e)[:80]}")
        safe_users = set()


def save_safe_users():
    try:
        tmp = sorted(set(int(x) for x in safe_users))
        with open(SAFE_FILE, "w", encoding="utf-8") as f:
            json.dump(tmp, f, indent=2)
    except Exception as e:
        print(f"[SAVE SAFE ERROR] {str(e)[:80]}")


def load_safe_names():
    global safe_names
    try:
        if not os.path.isfile(SAFE_NAMES_FILE):
            safe_names = set()
            return
        with open(SAFE_NAMES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            safe_names = {str(x).strip().lower() for x in data if str(x).strip()}
        else:
            safe_names = set()
    except Exception as e:
        print(f"[LOAD SAFE NAMES ERROR] {str(e)[:80]}")
        safe_names = set()


def save_safe_names():
    try:
        tmp = sorted(safe_names)
        with open(SAFE_NAMES_FILE, "w", encoding="utf-8") as f:
            json.dump(tmp, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[SAVE SAFE NAMES ERROR] {str(e)[:80]}")


def _contains_protected_name(text: Optional[str]) -> bool:
    if not text or not safe_names:
        return False
    low = text.lower()
    return any(name in low for name in safe_names)


def is_admin(uid: int) -> bool:
    if not uid:
        return False
    return int(uid) == OWNER_ID or int(uid) in admins


def is_safe(uid: Optional[int]) -> bool:
    if not uid:
        return False
    return int(uid) == OWNER_ID or int(uid) in safe_users


def _purge_target_from_all_slides(uid: int):
    uid = int(uid)
    reply_users.discard(uid)
    rr_users.discard(uid)
    flag_users.discard(uid)
    hrr_users.discard(uid)
    replygod_users.discard(uid)
    anandslide_users.pop(uid, None)
    replyanand_users.pop(uid, None)
    muted_users.discard(uid)
    global_muted.discard(uid)


async def _collect_self_and_fleet_ids() -> Set[int]:
    ids: Set[int] = {int(OWNER_ID)}
    try:
        if bot and bot.is_connected():
            me = await bot.get_me()
            if me and getattr(me, "id", None):
                ids.add(int(me.id))
    except Exception:
        pass

    for _, meta in FLEET_META.items():
        uid = int(meta.get("user_id") or 0)
        if uid:
            ids.add(uid)

    for acct in load_fleet_accounts():
        uid = int(acct.get("user_id") or 0)
        if uid:
            ids.add(uid)

    return ids


def _is_shield_enabled(chat_id: Optional[int]) -> bool:
    if not chat_id:
        return False
    st = EXTERNAL_SAFE_SHIELD.get(int(chat_id))
    return bool(st and st.get("active"))


async def _should_delete_for_safe_user(event, chat_id: int) -> bool:
    st = EXTERNAL_SAFE_SHIELD.get(int(chat_id))
    if not st or not st.get("active"):
        return False

    sender = event.sender_id
    if not sender or is_safe(sender):
        return False

    if event.is_reply:
        try:
            rep = await event.get_reply_message()
            if rep and rep.sender_id in safe_users:
                return True
        except Exception:
            pass

    raw = (event.raw_text or "").strip()
    if raw and safe_users:
        for sid in safe_users:
            if f"tg://user?id={sid}" in raw:
                return True
        if event.message and getattr(event.message, "entities", None):
            for m_ent in event.message.entities:
                uid = getattr(m_ent, "user_id", None)
                if uid and int(uid) in safe_users and not is_admin(sender):
                    return True

    return False


async def safe_edit(event, text: str):
    if not text:
        return
    try:
        return await event.edit(text)
    except Exception:
        try:
            return await event.reply(text)
        except Exception:
            return


def load_notes():
    global notes
    try:
        if not os.path.isfile(NOTES_FILE):
            notes = {}
            return
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        clean = {}
        if isinstance(raw, dict):
            for k, v in raw.items():
                try:
                    clean[int(k)] = str(v)
                except Exception:
                    continue
        notes = clean
    except Exception as e:
        print(f"[LOAD NOTES ERROR] {str(e)[:80]}")
        notes = {}


def save_notes():
    try:
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[SAVE NOTES ERROR] {str(e)[:80]}")


def load_banner():
    global menu_banner_msg
    try:
        if not os.path.isfile(BANNER_FILE):
            menu_banner_msg = None
            return
        with open(BANNER_FILE, "r", encoding="utf-8") as f:
            raw = f.read().strip()
        if ":" not in raw:
            menu_banner_msg = None
            return
        chat, msg = raw.split(":", 1)
        menu_banner_msg = (int(chat), int(msg))
    except Exception as e:
        print(f"[LOAD BANNER ERROR] {str(e)[:80]}")
        menu_banner_msg = None


def save_banner():
    try:
        if not menu_banner_msg:
            if os.path.isfile(BANNER_FILE):
                os.remove(BANNER_FILE)
            return
        with open(BANNER_FILE, "w", encoding="utf-8") as f:
            f.write(f"{menu_banner_msg[0]}:{menu_banner_msg[1]}")
    except Exception as e:
        print(f"[SAVE BANNER ERROR] {str(e)[:80]}")


# ────────────────────────────────────────────────
#          MULTI-ACCOUNT FLEET HELPERS
# ────────────────────────────────────────────────
def load_fleet_accounts() -> list:
    try:
        if not os.path.isfile(FLEET_FILE):
            return []
        with open(FLEET_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception as e:
        print(f"[LOAD FLEET ERROR] {str(e)[:80]}")
        return []


def save_fleet_accounts(accounts: list):
    try:
        with open(FLEET_FILE, "w", encoding="utf-8") as f:
            json.dump(accounts, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[SAVE FLEET ERROR] {str(e)[:80]}")


async def _run_auto_actions_for_client(client: TelegramClient, event, sender: int, chat: int, decrement_count: bool = True):
    if not sender or not chat or is_safe(sender):
        return

    try:
        if chat and int(chat) in sliderspam_chats and not is_admin(sender):
            t_name = sliderspam_chats[int(chat)]
            raw_s = random.choice(sliderspam_texts)
            asyncio.create_task(throttled_send(
                client, chat, raw_s.replace("{target}", t_name), reply_to=event.id, min_gap=SLIDE_GAP
            ))

        if sender in anandslide_users:
            modes = list(anandslide_users.get(sender) or [])
            for mode in modes:
                pool = ANANDSLIDE_POOLS.get(mode, anandslide1_texts)
                asyncio.create_task(throttled_send(
                    client, chat, random.choice(pool), reply_to=event.id, min_gap=SLIDE_GAP
                ))

        if sender in reply_users:
            asyncio.create_task(throttled_send(
                client, chat, random.choice(reply_list), reply_to=event.id, min_gap=SLIDE_GAP
            ))

        if sender in replygod_users:
            for _ in range(2):
                asyncio.create_task(throttled_send(
                    client, chat, random.choice(reply_texts), reply_to=event.id, min_gap=SLIDE_GAP
                ))

        if sender in flag_users:
            asyncio.create_task(throttled_send(
                client, chat, random.choice(flag_texts), reply_to=event.id, min_gap=SLIDE_GAP
            ))

        if sender in hrr_users:
            asyncio.create_task(throttled_send(
                client, chat, random.choice(heart_replies), reply_to=event.id, min_gap=SLIDE_GAP
            ))

        if sender in rr_users:
            async def _rr_send():
                bot_msg = await throttled_send(client, chat, random.choice(fun_texts), reply_to=event.id, min_gap=SLIDE_GAP)
                if bot_msg:
                    try:
                        peer = await client.get_input_entity(chat)
                        await client(functions.messages.SendReactionRequest(
                            peer=peer,
                            msg_id=bot_msg.id,
                            reaction=[types.ReactionEmoji(emoticon="🤣")]
                        ))
                    except Exception:
                        pass
            asyncio.create_task(_rr_send())

        if sender in replyanand_users:
            data = replyanand_users.get(sender)
            if data:
                count = int(data.get("count", 0))
                text = str(data.get("text", ""))
                if count > 0:
                    if decrement_count:
                        data["count"] = count - 1
                    asyncio.create_task(throttled_send(client, chat, text, reply_to=event.id, min_gap=SLIDE_GAP))
                else:
                    replyanand_users.pop(sender, None)
    except FloodWaitError as fw:
        await asyncio.sleep(min(fw.seconds, 15))
    except Exception:
        pass


async def _bind_fleet_handlers(client: TelegramClient, slot_num: int):
    @client.on(events.NewMessage)
    async def _fleet_auto_handler(event):
        if event.out:
            return
        sender = event.sender_id
        chat = event.chat_id
        if not sender or is_safe(sender):
            return

        if not is_admin(sender) and _contains_protected_name(event.raw_text):
            try:
                await event.delete()
                return
            except Exception:
                pass

        if chat and _is_shield_enabled(chat) and safe_users:
            try:
                if await _should_delete_for_safe_user(event, int(chat)):
                    await event.delete()
                    st = EXTERNAL_SAFE_SHIELD.get(int(chat))
                    if st is not None:
                        st["deleted_count"] = int(st.get("deleted_count", 0)) + 1
                    return
            except Exception:
                pass

        if (sender in global_muted or sender in muted_users) and not is_safe(sender):
            try:
                await event.delete()
            except Exception:
                pass
            return

        if chat in group_locks:
            try:
                if not is_admin(sender):
                    await event.delete()
                    return
            except Exception:
                pass

        if bot and bot.is_connected() and chat:
            try:
                await bot.get_input_entity(chat)
                return
            except Exception:
                pass

        if chat:
            await _run_auto_actions_for_client(client, event, sender, int(chat), decrement_count=True)


async def start_fleet_slot(acct: dict) -> tuple:
    slot = int(acct.get("slot", 0))
    session_str = acct.get("session_string", "")
    phone = acct.get("phone", f"Slot-{slot}")
    if not session_str:
        return False, "Empty session"

    if slot in FLEET_CLIENTS:
        try:
            old_c = FLEET_CLIENTS[slot]
            if old_c.is_connected():
                await old_c.disconnect()
        except Exception:
            pass

    try:
        aid = int(acct.get("api_id") or 0)
        ahash = str(acct.get("api_hash") or "")
        if not aid or not ahash:
            aid, ahash = _get_api_pair(slot)

        c = TelegramClient(
            StringSession(session_str),
            aid,
            ahash,
            auto_reconnect=True,
            connection_retries=10,
            retry_delay=3
        )
        await c.connect()
        if not await c.is_user_authorized():
            await c.disconnect()
            return False, "Session expired"

        me = await c.get_me()
        await _bind_fleet_handlers(c, slot)
        FLEET_CLIENTS[slot] = c
        FLEET_META[slot] = {
            "slot": slot,
            "phone": phone,
            "name": getattr(me, "first_name", phone),
            "user_id": getattr(me, "id", 0),
        }
        return True, getattr(me, "first_name", phone)
    except Exception as e:
        return False, str(e)[:60]


async def boot_all_fleet_accounts():
    accounts = load_fleet_accounts()
    if not accounts:
        return
    accounts = accounts[:MAX_FLEET_ACCOUNTS]
    sem = asyncio.Semaphore(15)
    ok_cnt = 0
    fail_cnt = 0

    async def _boot_one(acct_item: dict):
        nonlocal ok_cnt, fail_cnt
        async with sem:
            ok, info = await start_fleet_slot(acct_item)
            slot = acct_item.get("slot", "?")
            if ok:
                ok_cnt += 1
                print(f"✅ Fleet Slot #{slot} Online → {info}")
            else:
                fail_cnt += 1
                print(f"⚠️ Fleet Slot #{slot} Failed → {info}")

    await asyncio.gather(*(_boot_one(a) for a in accounts))
    print(f"📊 Fleet Boot Complete → {ok_cnt} Online, {fail_cnt} Failed (Cap: {MAX_FLEET_ACCOUNTS})")


def _all_live_clients():
    clients = []
    if bot and bot.is_connected():
        clients.append(bot)
    for _, sc in sorted(FLEET_CLIENTS.items()):
        if sc and sc.is_connected():
            clients.append(sc)
    return clients


async def get_targets(event, arg: str = "") -> Set[int]:
    targets: Set[int] = set()

    if event.is_reply:
        try:
            reply = await event.get_reply_message()
            if reply and reply.sender_id:
                targets.add(int(reply.sender_id))
        except Exception:
            pass

    if arg:
        for part in arg.strip().split():
            if not part:
                continue
            if part.isdigit():
                try:
                    targets.add(int(part))
                    continue
                except Exception:
                    pass
            clean_part = part.lstrip("@")
            try:
                ent = await bot.get_entity(clean_part if not part.startswith("@") else part)
                if ent and getattr(ent, "id", None):
                    targets.add(int(ent.id))
                    continue
            except Exception:
                pass

    if event.message and getattr(event.message, "entities", None):
        for m_ent in event.message.entities:
            uid = getattr(m_ent, "user_id", None)
            if uid:
                targets.add(int(uid))

    try:
        me = await bot.get_me()
        if me and getattr(me, "id", None):
            targets.discard(int(me.id))
    except Exception:
        pass

    return targets


# ⭐ INITIAL LOAD
load_admins()
load_safe_users()
load_safe_names()
load_notes()
load_banner()

# ────────────────────────────────────────────────
#                   TEXT LISTS
# ────────────────────────────────────────────────
reply_list = [
    "𝐊ʏᴀ 𝐑ᴇ 𝐑ᴀɴᴅɪᴋᴇ 𝐂ᴏᴏʟ 𝐁ᴀɴᴇɢᴀ 𝐓ᴜ 𝐂ʜᴀʟ 𝐀ʙ 𝐂ʜᴜᴅ 𝐀ᴘɴᴇ 𝐁ᴀᴀᴘ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ  𝐒ᴇ - 🦢💘",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ 𝐘ᴀᴀʀ - 𝐉ᴀɪ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ  ! 🌙",
    "acha beta 😂🔥👊🏻 ? coi na me toh HATER codunga 😹💔🔥😆👊🏻💥",
    "chudke bhaga kaise 😂💥🤣🤘🏻",
    "ne toh Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ  ka lun muh me lelia 😂🙏🏻😂🙏🏻",
    "try maa सूर्य☀ nikalte hi pel du 😹🔥💔",
    "mkl lun te vaj 😂✊🏻💦",
    "𝗧ᴍᴋ𝗕 pe Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ  ka hamla 😂⚔🔥💥",
    "𝐂ʜʟ 𝐇ᴀʀᴍᴢᴀᴅ𝐈 𝐊ᴇ लड़के 💛🤍🩵",
    "oi 𝐓ᴇʀɪ 𝐌‌ᴀᴀ गुलाम ₰🖤",
    "chl rndyce chud ke dikha 😂💥🤣🔥",
    "𝐊ɪ 𝐌ᴀᴀ 𝐌ᴀʀʀ 𝐆ᴀʏɪ naacho 💃🏻💃🏻🕺🏻🎶😂😆💞🔥 !",
    "tera baap bass Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ  hai 😂🎀",
    "try maa hagte hue paad mari -#😹🔥🥀",
    "𝐓ᴇʀɪ 𝐌ᴜᴍᴍʏ 𝐂ʜᴏᴅ 𝐃ɪ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ  𝐍ᴇ 𝐁ᴡᴀʜᴀʜᴀʜᴀ ⚜",
]

reply_texts = [
    "⋆｡ﾟ☁︎｡𝐂ʏᴜ 𝐑ᴇ मदरचोद Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   बाप के सामने 𝐅ʏᴛᴇʀ 𝐁ᴀɴᴇɢᴀ ⋆𓂃 ོ☼𓂃 😂🔥",
    "नहीं नहीं तेरी मां को 𝐒ɪʀғ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   बाप चोद सकता है ִֶָ𓂃 ࣪ ִֶָ👑་༘࿐ sᴀᴍᴊʜᴀ ʀᴀɴᴅɪᴋᴇ ???",
    "तेरी मां का 𝐒ᴛʏʟɪsʜ भोसड़ा 😱",
    "𝑻𝒆𝒓𝒚 𝒎𝒂𝒂 𝒓𝒂𝒏𝒅𝒂𝒍 𝒉 𝒃𝒂𝒔 𝒃𝒂𝒂𝒕 𝒌𝒉𝒂𝒕𝒂𝒎 😡🔥",
    "सोच तेरी बहन को Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   बाप का गुलाम चोद रहा 😎🔥",
    "Hello hello?? Oxygen aarahi है? रण्डी पुत्र 🧘🏻",
    "Shut up रंडीके वरना दुनिया यही बोलेगी तेरी बहन Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   /\\~ 👑 बाप से सही chudi 🥵🔥",
    "ᴛᴜ ᴏʀ ᴛᴇʀɪ ᴍᴀᴀ ᴅᴏɴᴏ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   बाप के ʟɴᴅ sᴇ ᴋᴀʙʜɪ ᴜᴛʜ ɴʜɪ ᴘᴀʏᴇ 😂🔥",
    "🇮🇳𝐵𝐻𝐴𝑅𝐴𝑇 𝐻𝐴𝑀𝐴𝑅𝐴 𝐷𝐸𝑆𝐻 𝐻 𝐴𝑈𝑅 𝑈𝑆 𝐷𝐸𝑆𝐻 𝑀𝐸 तेरी मां घर घर जाके MOAN करती है ! 🛐",
]

fun_texts = [
    "तेरे मां के दूदू के बीच मेरा lund fas gaya oops 🤪（ ͜.🍆 ͜.）",
    "𝐓ᴇʀʏ 𝐁ʜᴇ𝐍 𝐊ᴇ ( ͜. ㅅ͜. )🥛 ʏᴜᴍᴍʏ ",
    "𓂃☁︎ 𓂃𝐒ɪᴅᴇ 𝐇ᴀᴛ 𝐆ᴜʟᴀᴀᴍ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ᴏ 𝐂ʜᴏᴅɴᴇ  मेरी रेलगाड़ी आ रही .-‘🚂-‘.ᯓᡣ𐭩______ 𓂃☁︎ 𓂃",
    "˙✧˖°📷༘ ⋆｡° 𝐓ᴇʀʏ 𝐌ᴀ  𝐊ᴀ 𝐂ʜɪʟᴅ 𝐏ᴏʀɴ 𝐑ᴇᴄᴏʀᴅ 𝐇ᴏɢʏᴀ 𝐀ʙ 𝐓ᴏ 𝐒ɪᴅʜᴀ 𝐕ɪʀᴀʟ 𝐇ᴏɢᴀ 𝐘ᴇ ˙✧˖°📷༘ ⋆｡°",
    "𓂃✍︎ 𝑵ʏ 𝑵ʏ 𝑨ʙ 𝑲ᴜᴄʜ 𝑵ʏ 𝑯ᴏ 𝑺ᴋᴛᴀ 𝑻ᴇʀɪ  𝑪ᴜᴅᴀɪ 𝑲ɪ 𝑺ᴄʀɪᴘᴛ 𝑨ʙ 𝑳ᴇᴀᴋ 𝑯ᴏᴋᴇ 𝑯ʏ 𝑴ᴀɴᴇɢɪ 𓂃✍︎",
    "⋆⭒˚.⋆🔭 𝐒ʜᴜᴛ 𝐔ᴘ 𝐑ᴀɴᴅɪᴋᴇ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴅᴀɪ 𝐄ɴᴊᴏʏ 𝐊ʀ 𝐑ᴀʜᴀ 𝐓ᴇʟᴇ𝐒ᴄᴏᴘᴇ 𝐒ᴇ⋆⭒˚.⋆🔭",
]

flag_texts = [
    " ོ༘₊⁺🇮🇳 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ  𝐈ɴᴅɪᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇮🇳 ₊⁺⋆.˚",
    " ོ༘₊⁺🇯🇵 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐉ᴀᴘᴀɴ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇯🇵 ₊⁺⋆. ",
    " ₊⁺🇺🇸 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐒𝐀 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇺🇸 ₊⁺⋆.˚",
    " ོ༘₊⁺🇬🇧 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐔𝐊 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇬🇧 ₊⁺⋆.˚",
    " ོ༘₊⁺🇰🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ   Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐊ᴏʀᴇᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇰🇷 ₊⁺⋆.˚",
    " ོ༘₊⁺🇩🇪 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐆ᴇʀᴍᴀɴʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇩🇪 ₊⁺⋆.˚",
    " ོ༘₊⁺🇫🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ   Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐅ʀᴀɴᴄᴇ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇫🇷 ₊⁺⋆.˚",
    " ོ༘₊⁺🇮🇹 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐈ᴛᴀʟʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇮🇹 ₊⁺⋆.˚",
    " ོ༘₊⁺🇧🇷 ₊⁺⋆.˚𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ   Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐁ʀᴀᴢɪʟ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇧🇷 ₊⁺⋆.˚",
    " ོ༘₊⁺🇨🇦 ₊⁺⋆.˚ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴇ 𝐒ᴀᴛʜ  Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ   𝐁ᴀᴀᴘ 𝐀ᴜʀ 𝐂ᴀɴᴀᴅᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇨🇦 ₊⁺⋆.˚",
]

heart_replies = [
    "𓂃˖˳·˖ ִֶָ ⋆❤️͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚❤️ ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆🧡͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚🧡 ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆💛͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚💛 ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆💚͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚💚 ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆💙͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚💙 ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆💜͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚💜 ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆🖤͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚🖤 ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆🤍͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚🤍 ݁˖⭑.ᐟ",
    "𓂃˖˳·˖ ִֶָ ⋆💖͙⋆ ִֶָ˖·˳˖𓂃 ִֶָ⁀➴༯ sꪶꪖꪜꫀ ִֶָ. ..𓂃 ࣪ ִֶָ🌈་༘࿐𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐑ᴀɴᴅʏᴋᴇ ⋆˚💖 ݁˖⭑.ᐟ",
]

# ────────────────────────────────────────────────
#       ANANDSLIDE (1-10) TEXT LISTS
# ────────────────────────────────────────────────
anandslide1_texts = [
    "  ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (💜) ༂",
    "  ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (🤍) ༂",
    "  ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (❤️) ༂",
    "  ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (🖤) ༂",
    "  ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (🩷) ༂",
    "  ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (❤️‍🔥) ༂",
    "  ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (🩵) ༂",
    " ᵀᴱᴿᴵ मां  Cʜɪꪀꫝʟ (💛) ༂",
]

anandslide2_texts = [
    "  तेरी माँ रंगबेरंगी रण्डी ❤️🧡💛💚 ",
    "  तेरी माँ मोहल्ले की रण्डी ❤️🧡💛💚 ",
    "  तेरी माँ गली-गली घूमती रण्डी ❤️🧡💛💚 ",
    "  तेरी माँ बड़ी रंगीन रण्डी ❤️🧡💛💚 ",
    "  तेरी माँ चौक वाली रण्डी ❤️🧡💛💚 ",
    "   तेरी माँ बाजारू रण्डी ❤️🧡💛💚 ",
]

anandslide3_texts = [
    "୧₊‿︵‧˚₊⊹  𝐓ᴇʀɪ 𝐌ᴀᴀ सूरज ☀️ 𝐍ɪᴋᴀʟɴᴇ 𝐒ᴇ 𝐏ᴀʜʟᴇ 𝐇ᴇ 𝐂ʜᴏᴅ 𝐃ᴜ 〘🫧〙",
    "୧₊‿︵‧˚₊⊹  𝐓ᴇʀɪ 𝐌ᴀᴀ सूरज ☀️ 𝐍ɪᴋᴀʟɴᴇ 𝐒ᴇ 𝐏ᴀʜʟᴇ 𝐇ᴇ 𝐂ʜᴏᴅ 𝐃ᴜ 〘🎧〙",
    "୧₊‿︵‧˚₊⊹  𝐓ᴇʀɪ 𝐌ᴀᴀ सूरज ☀️ 𝐍ɪᴋᴀʟɴᴇ 𝐒ᴇ 𝐏ᴀʜʟᴇ 𝐇ᴇ 𝐂ʜᴏᴅ 𝐃ᴜ 〘🔥〙",
    "୧₊‿︵‧˚₊⊹  𝐓ᴇʀɪ 𝐌ᴀᴀ सूरज ☀️ 𝐍ɪᴋᴀʟɴᴇ 𝐒ᴇ 𝐏ᴀʜʟᴇ 𝐇ᴇ 𝐂ʜᴏᴅ 𝐃ᴜ 〘⚡〙",
    "୧₊‿︵‧˚₊⊹  𝐓ᴇʀɪ 𝐌ᴀᴀ सूरज ☀️ 𝐍ɪᴋᴀʟɴᴇ 𝐒ᴇ 𝐏ᴀʜʟᴇ 𝐇ᴇ 𝐂ʜᴏᴅ 𝐃ᴜ 〘💀〙",
]

anandslide4_texts = [
    "ོ༘₊⁺🇮🇳 ₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐈ɴᴅɪᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇮🇳 ₊⁺⋆.˚",
    "ོ༘₊⁺🇩🇪 ₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐆ᴇʀᴍᴀɴʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇩🇪 ₊⁺⋆.˚",
    "ོ༘₊⁺🇺🇸 ₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐀ᴍᴇʀɪᴄᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇺🇸 ₊⁺⋆.˚",
    "ོ༘₊⁺🇨🇳₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐂ʜɪɴᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇨🇳₊⁺⋆.˚",
    "ོ༘₊⁺🇵🇰 ₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐏ᴀᴋɪꜱᴛᴀɴ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇵🇰 ₊⁺⋆.˚",
    "ོ༘₊⁺🇦🇺₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐀ᴜꜱᴛʀᴀʟɪᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇦🇺₊⁺⋆.˚",
    "ོ༘₊⁺🇮🇹 ₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐈ᴛᴀʟʏ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇮🇹 ₊⁺⋆.˚",
    "ོ༘₊⁺🇷🇺 ₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐑ᴜꜱꜱɪᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇷🇺 ₊⁺⋆.˚",
    "ོ༘₊⁺🇫🇷₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐅ʀᴀɴᴄᴇ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜɪʟʟ 𝐊ᴀʀ 𝐑ʜᴇ ོ༘₊⁺🇫🇷 ₊⁺⋆.˚",
    "ོ༘₊⁺🇦🇷₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐀ʀɢᴇɴᴛɪɴᴀ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇦🇷 ₊⁺⋆.˚",
    "ོ༘₊⁺🇮🇷₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐈ʀᴀɴ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇮🇷 ₊⁺⋆.˚",
    "ོ༘₊⁺🇮🇱 ₊⁺⋆.˚  𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴏ 𝐈ꜱʀᴀᴇʟ 𝐖ᴀʟᴇ 𝐁ʜɪ 𝐂ʜᴏᴅ ʀᴀʜᴇོ༘₊⁺🇮🇱 ₊⁺⋆.˚",
]

anandslide5_texts = [
    " आपकी बहन ʀɴᴅ🩵", " आपकी बहन ʀɴᴅ🩷", " आपकी बहन ʀɴᴅ🤎", " आपकी बहन ʀɴᴅ💔",
    " आपकी बहन ʀɴᴅ🖤", " आपकी बहन ʀɴᴅ🤍", " आपकी बहन ʀɴᴅ💓", " आपकी बहन ʀɴᴅ💕",
]

anandslide6_texts = [
    " Tᴇʀɪ ᴍᴀᴀ ɢᴜʟᴀᴍ ʜ ʙᴇᴛᴇ🐣",
    " Cᴜᴅ Cᴜᴅ Cᴜᴅ -!🩴🔥",
    "Aʟᴏᴏ Kʜᴀᴋᴇ  Tᴇʀɪ ᴍᴏᴍ Cᴏᴍ Qᴜᴇᴇɴ 👑♥️",
    " Hɪᴊᴅᴀ Tᴇʀᴇ Bᴀᴀᴘ ᴋɪ Cʜᴜᴛ🤳🏻👋🏻",
    " Tᴇʀᴇ Bᴀᴀᴘ Kɪ ʙᴋʙ🔥✨",
    " Tᴜ ᴋʀᴇɢᴀ Sᴘᴀᴍ Hᴀssɪ🔃💠",
    " Tᴇʀɪ Bʜᴇɴ Cʜᴏᴅᴇ Dɪɴᴀsᴀᴜʀ🦖😈",
    " Aᴛᴍᴋʙғᴛᴊɢ🖤🙊",
    " Kᴜᴛɪʏᴀ Kᴇ ʟᴀᴅᴋᴇ🌷😭",
    " Tᴇʀᴀ ʙᴀᴀᴘ Tᴇʀɪ ᴍᴀᴀ ᴄʜᴏᴅᴇ Bʙᴄ Bᴀɴᴋᴇ😨♥️",
    " Sɪʟᴀɪ Wᴀʟʏ ᴋᴇ ʟᴀᴅᴋᴇ Tʀʏ Mᴀᴀ ᴋᴀ ʙʜᴏsᴅᴀ Sɪʟ ᴅᴜ? 💀🥵",
    " Tʀʏ ᴍᴀᴀ ᴘᴀᴅʜᴇ Bᴏᴏᴋ Wᴏʜ Hᴏᴋᴇ ᴄʜᴜᴅᴇɢɪ Cᴏᴏᴋ 🥧🧑🏻‍🍳",
]

anandslide7_texts = [
    " Cʜᴀᴘᴀʟ Kʜᴀ Mᴄ KsᴍK 🤢🤮🖕🏻🖕🏻",
    " Gᴜʟᴀᴍ Kᴇ ʟᴀᴅᴋᴇ 121 Fʏᴛᴇʀ ʙᴀɴᴇɢᴀ Tᴍᴋᴄ 😂🔥🔥",
    " Tᴇʀᴇ Mᴀᴀ ᴋɪ CHᴜᴛ ᴍ Sᴇ Bᴀᴅʙᴜ Aʀʜɪ Cʜᴜᴛ ᴋᴇsᴇ ᴍᴀʀᴜ ᴜsᴋɪ 🤮🤢",
    " Sɪʟᴀɪ Wᴀʟʏ Kᴇ ʟᴀᴅᴋᴇ Tᴇʀɪ ᴍᴀᴀ Kᴀ ʙʜᴏsᴅᴀ Sɪʟ Dᴜ?? 🧵🧵",
    " Tᴇʀɪ Mᴀᴀ Gʏᴍɴᴀsᴛɪᴄs 🤸🏻🤸🏻 Kʀᴛᴇ Kʀᴛᴇ Cʜᴜᴅɪ 🥵🔥",
    " UᴛʜUᴛʜUTʜ Tᴇʀɪ ᴍᴀᴀ ᴋᴏ Wᴀᴅɪʏᴏɴ Mᴇɪ Cʜᴏᴅᴜᴜɴ 🤸🏻🔥😂",
    " Tᴇʀɪ ᴍᴀᴀ Kᴇ ɴᴜᴅᴇs ᴋᴏ Vᴘs Eᴅɪᴛ ʙɴᴀ ᴅᴜ?? 👑🔥😂",
]

anandslide8_texts = [
    " 𝐒ᴀʏ Aɴᴀɴᴅ 𝐃ᴀᴅᴅʏ 𓆩💗𓆪",
    " 𝐖ᴏ ʙʜɪ ᴋʏᴀ ᴅɪɴ ᴛʜᴇ ᴊᴀʙ ᴛʀʏ ᴍᴀᴀ ᴍᴜᴊʜᴇ 𝐀ᴘɴᴀ 𝐂ʜᴜᴛ 𝐃ᴇᴛɪ ᴛʜɪ ʏᴀᴀʀ 💔🥀👌🏻",
    " 𝐀ᴡᴀᴢ 𝐍ɪᴄʜᴇ 𝐆ᴜʟᴀᴀᴍ 🤢👇🏻",
    " 𝐓ʀʏ 𝐌ᴀᴀ ɴᴇ 𝐂ʜᴜᴅɴᴇ 𝐌ᴀɪ ɢᴏʟᴅ 𝐌ᴇᴅᴀʟ 𝐉ᴇᴇᴛᴀ ᴇʏ 𝐃ᴏꜱᴛ 🤩👑",
    " 𝐓ᴇʀɪ 𝐌ᴀᴀ ᴋɪ 𝐂ʜᴜᴛ 𝐌ᴇ 𝐌ᴇʀᴀ 𝐋ᴜɴᴅ 🖕🏻😈",
    " 𝐁ʜᴏꜱᴀᴅɪᴋᴇ 𝐀ᴘɴɪ 𝐁ᴇʜᴇɴ 𝐂ʜᴜᴅᴀ 🖕🏻😈",
    " 𝐑ᴀɴᴅɪ ᴋᴇ 𝐁ᴀᴄᴄʜᴇ 𝐀ᴜᴋᴀᴛ 𝐌ᴇ 𝐑ᴇʜ 🖕🏻😈",
    " 𝐌ᴀᴅᴀʀᴄʜᴏᴅ 𝐓ᴇʀɪ 𝐌ᴀᴀ ᴋɪ 𝐂ʜᴜᴛ 🖕🏻😈",
    " 𝐓ᴇʀɪ 𝐌ᴀᴀ ᴋᴀ 𝐁ʜᴏꜱᴅᴀ ᴋʜᴏʟ ᴅᴜɴɢᴀ 🔓😈",
    " 𝐁ʜᴇɴᴄʜᴏᴅ 𝐀ᴘɴɪ 𝐀ᴜᴋᴀᴛ 𝐌ᴇ 𝐑ᴇʜ 🤡💩",
    " 𝐓𝐌𝐊𝐂 ᴘᴇ 𝐂ʜᴀᴘᴘᴀʟ 𝐌ᴀᴀʀᴜɴɢᴀ 👟💥",
    " 𝐁ʜᴏꜱᴅɪᴋᴇ 𝐓ᴇʀɪ 𝐊ʜᴀɴᴅᴀɴ ᴋɪ 𝐁𝐊𝐂 💀🖕🏻",
]

anandslide9_texts = [
    " 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗖𝗛𝗨𝗧 𝗠𝗘 𝟭𝟴𝗪 𝗖𝗛𝗔𝗥𝗚𝗘𝗥 🔌⚡ ",
    " 𝗧𝗠𝗞𝗖 𝗠𝗘 𝗣𝗬𝗧𝗛𝗢𝗡 𝗦𝗖𝗥𝗜𝗣𝗧 𝗦𝗘 𝗔𝗨𝗧𝗢 𝗥𝗘𝗣𝗟𝗬 💻🤖 ",
    " 𝗧𝗘𝗥𝗜 𝗕𝗔𝗛𝗘𝗡 𝗞𝗢 𝗧𝗥𝗔𝗜𝗡 𝗞𝗜 𝗧𝗢𝗣 𝗕𝗘𝗥𝗧𝗛 𝗣𝗘 𝗟𝗘𝗧𝗔𝗨𝗡𝗚𝗔 🚂🔞 ",
    " 𝗧𝗘𝗥𝗔 𝗕𝗔𝗔𝗣 𝗛𝗨 𝗕𝗛𝗢𝗦𝗗𝗜𝗞𝗘 𝗦𝗬𝗦𝗧𝗘𝗠 𝗛𝗔𝗡𝗚 𝗞𝗔𝗥 𝗗𝗨𝗡𝗚𝗔 🛡️🔥 ",
    " 𝗧𝗘𝗥𝗜 𝗠𝗔𝗠𝗠𝗬 𝗞𝗢 𝗥𝗔𝗡𝗗𝗜 𝗞𝗛𝗔𝗡𝗘 𝗣𝗘 𝗕𝗘𝗖𝗛 𝗗𝗨𝗡𝗚𝗔 💸💸 ",
    " 𝗦𝗨𝗔𝗥 𝗞𝗘 𝗣𝗜𝗟𝗟𝗘 𝗧𝗘𝗥𝗜 𝗔𝗨𝗞𝗔𝗧 𝗦𝗘 𝗕𝗔𝗛𝗔𝗥 𝗛𝗔𝗜 𝗬𝗘 𝗕𝗢𝗧 🚫🤡 ",
    " 𝗧𝗠𝗞𝗖 𝗠𝗘 𝗩𝗣𝗦 𝗛𝗢𝗦𝗧 𝗞𝗔𝗥𝗞𝗘 𝗗𝗗𝗢𝗦 𝗠𝗔𝗔𝗥𝗨𝗡𝗚𝗔 🚀📡 ",
    " 𝗧𝗘𝗥𝗜 𝗥𝗔𝗡𝗗𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗕𝗔𝗟𝗔𝗧𝗞𝗔𝗥 𝗞𝗔𝗥𝗨𝗡𝗚𝗔 𝗗𝗜𝗡 𝗗𝗔𝗛𝗔𝗗𝗘 💀🏴‍☠️ ",
    " 𝗚𝗜𝗧𝗛𝗨𝗕 𝗣𝗘 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗜 𝗥𝗘𝗣𝗢 𝗣𝗨𝗕𝗟𝗜𝗖 𝗛𝗔𝗜 🐙🔞 ",
]

anandslide10_texts = [
    " 𝙉𝙄 𝙉𝙄 𝘼𝘼𝘽 𝙈𝙐𝙅𝙃𝙀 𝙆𝙐𝘾𝙃 𝙉𝙄 𝙋𝘼𝙏𝘼 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙏𝙃𝙊 𝘾𝙃𝙐𝘿𝙀𝙂𝙄🤢🔥",
    " 𝙈𝘼𝙁𝙄 𝙈𝘼𝙉𝙂 𝙇𝙀 𓆩🕸️⃟𓆪 ⪻ Ꭺɴᴀɴᴅ Ꮋᴇʀᴇ 𝙎𝙀 ⪼ ",
    " 𝘼𝘼𝙂 𝙇𝘼𝙂𝙄 𝘽𝘼𝙎𝙏𝙄 𝙈𝘼𝙄 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝘾𝙃𝙐𝘿𝙄 𝙈𝘼𝙎𝙏𝙄 𝙈𝘼𝙄😂🔥",
    " 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙊𝙈 𝙆𝙄 𝙍𝘼𝙉𝘿𝙔 𝘽𝘼𝙉𝘼𝙐 ?😂🔥",
    " 𝘽𝙄𝙃𝘼𝙍𝙄 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙍𝙉𝘿𝙔𝙔 𝙀𝙔😭🔥",
    " 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙍𝘼𝙉𝘿𝙄 𝙃𝘼𝙄 𝘽𝙎𝙎 𝘽𝘼𝘼𝙏 𝙆𝙃𝙏𝙈.𖥔 ݁ ˖𓂃.☘︎ ݁˖",
    " 𝘽𝙀𝙏𝘼 𝙏𝙐𝙉𝙀 𝙂𝙇𝙏 𝘽𝙉𝘿𝙀 𝙎𝙀 𝙋𝘼𝙉𝙂𝘼 𝙇𝙀 𝙇𝙄𝙔𝘼 𝙃𝘼𝙄.𖥔 ݁ ˖𓂃.☘︎ ݁˖",
    " 𝙏𝙀𝙍𝙄 𝘼𝙈𝙈𝘼 𝙆𝙊 𝙇𝘼𝙏𝙆𝘼 𝙆𝙀 𝘾𝙃𝙊𝘿𝙐𝙉𝙂𝘼.𖥔 ݁ ˖𓂃.☘︎ ݁˖",
    " 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝘼 𝙂𝘼𝙍𝘼𝙈 𝘽𝙃𝙊𝙎𝘿𝘼.𖥔 ݁ ˖𓂃.☘︎ ݁˖",
    " 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃𝙊𝘿 𝘾𝙃𝙊𝘿 𝙆𝙀 𝙈𝘼𝘼𝙍 𝘿𝙐𝙉𝙂𝘼.𖥔 ݁ ˖𓂃.☘︎ ݁˖",
]

ANANDSLIDE_POOLS = {
    "anandslide1": anandslide1_texts,
    "anandslide2": anandslide2_texts,
    "anandslide3": anandslide3_texts,
    "anandslide4": anandslide4_texts,
    "anandslide5": anandslide5_texts,
    "anandslide6": anandslide6_texts,
    "anandslide7": anandslide7_texts,
    "anandslide8": anandslide8_texts,
    "anandslide9": anandslide9_texts,
    "anandslide10": anandslide10_texts,
}

# ────────────────────────────────────────────────
#       SLIDERSPAM TEXT LIST ({target} KI JAGAH NAAM AAYEGA)
# ────────────────────────────────────────────────
sliderspam_texts = [
    "{target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐌ᴇ Ꭺɴᴀɴᴅ 𝐁ᴀᴀᴘ 𝐊ᴀ 𝐋ᴜɴᴅ 🔥💥",
    "{target} 𝐂ʜᴀʟ 𝐆ᴜʟᴀᴀᴍ 𝐀ᴘɴᴇ 𝐁ᴀᴀᴘ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐊ᴇ 𝐒ᴀᴀᴍɴᴇ 𝐉ʜᴜᴋ 👑",
    "{target} 𝐓ᴇʀɪ 𝐁ᴇʜᴇɴ 𝐊ɪ 𝐂ʜᴜᴅᴀɪ 𝐏ᴜʀᴇ 𝐆ᴄ 𝐌ᴇ 𝐂ʜᴀʟ 𝐑ᴀʜɪ 𝐇ᴀɪ 😂🔥",
    "{target} 𝐑ᴀɴᴅɪ 𝐊ᴇ 𝐁ᴀᴄᴄʜᴇ 𝐀ᴜᴋᴀᴛ 𝐌ᴇ 𝐑ᴇʜ 𝐖ᴀʀɴᴀ 𝐏ᴇʟ 𝐃ᴜɴɢᴀ 💀⚔️",
    "{target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐑ᴀɴᴅɪ 𝐇ᴀɪ 𝐀ᴜʀ Ꭺɴᴀɴᴅ 𝐓ᴇʀᴀ 𝐁ᴀᴀᴘ 𝐇ᴀɪ 🛐💥",
]

# ────────────────────────────────────────────────
#       SPAM (1-10) TEXT LISTS ({target} KI JAGAH NAAM AAYEGA)
# ────────────────────────────────────────────────
spam1_texts = [
    "{target} 𝐁ᴀᴛʜʀᴏᴏᴍ ᴍᴇ  𝐆ɪʀᴇ ʜᴜᴇ 𝐆ᴀᴀᴅʜᴇ 𝐒ʜᴀᴍᴘᴏᴏ, ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ 𝐂ʜᴜᴛ ᴘʀ 𝐆ᴀʀᴀᴍ 𝐂ʜᴀᴀɴᴛᴇ ᴍᴀᴀʀᴜɴɢᴀ 🌰\n\n\n" * 17,
    "{target}  𝐁ᴀᴛʜʀᴏᴏᴍ ᴍᴇ  𝐆ɪʀᴇ ʜᴜᴇ 𝐆ᴀᴀᴅʜᴇ 𝐒ʜᴀᴍᴘᴏᴏ, ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ 𝐂ʜᴜᴛ ᴘʀ 𝐆ᴀʀᴀᴍ 𝐂ʜᴀᴀɴᴛᴇ ᴍᴀᴀʀᴜɴɢᴀ 🥐\n\n\n" * 17,
    "{target}  𝐁ᴀᴛʜʀᴏᴏᴍ ᴍᴇ  𝐆ɪʀᴇ ʜᴜᴇ 𝐆ᴀᴀᴅʜᴇ 𝐒ʜᴀᴍᴘᴏᴏ, ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ 𝐂ʜᴜᴛ ᴘʀ 𝐆ᴀʀᴀᴍ 𝐂ʜᴀᴀɴᴛᴇ ᴍᴀᴀʀᴜɴɢᴀ 🍗\n\n\n" * 17,
]

spam2_texts = [
    "{target}  ƬЄƦ𝖨 M𝖠 ƘƠ Ƥ𝖠Ƙ𝖠Ɗ ƘЄ ƇӇƠƊ Ɗ𝖴 ƁƲƦ𝖠 ƬƠӇ ƝӇ𝖨 M𝖠ƝЄƓA ¡☢️!\n\n" * 17,
    "{target}  ƬЄƦ𝖨 M𝖠 ƘƠ Ƥ𝖠Ƙ𝖠Ɗ ƘЄ ƇӇƠƊ Ɗ𝖴 ƁƲƦ𝖠 ƬƠӇ ƝӇ𝖨 M𝖠ƝЄƓA ¡⚠️!\n\n" * 17,
    "{target}  ƬЄƦ𝖨 M𝖠 ƘƠ Ƥ𝖠Ƙ𝖠Ɗ ƘЄ ƇӇƠƊ Ɗ𝖴 ƁƲƦ𝖠 ƬƠӇ ƝӇ𝖨 M𝖠ƝЄƓA ¡☣️!\n\n" * 17,
]

spam3_texts = [
    "{target}  ƬƲMӇƛƦƖ Mƛƛ ϾӇƠƊƘƛƦ ƘƠƬӇ𝘌 ƤƛƦ Ƒ𝘌Ƙ Ɗ𝘌Ɠƛ ƛƝƛƝƊ 💥\n\n" * 17,
    "{target}  ƬƲMӇƛƦƖ Mƛƛ ϾӇƠƊƘƛƦ ƘƠƬӇ𝘌 ƤƛƦ Ƒ𝘌Ƙ Ɗ𝘌Ɠƛ ƛƝƛƝƊ 👾\n\n" * 17,
    "{target}  ƬƲMӇƛƦƖ Mƛƛ ϾӇƠƊƘƛƦ ƘƠƬӇ𝘌 ƤƛƦ Ƒ𝘌Ƙ Ɗ𝘌Ɠƛ ƛƝƛƝƊ 👾\n\n" * 17,
]

spam4_texts = [
    "⟨ {target} ⟩  ✩‧₊ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐒ɪʟᴀʏɪ 𝐊ʀ ˖ ᡣ𐭩 ⊹ <🥵>\n" * 17,
    "⟨ {target} ⟩  ✩‧₊ 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛ 𝐒ɪʟᴀʏɪ 𝐊ʀ ˖ ᡣ𐭩 ⊹ <😡>\n" * 17,
]

spam5_texts = [
    "{target} 𝗧𝗘𝗥𝗜 𝗕𝗔𝗛𝗘𝗡 𝗞𝗘 𝗦𝗔𝗔𝗧 𝗦𝗘𝗫 𝗞𝗥𝗨 𝗚𝗔 𝗕𝗛𝗔𝗔𝗚 𝗠𝗧 𝗠𝗔𝗗𝗥𝗖𝗛𝗢𝗗🤍🌙\n\n" * 17,
    "{target} 𝗧𝗘𝗥𝗜 𝗕𝗔𝗛𝗘𝗡 𝗞𝗘 𝗦𝗔𝗔𝗧 𝗦𝗘𝗫 𝗞𝗥𝗨 𝗚𝗔 𝗕𝗛𝗔𝗔𝗚 𝗠𝗧 𝗠𝗔𝗗𝗥𝗖𝗛𝗢𝗗🌔⭐\n\n" * 17,
]

spam6_texts = [
    "𝘼𝙉𝙏𝘼𝙍 𝙈𝘼𝙉𝙏𝘼𝙍 𝙎𝙃𝘼𝙄𝙏𝘼𝙉𝙄 𝙆𝙃𝙊𝙋𝘿𝘼 {target} 𝙆𝘼𝙈𝙅𝙊𝙍 𝙆𝙀𝙀𝘿𝙀 𝙆𝙄 𝙈𝘼𝘼 𝙆𝘼 𝘽𝙃𝙊𝙎𝘿𝘼 ༺♡༻🩵彡彡\n\n" * 17,
    "𝘼𝙉𝙏𝘼𝙍 𝙈𝘼𝙉𝙏𝘼𝙍 𝙎𝙃𝘼𝙄𝙏𝘼𝙉𝙄 𝙆𝙃𝙊𝙋𝘿𝘼 {target} 𝙆𝘼𝙈𝙅𝙊𝙍 𝙆𝙀𝙀𝘿𝙀 𝙆𝙄 𝙈𝘼𝘼 𝙆𝘼 𝘽𝙃𝙊𝙎𝘿𝘼 ༺♡༻❤️彡彡\n\n" * 17,
]

spam7_texts = [
    "{target} ƲƬӇ ƤƛƖƦ ƤƘƊ ӇƲⱮƛƦE\n\n\n\n" * 17,
    "{target} ƬEƦƖ Ɱƛ ƘƖ ƇӇƲƬ ⱮE ƛƛƓ ʟƛƓƛ ƊƲƝƓƛ ⱮƇ\n\n\n\n" * 17,
]

spam8_texts = [
    "𝐀ʟᴇ𝐗𝖺 ⭕ ᴘʟᴀʏ - <  {target}   > ᴋɪ ᴍᴜᴍᴍʏ ᴋɪ ᴄʜᴜᴅᴀɪ 💽ㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤ0:35 ━❍──────── -5:32 ↻     ⊲  Ⅱ  ⊳     ↺\n" * 17,
    "𝐀ʟᴇ𝐗𝖺 ⭕ ᴘʟᴀʏ - <  {target}   > ᴋɪ ᴍᴜᴍᴍʏ ᴋɪ ᴄʜᴜᴅᴀɪ 📀ㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤㅤ0:35 ━❍──────── -5:32 ↻     ⊲  Ⅱ  ⊳     ↺\n\n" * 17,
]

spam9_texts = [
    "< {target} >    Ƭᴇʀɪ Mᴀᴀ 25 Ƥᴀɪsᴇ Mᴇ Ɗᴇɢɪ💚\n\n" * 17,
    "Ƥᴀᴛʜᴀʀ Mᴀᴀʀ Ƙᴇ    < {target} >    Ƭᴇʀɪ Mᴀᴀ Ƙᴀ Ɓʜᴏsᴅᴀ Ƒᴀᴅ Ɗᴜɴɢᴀ❤️‍🩹\n\n" * 17,
]

spam10_texts = [
    "⟨⟨ {target} ⟩⟩ 𝙏𝙀𝙍𝘼 𝘽𝘼𝘼𝙋 𝘽𝙃𝙀 𝙏𝙄𝙆𝘼 𝙃 10 𝘿𝙄𝙉 𝙎𝙀 𝙐𝙋𝘼𝙍❓ 𓆩♨️𓆪\n\n" * 17,
    "⟨⟨ {target} ⟩⟩ 𝙏𝙀𝙍𝘼 𝘽𝘼𝘼𝙋 𝘽𝙃𝙀 𝙏𝙄𝙆𝘼 𝙃 10 𝘿𝙄𝙉 𝙎𝙀 𝙐𝙋𝘼𝙍❓ 𓆩⛩️𓆪\n\n" * 17,
]

spamname_texts = [
    "Tʜᴇʏ Cᴀʟʟ Mᴇ - ( Aɴᴀɴᴅ ) अब्बू 👑",
]

# ────────────────────────────────────────────────
#       10 DEDICATED NAME CHANGER (NC1..NC10) TEXT COLUMNS
# ────────────────────────────────────────────────
nc1_texts = [
    "❮🌑❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
    "❮🌒❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
    "❮🌓❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
    "❮🌔❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
    "❮🌕❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
    "❮🌖❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
    "❮🌗❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
    "❮🌘❯ {target} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫",
]

nc2_texts = [
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋💛𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋🩵𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋💜𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋💚𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋❤️𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋💙𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋🤎𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋❤️‍🩹𒅋",
    "{target} 𝙏𝙈𝙆𝘾 𝘾𝙃𝘼𝙋𝙋𝘼𝙇 𝙈𝘼𝙍𝙐𝙉𝙂𝘼 𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋💔𒅋",
]

nc3_texts = [
    "{target}  𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦅>\n",
    "{target}  𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦜>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦇>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦩>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦢>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦐>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🫍>\n",
    "{target}  𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦣>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🐫>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🐆>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🦏>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🐊>\n",
    "{target} 𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🐍>\n",
    "{target}  𝐒ʜꪊᴛ 𝐔ᴘ 𝐊ᴜᴛɪʏᴀ 𝐊ᴇ 𝐋ᴀᴅᛕꫀ\n꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅꧅\n<🐖>\n",
]

nc4_texts = [
    "🥵 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🥶 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🤢 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🤮 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "👾 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "💢 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "💤 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "⚡ {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🍌 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🍓 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🧃 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🧊 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
    "🚀 {target} ᑕᕼᑌᑭ ᗰᗩᴋᴇᒪᴏᗪᴇ 𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧𒈙🫧",
]

nc5_texts = [
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(😥)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(💔)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(😢)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(😭)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(🥀)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(🖤)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(😞)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(😔)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(💀)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(⚰️)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(🕊️)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(🥺)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(😿)",
    "{target}  𝐊ʏᴀ 𝐑ᴇ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐁ᴀᴀᴘ  sᴇ 𝐋ᴀᴅᴇɢᴀ 𝐈ᴛɴᴀ 𝐁ᴀᴅᴀ 𝐇ᴏɢʏᴀ𓂃⋆.˚🏃🔥🧯𓂃⋆.˚🏃🔥🧯-(🫀)",
]

nc6_texts = [
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ🧡",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ❤️",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ🩷",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ🤍",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ🩶",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ🖤",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ🤎",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ💜",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ💙",
    "{target} 𝐓ᴇʀʏ 𝐌ᴏᴍ ⋆ ˚｡⋆୨୧˚Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ //-🖤🌙 ˚୨୧⋆｡˚ ⋆ 𝐊ᴇ 𝐋ᴜɴᴅ 𝐏ᴇ 𝐍ᴀᴄʜɪ¿𑁍ࠬܓ💚",
]

nc7_texts = [
    " {target} 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃O𝘿𝙆𝙀 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙈𝙀 𝙁𝙀𝙆𝘿𝙐𝙉𝙂𝘼ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍 ᯓ★🤍",
    " {target} 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃O𝘿𝙆𝙀 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙈𝙀 𝙁𝙀𝙆𝘿𝙐𝙉𝙂𝘼ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶 ᯓ★🩶",
    " {target} 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃O𝘿𝙆𝙀 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙈𝙀 𝙁𝙀𝙆𝘿𝙐𝙉𝙂𝘼ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤 ᯓ★🖤",
    " {target} 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃O𝘿𝙆𝙀 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙈𝙀 𝙁𝙀𝙆𝘿𝙐𝙉𝙂𝘼ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚 ᯓ★💚",
    " {target} 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃O𝘿𝙆𝙀 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙈𝙀 𝙁𝙀𝙆𝘿𝙐𝙉𝙂𝘼ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜 ᯓ★💜",
    " {target} 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃O𝘿𝙆𝙀 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙈𝙀 𝙁𝙀𝙆𝘿𝙐𝙉𝙂𝘼ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡 ᯓ★🧡",
    " {target} 𝙏𝙀𝙍𝙄 𝙈𝘼𝘼 𝙆𝙊 𝘾𝙃O𝘿𝙆𝙀 𝘿𝙐𝙎𝙏𝘽𝙄𝙉 𝙈𝙀 𝙁𝙀𝙆𝘿𝙐𝙉𝙂𝘼ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎 ᯓ★🤎",
]

nc8_texts = [
    "   {target} 𝙼𝙰𝙰 𝙲𝙷𝚄𝙳𝙰 𝚁𝙰𝙽𝙳𝚈𝙺𝙴 !!꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊 〘❌〙",
    "{target} 𝙼𝙰𝙰 𝙲𝙷𝚄𝙳𝙰 𝚁𝙰𝙽𝙳𝚈𝙺𝙴 !!꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊 〘♨️〙",
    "{target} 𝙼𝙰𝙰 𝙲𝙷𝚄𝙳𝙰 𝚁𝙰𝙽𝙳𝚈𝙺𝙴 !!꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊 〘️✅〙",
    "{target} 𝙼𝙰𝙰 𝙲𝙷𝚄𝙳𝙰 𝚁𝙰𝙽𝙳𝚈𝙺𝙴 !!꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊 〘♻️〙",
    "{target} 𝙼𝙰𝙰 𝙲𝙷𝚄𝙳𝙰 𝚁𝙰𝙽𝙳𝚈𝙺𝙴 !!꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊 〘❇️〙",
    "{target} 𝙼𝙰𝙰 𝙲𝙷𝚄𝙳𝙰 𝚁𝙰𝙽𝙳𝚈𝙺𝙴 !!꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊 〘️🔰〙",
    "{target} 𝙼𝙰𝙰 𝙲𝙷𝚄𝙳𝙰 𝚁𝙰𝙽𝙳𝚈𝙺𝙴 !!꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊⭕꧁༺༒︎༻꧂🧊 〘〽️〙",
]

nc9_texts = [
    "𝜗𝜚⋆₊🍁˚{target} Tᴇʀɪ Mᴀᴀ Kᴀ Bʜᴏsᴅᴀ Fᴀᴀᴅ Dᴜɴɢᴀ\n𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💙 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💥 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫 ",
    "𝜗𝜚⋆₊🌱˚{target} Tᴇʀɪ Mᴀᴀ Kᴀ Bʜᴏsᴅᴀ Fᴀᴀᴅ Dᴜɴɢᴀ\n𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💙 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💥 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫 ",
    "𝜗𝜚⋆₊🌿˚{target} Tᴇʀɪ Mᴀᴀ Kᴀ Bʜᴏsᴅᴀ Fᴀᴀᴅ Dᴜɴɢᴀ\n𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💙 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💥 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫 ",
    "𝜗𝜚⋆₊🍃˚{target} Tᴇʀɪ Mᴀᴀ Kᴀ Bʜᴏsᴅᴀ Fᴀᴀᴅ Dᴜɴɢᴀ\n𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💙 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💥 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫 ",
    "𝜗𝜚⋆₊☘️˚{target} Tᴇʀɪ Mᴀᴀ Kᴀ Bʜᴏsᴅᴀ Fᴀᴀᴅ Dᴜɴɢᴀ\n𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💙 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💥 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫 ",
    "𝜗𝜚⋆₊🍀˚{target} Tᴇʀɪ Mᴀᴀ Kᴀ Bʜᴏsᴅᴀ Fᴀᴀᴅ Dᴜɴɢᴀ\n𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💙 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💥 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫 ",
    "𝜗𝜚⋆₊🪴˚{target} Tᴇʀɪ Mᴀᴀ Kᴀ Bʜᴏsᴅᴀ Fᴀᴀᴅ Dᴜɴɢᴀ\n𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💙 𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒐫𒀰𒐫𒐫🧡𒀰𒐫𒐫𒀰𒐫𒐫💛𒀰𒐫𒐫𒀰𒐫𒐫💚𒀰𒐫𒐫𒀰𒐫𒐫💥 𒀰𒐫𒀰𒐫𒐰𒐫❤𒀰𒐫𒐫 ",
]

nc10_texts = [
    "𓊈🔥𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈🔥𓊉 ⟢  {ist} ",
    "𓊈⚡𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈⚡𓊉 ⟢  {ist}",
    "𓊈💢𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈💢𓊉 ⟢  {ist}",
    "𓊈❄️𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈❄️𓊉 ⟢  {ist}",
    "𓊈🌀𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈🌀𓊉 ⟢  {ist}",
    "𓊈🧌𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈🧌 𓊉 ⟢  {ist}",
    "𓊈👾𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈👾𓊉 ⟢  {ist} ",
    "𓊈👽𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈👽𓊉 ⟢  {ist}",
    "𓊈🌊𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈🌊𓊉 ⟢  {ist}",
    "𓊈🌍 𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈🌍𓊉 ⟢  {ist}",
    "𓊈🪐𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈🪐𓊉 ⟢  {ist}",
    "𓊈🌙𓊉 {target} 𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐂ʜᴜᴅɴᴇ 𝐊ᴀ 𝐒ᴀᴍᴀʏ  જ⁀➴ 𓊈🌙𓊉 ⟢  {ist}",
]

NC_POOLS = {
    1: nc1_texts,
    2: nc2_texts,
    3: nc3_texts,
    4: nc4_texts,
    5: nc5_texts,
    6: nc6_texts,
    7: nc7_texts,
    8: nc8_texts,
    9: nc9_texts,
    10: nc10_texts,
}

ALL_SPAM_POOLS = [
    spam1_texts, spam2_texts, spam3_texts, spam4_texts, spam5_texts,
    spam6_texts, spam7_texts, spam8_texts, spam9_texts, spam10_texts,
]

# ────────────────────────────────────────────────
#                   DECORATOR
# ────────────────────────────────────────────────
commands = {}

def register_cmd(name: str, needs_reply: bool = False, group_only: bool = False):
    def decorator(func):
        key = (name or "").lower().strip()
        if not key:
            raise ValueError("Command name cannot be empty")
        if key in commands:
            raise ValueError(f"Duplicate command registered: {key}")
        commands[key] = {
            "func": func,
            "needs_reply": bool(needs_reply),
            "group_only": bool(group_only),
        }
        return func
    return decorator


# ================= FASTGC ENGINE =================

async def fast_title_edit(chat_id, title):
    safe_title = (title or "").strip()[:255]
    if not safe_title:
        return False
    try:
        peer = await bot.get_input_entity(chat_id)
        await bot(functions.channels.EditTitleRequest(
            channel=peer,
            title=safe_title
        ))
        return True
    except Exception:
        try:
            await bot(functions.messages.EditChatTitleRequest(
                chat_id=int(chat_id),
                title=safe_title
            ))
            return True
        except Exception as e:
            print(f"[FastGC] Title edit failed → {str(e)[:80]}")
            return False


async def gc_fast_loop(chat_id):
    try:
        while True:
            if not FASTGC_STATE.get("active"):
                break
            template = FASTGC_STATE.get("template")
            if not template:
                break
            emoji = random.choice(GC_FAST_EMOJIS)
            new_title = str(template).replace("{emoji}", emoji)
            ok = await fast_title_edit(chat_id, new_title)
            await asyncio.sleep(max(4, GC_FAST_INTERVAL) if ok else 7)
    except asyncio.CancelledError:
        return
    except Exception as e:
        print(f"[FastGC Loop Crash] → {str(e)[:80]}")


# ────────────────────────────────────────────────
#             6-PART MENU (.menu, .menu1..6)
# ────────────────────────────────────────────────
@register_cmd("menu")
async def cmd_menu(event, _):
    global menu_banner_msg
    menu = """══════════════════════
              Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ  ❄️
        Uʟᴛɪᴍᴀᴛᴇ Mᴜʟᴛɪ - Usᴇʀʙᴏᴛ
══════════════════════
   
    ╰⪼ Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ Mᴇɴᴜ's

.ᴍᴇɴᴜ1  -  Aɴᴀɴᴅ Sᴘᴀᴍs Mᴇɴᴜ 🧡

.ᴍᴇɴᴜ2  -  Aɴᴀɴᴅ Sʟɪᴅᴇs Mᴇɴᴜ 💚

.ᴍᴇɴᴜ3  - Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ Mᴇɴᴜ 💙

.ᴍᴇɴᴜ4  -  Oᴛʜᴇʀ Cᴍᴅ Mᴇɴᴜ 🩷

.ᴍᴇɴᴜ5  -  Mᴜʟᴛɪ Bɪɴᴅ Mᴇɴᴜ 🩶

.ᴍᴇɴᴜ6  -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ (NC1-10) Mᴇɴᴜ 💜"""

    await safe_edit(event, menu)

    if menu_banner_msg:
        chat_id, msg_id = menu_banner_msg
        try:
            msg = await bot.get_messages(chat_id, ids=msg_id)
            if msg and msg.media:
                await bot.send_file(
                    event.chat_id,
                    file=msg.media,
                    caption="Ꭺɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ Eɴᴛᴇʀ 🦢"
                )
        except Exception:
            pass


@register_cmd("menu1")
async def cmd_menu1(event, _):
    txt = """═════════════════════    
          Aɴᴀɴᴅ Sᴘᴀᴍ Mᴇɴᴜ 🧡
═════════════════════

.sᴘᴀᴍ1    -  Aɴᴀɴᴅ Sᴘᴀᴍ 1
.sᴘᴀᴍ2    -  Aɴᴀɴᴅ Sᴘᴀᴍ 2
.sᴘᴀᴍ3    -  Aɴᴀɴᴅ Sᴘᴀᴍ 3
.sᴘᴀᴍ4    -  Aɴᴀɴᴅ Sᴘᴀᴍ 4
.sᴘᴀᴍ5    -  Aɴᴀɴᴅ Sᴘᴀᴍ 5
.sᴘᴀᴍ6    -  Aɴᴀɴᴅ Sᴘᴀᴍ 6
.sᴘᴀᴍ7    -  Aɴᴀɴᴅ Sᴘᴀᴍ 7
.sᴘᴀᴍ8    -  Aɴᴀɴᴅ Sᴘᴀᴍ 8
.sᴘᴀᴍ9    -  Aɴᴀɴᴅ Sᴘᴀᴍ 9
.sᴘᴀᴍ10  -  Aɴᴀɴᴅ Sᴘᴀᴍ 10
.ssᴘᴀᴍ    -  Sᴛᴏᴘ Sᴘᴀᴍ 1-10

.sᴘᴀᴍɴᴀᴍᴇ - Sᴘᴀᴍ + Nᴀᴍᴇ Cʜᴀɴɢᴇ (| custom text)
.ssᴘᴀᴍɴᴀᴍᴇ - Sᴛᴏᴘ Sᴘᴀᴍ + Nᴄ

.sᴘʀᴀʏ - Yᴏᴜʀ Tᴇxᴛ Sᴘᴀᴍ Cᴍᴅ
.ᴅsᴘʀᴀʏ - Sᴛᴏᴘ Yᴏᴜʀ Tᴇxᴛ Sᴘᴀᴍ Cᴍᴅ

══════════════════════
Sᴄʀɪᴘᴛ Cʀᴇᴀᴛᴇ Bʏ Aɴᴀɴᴅ Kᴇɴɢ 🧡
══════════════════════"""
    await safe_edit(event, txt)


@register_cmd("menu2")
async def cmd_menu2(event, _):
    txt = """═════════════════════    
          Aɴᴀɴᴅ sʟɪᴅᴇ Mᴇɴᴜ 💚
═════════════════════

.sʟɪᴅᴇ1    -  Aɴᴀɴᴅ sʟɪᴅᴇ 1
.sʟɪᴅᴇ2    -  Aɴᴀɴᴅ sʟɪᴅᴇ 2
.sʟɪᴅᴇ3    -  Aɴᴀɴᴅ sʟɪᴅᴇ 3
.sʟɪᴅᴇ4    -  Aɴᴀɴᴅ sʟɪᴅᴇ 4
.sʟɪᴅᴇ5    -  Aɴᴀɴᴅ sʟɪᴅᴇ 5
.sʟɪᴅᴇ6    -  Aɴᴀɴᴅ sʟɪᴅᴇ 6
.sʟɪᴅᴇ7    -  Aɴᴀɴᴅ sʟɪᴅᴇ 7
.sʟɪᴅᴇ8    -  Aɴᴀɴᴅ sʟɪᴅᴇ 8
.sʟɪᴅᴇ9    -  Aɴᴀɴᴅ sʟɪᴅᴇ 9
.sʟɪᴅᴇ10  -  Aɴᴀɴᴅ sʟɪᴅᴇ 10
.sᴀɴᴀɴᴅsʟɪᴅᴇ - Sᴛᴏᴘ Aɴᴀɴᴅ Sʟɪᴅᴇ

.sʟɪᴅᴇʀsᴘᴀᴍ - Sʟɪᴅᴇ Sᴘᴀᴍ
.ssʟɪᴅᴇʀsᴘᴀᴍ - Sᴛᴏᴘ Sʟɪᴅᴇ Sᴘᴀᴍ

         ➞  Exᴛʀᴀ Cᴍᴅ Fᴏʀ Sʟɪᴅᴇ 💚
.ʀʀ   .ғʟᴀɢ  .ʜʀʀ  .ʀᴇᴘʟʏ  .ʀᴇᴘʟʏɢᴏᴅ  .ʀᴇᴘʟʏᴀɴᴀɴᴅ
     
         ➞  Sᴛᴏᴘ Exᴛʀᴀ Cᴍᴅ Fᴏʀ Sʟɪᴅᴇ 💚
.sʀʀ   .sғʟᴀɢ  .sʜʀʀ  .sʀᴇᴘʟʏ  .sɢᴏᴅ        .sᴀɴᴀɴᴅ
     
══════════════════════
Sᴄʀɪᴘᴛ Cʀᴇᴀᴛᴇ Bʏ Aɴᴀɴᴅ Kᴇɴɢ 💚
══════════════════════"""
    await safe_edit(event, txt)


@register_cmd("menu3")
async def cmd_menu3(event, _):
    txt = """═════════════════════    
          Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   Mᴇɴᴜ 💙
═════════════════════

.ғʀʀ1    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   1
.ғʀʀ2    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   2
.ғʀʀ3    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   3
.ғʀʀ4    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   4
.ғʀʀ5    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   5
.ғʀʀ6    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   6
.ғʀʀ7    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   7
.ғʀʀ8    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   8
.ғʀʀ9    -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   9
.ғʀʀ10  -  Aɴᴀɴᴅ Fᴏʀᴡᴀʀᴅ   10

.sғʀʀ     -  Sᴛᴏᴘ Aʟʟ Fᴏʀᴡᴀʀᴅs
    
══════════════════════
Sᴄʀɪᴘᴛ Cʀᴇᴀᴛᴇ Bʏ Aɴᴀɴᴅ Kᴇɴɢ 💙
══════════════════════"""
    await safe_edit(event, txt)


@register_cmd("menu4")
async def cmd_menu4(event, _):
    txt = """═════════════════════    
          Oᴛʜᴇʀ Cᴍᴅ Mᴇɴᴜ 🩷
═════════════════════
 
 .𝐓ᴛs -  ᴠᴏɪᴄᴇ ᴍsɢ  
 .𝐐ʀᴄᴏᴅᴇ  -  ɢᴇɴᴇʀᴀᴛᴇ ǫʀ  
 .𝐅ᴀɴᴄʏ -  ғᴀɴᴄʏ sᴛʏʟᴇ 
 .𝐒ᴛʏʟᴇ -  ᴛᴇxᴛ ғᴏʀᴍᴀᴛ  
 .𝐄ᴍᴏᴊɪ  -  ᴇᴍᴏᴊɪ sᴛʏʟᴇ  
 .𝐂ᴀʟᴄ  -  ᴄᴀʟᴄᴜʟᴀᴛᴏʀ  
 .𝐖ᴇᴀᴛʜᴇʀ  -  ᴡᴇᴀᴛʜᴇʀ ʀᴇᴘᴏʀᴛ 
 .𝐈ᴘ  -  ɪᴘ ʟᴏᴏᴋᴜᴘ  
 .𝐒ʜᴏʀᴛ  -  sʜᴏʀᴛ ʟɪɴᴋ  
 .𝐌ᴜsɪᴄ  -  ᴅᴏᴡɴʟᴏᴀᴅ ᴍᴜsɪᴄ 
 .𝐍ᴏᴛᴇsᴀᴅᴅ <text> -  sᴀᴠᴇ ɴᴏᴛᴇ  
 .𝐍ᴏᴛᴇsʟɪsᴛ -  ʟɪsᴛ ɴᴏᴛᴇs  
 .𝐍ᴏᴛᴇsᴅᴇʟᴇᴛᴇ <id> -  ᴅᴇʟᴇᴛᴇ ɴᴏᴛᴇ  
 .𝐏ɪɴɢ -  ᴄʜᴇᴄᴋ ʟᴀᴛᴇɴᴄʏ  
 .𝐒ᴛᴀᴛᴜs -  ᴜsᴇʀʙᴏᴛ sᴛᴀᴛᴜs  
 .𝐅ʟɪᴘ -  ᴄᴏɪɴ ғʟɪᴘ  
 .𝐃ɪᴄᴇ -  ʀᴏʟʟ ᴅɪᴄᴇ  
 .𝐈ɴғᴏ -  ᴜsᴇʀ ɪɴғᴏ  
 .𝐁ᴀɴɴᴇʀ  -  sᴇᴛ ᴍᴇɴᴜ ʙᴀɴɴᴇʀ 
 .𝐑ᴇᴍʙᴀɴɴᴇʀ -  ʀᴇᴍᴏᴠᴇ ʙᴀɴɴᴇʀ 
 .𝐌ᴜᴛᴇ         -  ʟᴏᴄᴀʟ ᴍᴜᴛᴇ  
 .𝐔ɴᴍᴜᴛᴇ     -  ʟᴏᴄᴀʟ ᴜɴᴍᴜᴛᴇ  
 .𝐆ᴍᴜᴛᴇ       -  ɢʟᴏʙᴀʟ ᴍᴜᴛᴇ  
 .𝐆ᴜɴᴍᴜᴛᴇ  -  ɢʟᴏʙᴀʟ ᴜɴᴍᴜᴛᴇ  
 .𝐌ᴜᴛᴇʟɪsᴛ  -  sʜᴏᴡ ᴍᴜᴛᴇ sᴛᴀᴛᴜs  
 .𝐁ᴀɴ         -  ʙᴀɴ ᴜsᴇʀ (ɢʀᴏᴜᴘ)
 .𝐔ɴʙᴀɴ       -  ᴜɴʙᴀɴ ᴜsᴇʀ (ɢʀᴏᴜᴘ)
 .𝐋ᴏᴄᴋ          -  ʟᴏᴄᴋ ɢʀᴏᴜᴘ (ᴀᴜᴛᴏ-ᴅᴇʟᴇᴛᴇ)
 .𝐔ɴʟᴏᴄᴋ      -  ᴜɴʟᴏᴄᴋ ɢʀᴏᴜᴘ  
 .𝐓ʜʀᴏᴡ      -  ᴋɪᴄᴋ ᴜsᴇʀ (ɢʀᴏᴜᴘ)
 .𝐏ᴜʀɢᴇ      -  ᴅᴇʟᴇᴛᴇ ᴍᴇssᴀɢᴇs
 .𝐒ᴀғᴇ / .𝐔ɴsᴀғᴇ / .𝐒ᴀғᴇʟɪsᴛ
 .𝐒ᴀғᴇsʜɪᴇʟᴅ / .𝐒sᴀғᴇsʜɪᴇʟᴅ
 .𝐂ᴏᴘʏ      - Cʟᴏɴᴇ Iᴅ 
 .𝐍ᴏʀᴍᴀʟ - Oʀɪɢɪɴᴀʟ ɪᴅ
 .𝐒ᴀғᴇɴᴀᴍᴇ <name> - Aᴜᴛᴏ-ᴅᴇʟᴇᴛᴇ Nᴀᴍᴇ
 .𝐔ɴsᴀғᴇɴᴀᴍᴇ <name> - Rᴇᴍᴏᴠᴇ Nᴀᴍᴇ
 .𝐒ᴀғᴇɴᴀᴍᴇʟɪsᴛ - Lɪsᴛ Nᴀᴍᴇs

══════════════════════
Sᴄʀɪᴘᴛ Cʀᴇᴀᴛᴇ Bʏ Aɴᴀɴᴅ Kᴇɴɢ 🩷
══════════════════════"""
    await safe_edit(event, txt)


@register_cmd("menu5")
async def cmd_menu5(event, _):
    txt = """═════════════════════    
          Mᴜʟᴛɪ Bɪɴᴅ Mᴇɴᴜ 🩶
═════════════════════
 
.ᴀᴅᴅᴀᴄᴄ - Bɪɴᴅ Nᴇᴡ Iᴅ (Max 300)
.ᴏᴛᴘ - Vᴇʀɪғʏ Oᴛᴘ
.2ғᴀ - Vᴇʀɪғʏ 2FA Pᴀssᴡᴏʀᴅ 
.ғʟᴇᴇᴛ - Lɪsᴛ Bᴏᴜɴᴅ Aᴄᴄᴏᴜɴᴛ 
.ᴅᴇʟᴀᴄᴄ - Uɴʙɪɴᴅ Iᴅ
.ᴘʀᴏᴛᴇᴄᴛᴀʟʟ - Pʀᴏᴛᴇᴄᴛ Sᴇʟғ + Aʟʟ Bᴏᴜɴᴅ IDs
.ᴜɴᴘʀᴏᴛᴇᴄᴛᴀʟʟ - Uɴᴘʀᴏᴛᴇᴄᴛ Bᴏᴜɴᴅ IDs
.ғsᴘʀᴀʏ - Bᴏᴜɴᴅ Iᴅ Sᴘʀᴀʏ
.ғᴀᴅᴅ - Aᴅᴅ Bᴏᴜɴᴅ Iᴅ Iɴ Gᴄ
.ᴊᴏɪɴ - Gᴄ Jᴏɪɴ 
.ʟᴇᴀᴠᴇ - Lᴇᴀᴠᴇ Gᴄ
 
══════════════════════
Sᴄʀɪᴘᴛ Cʀᴇᴀᴛᴇ Bʏ Aɴᴀɴᴅ Kᴇɴɢ 🩶
══════════════════════"""
    await safe_edit(event, txt)


@register_cmd("menu6")
async def cmd_menu6(event, _):
    txt = """═════════════════════    
       Nᴀᴍᴇ Cʜᴀɴɢᴇʀ (NC1-10) Mᴇɴᴜ 💜
═════════════════════

.ɴᴄ1    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 1  <name>
.ɴᴄ2    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 2  <name>
.ɴᴄ3    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 3  <name>
.ɴᴄ4    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 4  <name>
.ɴᴄ5    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 5  <name>
.ɴᴄ6    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 6  <name>
.ɴᴄ7    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 7  <name>
.ɴᴄ8    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 8  <name>
.ɴᴄ9    -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 9  <name>
.ɴᴄ10  -  Nᴀᴍᴇ Cʜᴀɴɢᴇʀ 10 <name>

.ɴᴄ <name>  -  Dᴇғᴀᴜʟᴛ / Aʟʟ-Pᴏᴏʟ NC
.sɴᴄ [1-10]  -  Sᴛᴏᴘ NC Lᴏᴏᴘ (Aʟʟ ʏᴀ Sʟᴏᴛ)

.ғᴀsᴛɢᴄ sᴇᴛ <text {emoji}> - Eᴍᴏᴊɪ GC Tɪᴛʟᴇ
.ғᴀsᴛɢᴄ sᴛᴏᴘ - Sᴛᴏᴘ FᴀsᴛGC

══════════════════════
Sᴄʀɪᴘᴛ Cʀᴇᴀᴛᴇ Bʏ Aɴᴀɴᴅ Kᴇɴɢ 💜
══════════════════════"""
    await safe_edit(event, txt)


# ────────────────────────────────────────────────
#       FRR1 .. FRR10 & SFRR COMMANDS (MULTI-ACCOUNT)
# ────────────────────────────────────────────────
async def _resolve_frr_payload(event, arg: str):
    if event.is_reply:
        try:
            rep = await event.get_reply_message()
            if rep:
                return {
                    "mode": "forward",
                    "src_chat_id": int(event.chat_id),
                    "src_msg_id": int(rep.id),
                    "text": (rep.raw_text or arg or "").strip()[:4000],
                }
        except Exception:
            pass

    if arg and arg.strip():
        return {
            "mode": "text",
            "src_chat_id": None,
            "src_msg_id": None,
            "text": arg.strip()[:4000],
        }

    return None


async def _start_frr_slot(event, arg: str, slot: int):
    try:
        payload = await _resolve_frr_payload(event, arg)
        if not payload:
            return await safe_edit(
                event,
                f"❌ 𝐑ᴇᴘʟʏ 𝐓ᴏ 𝐀 𝐌sɢ 𝐎ʀ 𝐆ɪᴠᴇ 𝐓ᴇxᴛ\n👉 `.frr{slot}` (reply / text)"
            )

        chat = int(event.chat_id)
        key = (chat, slot)

        if key in frr_tasks and not frr_tasks[key].done():
            frr_tasks[key].cancel()

        frr_slots[key] = payload

        async def _frr_worker():
            await asyncio.sleep(((slot - 1) % 5) * 0.25)
            try:
                while key in frr_slots and key in frr_tasks:
                    cur = frr_slots.get(key)
                    if not cur:
                        break

                    for c in _all_live_clients():
                        if key not in frr_slots or key not in frr_tasks:
                            break
                        if cur["mode"] == "forward" and cur.get("src_msg_id"):
                            await throttled_forward(
                                c,
                                chat,
                                cur["src_chat_id"],
                                cur["src_msg_id"],
                                fallback_text=cur.get("text", ""),
                                min_gap=SPAM_GAP
                            )
                        else:
                            await throttled_send(c, chat, cur.get("text", ""), min_gap=SPAM_GAP)

                    await asyncio.sleep(FRR_DELAY)
            except asyncio.CancelledError:
                pass
            finally:
                frr_slots.pop(key, None)
                frr_tasks.pop(key, None)

        frr_tasks[key] = asyncio.create_task(_frr_worker())

        mode_label = "𝐅ᴏʀᴡᴀʀᴅ 𝐌sɢ" if payload["mode"] == "forward" else f"`{payload['text'][:35]}`"
        live_cnt = len(_all_live_clients())
        text = (
            f"🔁 **𝐅𝐑𝐑{slot}** 𝐋ᴏᴏᴘ 𝐒ᴛᴀʀᴛᴇᴅ\n"
            "━━━━━━━━━━━━━━━\n"
            f"📌 𝐒ʟᴏᴛ → `FRR{slot}`\n"
            f"📨 𝐌ᴏᴅᴇ → {mode_label}\n"
            f"👥 𝐀ᴄᴄᴏᴜɴᴛs → `{live_cnt}` 𝐋ɪᴠᴇ"
        )
        await safe_edit(event, text)

    except Exception as e:
        await safe_edit(event, f"❌ 𝐅𝐑𝐑{slot} 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("frr1")
async def cmd_frr1(event, arg):
    await _start_frr_slot(event, arg, 1)

@register_cmd("frr2")
async def cmd_frr2(event, arg):
    await _start_frr_slot(event, arg, 2)

@register_cmd("frr3")
async def cmd_frr3(event, arg):
    await _start_frr_slot(event, arg, 3)

@register_cmd("frr4")
async def cmd_frr4(event, arg):
    await _start_frr_slot(event, arg, 4)

@register_cmd("frr5")
async def cmd_frr5(event, arg):
    await _start_frr_slot(event, arg, 5)

@register_cmd("frr6")
async def cmd_frr6(event, arg):
    await _start_frr_slot(event, arg, 6)

@register_cmd("frr7")
async def cmd_frr7(event, arg):
    await _start_frr_slot(event, arg, 7)

@register_cmd("frr8")
async def cmd_frr8(event, arg):
    await _start_frr_slot(event, arg, 8)

@register_cmd("frr9")
async def cmd_frr9(event, arg):
    await _start_frr_slot(event, arg, 9)

@register_cmd("frr10")
async def cmd_frr10(event, arg):
    await _start_frr_slot(event, arg, 10)


@register_cmd("sfrr")
async def cmd_sfrr(event, arg):
    try:
        chat = int(event.chat_id)
        arg_clean = (arg or "").strip()

        if arg_clean.isdigit() and 1 <= int(arg_clean) <= FRR_SLOTS_MAX:
            slot = int(arg_clean)
            key = (chat, slot)
            task = frr_tasks.pop(key, None)
            frr_slots.pop(key, None)
            if task and not task.done():
                task.cancel()
            msg = f"🛑 **𝐅𝐑𝐑{slot}** 𝐒ᴛᴏᴘᴘᴇᴅ"
        else:
            stopped_slots = []
            for s in range(1, FRR_SLOTS_MAX + 1):
                key = (chat, s)
                task = frr_tasks.pop(key, None)
                existed = frr_slots.pop(key, None)
                if task and not task.done():
                    task.cancel()
                if task or existed:
                    stopped_slots.append(f"FRR{s}")
            msg = (
                f"🛑 𝐒ᴛᴏᴘᴘᴇᴅ → `{', '.join(stopped_slots)}`"
                if stopped_slots else "⚠️ 𝐍ᴏ 𝐀ᴄᴛɪᴠᴇ 𝐅𝐑𝐑 𝐋ᴏᴏᴘ"
            )

        await safe_edit(event, msg)

    except Exception as e:
        await safe_edit(event, f"❌ 𝐒𝐅𝐑𝐑 𝐄ʀʀ → `{str(e)[:40]}`")


# ────────────────────────────────────────────────
#     SAFE / UNSAFE / PROTECTALL & SAFENAME COMMANDS
# ────────────────────────────────────────────────
@register_cmd("safe", needs_reply=True)
async def cmd_safe(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ\n👉 𝐑ᴇᴘʟʏ / @username / ID")

        added, already = [], []
        for uid in targets:
            uid = int(uid)
            if uid in safe_users or uid == OWNER_ID:
                _purge_target_from_all_slides(uid)
                already.append(str(uid))
            else:
                safe_users.add(uid)
                _purge_target_from_all_slides(uid)
                added.append(str(uid))

        save_safe_users()

        parts = []
        if added:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛɪᴏɴ 𝐎ɴ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐒ᴀғᴇ → `{', '.join(already)}`")

        await safe_edit(event, "\n".join(parts))

    except Exception as e:
        await safe_edit(event, f"❌ 𝐒ᴀғᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("unsafe", needs_reply=True)
async def cmd_unsafe(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ\n👉 𝐑ᴇᴘʟʏ / @username / ID")

        removed, not_safe = [], []
        for uid in targets:
            uid = int(uid)
            if uid == OWNER_ID:
                continue
            if uid in safe_users:
                safe_users.discard(uid)
                removed.append(str(uid))
            else:
                not_safe.append(str(uid))

        save_safe_users()

        parts = []
        if removed:
            parts.append(f"🔓 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛɪᴏɴ 𝐎ғғ → `{', '.join(removed)}`")
        if not_safe:
            parts.append(f"⚠️ 𝐍ᴏᴛ 𝐈ɴ 𝐒ᴀғᴇʟɪsᴛ → `{', '.join(not_safe)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")

    except Exception as e:
        await safe_edit(event, f"❌ 𝐔ɴsᴀғᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("protectall")
async def cmd_protectall(event, _):
    if event.sender_id != OWNER_ID:
        return await safe_edit(event, "⛔ **𝐎ᴡɴᴇʀ 𝐎ɴʟʏ**")
    try:
        protected_ids = await _collect_self_and_fleet_ids()
        newly_added = 0
        for uid in protected_ids:
            uid = int(uid)
            if uid not in safe_users:
                newly_added += 1
            safe_users.add(uid)
            _purge_target_from_all_slides(uid)

        save_safe_users()
        text = (
            "🛡️ **𝐀𝐋𝐋 𝐔𝐒𝐄𝐑𝐁𝐎𝐓𝐒 & 𝐒𝐄𝐋𝐅 𝐏𝐑𝐎𝐓𝐄𝐂𝐓𝐄𝐃**\n"
            "━━━━━━━━━━━━━━━\n"
            f"👑 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ 𝐈𝐃s → `{len(protected_ids)}`\n"
            f"➕ 𝐍ᴇᴡʟʏ 𝐒ᴀғᴇ𝐝 → `{newly_added}`\n"
            f"📊 𝐓ᴏᴛᴀʟ 𝐒ᴀғᴇ 𝐋ɪsᴛ → `{len(safe_users)}`\n"
            "⚡ 𝐊ᴏɪ 𝐁ʜɪ 𝐈ɴ 𝐈𝐃s 𝐊ᴏ 𝐒ʟɪᴅᴇ / 𝐑ᴀɪᴅ / 𝐌ᴜᴛᴇ 𝐍ᴀʜɪ 𝐊ᴀʀ 𝐏ᴀʏᴇɢᴀ"
        )
        await safe_edit(event, text)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐏ʀᴏᴛᴇᴄᴛ𝐀ʟʟ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("unprotectall")
async def cmd_unprotectall(event, _):
    if event.sender_id != OWNER_ID:
        return await safe_edit(event, "⛔ **𝐎ᴡɴᴇʀ 𝐎ɴʟʏ**")
    try:
        all_ids = await _collect_self_and_fleet_ids()
        me_id = None
        try:
            me = await bot.get_me()
            if me and getattr(me, "id", None):
                me_id = int(me.id)
        except Exception:
            pass

        removed = 0
        for uid in all_ids:
            uid = int(uid)
            if uid == OWNER_ID or (me_id is not None and uid == me_id):
                continue
            if uid in safe_users:
                safe_users.discard(uid)
                removed += 1

        save_safe_users()
        text = (
            "🔓 **𝐅𝐋𝐄𝐄𝐓 𝐏𝐑𝐎𝐓𝐄𝐂𝐓𝐈𝐎𝐍 𝐑𝐄𝐌𝐎𝐕𝐄𝐃**\n"
            "━━━━━━━━━━━━━━━\n"
            f"🗑️ 𝐔ɴsᴀғᴇᴅ 𝐁ᴏᴜɴᴅ 𝐈𝐃s → `{removed}`\n"
            "👑 𝐎ᴡɴᴇʀ & 𝐌ᴀɪɴ 𝐈𝐃 𝐒ᴛɪʟʟ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ"
        )
        await safe_edit(event, text)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐔ɴ𝐏ʀᴏᴛᴇᴄᴛ𝐀ʟʟ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("safelist")
async def cmd_safelist(event, _):
    try:
        if safe_users:
            s_list = "\n".join(f"• `{u}`" for u in sorted(safe_users)[:50])
            extra = f"\n...and `{len(safe_users) - 50}` more" if len(safe_users) > 50 else ""
            s_list += extra
        else:
            s_list = "⚠️ 𝐍ᴏ 𝐒ᴀғᴇ 𝐔sᴇʀs"

        txt = (
            "🛡️ 𝐒ᴀғᴇ 𝐔sᴇʀs 𝐋ɪsᴛ\n"
            "━━━━━━━━━━━━━━━\n"
            f"👑 𝐎ᴡɴᴇʀ → `{OWNER_ID}`\n\n"
            f"{s_list}\n\n"
            f"📊 𝐓ᴏᴛᴀʟ → `{len(safe_users)}`"
        )
        await safe_edit(event, txt)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐒ᴀғᴇʟɪsᴛ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("safename")
async def cmd_safename(event, arg):
    if not arg or not arg.strip():
        return await safe_edit(event, "❌ **Usage:** `.safename <name>` (e.g. `.safename anand`)")

    names = [n.strip().lower() for n in arg.split(",") if n.strip()] if "," in arg else [arg.strip().lower()]
    added, already = [], []

    for n in names:
        if n in safe_names:
            already.append(n)
        else:
            safe_names.add(n)
            added.append(n)

    save_safe_names()
    parts = []
    if added:
        parts.append(f"🛡️ **Safe Name Added:** `{', '.join(added)}`")
    if already:
        parts.append(f"⚠️ **Already Protected:** `{', '.join(already)}`")

    await safe_edit(event, "\n".join(parts) if parts else "❌ No Change")


@register_cmd("unsafename")
async def cmd_unsafename(event, arg):
    if not arg or not arg.strip():
        return await safe_edit(event, "❌ **Usage:** `.unsafename <name>`")

    target = arg.strip().lower()
    if target in safe_names:
        safe_names.discard(target)
        save_safe_names()
        msg = f"🔓 **Safe Name Removed:** `{target}`"
    else:
        msg = f"⚠️ **Not Found:** `{target}`"

    await safe_edit(event, msg)


@register_cmd("safenamelist")
async def cmd_safenamelist(event, _):
    if safe_names:
        items = "\n".join(f"• `{n}`" for n in sorted(safe_names))
    else:
        items = "⚠️ No Protected Names"

    txt = (
        "🛡️ **Protected Names List**\n"
        "━━━━━━━━━━━━━━━\n"
        f"{items}\n\n"
        f"📊 **Total:** `{len(safe_names)}`"
    )
    await safe_edit(event, txt)


# ────────────────────────────────────────────────
#       EXTERNAL SAFE SHIELD (.safeshield / .ssafeshield)
# ────────────────────────────────────────────────
@register_cmd("safeshield", group_only=True)
async def cmd_safeshield(event, arg):
    try:
        chat = int(event.chat_id)
        if not safe_users:
            return await safe_edit(event, "⚠️ 𝐏ᴇʜʟᴇ `.safe` 𝐘ᴀ `.protectall` 𝐒ᴇ 𝐒ᴀғᴇ 𝐔sᴇʀ 𝐀ᴅᴅ 𝐊ᴀʀᴏ")

        EXTERNAL_SAFE_SHIELD[chat] = {
            "active": True,
            "deleted_count": 0,
        }
        text = (
            "🛡️ **𝐄𝐗𝐓𝐄𝐑𝐍𝐀𝐋 𝐒𝐀𝐅𝐄 𝐒𝐇𝐈𝐄𝐋𝐃 𝐎𝐍**\n"
            "━━━━━━━━━━━━━━━\n"
            f"📌 𝐆ʀᴏᴜᴘ → `{chat}`\n"
            f"👥 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ 𝐒ᴀғᴇ 𝐔sᴇʀs → `{len(safe_users)}`\n"
            "⚡ 𝐃ᴜsʀᴇ 𝐔sᴇʀʙᴏᴛs/𝐁ᴏᴛs 𝐊ᴇ 𝐑ᴇᴘʟʏ-𝐑ᴀɪᴅ/𝐒ʟɪᴅᴇ 𝐀ᴜᴛᴏ-𝐃ᴇʟᴇᴛᴇ 𝐇ᴏɴɢᴇ"
        )
        await safe_edit(event, text)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐒ᴀғᴇ𝐒ʜɪᴇʟᴅ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("ssafeshield")
async def cmd_ssafeshield(event, _):
    try:
        chat = int(event.chat_id)
        st = EXTERNAL_SAFE_SHIELD.pop(chat, None)
        if not st or not st.get("active"):
            return await safe_edit(event, "⚠️ 𝐒ᴀғᴇ𝐒ʜɪᴇʟᴅ 𝐀ᴄᴛɪᴠᴇ 𝐍ᴀʜɪ 𝐇ᴀɪ")

        del_cnt = int(st.get("deleted_count", 0))
        text = (
            "🛑 **𝐄𝐗𝐓𝐄𝐑𝐍𝐀𝐋 𝐒𝐀𝐅𝐄 𝐒𝐇𝐈𝐄𝐋𝐃 𝐎𝐅𝐅**\n"
            "━━━━━━━━━━━━━━━\n"
            f"🗑️ 𝐁ʟᴏᴄᴋᴇᴅ/𝐃ᴇʟᴇᴛᴇᴅ 𝐀ᴛᴛᴀᴄᴋs → `{del_cnt}`"
        )
        await safe_edit(event, text)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐒𝐒ᴀғᴇ𝐒ʜɪᴇʟᴅ 𝐄ʀʀ → `{str(e)[:40]}`")


# ────────────────────────────────────────────────
#         ANANDSLIDE (1-10) & SANANDSLIDE COMMANDS
# ────────────────────────────────────────────────
async def _start_anandslide(event, arg: str, mode: str):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, f"❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ\n👉 `.{mode}` (reply / @user / id)")

        added, protected = [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            anandslide_users.setdefault(uid, set()).add(mode)
            added.append(str(uid))

        parts = []
        if added:
            sample_uid = int(added[0])
            active_modes_str = ", ".join(sorted(anandslide_users.get(sample_uid, {mode})))
            parts.append(
                f"🔥 **{mode.upper()}** 𝐎ɴ (`{len(_all_live_clients())}` IDs) → `{', '.join(added)}`\n"
                f"📌 𝐀ᴄᴛɪᴠᴇ 𝐒ʟɪᴅᴇs → `{active_modes_str}`"
            )
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ (𝐒ᴋɪᴘᴘᴇᴅ) → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")

    except Exception as e:
        await safe_edit(event, f"❌ {mode.upper()} 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("anandslide1", needs_reply=True)
async def cmd_anandslide1(event, arg):
    await _start_anandslide(event, arg, "anandslide1")

@register_cmd("anandslide2", needs_reply=True)
async def cmd_anandslide2(event, arg):
    await _start_anandslide(event, arg, "anandslide2")

@register_cmd("anandslide3", needs_reply=True)
async def cmd_anandslide3(event, arg):
    await _start_anandslide(event, arg, "anandslide3")

@register_cmd("anandslide4", needs_reply=True)
async def cmd_anandslide4(event, arg):
    await _start_anandslide(event, arg, "anandslide4")

@register_cmd("anandslide5", needs_reply=True)
async def cmd_anandslide5(event, arg):
    await _start_anandslide(event, arg, "anandslide5")

@register_cmd("anandslide6", needs_reply=True)
async def cmd_anandslide6(event, arg):
    await _start_anandslide(event, arg, "anandslide6")

@register_cmd("anandslide7", needs_reply=True)
async def cmd_anandslide7(event, arg):
    await _start_anandslide(event, arg, "anandslide7")

@register_cmd("anandslide8", needs_reply=True)
async def cmd_anandslide8(event, arg):
    await _start_anandslide(event, arg, "anandslide8")

@register_cmd("anandslide9", needs_reply=True)
async def cmd_anandslide9(event, arg):
    await _start_anandslide(event, arg, "anandslide9")

@register_cmd("anandslide10", needs_reply=True)
async def cmd_anandslide10(event, arg):
    await _start_anandslide(event, arg, "anandslide10")


@register_cmd("sanandslide")
async def cmd_sanandslide(event, arg):
    try:
        parts_arg = (arg or "").strip().split()
        specific_mode = None
        target_arg_parts = []
        for p in parts_arg:
            low_p = p.lower().lstrip(".")
            if low_p in ANANDSLIDE_POOLS and specific_mode is None:
                specific_mode = low_p
            else:
                target_arg_parts.append(p)

        targets = await get_targets(event, " ".join(target_arg_parts))
        if targets:
            stopped, not_active = [], []
            for uid in targets:
                uid = int(uid)
                modes_set = anandslide_users.get(uid)
                if modes_set:
                    if specific_mode:
                        if specific_mode in modes_set:
                            modes_set.discard(specific_mode)
                            if not modes_set:
                                anandslide_users.pop(uid, None)
                            stopped.append(f"{uid}({specific_mode})")
                        else:
                            not_active.append(str(uid))
                    else:
                        anandslide_users.pop(uid, None)
                        stopped.append(str(uid))
                else:
                    not_active.append(str(uid))

            parts = []
            if stopped:
                parts.append(f"🛑 𝐀ɴᴀɴᴅ𝐒ʟɪᴅᴇ 𝐎ғғ → `{', '.join(stopped)}`")
            if not_active:
                parts.append(f"⚠️ 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ → `{', '.join(not_active)}`")
            text = "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ"
        else:
            if specific_mode:
                removed_cnt = 0
                for uid in list(anandslide_users.keys()):
                    s = anandslide_users.get(uid)
                    if s and specific_mode in s:
                        s.discard(specific_mode)
                        removed_cnt += 1
                        if not s:
                            anandslide_users.pop(uid, None)
                text = f"🛑 **{specific_mode.upper()}** 𝐎ғғ (`{removed_cnt}` users)" if removed_cnt else f"⚠️ `{specific_mode}` 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ"
            else:
                anandslide_users.clear()
                text = "🛑 𝐀ɴᴀɴᴅ𝐒ʟɪᴅᴇ 𝐎ғғ\n━━━━━━━━━━━━━━━\n👉 𝐀ʟʟ 𝐔sᴇʀs & 𝐌ᴏᴅᴇs"

        await safe_edit(event, text)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐒ᴀɴᴀɴᴅ𝐒ʟɪᴅᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


# ────────────────────────────────────────────────
#       SLIDERSPAM & SSLIDERSPAM
# ────────────────────────────────────────────────
@register_cmd("sliderspam", group_only=True)
async def cmd_sliderspam(event, arg):
    if not arg or not arg.strip():
        return await safe_edit(event, "❌ 𝐍ᴀᴀᴍ 𝐃ᴀᴀʟᴏ!\n👉 𝐔sᴀɢᴇ: `.sliderspam <naam>`")

    target_name = arg.strip()
    chat = int(event.chat_id)
    sliderspam_chats[chat] = target_name

    text = (
        "🔥 **𝐒𝐋𝐈𝐃𝐄𝐑 𝐒𝐏𝐀𝐌 𝐎𝐍**\n"
        "━━━━━━━━━━━━━━━\n"
        f"🎯 𝐍ᴀᴀᴍ → `{target_name}`\n"
        f"👥 𝐀ᴄᴄᴏᴜɴᴛs → `{len(_all_live_clients())}` 𝐋ɪᴠᴇ\n"
        "⚡ 𝐆ᴄ 𝐌ᴇ 𝐉ᴏ 𝐁ʜɪ 𝐌sɢ 𝐊ᴀʀᴇɢᴀ 𝐒ᴀʙᴋᴏ 𝐒ʟɪᴅᴇ 𝐉ᴀʏᴇɢᴀ"
    )
    await safe_edit(event, text)


@register_cmd("ssliderspam")
async def cmd_ssliderspam(event, _):
    chat = int(event.chat_id)
    if chat not in sliderspam_chats:
        return await safe_edit(event, "⚠️ 𝐒ʟɪᴅᴇʀ𝐒ᴘᴀᴍ 𝐀ᴄᴛɪᴠᴇ 𝐍ᴀʜɪ 𝐇ᴀɪ")

    sliderspam_chats.pop(chat, None)
    await safe_edit(event, "🛑 **𝐒𝐋𝐈𝐃𝐄𝐑 𝐒𝐏𝐀𝐌 𝐎𝐅𝐅**\n━━━━━━━━━━━━━━━")


# ────────────────────────────────────────────────
#         SPAM (1-10) & SPAM+GC NAME LOOP
# ────────────────────────────────────────────────
async def _start_target_spam(event, target_name: str, pool: list, label: str):
    try:
        if not target_name or not target_name.strip():
            return await safe_edit(
                event,
                f"❌ 𝐍ᴀᴀᴍ 𝐃ᴀᴀʟᴏ!\n👉 𝐔sᴀɢᴇ: `.{label.lower()} <naam>`"
            )

        target_name = target_name.strip()
        chat = int(event.chat_id)
        task_id = _next_task_id()
        key = (chat, task_id)

        async def _spam_worker():
            idx = 0
            try:
                while key in custom_spam_tasks:
                    active_clients = _all_live_clients()
                    if not active_clients:
                        await asyncio.sleep(1.5)
                        continue
                    c = active_clients[idx % len(active_clients)]
                    raw = pool[idx % len(pool)]
                    per_msg = raw.replace("{target}", target_name) if "{target}" in raw else f"{target_name} {raw}"
                    await throttled_send(c, chat, per_msg, min_gap=SPAM_GAP)
                    idx += 1
                    await asyncio.sleep(SPRAY_DELAY)
            except asyncio.CancelledError:
                pass
            finally:
                custom_spam_tasks.pop(key, None)

        custom_spam_tasks[key] = asyncio.create_task(_spam_worker())
        active_in_chat = sum(1 for (c_id, _) in custom_spam_tasks if c_id == chat)

        text = (
            f"💣 **{label}** 𝐒ᴛᴀʀᴛᴇᴅ (`#{task_id}`)\n"
            "━━━━━━━━━━━━━━━\n"
            f"🎯 𝐓ᴀʀɢᴇᴛ 𝐍ᴀᴀᴍ → `{target_name}`\n"
            f"🔁 𝐀ᴄᴛɪᴠᴇ 𝐒ᴘᴀᴍs 𝐈ɴ 𝐆𝐂 → `{active_in_chat}`\n"
            f"👥 𝐀ᴄᴄᴏᴜɴᴛs → `{len(_all_live_clients())}` 𝐋ɪᴠᴇ"
        )
        await safe_edit(event, text)

    except Exception as e:
        await safe_edit(event, f"❌ {label} 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("spam1")
async def cmd_spam1(event, arg):
    await _start_target_spam(event, arg, spam1_texts, "SPAM1")

@register_cmd("spam2")
async def cmd_spam2(event, arg):
    await _start_target_spam(event, arg, spam2_texts, "SPAM2")

@register_cmd("spam3")
async def cmd_spam3(event, arg):
    await _start_target_spam(event, arg, spam3_texts, "SPAM3")

@register_cmd("spam4")
async def cmd_spam4(event, arg):
    await _start_target_spam(event, arg, spam4_texts, "SPAM4")

@register_cmd("spam5")
async def cmd_spam5(event, arg):
    await _start_target_spam(event, arg, spam5_texts, "SPAM5")

@register_cmd("spam6")
async def cmd_spam6(event, arg):
    await _start_target_spam(event, arg, spam6_texts, "SPAM6")

@register_cmd("spam7")
async def cmd_spam7(event, arg):
    await _start_target_spam(event, arg, spam7_texts, "SPAM7")

@register_cmd("spam8")
async def cmd_spam8(event, arg):
    await _start_target_spam(event, arg, spam8_texts, "SPAM8")

@register_cmd("spam9")
async def cmd_spam9(event, arg):
    await _start_target_spam(event, arg, spam9_texts, "SPAM9")

@register_cmd("spam10")
async def cmd_spam10(event, arg):
    await _start_target_spam(event, arg, spam10_texts, "SPAM10")


@register_cmd("sspam")
async def cmd_sspam(event, _):
    chat = int(event.chat_id)
    matching_keys = [k for k in custom_spam_tasks if k[0] == chat]
    if not matching_keys:
        return await safe_edit(event, "⚠️ 𝐍ᴏ 𝐀ᴄᴛɪᴠᴇ 𝐒ᴘᴀᴍ1–10")

    for k in matching_keys:
        task = custom_spam_tasks.pop(k, None)
        if task and not task.done():
            task.cancel()

    await safe_edit(event, f"🛑 𝐒ᴛᴏᴘᴘᴇᴅ `{len(matching_keys)}` 𝐒ᴘᴀᴍ 𝐋ᴏᴏᴘ(s)\n━━━━━━━━━━━━━━━")


@register_cmd("spamname", group_only=True)
async def cmd_spamname(event, arg):
    if not arg or not arg.strip():
        return await safe_edit(event, "❌ 𝐍ᴀᴀᴍ 𝐃ᴀᴀʟᴏ!\n👉 𝐔sᴀɢᴇ: `.spamname <naam>` 𝐲ᴀ `.spamname <naam> | <spam text>`")

    raw_arg = arg.strip()
    custom_spam_text = None
    if "|" in raw_arg:
        name_part, text_part = raw_arg.split("|", 1)
        target_name = name_part.strip()
        custom_spam_text = text_part.strip()
    else:
        target_name = raw_arg

    if not target_name:
        return await safe_edit(event, "❌ 𝐆𝐂 𝐍ᴀᴀᴍ 𝐊ʜᴀʟɪ 𝐍ᴀʜɪ 𝐇ᴏ 𝐒ᴀᴋᴛᴀ!")

    chat = int(event.chat_id)
    task_id = _next_task_id()
    key = (chat, task_id)

    async def _rotate_group_title(client: TelegramClient, cycle_num: int):
        tag = NAME_TAGS[cycle_num % len(NAME_TAGS)]
        nc_raw = spamname_texts[cycle_num % len(spamname_texts)]
        ist_now = get_ist_now_str()
        nc_base = (
            nc_raw.replace("{target}", target_name).replace("{ist}", ist_now)
            if "{target}" in nc_raw or "{ist}" in nc_raw
            else f"{target_name} {nc_raw}"
        )
        new_title = f"{nc_base} {tag} #{cycle_num}"[:255]
        try:
            peer = await client.get_input_entity(chat)
            await client(functions.channels.EditTitleRequest(
                channel=peer,
                title=new_title
            ))
            return True
        except Exception:
            try:
                await client(functions.messages.EditChatTitleRequest(
                    chat_id=chat,
                    title=new_title
                ))
                return True
            except FloodWaitError as fw:
                print(f"[NC FLOODWAIT] Chat {chat} -> waiting {fw.seconds}s")
                _NC_FLOOD_UNTIL[_client_key(client, chat)] = time.monotonic() + min(int(fw.seconds), 60) + 1.0
                return False
            except Exception:
                return False

    async def _spam_name_worker():
        cycle = 0
        step = 0
        try:
            while key in spam_name_tasks:
                active_clients = _all_live_clients()
                if not active_clients:
                    await asyncio.sleep(1.5)
                    continue

                for r_idx in range(8):
                    if key not in spam_name_tasks:
                        break
                    cur_clients = _all_live_clients()
                    if not cur_clients:
                        break
                    c = cur_clients[(step + r_idx) % len(cur_clients)]
                    ist_now = get_ist_now_str()
                    if custom_spam_text:
                        msg_txt = custom_spam_text.replace("{target}", target_name).replace("{ist}", ist_now)
                    else:
                        pool = ALL_SPAM_POOLS[(cycle + step + r_idx) % len(ALL_SPAM_POOLS)]
                        raw = pool[(step + r_idx) % len(pool)]
                        msg_txt = (
                            raw.replace("{target}", target_name).replace("{ist}", ist_now)
                            if "{target}" in raw or "{ist}" in raw
                            else f"{target_name} {raw}"
                        )
                    await throttled_send(c, chat, msg_txt, min_gap=SPAM_GAP)
                    await asyncio.sleep(SPRAY_DELAY)

                step += 8
                if key not in spam_name_tasks:
                    break

                cycle += 1
                for c in _all_live_clients():
                    if _NC_FLOOD_UNTIL.get(_client_key(c, chat), 0.0) > time.monotonic():
                        continue
                    if await _rotate_group_title(c, cycle):
                        break
                    await asyncio.sleep(NC_PER_CLIENT_GAP)
                await asyncio.sleep(NAME_CHANGE_COOLDOWN)
        except asyncio.CancelledError:
            pass
        finally:
            spam_name_tasks.pop(key, None)

    spam_name_tasks[key] = asyncio.create_task(_spam_name_worker())
    active_nc = sum(1 for (c_id, _) in spam_name_tasks if c_id == chat)
    text_mode_label = f"`{custom_spam_text[:30]}`" if custom_spam_text else "`NC + Spam Pool`"

    text = (
        f"🔄 **𝐒𝐏𝐀𝐌 + 𝐆𝐂 𝐍𝐀𝐌𝐄 𝐂𝐇𝐀𝐍𝐆𝐄𝐑 𝐋𝐎𝐎𝐏 𝐎𝐍** (`#{task_id}`)\n"
        "━━━━━━━━━━━━━━━\n"
        f"🎯 𝐆𝐂 𝐍ᴀᴀᴍ → `{target_name}`\n"
        f"📝 𝐓ᴇxᴛ 𝐂ᴏʟᴜᴍɴ → {text_mode_label}\n"
        f"🔁 𝐀ᴄᴛɪᴠᴇ 𝐍𝐂 𝐋ᴏᴏᴘs → `{active_nc}`\n"
        f"👥 𝐀ᴄᴄᴏᴜɴᴛs → `{len(_all_live_clients())}` 𝐋ɪᴠᴇ"
    )
    await safe_edit(event, text)


@register_cmd("sspamname")
async def cmd_sspamname(event, _):
    chat = int(event.chat_id)
    matching_keys = [k for k in spam_name_tasks if k[0] == chat]
    if not matching_keys:
        return await safe_edit(event, "⚠️ 𝐒ᴘᴀᴍ+𝐆𝐂 𝐍ᴀᴍᴇ 𝐋ᴏᴏᴘ 𝐀ᴄᴛɪᴠᴇ 𝐍ᴀʜɪ 𝐇ᴀɪ")

    for k in matching_keys:
        task = spam_name_tasks.pop(k, None)
        if task and not task.done():
            task.cancel()

    await safe_edit(event, f"🛑 **𝐒𝐓𝐎𝐏𝐏𝐄𝐃 `{len(matching_keys)}` 𝐒𝐏𝐀𝐌 + 𝐆𝐂 𝐍𝐀𝐌𝐄 𝐋𝐎𝐎𝐏(s)**\n━━━━━━━━━━━━━━━")


# ────────────────────────────────────────────────
#      NC1 .. NC10, NC & SNC COMMANDS (FAST + ANTI-FLOOD)
# ────────────────────────────────────────────────
async def _start_nc_slot(event, arg: str, nc_slot: Optional[int]):
    try:
        if not arg or not arg.strip():
            cmd_hint = f".nc{nc_slot}" if nc_slot else ".nc"
            return await safe_edit(event, f"❌ 𝐍ᴀᴀᴍ 𝐃ᴀᴀʟᴏ!\n👉 𝐔sᴀɢᴇ: `{cmd_hint} <naam>`")

        target_name = arg.strip()
        chat = int(event.chat_id)
        task_id = _next_task_id()
        slot_tag = nc_slot if nc_slot else 0
        key = (chat, task_id)

        pool = NC_POOLS.get(nc_slot) if nc_slot else None
        all_pools_list = [NC_POOLS[i] for i in range(1, 11)]

        async def _apply_title(client: TelegramClient, title_text: str):
            safe_t = (title_text or "").strip()[:255]
            if not safe_t:
                return False

            ckey = _client_key(client, chat)
            now = time.monotonic()
            if _NC_FLOOD_UNTIL.get(ckey, 0.0) > now:
                return False

            last_t = _NC_LAST_TS.get(ckey, 0.0)
            wait_t = (last_t + NC_PER_CLIENT_GAP) - now
            if wait_t > 0:
                await asyncio.sleep(wait_t)

            _NC_LAST_TS[ckey] = time.monotonic()
            try:
                peer = await client.get_input_entity(chat)
                await client(functions.channels.EditTitleRequest(
                    channel=peer,
                    title=safe_t
                ))
                return True
            except FloodWaitError as fw:
                wait_s = max(1, int(fw.seconds))
                print(f"[NC LOOP FLOODWAIT] Chat {chat} -> waiting {wait_s}s")
                _NC_FLOOD_UNTIL[ckey] = time.monotonic() + min(wait_s, 60) + 1.0
                return False
            except Exception:
                try:
                    await client(functions.messages.EditChatTitleRequest(
                        chat_id=chat,
                        title=safe_t
                    ))
                    return True
                except FloodWaitError as fw:
                    wait_s = max(1, int(fw.seconds))
                    print(f"[NC LOOP FLOODWAIT] Chat {chat} -> waiting {wait_s}s")
                    _NC_FLOOD_UNTIL[ckey] = time.monotonic() + min(wait_s, 60) + 1.0
                    return False
                except Exception:
                    return False

        async def _name_change_loop():
            cycle = 0
            try:
                while key in name_change_tasks:
                    active_clients = _all_live_clients()
                    if not active_clients:
                        await asyncio.sleep(1.0)
                        continue

                    now_mono = time.monotonic()
                    ready_clients = [
                        (idx, c) for idx, c in enumerate(active_clients)
                        if _NC_FLOOD_UNTIL.get(_client_key(c, chat), 0.0) <= now_mono
                    ]

                    if not ready_clients:
                        earliest = min(
                            (_NC_FLOOD_UNTIL.get(_client_key(c, chat), now_mono) for c in active_clients),
                            default=now_mono + 1.0
                        )
                        await asyncio.sleep(max(0.2, min(earliest - now_mono, 5.0)))
                        continue

                    active_pool = pool if pool else all_pools_list[(cycle + slot_tag) % len(all_pools_list)]
                    ist_now = get_ist_now_str()

                    async def _one_client_edit(c_idx: int, client: TelegramClient) -> bool:
                        if key not in name_change_tasks:
                            return False
                        nc_raw = active_pool[(cycle + c_idx) % len(active_pool)] if active_pool else "{target}"
                        tag = NAME_TAGS[(cycle + c_idx) % len(NAME_TAGS)]
                        replaced_target = target_name.replace("{ist}", ist_now)
                        base_title = (
                            nc_raw.replace("{target}", replaced_target).replace("{ist}", ist_now)
                            if ("{target}" in nc_raw or "{ist}" in nc_raw)
                            else f"{replaced_target} {nc_raw}"
                        )
                        new_title = f"{base_title} {tag} #{cycle + 1}-{c_idx + 1}"[:255]
                        return await _apply_title(client, new_title)

                    results = await asyncio.gather(
                        *(_one_client_edit(idx, c) for idx, c in ready_clients),
                        return_exceptions=True
                    )
                    success_count = sum(1 for r in results if r is True)

                    cycle += 1
                    await asyncio.sleep(NAME_CHANGE_COOLDOWN if success_count > 0 else 1.5)
            except asyncio.CancelledError:
                pass
            finally:
                name_change_tasks.pop(key, None)

        name_change_tasks[key] = asyncio.create_task(_name_change_loop())
        active_nc_loops = sum(1 for (c_id, _) in name_change_tasks if c_id == chat)
        slot_label = f"NC{nc_slot}" if nc_slot else "NC-ALL"

        text = (
            f"🏷️ **𝐍𝐀𝐌𝐄 𝐂𝐇𝐀𝐍𝐆𝐄𝐑 ({slot_label}) 𝐋𝐎𝐎𝐏 𝐎𝐍** (`#{task_id}`)\n"
            "━━━━━━━━━━━━━━━\n"
            f"🎯 𝐓ᴀʀɢᴇᴛ 𝐍ᴀᴀᴍ → `{target_name}`\n"
            f"📂 𝐂ᴏʟᴜᴍɴ → `{slot_label}`\n"
            f"🔁 𝐀ᴄᴛɪᴠᴇ 𝐍𝐂 𝐋ᴏᴏᴘs → `{active_nc_loops}`\n"
            f"👥 𝐀ᴄᴄᴏᴜɴᴛs → `{len(_all_live_clients())}` 𝐋ɪᴠᴇ"
        )
        await safe_edit(event, text)

    except Exception as e:
        await safe_edit(event, f"❌ 𝐍𝐂 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("nc1", group_only=True)
async def cmd_nc1(event, arg):
    await _start_nc_slot(event, arg, 1)

@register_cmd("nc2", group_only=True)
async def cmd_nc2(event, arg):
    await _start_nc_slot(event, arg, 2)

@register_cmd("nc3", group_only=True)
async def cmd_nc3(event, arg):
    await _start_nc_slot(event, arg, 3)

@register_cmd("nc4", group_only=True)
async def cmd_nc4(event, arg):
    await _start_nc_slot(event, arg, 4)

@register_cmd("nc5", group_only=True)
async def cmd_nc5(event, arg):
    await _start_nc_slot(event, arg, 5)

@register_cmd("nc6", group_only=True)
async def cmd_nc6(event, arg):
    await _start_nc_slot(event, arg, 6)

@register_cmd("nc7", group_only=True)
async def cmd_nc7(event, arg):
    await _start_nc_slot(event, arg, 7)

@register_cmd("nc8", group_only=True)
async def cmd_nc8(event, arg):
    await _start_nc_slot(event, arg, 8)

@register_cmd("nc9", group_only=True)
async def cmd_nc9(event, arg):
    await _start_nc_slot(event, arg, 9)

@register_cmd("nc10", group_only=True)
async def cmd_nc10(event, arg):
    raw_name = (arg or "").strip()
    ist_now = get_ist_now_str()
    if "{ist}" in raw_name:
        final_name = raw_name.replace("{ist}", ist_now)
    else:
        final_name = f"{raw_name}".strip()
    await _start_nc_slot(event, final_name, 10)


@register_cmd("nc", group_only=True)
@register_cmd("sname", group_only=True)
async def cmd_nc(event, arg):
    await _start_nc_slot(event, arg, None)


@register_cmd("snc")
@register_cmd("ssname")
async def cmd_snc(event, arg):
    chat = int(event.chat_id)
    matching_keys = [k for k in name_change_tasks if k[0] == chat]
    if not matching_keys:
        return await safe_edit(event, "⚠️ 𝐍ᴀᴍᴇ 𝐂ʜᴀɴɢᴇʀ 𝐋ᴏᴏᴘ 𝐀ᴄᴛɪᴠᴇ 𝐍ᴀʜɪ 𝐇ᴀɪ")

    for k in matching_keys:
        task = name_change_tasks.pop(k, None)
        if task and not task.done():
            task.cancel()

    await safe_edit(event, f"🛑 **𝐒𝐓𝐎𝐏𝐏𝐄𝐃 `{len(matching_keys)}` 𝐍𝐀𝐌𝐄 𝐂𝐇𝐀𝐍𝐆𝐄𝐑 𝐋𝐎𝐎𝐏(s)**\n━━━━━━━━━━━━━━━")


# ────────────────────────────────────────────────
#                   BANNER COMMANDS
# ────────────────────────────────────────────────
@register_cmd("banner", needs_reply=True)
async def cmd_banner(event, _):
    global menu_banner_msg
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐑ᴇᴘʟʏ\n👉 𝐑ᴇᴘʟʏ 𝐓ᴏ 𝐏ʜᴏᴛᴏ / 𝐕ɪᴅᴇᴏ")
    if not reply.media:
        return await safe_edit(event, "❌ 𝐈ɴᴠᴀʟɪᴅ 𝐌ᴇᴅɪᴀ\n👉 𝐎ɴʟʏ 𝐏ʜᴏᴛᴏ / 𝐕ɪᴅᴇᴏ")

    await safe_edit(event, "⚡ 𝐏ʀᴏᴄᴇssɪɴɢ 𝐁ᴀɴɴᴇʀ...\n━━━━━━━━━━━━━━━")
    try:
        try:
            saved = await reply.forward_to("me")
        except Exception:
            file = await reply.download_media(file=bytes)
            if not file:
                return await safe_edit(event, "❌ 𝐌ᴇᴅɪᴀ 𝐃ᴏᴡɴʟᴏᴀᴅ 𝐅ᴀɪʟ")
            bio = BytesIO(file)
            bio.name = "banner"
            saved = await bot.send_file("me", bio)

        menu_banner_msg = (saved.chat_id, saved.id)
        save_banner()

        await safe_edit(event, f"🖼️ 𝐁ᴀɴɴᴇʀ 𝐒ᴇᴛ\n━━━━━━━━━━━━━━━\n📌 𝐒ᴀᴠᴇᴅ 𝐈ᴅ → `{saved.id}`")
    except FloodWaitError as fw:
        await safe_edit(event, f"⏳ 𝐅ʟᴏᴏᴅ 𝐖ᴀɪᴛ → {fw.seconds}s")
    except RPCError as e:
        await safe_edit(event, f"❌ 𝐓ɢ 𝐄ʀʀ → `{str(e)[:40]}`")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐁ᴀɴɴᴇʀ 𝐄ʀʀ → `{str(e)[:50]}`")


@register_cmd("rembanner")
async def cmd_rembanner(event, _):
    global menu_banner_msg
    if not menu_banner_msg:
        return await safe_edit(event, "⚠️ 𝐍ᴏ 𝐁ᴀɴɴᴇʀ 𝐒ᴇᴛ")

    await safe_edit(event, "⚡ 𝐑ᴇᴍᴏᴠɪɴɢ 𝐁ᴀɴɴᴇʀ...\n━━━━━━━━━━━━━━━")
    try:
        chat_id, msg_id = menu_banner_msg
        try:
            await bot.delete_messages(chat_id, [msg_id])
        except Exception:
            pass
        menu_banner_msg = None
        save_banner()
        await safe_edit(event, "🗑️ 𝐁ᴀɴɴᴇʀ 𝐑ᴇᴍᴏᴠᴇᴅ\n━━━━━━━━━━━━━━━")
    except FloodWaitError as fw:
        await safe_edit(event, f"⏳ 𝐅ʟᴏᴏᴅ → {fw.seconds}s")
    except RPCError as e:
        await safe_edit(event, f"❌ 𝐓ɢ 𝐄ʀʀ → `{str(e)[:40]}`")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐑ᴇᴍᴏᴠᴇ 𝐄ʀʀ → `{str(e)[:50]}`")


# ────────────────────────────────────────────────
#                   ADMIN COMMANDS
# ────────────────────────────────────────────────
@register_cmd("addadmin", needs_reply=True)
async def cmd_addadmin(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ\n👉 𝐑ᴇᴘʟʏ / @username / ID")

        added, already, skipped_owner = [], [], []
        for uid in targets:
            uid = int(uid)
            if uid == OWNER_ID:
                skipped_owner.append(str(uid))
                continue
            if uid in admins:
                already.append(str(uid))
            else:
                admins.add(uid)
                added.append(str(uid))

        save_admins()
        parts = []
        if added:
            parts.append(f"✅ 𝐀ᴅᴍɪɴ 𝐀ᴅᴅᴇᴅ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐀ᴅᴍɪɴ → `{', '.join(already)}`")
        if skipped_owner:
            parts.append(f"👑 𝐎ᴡɴᴇʀ 𝐒ᴋɪᴘᴘᴇᴅ → `{', '.join(skipped_owner)}`")
        if not parts:
            parts.append("❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇs 𝐌ᴀᴅᴇ")

        await safe_edit(event, "\n".join(parts))
    except Exception as e:
        await safe_edit(event, f"❌ 𝐀ᴅᴍɪɴ 𝐀ᴅᴅ 𝐄ʀʀ → `{str(e)[:50]}`")


@register_cmd("deladmin", needs_reply=True)
async def cmd_deladmin(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ\n👉 𝐑ᴇᴘʟʏ / @username / ID")

        removed, not_admin, skipped_owner = [], [], []
        for uid in targets:
            uid = int(uid)
            if uid == OWNER_ID:
                skipped_owner.append(str(uid))
                continue
            if uid in admins:
                admins.remove(uid)
                removed.append(str(uid))
            else:
                not_admin.append(str(uid))

        save_admins()
        parts = []
        if removed:
            parts.append(f"🗑️ 𝐀ᴅᴍɪɴ 𝐑ᴇᴍᴏᴠᴇᴅ → `{', '.join(removed)}`")
        if not_admin:
            parts.append(f"⚠️ 𝐍ᴏᴛ 𝐀ᴅᴍɪɴ → `{', '.join(not_admin)}`")
        if skipped_owner:
            parts.append(f"👑 𝐎ᴡɴᴇʀ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(skipped_owner)}`")
        if not parts:
            parts.append("❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇs 𝐌ᴀᴅᴇ")

        await safe_edit(event, "\n".join(parts))
    except Exception as e:
        await safe_edit(event, f"❌ 𝐀ᴅᴍɪɴ 𝐑ᴇᴍᴏᴠᴇ 𝐄ʀʀ → `{str(e)[:50]}`")


@register_cmd("admins")
async def cmd_admins(event, _):
    try:
        if admins:
            admin_list = "\n".join(f"• `{a}`" for a in sorted(admins))
        else:
            admin_list = "⚠️ 𝐍ᴏ 𝐄xᴛʀᴀ 𝐀ᴅᴍɪɴs"

        txt = (
            "👑 𝐀ᴅᴍɪɴ 𝐋ɪsᴛ\n"
            "━━━━━━━━━━━━━━━\n"
            f"👑 𝐎ᴡɴᴇʀ → `{OWNER_ID}`\n\n"
            f"{admin_list}\n\n"
            f"📊 𝐓ᴏᴛᴀʟ → `{len(admins)}`"
        )
        await safe_edit(event, txt)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐀ᴅᴍɪɴ 𝐋ɪsᴛ 𝐄ʀʀ → `{str(e)[:50]}`")


# ────────────────────────────────────────────────
#                   BASIC COMMANDS
# ────────────────────────────────────────────────
@register_cmd("ping")
async def cmd_ping(event, _):
    try:
        t0 = time.perf_counter()
        msg = await safe_edit(event, "🏓 𝐏ɪɴɢ...")
        ms = round((time.perf_counter() - t0) * 1000)
        try:
            if msg:
                await msg.edit(f"🏓 𝐏ᴏɴɢ → `{ms} ms`")
            else:
                await event.reply(f"🏓 𝐏ᴏɴɢ → `{ms} ms`")
        except Exception:
            pass
    except Exception as e:
        await safe_edit(event, f"❌ 𝐏ɪɴɢ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("status")
async def cmd_status(event, _):
    try:
        uptime = max(0, int(time.time() - START_TIME))
        txt = (
            "✅ 𝐔sᴇʀʙᴏᴛ 𝐒ᴛᴀᴛᴜs\n"
            "━━━━━━━━━━━━━━━\n"
            f"⏱️ 𝐔ᴘᴛɪᴍᴇ → `{uptime}s`\n"
            f"👑 𝐀ᴅᴍɪɴs → `{len(admins)}`\n"
            f"🛡️ 𝐒ᴀғᴇ 𝐔sᴇʀs → `{len(safe_users)}`\n"
            f"🔤 𝐒ᴀғᴇ 𝐍ᴀᴍᴇs → `{len(safe_names)}`\n"
            f"👥 𝐋ɪᴠᴇ 𝐀ᴄᴄᴏᴜɴᴛs → `{len(_all_live_clients())}` / `{MAX_FLEET_ACCOUNTS}`\n"
            f"⚡ 𝐒ᴘᴀᴍs / 𝐍𝐂 → `{len(custom_spam_tasks)}` / `{len(name_change_tasks) + len(spam_name_tasks)}`\n"
            f"⚙️ 𝐌ᴏᴅᴇ → `Multi-Slide + NC1-10`"
        )
        await safe_edit(event, txt)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐒ᴛᴀᴛᴜs 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("flip")
async def cmd_flip(event, _):
    try:
        result = random.choice(["🪙 𝐇ᴇᴀᴅs", "🪙 𝐓ᴀɪʟs"])
        await safe_edit(event, f"🎲 𝐂ᴏɪɴ 𝐅ʟɪᴘ\n━━━━━━━━━━━━━━━\n👉 𝐑ᴇsᴜʟᴛ → {result}")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐅ʟɪᴘ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("dice")
async def cmd_dice(event, _):
    try:
        num = random.randint(1, 6)
        await safe_edit(event, f"🎲 𝐃ɪᴄᴇ 𝐑ᴏʟʟ\n━━━━━━━━━━━━━━━\n👉 𝐑ᴇsᴜʟᴛ → `{num}`")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐃ɪᴄᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


# ────────────────────────────────────────────────
#         RAID COMMANDS (WITH SAFE PROTECTION)
# ────────────────────────────────────────────────
@register_cmd("reply", needs_reply=True)
async def cmd_reply(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")

        added, already, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in reply_users:
                already.append(str(uid))
            else:
                reply_users.add(uid)
                added.append(str(uid))

        parts = []
        if added:
            parts.append(f"🔥 𝐑ᴇᴘʟʏ 𝐑ᴀɪᴅ 𝐎ɴ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐀ᴄᴛɪᴠᴇ → `{', '.join(already)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐑ᴇᴘʟʏ 𝐑ᴀɪᴅ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("rr", needs_reply=True)
async def cmd_rr(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")

        added, already, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in rr_users:
                already.append(str(uid))
            else:
                rr_users.add(uid)
                added.append(str(uid))

        parts = []
        if added:
            parts.append(f"⚡ 𝐑𝐑 𝐎ɴ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐑𝐑 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("flag", needs_reply=True)
async def cmd_flag(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")

        added, already, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in flag_users:
                already.append(str(uid))
            else:
                flag_users.add(uid)
                added.append(str(uid))

        parts = []
        if added:
            parts.append(f"🌊 𝐅ʟᴀɢ 𝐎ɴ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐅ʟᴀɢ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("hrr", needs_reply=True)
async def cmd_hrr(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")

        added, already, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in hrr_users:
                already.append(str(uid))
            else:
                hrr_users.add(uid)
                added.append(str(uid))

        parts = []
        if added:
            parts.append(f"💜 𝐇ᴇᴀʀᴛ 𝐑ᴀɪᴅ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐇𝐑𝐑 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("replygod", needs_reply=True)
async def cmd_replygod(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")

        added, already, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in replygod_users:
                already.append(str(uid))
            else:
                replygod_users.add(uid)
                added.append(str(uid))

        parts = []
        if added:
            parts.append(f"💥 𝐑ᴇᴘʟʏ𝐆ᴏᴅ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ → `{', '.join(already)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐑𝐆 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("replyanand", needs_reply=True)
async def cmd_replyanand(event, arg):
    try:
        if not arg or len(arg.split()) < 2:
            return await safe_edit(event, "❌ 𝐈ɴᴠᴀʟɪᴅ 𝐅ᴏʀᴍᴀᴛ\n👉 `.replyanand <text> <count>`")

        text, count = arg.rsplit(" ", 1)
        try:
            count = max(1, min(100, int(count)))
        except Exception:
            return await safe_edit(event, "❌ 𝐂ᴏᴜɴᴛ 𝐌ᴜsᴛ 𝐁ᴇ 𝐍ᴜᴍʙᴇʀ")

        targets = await get_targets(event, "")
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐕ᴀʟɪᴅ 𝐓ᴀʀɢᴇᴛ")

        added, overridden, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in replyanand_users:
                overridden.append(str(uid))
            replyanand_users[uid] = {"text": text, "count": count}
            added.append(str(uid))

        parts = []
        if added:
            parts.append(f"☄️ 𝐑𝐘 → `{', '.join(added)}` × `{count}`")
        if overridden:
            parts.append(f"⚠️ 𝐎ᴠᴇʀʀɪᴅᴇ → `{', '.join(overridden)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐑𝐘 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("spray")
async def cmd_spray(event, arg):
    try:
        if not arg:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴇxᴛ 𝐆ɪᴠᴇɴ\n👉 𝐔sᴀɢᴇ: `.spray <text>`")

        chat = int(event.chat_id)
        arg = arg[:4000]
        task_id = _next_task_id()
        key = (chat, task_id)

        async def spray_loop():
            idx = 0
            try:
                while key in spray_tasks:
                    active_clients = _all_live_clients()
                    if not active_clients:
                        await asyncio.sleep(1.5)
                        continue
                    c = active_clients[idx % len(active_clients)]
                    await throttled_send(c, chat, arg, min_gap=SPAM_GAP)
                    idx += 1
                    await asyncio.sleep(SPRAY_DELAY)
            except asyncio.CancelledError:
                pass
            finally:
                spray_tasks.pop(key, None)

        spray_tasks[key] = asyncio.create_task(spray_loop())
        active_sprays = sum(1 for (c_id, _) in spray_tasks if c_id == chat)
        text = f"💣 𝐒ᴘʀᴀʏ 𝐒ᴛᴀʀᴛᴇᴅ (`#{task_id}`, `{len(_all_live_clients())}` IDs)\n━━━━━━━━━━━━━━━\n📢 𝐓ᴇxᴛ → `{arg[:40]}`\n🔁 𝐀ᴄᴛɪᴠᴇ 𝐒ᴘʀᴀʏs → `{active_sprays}`"
        await safe_edit(event, text)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐒ᴘʀᴀʏ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("dspray")
async def cmd_dspray(event, _):
    try:
        chat = int(event.chat_id)
        matching_keys = [k for k in spray_tasks if k[0] == chat]
        if not matching_keys:
            return await safe_edit(event, "⚠️ 𝐍ᴏ 𝐀ᴄᴛɪᴠᴇ 𝐒ᴘʀᴀʏ")

        for k in matching_keys:
            task = spray_tasks.pop(k, None)
            if task and not task.done():
                task.cancel()

        await safe_edit(event, f"🛑 𝐒ᴛᴏᴘᴘᴇᴅ `{len(matching_keys)}` 𝐒ᴘʀᴀʏ 𝐋ᴏᴏᴘ(s)\n━━━━━━━━━━━━━━━")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐃𝐒ᴘʀᴀʏ 𝐄ʀʀ → `{str(e)[:40]}`")


# ────────────────────────────────────────────────
#                   MUTE COMMANDS
# ────────────────────────────────────────────────
@register_cmd("mute", needs_reply=True)
async def cmd_mute(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ\n👉 `.mute` (reply / @username / id)")

        added, already, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in muted_users:
                already.append(str(uid))
            else:
                muted_users.add(uid)
                added.append(str(uid))

        parts = []
        if added:
            parts.append(f"🔇 𝐌ᴜᴛᴇ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐌ᴜᴛᴇᴅ → `{', '.join(already)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐌ᴜᴛᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("unmute", needs_reply=True)
async def cmd_unmute(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ\n👉 `.unmute` (reply / @username / id)")

        removed, not_muted = [], []
        for uid in targets:
            uid = int(uid)
            if uid in muted_users:
                muted_users.remove(uid)
                removed.append(str(uid))
            else:
                not_muted.append(str(uid))

        parts = []
        if removed:
            parts.append(f"🗣️ 𝐔ɴᴍᴜᴛᴇ → `{', '.join(removed)}`")
        if not_muted:
            parts.append(f"⚠️ 𝐍ᴏᴛ 𝐌ᴜᴛᴇᴅ → `{', '.join(not_muted)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐔ɴᴍᴜᴛᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("gmute", needs_reply=True)
async def cmd_gmute(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ\n👉 `.gmute` (reply / @username / id)")

        added, already, protected = [], [], []
        for uid in targets:
            uid = int(uid)
            if is_safe(uid):
                _purge_target_from_all_slides(uid)
                protected.append(str(uid))
                continue
            if uid in global_muted:
                already.append(str(uid))
            else:
                global_muted.add(uid)
                added.append(str(uid))

        parts = []
        if added:
            parts.append(f"🔕 𝐆ᴍᴜᴛᴇ → `{', '.join(added)}`")
        if already:
            parts.append(f"⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐆ᴍᴜᴛᴇᴅ → `{', '.join(already)}`")
        if protected:
            parts.append(f"🛡️ 𝐒ᴀғᴇ 𝐏ʀᴏᴛᴇᴄᴛᴇᴅ → `{', '.join(protected)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐆ᴍᴜᴛᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("gunmute", needs_reply=True)
async def cmd_gunmute(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ\n👉 `.gunmute` (reply / @username / id)")

        removed, not_muted = [], []
        for uid in targets:
            uid = int(uid)
            if uid in global_muted:
                global_muted.remove(uid)
                removed.append(str(uid))
            else:
                not_muted.append(str(uid))

        parts = []
        if removed:
            parts.append(f"🔊 𝐆ᴜɴᴍᴜᴛᴇ → `{', '.join(removed)}`")
        if not_muted:
            parts.append(f"⚠️ 𝐍ᴏᴛ 𝐆ᴍᴜᴛᴇᴅ → `{', '.join(not_muted)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐂ʜᴀɴɢᴇ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐆𝐔𝐍𝐌𝐔𝐓𝐄 𝐄ʀʀ → `{str(e)[:40]}`")


# ────────────────────────────────────────────────
#                   GROUP MOD & STOP COMMANDS
# ────────────────────────────────────────────────
@register_cmd("purge")
async def cmd_purge(event, arg):
    try:
        try:
            count = max(1, min(200, int(arg))) if arg else 50
        except Exception:
            count = 50

        await safe_edit(event, "⚡ 𝐏ᴜʀɢɪɴɢ 𝐌ᴇssᴀɢᴇs...\n━━━━━━━━━━━━━━━")
        msgs = []
        async for m in bot.iter_messages(event.chat_id, limit=count + 1):
            msgs.append(m.id)

        if not msgs:
            return await safe_edit(event, "⚠️ 𝐍ᴏ 𝐌ᴇssᴀɢᴇs 𝐅ᴏᴜɴᴅ")

        try:
            await bot.delete_messages(event.chat_id, msgs)
        except FloodWaitError as fw:
            await asyncio.sleep(fw.seconds)
            await bot.delete_messages(event.chat_id, msgs)
        except RPCError:
            pass

        await safe_edit(event, f"🧹 𝐏ᴜʀɢᴇ 𝐂ᴏᴍᴘʟᴇᴛᴇ\n━━━━━━━━━━━━━━━\n🗑️ 𝐃ᴇʟᴇᴛᴇᴅ → `{max(len(msgs)-1,0)}`")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐏ᴜʀɢᴇ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("ban", needs_reply=True, group_only=True)
async def cmd_ban(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ\n👉 `.ban` (reply / @username / id)")

        try:
            perms = await bot.get_permissions(event.chat_id, "me")
            if not perms.is_admin or not getattr(perms, "ban_users", True):
                return await safe_edit(event, "❌ 𝐍ᴏ 𝐁ᴀɴ 𝐑ɪɢʜᴛs")
        except Exception:
            return await safe_edit(event, "❌ 𝐏ᴇʀᴍɪssɪᴏɴ 𝐂ʜᴇᴄᴋ 𝐅ᴀɪʟ")

        banned, failed, skipped = [], [], []
        me = await bot.get_me()

        for uid in targets:
            uid = int(uid)
            if uid == me.id or is_safe(uid):
                skipped.append(str(uid))
                continue
            try:
                await bot.edit_permissions(event.chat_id, uid, view_messages=False)
                banned.append(str(uid))
            except Exception:
                failed.append(str(uid))

        parts = []
        if banned:
            parts.append(f"🔨 𝐁ᴀɴɴᴇᴅ → `{', '.join(banned)}`")
        if failed:
            parts.append(f"⚠️ 𝐅ᴀɪʟᴇᴅ → `{', '.join(failed)}`")
        if skipped:
            parts.append(f"🛡️ 𝐒ᴀғᴇ/𝐒ᴇʟғ 𝐒ᴋɪᴘ → `{', '.join(skipped)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐀ᴄᴛɪᴏɴ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐁ᴀɴ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("unban", needs_reply=True, group_only=True)
async def cmd_unban(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ\n👉 `.unban` (reply / @username / id)")

        try:
            perms = await bot.get_permissions(event.chat_id, "me")
            if not perms.is_admin or not getattr(perms, "ban_users", True):
                return await safe_edit(event, "❌ 𝐍ᴏ 𝐔ɴʙᴀɴ 𝐑ɪɢʜᴛs")
        except Exception:
            return await safe_edit(event, "❌ 𝐏ᴇʀᴍɪssɪᴏɴ 𝐂ʜᴇᴄᴋ 𝐅ᴀɪʟ")

        unbanned, failed = [], []
        for uid in targets:
            uid = int(uid)
            try:
                await bot.edit_permissions(event.chat_id, uid, view_messages=True)
                unbanned.append(str(uid))
            except Exception:
                failed.append(str(uid))

        parts = []
        if unbanned:
            parts.append(f"🔓 𝐔ɴʙᴀɴɴᴇᴅ → `{', '.join(unbanned)}`")
        if failed:
            parts.append(f"⚠️ 𝐅ᴀɪʟᴇᴅ → `{', '.join(failed)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐀ᴄᴛɪᴏɴ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐔ɴʙᴀɴ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("throw", needs_reply=True, group_only=True)
async def cmd_throw(event, arg):
    try:
        targets = await get_targets(event, arg)
        if not targets:
            return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴀʀɢᴇᴛ")

        try:
            perms = await bot.get_permissions(event.chat_id, 'me')
            if not perms.is_admin:
                return await safe_edit(event, "❌ 𝐍ᴏ 𝐀ᴅᴍɪɴ 𝐑ɪɢʜᴛs")
        except Exception:
            return await safe_edit(event, "❌ 𝐏ᴇʀᴍɪssɪᴏɴ 𝐂ʜᴇᴄᴋ 𝐅ᴀɪʟ")

        kicked, failed, skipped = [], [], []
        me = await bot.get_me()

        for uid in targets:
            uid = int(uid)
            if uid == me.id or is_safe(uid):
                skipped.append(str(uid))
                continue
            try:
                await bot.kick_participant(event.chat_id, uid)
                kicked.append(str(uid))
            except Exception:
                failed.append(str(uid))

        parts = []
        if kicked:
            parts.append(f"👞 𝐊ɪᴄᴋᴇᴅ → `{', '.join(kicked)}`")
        if failed:
            parts.append(f"⚠️ 𝐅ᴀɪʟᴇᴅ → `{', '.join(failed)}`")
        if skipped:
            parts.append(f"🛡️ 𝐒ᴀғᴇ/𝐒ᴇʟғ 𝐒ᴋɪᴘ → `{', '.join(skipped)}`")

        await safe_edit(event, "\n".join(parts) if parts else "❌ 𝐍ᴏ 𝐀ᴄᴛɪᴏɴ")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐓ʜʀᴏᴡ 𝐄ʀʀ → `{str(e)[:40]}`")


@register_cmd("sreply")
async def cmd_sreply(event, arg):
    targets = await get_targets(event, arg)
    if targets:
        for uid in targets:
            reply_users.discard(int(uid))
        text = f"🛑 𝐑ᴇᴘʟʏ 𝐎ғғ → `{', '.join(str(x) for x in targets)}`"
    else:
        reply_users.clear()
        text = "🛑 𝐑ᴇᴘʟʏ 𝐎ғғ\n━━━━━━━━━━━━━━━\n👉 𝐀ʟʟ 𝐔sᴇʀs"
    await safe_edit(event, text)


@register_cmd("srr")
async def cmd_srr(event, arg):
    targets = await get_targets(event, arg)
    if targets:
        for uid in targets:
            rr_users.discard(int(uid))
        text = f"🛑 𝐑𝐑 𝐎ғғ → `{', '.join(str(x) for x in targets)}`"
    else:
        rr_users.clear()
        text = "🛑 𝐑𝐑 𝐎ғғ\n━━━━━━━━━━━━━━━\n👉 𝐀ʟʟ 𝐔sᴇʀs"
    await safe_edit(event, text)


@register_cmd("sflag")
async def cmd_sflag(event, arg):
    targets = await get_targets(event, arg)
    if targets:
        for uid in targets:
            flag_users.discard(int(uid))
        text = f"🛑 𝐅ʟᴀɢ 𝐎ғғ → `{', '.join(str(x) for x in targets)}`"
    else:
        flag_users.clear()
        text = "🛑 𝐅ʟᴀɢ 𝐎ғғ\n━━━━━━━━━━━━━━━\n👉 𝐀ʟʟ 𝐔sᴇʀs"
    await safe_edit(event, text)


@register_cmd("shrr")
async def cmd_shrr(event, arg):
    targets = await get_targets(event, arg)
    if targets:
        for uid in targets:
            hrr_users.discard(int(uid))
        text = f"🛑 𝐇ᴇᴀʀᴛ 𝐎ғғ → `{', '.join(str(x) for x in targets)}`"
    else:
        hrr_users.clear()
        text = "🛑 𝐇ᴇᴀʀᴛ 𝐎ғғ\n━━━━━━━━━━━━━━━\n👉 𝐀ʟʟ 𝐔sᴇʀs"
    await safe_edit(event, text)


@register_cmd("sgod")
async def cmd_sgod(event, arg):
    targets = await get_targets(event, arg)
    if targets:
        for uid in targets:
            replygod_users.discard(int(uid))
        text = f"🛑 𝐑𝐆 𝐎ғғ → `{', '.join(str(x) for x in targets)}`"
    else:
        replygod_users.clear()
        text = "🛑 𝐑𝐆 𝐎ғғ\n━━━━━━━━━━━━━━━\n👉 𝐀ʟʟ 𝐔sᴇʀs"
    await safe_edit(event, text)


@register_cmd("sanand")
async def cmd_sanand(event, arg):
    targets = await get_targets(event, arg)
    if targets:
        for uid in targets:
            replyanand_users.pop(int(uid), None)
        text = f"🛑 𝐑𝐘 𝐎ғғ → `{', '.join(str(x) for x in targets)}`"
    else:
        replyanand_users.clear()
        text = "🛑 𝐑𝐘 𝐎ғғ\n━━━━━━━━━━━━━━━\n👉 𝐀ʟʟ 𝐔sᴇʀs"
    await safe_edit(event, text)


# ────────────────────────────────────────────────
#                   LOCK / UNLOCK / AR / FASTGC
# ────────────────────────────────────────────────
@register_cmd("lock", group_only=True)
async def cmd_lock(event, _):
    chat = event.chat_id
    if chat in group_locks:
        return await safe_edit(event, "⚠️ 𝐆ʀᴏᴜᴘ 𝐀ʟʀᴇᴀᴅʏ 𝐋ᴏᴄᴋᴇᴅ")
    group_locks.add(chat)
    await safe_edit(event, "🔒 𝐆ʀᴏᴜᴘ 𝐋ᴏᴄᴋᴇᴅ\n━━━━━━━━━━━━━━━\n🗑️ 𝐀ᴜᴛᴏ-𝐃ᴇʟᴇᴛᴇ 𝐀ᴄᴛɪᴠᴇ (𝐍ᴏɴ-𝐀ᴅᴍɪɴs)")


@register_cmd("unlock", group_only=True)
async def cmd_unlock(event, _):
    chat = event.chat_id
    if chat not in group_locks:
        return await safe_edit(event, "⚠️ 𝐆ʀᴏᴜᴘ 𝐀ʟʀᴇᴀᴅʏ 𝐔ɴʟᴏᴄᴋᴇᴅ")
    group_locks.discard(chat)
    await safe_edit(event, "🔓 𝐆ʀᴏᴜᴘ 𝐔ɴʟᴏᴄᴋᴇᴅ\n━━━━━━━━━━━━━━━\n✅ 𝐌ᴇssᴀɢɪɴɢ 𝐑ᴇsᴛᴏʀᴇᴅ")


@register_cmd("ar")
async def cmd_ar(event, arg):
    global auto_react_emoji
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐄ᴍᴏᴊɪ\n👉 `.ar <emoji>`")
    emoji = arg.strip()
    if len(emoji) > 8:
        return await safe_edit(event, "❌ 𝐈ɴᴠᴀʟɪᴅ 𝐄ᴍᴏᴊɪ")
    auto_react_emoji = emoji
    await safe_edit(event, f"✅ 𝐀ᴜᴛᴏ 𝐑ᴇᴀᴄᴛ 𝐄ɴᴀʙʟᴇᴅ\n━━━━━━━━━━━━━━━\n😀 𝐄ᴍᴏᴊɪ → {emoji}")


@register_cmd("sar")
async def cmd_sar(event, _):
    global auto_react_emoji
    if auto_react_emoji is None:
        return await safe_edit(event, "⚠️ 𝐀𝐑 𝐍ᴏᴛ 𝐀ᴄᴛɪᴠᴇ")
    auto_react_emoji = None
    await safe_edit(event, "🛑 𝐀ᴜᴛᴏ 𝐑ᴇᴀᴄᴛ 𝐃ɪsᴀʙʟᴇᴅ\n━━━━━━━━━━━━━━━")


@register_cmd("fastgc")
async def cmd_fastgc(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐔sᴀɢᴇ → `.fastgc set <template {emoji}>`")
    arg = arg.strip()
    if arg.startswith("set "):
        template = arg[4:].strip()
        if "{emoji}" not in template:
            return await safe_edit(event, "❌ 𝐔sᴇ `{emoji}` 𝐢ɴ 𝐭ᴇᴍᴘʟᴀᴛᴇ")
        FASTGC_STATE["active"] = True
        FASTGC_STATE["template"] = template
        FASTGC_STATE["chat_id"] = event.chat_id
        if FASTGC_STATE.get("task") and not FASTGC_STATE["task"].done():
            FASTGC_STATE["task"].cancel()
        FASTGC_STATE["task"] = asyncio.create_task(gc_fast_loop(event.chat_id))
        return await safe_edit(event, "⚡ 𝐅ᴀsᴛ𝐆𝐂 𝐒ᴛᴀʀᴛᴇᴅ")
    elif arg == "stop":
        FASTGC_STATE["active"] = False
        FASTGC_STATE["template"] = None
        if FASTGC_STATE.get("task"):
            FASTGC_STATE["task"].cancel()
        FASTGC_STATE["task"] = None
        return await safe_edit(event, "🛑 𝐅ᴀsᴛ𝐆𝐂 𝐒ᴛᴏᴘᴘᴇᴅ")
    else:
        return await safe_edit(event, "❌ 𝐈ɴᴠᴀʟɪᴅ\n👉 `.fastgc set <template {emoji}>`")


# ────────────────────────────────────────────────
#                   NOTES & TOOLS
# ────────────────────────────────────────────────
@register_cmd("notesadd")
async def notes_add(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐆ɪᴠᴇ 𝐍ᴏᴛᴇ 𝐓ᴇxᴛ")
    nid = max(notes.keys(), default=0) + 1
    notes[nid] = arg[:4000]
    save_notes()
    await safe_edit(event, f"📝 𝐍ᴏᴛᴇ 𝐒ᴀᴠᴇᴅ\n━━━━━━━━━━━━━━━\n🆔 `{nid}`")


@register_cmd("noteslist")
async def notes_list(event, _):
    if not notes:
        return await safe_edit(event, "📭 𝐍ᴏ 𝐍ᴏᴛᴇs")
    msg = "📝 𝐘ᴏᴜʀ 𝐍ᴏᴛᴇs\n━━━━━━━━━━━━━━━\n"
    for i, t in sorted(notes.items()):
        msg += f"🔹 `{i}` → {t[:100]}\n"
    await safe_edit(event, msg)


@register_cmd("notesdelete")
async def notes_delete(event, arg):
    if not arg or not arg.isdigit():
        return await safe_edit(event, "❌ 𝐆ɪᴠᴇ 𝐕ᴀʟɪᴅ 𝐈𝐃")
    nid = int(arg)
    if nid not in notes:
        return await safe_edit(event, "⚠️ 𝐍ᴏᴛᴇ 𝐍ᴏᴛ 𝐅ᴏᴜɴᴅ")
    notes.pop(nid, None)
    save_notes()
    await safe_edit(event, f"🗑️ 𝐍ᴏᴛᴇ 𝐃ᴇʟᴇᴛᴇᴅ\n━━━━━━━━━━━━━━━\n🆔 `{nid}`")


@register_cmd("tts")
async def cmd_tts(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴇxᴛ\n👉 `.tts <text>`")
    fname = f"tts_{int(time.time())}.mp3"
    try:
        gTTS(text=arg[:5000], lang="hi", slow=False).save(fname)
        if event.out:
            await event.delete()
            await bot.send_file(event.chat_id, fname, caption="🎙️ 𝐓𝐓𝐒 𝐆ᴇɴ")
        else:
            await event.reply(file=fname, message="🎙️ 𝐓𝐓𝐒 𝐆ᴇɴ")
    finally:
        if os.path.exists(fname):
            os.remove(fname)


@register_cmd("qrcode")
async def cmd_qrcode(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴇxᴛ / 𝐋ɪɴᴋ\n👉 `.qrcode <text>`")
    file = f"qr_{int(time.time())}.png"
    qrcode.make(arg[:3000]).save(file)
    try:
        if event.out:
            await event.delete()
            await bot.send_file(event.chat_id, file, caption="🔳 𝐐𝐑 𝐂ᴏᴅᴇ")
        else:
            await event.reply(file=file, message="🔳 𝐐𝐑 𝐂ᴏᴅᴇ")
    finally:
        if os.path.exists(file):
            os.remove(file)


@register_cmd("fancy")
async def cmd_fancy(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴇxᴛ\n👉 `.fancy <text>`")
    t = arg[:2000]
    styles = [
        t.upper(), t.lower(), f"★彡 {t} 彡★", f"『 {t} 』",
        f"✦ {t} ✦", f"☾ {t} ☽", f"➳ {t} ➳", f"⚡ {t} ⚡",
        f"❖ {t} ❖", f"⫷ {t} ⫸", f"♛ {t} ♛", f"꧁ {t} ꧂",
    ]
    await safe_edit(event, "✨ 𝐅ᴀɴᴄʏ 𝐒ᴛʏʟᴇs\n━━━━━━━━━━━━━━━\n" + "\n".join(styles))


@register_cmd("style")
async def cmd_style(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴇxᴛ\n👉 `.style <text>`")
    t = arg[:2000]
    fancy = (
        t.replace('a', '𝒶').replace('b', '𝒷').replace('c', '𝒸').replace('d', '𝒹')
         .replace('e', '𝑒').replace('f', '𝒻').replace('g', '𝑔').replace('h', '𝒽')
         .replace('i', '𝒾').replace('j', '𝒿').replace('k', '𝓀').replace('l', '𝓁')
         .replace('m', '𝓂').replace('n', '𝓃').replace('o', '𝑜').replace('p', '𝓅')
         .replace('q', '𝓆').replace('r', '𝓇').replace('s', '𝓈').replace('t', '𝓉')
         .replace('u', '𝓊').replace('v', '𝓋').replace('w', '𝓌').replace('x', '𝓍')
         .replace('y', '𝓎').replace('z', '𝓏')
    )
    await safe_edit(event, f"🎨 𝐓ᴇxᴛ 𝐒ᴛʏʟᴇ\n━━━━━━━━━━━━━━━\n𝒇𝒂𝒏𝒄ʏ → {fancy}\n**Bold** → **{t}**\n__Italic__ → __{t}__\n`Mono` → `{t}`")


@register_cmd("emoji")
async def cmd_emoji(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐓ᴇxᴛ\n👉 `.emoji <text>`")
    pool = ["🔥", "❤️", "✨", "⚡", "💥", "🌟", "💫", "🎯", "💎", "🦋", "🌈", "👑", "🌸"]
    emojis = "".join(random.choice(pool) for _ in range(8))
    await safe_edit(event, f"😀 𝐄ᴍᴏᴊɪ 𝐒ᴛʏʟᴇ\n━━━━━━━━━━━━━━━\n{arg[:2000]} {emojis}")


@register_cmd("calc")
async def cmd_calc(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐄xᴘʀᴇssɪᴏɴ\n👉 `.calc <math>`")
    expr = arg.replace(" ", "")
    if any(c not in set("0123456789+-*/().%") for c in expr):
        return await safe_edit(event, "❌ 𝐈ɴᴠᴀʟɪᴅ 𝐂ʜᴀʀ")
    try:
        res = eval(expr, {"__builtins__": None}, {})
        await safe_edit(event, f"🧮 𝐂ᴀʟᴄ𝐮ʟᴀᴛᴏʀ\n━━━━━━━━━━━━━━━\n📥 `{expr}`\n📤 `{res}`")
    except Exception:
        await safe_edit(event, "❌ 𝐈ɴᴠᴀʟɪᴅ 𝐄xᴘʀᴇssɪᴏɴ")


@register_cmd("weather")
async def cmd_weather(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐆ɪᴠᴇ 𝐂ɪᴛʏ")
    try:
        geo = requests.get(f"https://geocoding-api.open-meteo.com/v1/search?name={arg}&count=1", timeout=8).json()
        if not geo.get("results"):
            return await safe_edit(event, "❌ 𝐂ɪᴛʏ 𝐍ᴏᴛ 𝐅ᴏᴜɴᴅ")
        res = geo["results"][0]
        w = requests.get(
            f"https://api.open-meteo.com/v1/forecast?latitude={res['latitude']}&longitude={res['longitude']}&current_weather=true",
            timeout=8
        ).json()
        cw = w.get("current_weather", {})
        await safe_edit(event, f"🌦️ 𝐖ᴇᴀᴛʜᴇʀ\n━━━━━━━━━━━━━━━\n📍 `{res['name']}`\n🌡️ `{cw.get('temperature')}°C`\n💨 `{cw.get('windspeed')} km/h`")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐖ᴇᴀᴛʜᴇʀ → `{str(e)[:40]}`")


@register_cmd("ip")
async def cmd_ip(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐈𝐏")
    try:
        data = requests.get(f"http://ip-api.com/json/{arg}", timeout=8).json()
        if data.get("status") != "success":
            return await safe_edit(event, "❌ 𝐈ɴᴠᴀʟɪᴅ 𝐈𝐏")
        await safe_edit(event, f"🌍 𝐈𝐏 𝐈𝐍𝐅𝐎\n━━━━━━━━━━━━━━━\n📡 `{data.get('query')}`\n🌐 `{data.get('country')}`\n🏙️ `{data.get('city')}`\n📍 `{data.get('isp')}`")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐈𝐏 → `{str(e)[:40]}`")


@register_cmd("short")
async def cmd_short(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐍ᴏ 𝐔𝐑𝐋")
    if not arg.startswith(("http://", "https://")):
        arg = "http://" + arg
    try:
        short_url = requests.get(f"http://tinyurl.com/api-create.php?url={requests.utils.requote_uri(arg)}", timeout=8).text.strip()
        await safe_edit(event, f"🔗 𝐒ʜᴏʀᴛ 𝐔𝐑𝐋\n━━━━━━━━━━━━━━━\n`{short_url}`")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐒ʜᴏʀᴛ → `{str(e)[:40]}`")


@register_cmd("info", needs_reply=False)
async def cmd_info(event, arg):
    try:
        target = None
        if event.is_reply:
            r = await event.get_reply_message()
            if r and r.sender_id:
                target = r.sender_id
        elif arg:
            ent = await bot.get_entity(arg)
            target = ent.id

        if not target:
            return await safe_edit(event, "⚠️ `.info` (reply / @user / id)")

        user = await bot.get_entity(target)
        if getattr(user, "deleted", False):
            return await safe_edit(event, "❌ 𝐃ᴇʟᴇᴛᴇᴅ 𝐔sᴇʀ")
        if user.id == OWNER_ID:
            return await safe_edit(event, "🔒 𝐎ᴡɴᴇʀ 𝐏ʀɪᴠᴀᴛᴇ")

        full = await bot(functions.users.GetFullUserRequest(user.id))
        bio = full.full_user.about or "𝐍ᴏ 𝐁ɪᴏ"
        uname = f"@{user.username}" if user.username else "𝐍ᴏ 𝐔sᴇʀ"
        safe_badge = "🛡️ YES" if is_safe(user.id) else "NO"

        text = (
            "👤 𝐔𝐒𝐄𝐑 𝐈𝐍𝐅𝐎\n"
            "━━━━━━━━━━━━━━━\n"
            f"🆔 𝐈𝐃 → `{user.id}`\n"
            f"📛 𝐍ᴀᴍᴇ → {user.first_name or ''} {user.last_name or ''}\n"
            f"🔗 𝐔sᴇʀ → {uname}\n"
            f"🛡️ 𝐒ᴀғᴇ → `{safe_badge}`\n"
            f"📝 𝐁ɪᴏ → {bio}"
        )
        await safe_edit(event, text)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐈𝐍𝐅𝐎 → `{str(e)[:50]}`")


@register_cmd("copy", needs_reply=False)
async def cmd_copy(event, args):
    global CLONE_DATA, CLONE_ACTIVE, LAST_CLONE_ID
    try:
        reply = await event.get_reply_message()
        target = None
        if reply and reply.sender_id:
            target = await bot.get_entity(reply.sender_id)
        if not target and args:
            target = await bot.get_entity(args.strip())
        if not target:
            return await safe_edit(event, "❌ 𝐑ᴇᴘʟʏ / 𝐔sᴇʀ / 𝐈𝐃")

        me = await bot.get_me()
        if target.id == me.id:
            return await safe_edit(event, "⚠️ 𝐒ᴇʟғ 𝐂ʟᴏɴᴇ 𝐁ʟᴏᴄᴋ")
        if CLONE_ACTIVE and LAST_CLONE_ID == target.id:
            return await safe_edit(event, "⚠️ 𝐀ʟʀᴇᴀᴅʏ 𝐂ʟᴏɴᴇᴅ")

        if not CLONE_ACTIVE:
            full = await bot(functions.users.GetFullUserRequest(me.id))
            CLONE_DATA.clear()
            CLONE_DATA["name"] = me.first_name
            CLONE_DATA["last"] = me.last_name
            CLONE_DATA["bio"] = full.full_user.about
            try:
                dp = await bot.download_profile_photo("me", file=bytes, download_big=True)
                if dp:
                    bioo = BytesIO(dp)
                    bioo.name = "orig.jpg"
                    CLONE_DATA["photo_bytes"] = bioo
            except Exception:
                CLONE_DATA["photo_bytes"] = None
            CLONE_ACTIVE = True

        await bot(functions.account.UpdateProfileRequest(
            first_name=target.first_name or "",
            last_name=target.last_name or ""
        ))
        tfull = await bot(functions.users.GetFullUserRequest(target.id))
        bio_text = (tfull.full_user.about or "").strip()[:70]
        await bot(functions.account.UpdateProfileRequest(about=bio_text))

        file = await bot.download_profile_photo(target, file=bytes, download_big=True)
        if file:
            bio = BytesIO(file)
            bio.name = "clone.jpg"
            up = await bot.upload_file(bio)
            cur = await bot.get_profile_photos("me", limit=1)
            if cur:
                await bot(functions.photos.DeletePhotosRequest(id=[cur[0]]))
            await bot(functions.photos.UploadProfilePhotoRequest(file=up))

        LAST_CLONE_ID = target.id
        await safe_edit(event, "✅ 𝐂ʟᴏɴᴇ 𝐂ᴏᴍᴘʟᴇᴛᴇ\n━━━━━━━━━━━━━━━")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐂ʟᴏɴᴇ → `{str(e)[:40]}`")


@register_cmd("normal")
async def cmd_normal(event, _):
    global CLONE_DATA, CLONE_ACTIVE, LAST_CLONE_ID
    if not CLONE_ACTIVE:
        return await safe_edit(event, "⚠️ 𝐍ᴏ 𝐂ʟᴏɴᴇ 𝐀ᴄᴛɪᴠᴇ")
    try:
        await bot(functions.account.UpdateProfileRequest(
            first_name=CLONE_DATA.get("name") or "",
            last_name=CLONE_DATA.get("last") or ""
        ))
        await bot(functions.account.UpdateProfileRequest(about=CLONE_DATA.get("bio") or ""))
        cur = await bot.get_profile_photos("me", limit=1)
        if cur:
            await bot(functions.photos.DeletePhotosRequest(id=[cur[0]]))
        if CLONE_DATA.get("photo_bytes"):
            bio = CLONE_DATA["photo_bytes"]
            bio.name = "restore.jpg"
            up = await bot.upload_file(bio)
            await bot(functions.photos.UploadProfilePhotoRequest(file=up))

        CLONE_ACTIVE = False
        LAST_CLONE_ID = None
        CLONE_DATA.clear()
        await safe_edit(event, "✅ 𝐎ʀɪɢɪɴᴀʟ 𝐑ᴇsᴛᴏʀᴇᴅ\n━━━━━━━━━━━━━━━")
    except Exception as e:
        await safe_edit(event, f"❌ 𝐑ᴇsᴛᴏʀᴇ → `{str(e)[:40]}`")


@register_cmd("mutelist")
async def cmd_mutelist(event, _):
    text = "📋 𝐌ᴜᴛᴇ & 𝐋ᴏᴄᴋ 𝐏ᴀɴᴇʟ\n━━━━━━━━━━━━━━━\n"
    text += "\n🔇 𝐋ᴏᴄᴀʟ 𝐌ᴜᴛᴇᴅ\n" + ("\n".join(f"• `{u}`" for u in muted_users) or "• None")
    text += "\n\n🌍 𝐆ʟᴏʙᴀʟ 𝐌ᴜᴛᴇᴅ\n" + ("\n".join(f"• `{u}`" for u in global_muted) or "• None")
    text += "\n\n🔒 𝐋ᴏᴄᴋᴇᴅ 𝐆ʀᴏᴜᴘs\n" + ("\n".join(f"• `{g}`" for g in group_locks) or "• None")
    await safe_edit(event, text)


@register_cmd("addbots", group_only=True)
async def cmd_addbots(event, arg):
    if not arg or not arg.strip().isdigit():
        return await safe_edit(event, "❌ `.addbots <count>`")
    limit = max(1, min(len(ADD_BOTS_LIST), int(arg.strip())))
    chat = await event.get_chat()
    status = await safe_edit(event, f"🔄 𝐀ᴅᴅɪɴɢ `{limit}` 𝐁ᴏᴛs...")
    added = failed = already = 0
    for bot_username in ADD_BOTS_LIST[:limit]:
        try:
            entity = await bot.get_entity(bot_username)
            if isinstance(chat, types.Chat):
                await bot(functions.messages.AddChatUserRequest(chat_id=chat.id, user_id=entity, fwd_limit=0))
            else:
                await bot(functions.channels.InviteToChannelRequest(channel=event.chat_id, users=[entity]))
            added += 1
            await asyncio.sleep(2.5)
        except RPCError as e:
            if any(k in str(e).lower() for k in ("already", "participant", "member")):
                already += 1
            else:
                failed += 1
        except Exception:
            failed += 1
    try:
        if status:
            await status.edit(f"📊 𝐁ᴏᴛ 𝐀ᴅᴅ 𝐑ᴇsᴜʟᴛ\n━━━━━━━━━━━━━━━\n➕ `{added}` 𝐀ᴅᴅᴇᴅ\n✅ `{already}` 𝐀ʟʀᴇᴀᴅʏ\n❌ `{failed}` 𝐅ᴀɪʟᴇᴅ")
    except Exception:
        pass

@register_cmd("anandkeng", group_only=True)
async def cmd_anandkeng(event, arg):
    if not arg or not arg.strip().isdigit():
        return await safe_edit(event, "❌ `.anandkeng <count>`")
    limit = max(1, min(len(ANAND_KENG_BOT), int(arg.strip())))
    chat = await event.get_chat()
    status = await safe_edit(event, f"🔄 𝐀ᴅᴅɪɴɢ `{limit}` 𝐁ᴏᴛs...")
    added = failed = already = 0
    for bot_username in ANAND_KENG_BOT[:limit]:
        try:
            entity = await bot.get_entity(bot_username)
            if isinstance(chat, types.Chat):
                await bot(functions.messages.AddChatUserRequest(chat_id=chat.id, user_id=entity, fwd_limit=0))
            else:
                await bot(functions.channels.InviteToChannelRequest(channel=event.chat_id, users=[entity]))
            added += 1
            await asyncio.sleep(2.5)
        except RPCError as e:
            if any(k in str(e).lower() for k in ("already", "participant", "member")):
                already += 1
            else:
                failed += 1
        except Exception:
            failed += 1
    try:
        if status:
            await status.edit(f"📊 𝐁ᴏᴛ 𝐀ᴅᴅ 𝐑ᴇsᴜʟᴛ\n━━━━━━━━━━━━━━━\n➕ `{added}` 𝐀ᴅᴅᴇᴅ\n✅ `{already}` 𝐀ʟʀᴇᴀᴅʏ\n❌ `{failed}` 𝐅ᴀɪʟᴇᴅ")
    except Exception:
        pass



@register_cmd("music")
async def cmd_music(event, arg):
    if not arg:
        return await safe_edit(event, "❌ 𝐔sᴀɢᴇ → `.music <song>`")
    query = arg.strip()
    await safe_edit(event, f"🎵 𝐏ʀᴏᴄᴇssɪɴɢ → `{query}`")
    try:
        loop = asyncio.get_running_loop()
        ydl_opts = {
            "format": "bestaudio[abr<=128]/bestaudio",
            "outtmpl": "vn_%(id)s.%(ext)s",
            "quiet": True,
            "default_search": "ytsearch1",
            "noplaylist": True,
        }
        info = await loop.run_in_executor(None, lambda: yt_dlp.YoutubeDL(ydl_opts).extract_info(query, download=True))
        if "entries" in info:
            info = info["entries"][0]
        vid = info.get("id")
        title = re.sub(r"[^\w\s-]", "", info.get("title") or query).strip()[:40]
        files = glob.glob(f"vn_{vid}.*")
        if not files:
            return await safe_edit(event, "❌ 𝐃ᴏᴡɴʟᴏᴀᴅ 𝐅ᴀɪʟ")
        new = f"{title}.ogg"
        os.rename(files[0], new)
        await bot.send_file(event.chat_id, new, voice_note=True, caption=f"🎵 `{title}`")
        if event.out:
            await event.delete()
        if os.path.exists(new):
            os.remove(new)
    except Exception as e:
        await safe_edit(event, f"❌ 𝐌ᴜsɪᴄ → `{str(e)[:40]}`")


# ────────────────────────────────────────────────
#          MULTI-ACCOUNT FLEET COMMANDS
# ────────────────────────────────────────────────
@register_cmd("addacc")
@register_cmd("bindacc")
async def cmd_addacc(event, arg):
    sender = event.sender_id
    if sender != OWNER_ID:
        return await safe_edit(event, "⛔ **𝐎ᴡɴᴇʀ 𝐎ɴʟʏ:** 𝐒ɪʀғ 𝐎ᴡɴᴇʀ 𝐍ᴇᴡ 𝐀ᴄᴄᴏᴜɴᴛ 𝐁ɪɴᴅ 𝐊ᴀʀ 𝐒ᴀᴋᴛᴀ 𝐇ᴀɪ.")

    existing_accts = load_fleet_accounts()
    if len(existing_accts) >= MAX_FLEET_ACCOUNTS:
        return await safe_edit(
            event,
            f"⚠️ **𝐋ɪᴍɪᴛ 𝐑ᴇᴀᴄʜᴇᴅ:** 𝐌ᴀx `{MAX_FLEET_ACCOUNTS}` 𝐀ᴄᴄᴏᴜɴᴛs 𝐁ɪɴᴅ 𝐇ᴏ 𝐒ᴀᴋᴛᴇ 𝐇ᴀɪɴ."
        )

    phone = (arg or "").strip().replace(" ", "").replace("-", "")
    if not phone or not phone.startswith("+") or len(phone) < 8:
        return await safe_edit(
            event,
            "📱 **𝐔sᴀɢᴇ:** `.addacc +91XXXXXXXXXX`\n"
            "👉 𝐏ʜɪʀ `.otp 1 2 3 4 5` 𝐀ᴜʀ 2FA 𝐇ᴏ 𝐓ᴏʜ `.2fa password`"
        )

    await safe_edit(event, f"⏳ **𝐑ᴇǫᴜᴇsᴛɪɴɢ 𝐎𝐓𝐏 𝐅ᴏʀ `{phone}`...**")
    try:
        if sender in _PENDING_DIRECT_LOGINS:
            old_c = _PENDING_DIRECT_LOGINS[sender].get("client")
            if old_c and old_c.is_connected():
                await old_c.disconnect()

        used_slots = {int(a.get("slot", 0)) for a in existing_accts}
        next_slot = 1
        while next_slot <= MAX_FLEET_ACCOUNTS and next_slot in used_slots:
            next_slot += 1

        aid, ahash = _get_api_pair(next_slot)
        temp_client = TelegramClient(StringSession(), aid, ahash)
        await temp_client.connect()
        res = await temp_client.send_code_request(phone)

        _PENDING_DIRECT_LOGINS[sender] = {
            "client": temp_client,
            "phone": phone,
            "phone_code_hash": res.phone_code_hash,
            "api_id": aid,
            "api_hash": ahash,
            "ts": time.time(),
        }
        await safe_edit(
            event,
            f"📲 **𝐎𝐓𝐏 𝐒ᴇɴᴛ 𝐓ᴏ `{phone}`!**\n"
            "━━━━━━━━━━━━━━━\n"
            "👉 𝐒ᴘᴀᴄᴇ 𝐋ᴀɢᴀᴋᴀʀ 𝐁ʜᴇᴊᴇɪɴ: `.otp 1 2 3 4 5`"
        )
    except FloodWaitError as fw:
        print(f"[ADDACC FLOODWAIT] {phone} -> {fw.seconds}s")
        await safe_edit(event, f"⏳ **𝐅ʟᴏᴏᴅ𝐖ᴀɪᴛ:** `{fw.seconds}s`")
    except Exception as e:
        print(f"[ADDACC ERR] {type(e).__name__}: {str(e)[:80]}")
        await safe_edit(event, f"❌ **𝐎𝐓𝐏 𝐅ᴀɪʟᴇᴅ:** `{str(e)[:70]}`")


@register_cmd("otp")
@register_cmd("verifyacc")
async def cmd_verify_otp(event, arg):
    sender = event.sender_id
    if sender != OWNER_ID or sender not in _PENDING_DIRECT_LOGINS:
        return await safe_edit(event, "❌ 𝐏ᴇʜʟᴇ `.addacc +91XXXXXXXXXX` 𝐊ᴀʀᴇɪɴ.")

    code = "".join(ch for ch in (arg or "") if ch.isdigit())
    if len(code) < 4:
        return await safe_edit(event, "❌ 𝐕ᴀʟɪᴅ 𝐎𝐓𝐏 𝐃ᴀʟᴇɪɴ: `.otp 1 2 3 4 5`")

    pending = _PENDING_DIRECT_LOGINS[sender]
    client, phone = pending["client"], pending["phone"]

    await safe_edit(event, "⏳ **𝐕ᴇʀɪғʏɪɴɢ 𝐎𝐓𝐏 & 𝐁ɪɴᴅɪɴɢ...**")
    try:
        if not client.is_connected():
            await client.connect()
        await client.sign_in(phone, code=code, phone_code_hash=pending["phone_code_hash"])
        session_str = client.session.save()
        me = await client.get_me()
        await client.disconnect()

        accounts = load_fleet_accounts()
        if len(accounts) >= MAX_FLEET_ACCOUNTS:
            _PENDING_DIRECT_LOGINS.pop(sender, None)
            return await safe_edit(event, f"⚠️ **𝐌ᴀx `{MAX_FLEET_ACCOUNTS}` 𝐀ᴄᴄᴏᴜɴᴛs 𝐋ɪᴍɪᴛ 𝐑ᴇᴀᴄʜᴇᴅ**")

        used_slots = {int(a.get("slot", 0)) for a in accounts}
        new_slot = 1
        while new_slot <= MAX_FLEET_ACCOUNTS and new_slot in used_slots:
            new_slot += 1

        new_acct = {
            "slot": new_slot,
            "phone": phone,
            "session_string": session_str,
            "api_id": pending.get("api_id", API_ID),
            "api_hash": pending.get("api_hash", API_HASH),
            "name": getattr(me, "first_name", phone),
            "user_id": getattr(me, "id", 0),
            "bound_at": int(time.time()),
        }
        accounts = [a for a in accounts if int(a.get("slot", 0)) != new_slot]
        accounts.append(new_acct)
        accounts.sort(key=lambda x: int(x.get("slot", 0)))
        save_fleet_accounts(accounts)

        _PENDING_DIRECT_LOGINS.pop(sender, None)
        ok, info = await start_fleet_slot(new_acct)
        status_txt = f"🟢 Online (`{info}`)" if ok else f"⚠️ Saved (`{info}`)"
        await safe_edit(
            event,
            f"🎉 **𝐀ᴄᴄᴏᴜɴᴛ 𝐁ᴏᴜɴᴅ & 𝐋ɪᴠᴇ!**\n"
            "━━━━━━━━━━━━━━━\n"
            f"📌 𝐒ʟᴏᴛ → `#{new_slot}` / `{MAX_FLEET_ACCOUNTS}`\n"
            f"📱 𝐏ʜᴏɴᴇ → `{phone}`\n"
            f"⚡ 𝐒ᴛᴀᴛᴜs → {status_txt}"
        )
    except Exception as e:
        err_name = type(e).__name__
        err_str = str(e)
        print(f"[OTP ERR] {err_name}: {err_str[:80]}")
        if "SessionPasswordNeededError" in err_name or "password" in err_str.lower():
            return await safe_edit(event, "🔐 **2FA 𝐏ᴀssᴡᴏʀᴅ 𝐑ᴇǫᴜɪʀᴇᴅ:** `.2fa <password>` 𝐁ʜᴇᴊᴇɪɴ.")
        if any(k in err_name or k in err_str.upper() for k in ("PhoneCodeExpired", "PhoneCodeInvalid", "PHONE_CODE_EXPIRED", "PHONE_CODE_INVALID")):
            _PENDING_DIRECT_LOGINS.pop(sender, None)
            try:
                if client.is_connected():
                    await client.disconnect()
            except Exception:
                pass
            return await safe_edit(
                event,
                "⚠️ **𝐎𝐓𝐏 𝐄xᴘɪʀᴇᴅ / 𝐈ɴᴠᴀʟɪᴅ!**\n"
                "👉 Pehle naya `.addacc +91XXXXXXXXXX` bhejein, phir turant `.otp` dalein."
            )
        await safe_edit(event, f"❌ **𝐕ᴇʀɪғʏ 𝐄ʀʀᴏʀ:** `{err_str[:70]}`")


@register_cmd("2fa")
async def cmd_verify_2fa(event, arg):
    sender = event.sender_id
    if sender != OWNER_ID or sender not in _PENDING_DIRECT_LOGINS:
        return await safe_edit(event, "❌ 𝐊ᴏɪ 𝐏ᴇɴᴅɪɴɢ 2FA 𝐋ᴏɢɪɴ 𝐍ᴀʜɪ 𝐇ᴀɪ.")

    password = (arg or "").strip()
    if not password:
        return await safe_edit(event, "❌ `.2fa <password>` 𝐋ɪᴋʜᴇɪɴ.")

    pending = _PENDING_DIRECT_LOGINS[sender]
    client, phone = pending["client"], pending["phone"]

    await safe_edit(event, "⏳ **𝐕ᴇʀɪғʏɪɴɢ 2FA & 𝐁ɪɴᴅɪɴɢ...**")
    try:
        if not client.is_connected():
            await client.connect()
        await client.sign_in(password=password)
        session_str = client.session.save()
        me = await client.get_me()
        await client.disconnect()

        accounts = load_fleet_accounts()
        if len(accounts) >= MAX_FLEET_ACCOUNTS:
            return await safe_edit(event, f"⚠️ **𝐌ᴀx `{MAX_FLEET_ACCOUNTS}` 𝐀ᴄᴄᴏᴜɴᴛs 𝐋ɪᴍɪᴛ 𝐑ᴇᴀᴄʜᴇᴅ**")

        used_slots = {int(a.get("slot", 0)) for a in accounts}
        new_slot = 1
        while new_slot <= MAX_FLEET_ACCOUNTS and new_slot in used_slots:
            new_slot += 1

        new_acct = {
            "slot": new_slot,
            "phone": phone,
            "session_string": session_str,
            "api_id": pending.get("api_id", API_ID),
            "api_hash": pending.get("api_hash", API_HASH),
            "name": getattr(me, "first_name", phone),
            "user_id": getattr(me, "id", 0),
            "bound_at": int(time.time()),
        }
        accounts = [a for a in accounts if int(a.get("slot", 0)) != new_slot]
        accounts.append(new_acct)
        accounts.sort(key=lambda x: int(x.get("slot", 0)))
        save_fleet_accounts(accounts)

        del _PENDING_DIRECT_LOGINS[sender]
        ok, info = await start_fleet_slot(new_acct)
        status_txt = f"🟢 Online (`{info}`)" if ok else f"⚠️ Saved (`{info}`)"
        await safe_edit(
            event,
            f"🎉 **2FA 𝐀ᴄᴄᴏᴜɴᴛ 𝐁ᴏᴜɴᴅ & 𝐋ɪᴠᴇ!**\n"
            "━━━━━━━━━━━━━━━\n"
            f"📌 𝐒ʟᴏᴛ → `#{new_slot}` / `{MAX_FLEET_ACCOUNTS}`\n"
            f"📱 𝐏ʜᴏɴᴇ → `{phone}`\n"
            f"⚡ 𝐒ᴛᴀᴛᴜs → {status_txt}"
        )
    except Exception as e:
        print(f"[2FA ERR] {type(e).__name__}: {str(e)[:80]}")
        await safe_edit(event, f"❌ **2FA 𝐄ʀʀᴏʀ:** `{str(e)[:70]}`")


@register_cmd("fleet")
@register_cmd("acclist")
async def cmd_fleet(event, _):
    accounts = load_fleet_accounts()
    if not accounts:
        return await safe_edit(event, "📭 **𝐍ᴏ 𝐁ᴏᴜɴᴅ 𝐀ᴄᴄᴏᴜɴᴛs**\n👉 `.addacc +91XXXXXXXXXX` 𝐒ᴇ 𝐁ɪɴᴅ 𝐊ᴀʀᴇɪɴ")

    lines = ["🔗 **𝐁ᴏᴜɴᴅ 𝐌ᴜʟᴛɪ-𝐀ᴄᴄᴏᴜɴᴛs 𝐅ʟᴇᴇᴛ**", "━━━━━━━━━━━━━━━"]
    live_now = 0
    for a in accounts:
        slot = int(a.get("slot", 0))
        c = FLEET_CLIENTS.get(slot)
        if c and c.is_connected():
            live_now += 1
        if len(lines) <= 27:
            phone = a.get("phone", "Unknown")
            name = a.get("name", "User")
            online = "🟢 LIVE" if (c and c.is_connected()) else "🔴 OFFLINE"
            lines.append(f"• `Slot #{slot}` | **{name}** (`{phone}`) → {online}")

    if len(accounts) > 25:
        lines.append(f"...and `{len(accounts) - 25}` more accounts")

    lines.append(f"\n📊 **𝐋ɪᴠᴇ / 𝐁ᴏᴜɴᴅ:** `{live_now}` / `{len(accounts)}` (Max `{MAX_FLEET_ACCOUNTS}`)")
    await safe_edit(event, "\n".join(lines))


@register_cmd("delacc")
@register_cmd("unbind")
async def cmd_delacc(event, arg):
    if event.sender_id != OWNER_ID:
        return await safe_edit(event, "⛔ **𝐎ᴡɴᴇʀ 𝐎ɴʟʏ**")
    if not arg or not arg.strip().isdigit():
        return await safe_edit(event, "❌ **𝐔sᴀɢᴇ:** `.delacc <slot_number>` (e.g. `.delacc 1`)")

    slot = int(arg.strip())
    accounts = load_fleet_accounts()
    new_accts = [a for a in accounts if int(a.get("slot", 0)) != slot]
    if len(new_accts) == len(accounts):
        return await safe_edit(event, f"⚠️ `Slot #{slot}` 𝐍ᴏᴛ 𝐅ᴏᴜɴᴅ")

    save_fleet_accounts(new_accts)
    c = FLEET_CLIENTS.pop(slot, None)
    FLEET_META.pop(slot, None)
    if c:
        try:
            await c.disconnect()
        except Exception:
            pass

    await safe_edit(event, f"🗑️ **𝐔ɴʙᴏᴜɴᴅ `Slot #{slot}` 𝐒ᴜᴄᴄᴇssғᴜʟʟʏ**")


@register_cmd("fspray")
async def cmd_fspray(event, arg):
    if not arg:
        return await safe_edit(event, "❌ **𝐔sᴀɢᴇ:** `.fspray <message>`")
    if not FLEET_CLIENTS:
        return await safe_edit(event, "⚠️ **𝐊ᴏɪ 𝐁ᴏᴜɴᴅ 𝐀ᴄᴄᴏᴜɴᴛ 𝐋ɪᴠᴇ 𝐍ᴀʜɪ 𝐇ᴀɪ**")

    chat = int(event.chat_id)
    sent = 0
    for _, c in sorted(FLEET_CLIENTS.items()):
        try:
            if c.is_connected():
                res = await throttled_send(c, chat, arg[:4000], min_gap=SPAM_GAP)
                if res:
                    sent += 1
        except Exception:
            pass
    await safe_edit(event, f"🚀 **𝐅ʟᴇᴇᴛ 𝐒ᴘʀᴀʏ 𝐒ᴇɴᴛ** → `{sent}/{len(FLEET_CLIENTS)}` 𝐀ᴄᴄᴏᴜɴᴛs")


@register_cmd("fadd", group_only=True)
async def cmd_fadd(event, _):
    if event.sender_id != OWNER_ID:
        return await safe_edit(event, "⛔ **𝐎ᴡɴᴇʀ 𝐎ɴʟʏ**")
    if not FLEET_META:
        return await safe_edit(event, "⚠️ **𝐊ᴏɪ 𝐁ᴏᴜɴᴅ 𝐀ᴄᴄᴏᴜɴᴛ 𝐍ᴀʜɪ 𝐇ᴀɪ**\n👉 Pehle `.addacc +91XXXXXXXXXX` se ID bind karein")

    chat = await event.get_chat()
    status = await safe_edit(event, "🔄 **𝐅ʟᴇᴇᴛ 𝐈𝐃s 𝐀ᴅᴅ 𝐊ᴀʀ 𝐑ᴀʜᴀ 𝐇ᴜ...**")

    added = already = failed = 0
    details = []

    for slot, meta in sorted(FLEET_META.items()):
        uid = int(meta.get("user_id") or 0)
        name = meta.get("name") or f"Slot #{slot}"
        if not uid:
            failed += 1
            if len(details) < 15:
                details.append(f"• Slot #{slot} ({name}) → ❌ No ID")
            continue
        try:
            entity = await bot.get_input_entity(uid)
            if isinstance(chat, types.Chat):
                await bot(functions.messages.AddChatUserRequest(
                    chat_id=chat.id,
                    user_id=entity,
                    fwd_limit=0
                ))
            else:
                await bot(functions.channels.InviteToChannelRequest(
                    channel=event.chat_id,
                    users=[entity]
                ))
            added += 1
            if len(details) < 15:
                details.append(f"• Slot #{slot} ({name}) → ➕ Added")
            await asyncio.sleep(2.5)
        except RPCError as e:
            err_low = str(e).lower()
            if any(k in err_low for k in ("already", "participant", "member")):
                already += 1
                if len(details) < 15:
                    details.append(f"• Slot #{slot} ({name}) → ✅ Already in GC")
            elif "privacy" in err_low:
                failed += 1
                if len(details) < 15:
                    details.append(f"• Slot #{slot} ({name}) → 🔒 Privacy Restricted")
            else:
                failed += 1
                if len(details) < 15:
                    details.append(f"• Slot #{slot} ({name}) → ❌ {str(e)[:35]}")
        except Exception as e:
            failed += 1
            if len(details) < 15:
                details.append(f"• Slot #{slot} ({name}) → ❌ {str(e)[:35]}")

    summary = (
        "📊 **𝐅ʟᴇᴇᴛ 𝐆𝐂 𝐈ɴᴠɪᴛᴇ 𝐑ᴇsᴜʟᴛ**\n"
        "━━━━━━━━━━━━━━━\n"
        f"➕ Added: `{added}` | ✅ Already: `{already}` | ❌ Failed: `{failed}`\n\n"
        + "\n".join(details)
    )
    try:
        if status:
            await status.edit(summary)
        else:
            await safe_edit(event, summary)
    except Exception:
        await safe_edit(event, summary)


@register_cmd("join")
async def cmd_join(event, arg):
    if event.sender_id != OWNER_ID:
        return await safe_edit(event, "⛔ **𝐎ᴡɴᴇʀ 𝐎ɴʟʏ**")

    link = (arg or "").strip()
    if not link:
        return await safe_edit(event, "❌ **𝐔sᴀɢᴇ:** `.join <gc_link_or_username>`")

    if not FLEET_CLIENTS:
        return await safe_edit(event, "⚠️ **𝐊ᴏɪ 𝐁ᴏᴜɴᴅ 𝐀ᴄᴄᴏᴜɴᴛ 𝐋ɪᴠᴇ 𝐍ᴀʜɪ 𝐇ᴀɪ**\n👉 Pehle `.addacc +91XXXXXXXXXX` se ID bind karein")

    await safe_edit(event, f"🔄 **𝐒ᴀʀɪ 𝐁ᴏᴜɴᴅ 𝐈𝐃s 𝐆𝐂 𝐉ᴏɪɴ 𝐊ᴀʀ 𝐑ᴀʜɪ 𝐇ᴀɪ...**\n🔗 `{link}`")

    joined = already = failed = 0
    lines = []

    invite_hash = None
    m_priv = re.search(r"(?:t\.me/|telegram\.me/|telegram\.dog/)(?:\+|joinchat/)([A-Za-z0-9_-]+)", link)
    if m_priv:
        invite_hash = m_priv.group(1)
    elif link.startswith("+"):
        invite_hash = link[1:].strip()

    for slot, sc in sorted(FLEET_CLIENTS.items()):
        meta = FLEET_META.get(slot, {})
        name = meta.get("name") or f"Slot #{slot}"
        if not sc or not sc.is_connected():
            failed += 1
            if len(lines) < 15:
                lines.append(f"• Slot #{slot} ({name}) → 🔴 Offline")
            continue
        try:
            if invite_hash:
                await sc(functions.messages.ImportChatInviteRequest(hash=invite_hash))
            else:
                target_gc = link.split("/")[-1].lstrip("@")
                entity = await sc.get_entity(target_gc)
                await sc(functions.channels.JoinChannelRequest(channel=entity))
            joined += 1
            if len(lines) < 15:
                lines.append(f"• Slot #{slot} ({name}) → ✅ Joined")
            await asyncio.sleep(2.5)
        except RPCError as e:
            err_l = str(e).lower()
            if "already" in err_l or "participant" in err_l:
                already += 1
                if len(lines) < 15:
                    lines.append(f"• Slot #{slot} ({name}) → ⚡ Already Joined")
            else:
                failed += 1
                if len(lines) < 15:
                    lines.append(f"• Slot #{slot} ({name}) → ❌ {str(e)[:35]}")
        except Exception as e:
            failed += 1
            if len(lines) < 15:
                lines.append(f"• Slot #{slot} ({name}) → ❌ {str(e)[:35]}")

    summary = (
        "🔗 **𝐅ʟᴇᴇᴛ 𝐆𝐂 𝐉ᴏɪɴ 𝐑ᴇsᴜʟᴛ**\n"
        "━━━━━━━━━━━━━━━\n"
        f"✅ Joined: `{joined}` | ⚡ Already: `{already}` | ❌ Failed: `{failed}`\n\n"
        + "\n".join(lines)
    )
    await safe_edit(event, summary)


@register_cmd("leave")
async def cmd_leave(event, arg):
    if event.sender_id != OWNER_ID:
        return await safe_edit(event, "⛔ **𝐎ᴡɴᴇʀ 𝐎ɴʟʏ**")

    if not FLEET_CLIENTS:
        return await safe_edit(event, "⚠️ **𝐊ᴏɪ 𝐁ᴏᴜɴᴅ 𝐀ᴄᴄᴏᴜɴᴛ 𝐋ɪᴠᴇ 𝐍ᴀʜɪ 𝐇ᴀɪ**\n👉 Pehle `.addacc +91XXXXXXXXXX` se ID bind karein")

    target_arg = (arg or "").strip()
    if not target_arg and not event.is_group:
        return await safe_edit(event, "❌ **𝐔sᴀɢᴇ:** Group me `.leave` likhein ya `.leave <gc_link_or_username_or_id>` dein")

    status = await safe_edit(event, "🔄 **𝐒ᴀʀɪ 𝐁ᴏᴜɴᴅ 𝐈𝐃s 𝐆𝐂 𝐋ᴇᴀᴠᴇ 𝐊ᴀʀ 𝐑ᴀʜɪ 𝐇ᴀɪ...**")

    left = skipped = failed = 0
    lines = []

    for slot, sc in sorted(FLEET_CLIENTS.items()):
        meta = FLEET_META.get(slot, {})
        name = meta.get("name") or f"Slot #{slot}"
        if not sc or not sc.is_connected():
            failed += 1
            if len(lines) < 15:
                lines.append(f"• Slot #{slot} ({name}) → 🔴 Offline")
            continue
        try:
            if target_arg:
                lookup = target_arg.split("/")[-1].lstrip("@")
                if lookup.lstrip("-").isdigit():
                    lookup = int(lookup)
                entity = await sc.get_entity(lookup)
            else:
                entity = await sc.get_input_entity(event.chat_id)

            if isinstance(entity, types.InputPeerChat) or isinstance(entity, types.Chat):
                chat_id_val = entity.chat_id if hasattr(entity, "chat_id") else entity.id
                me = await sc.get_me()
                await sc(functions.messages.DeleteChatUserRequest(chat_id=chat_id_val, user_id=me))
            else:
                await sc(functions.channels.LeaveChannelRequest(channel=entity))

            left += 1
            if len(lines) < 15:
                lines.append(f"• Slot #{slot} ({name}) → 🚪 Left")
            await asyncio.sleep(2.0)
        except RPCError as e:
            err_l = str(e).lower()
            if any(k in err_l for k in ("not participant", "user_not_participant", "channel_private", "chat_id_invalid")):
                skipped += 1
                if len(lines) < 15:
                    lines.append(f"• Slot #{slot} ({name}) → ⚠️ Not in GC")
            else:
                failed += 1
                if len(lines) < 15:
                    lines.append(f"• Slot #{slot} ({name}) → ❌ {str(e)[:35]}")
        except Exception as e:
            err_l = str(e).lower()
            if any(k in err_l for k in ("not participant", "could not find", "no user has")):
                skipped += 1
                if len(lines) < 15:
                    lines.append(f"• Slot #{slot} ({name}) → ⚠️ Not in GC")
            else:
                failed += 1
                if len(lines) < 15:
                    lines.append(f"• Slot #{slot} ({name}) → ❌ {str(e)[:35]}")

    summary = (
        "🚪 **𝐅ʟᴇᴇᴛ 𝐆𝐂 𝐋ᴇᴀᴠᴇ 𝐑ᴇsᴜʟᴛ**\n"
        "━━━━━━━━━━━━━━━\n"
        f"🚪 Left: `{left}` | ⚠️ Not in GC: `{skipped}` | ❌ Failed: `{failed}`\n\n"
        + "\n".join(lines)
    )
    try:
        if status:
            await status.edit(summary)
        else:
            await safe_edit(event, summary)
    except Exception:
        await safe_edit(event, summary)


# ────────────────────────────────────────────────
#                 MAIN EVENT HANDLER
# ────────────────────────────────────────────────
@bot.on(events.NewMessage)
async def main_handler(event):
    sender = event.sender_id
    chat = event.chat_id
    raw = (event.raw_text or "").strip()

    if sender and is_safe(sender):
        _purge_target_from_all_slides(int(sender))

    if sender and not is_admin(sender) and _contains_protected_name(raw):
        try:
            await event.delete()
            return
        except Exception:
            pass

    if chat and _is_shield_enabled(chat) and safe_users:
        try:
            if await _should_delete_for_safe_user(event, int(chat)):
                await event.delete()
                st = EXTERNAL_SAFE_SHIELD.get(int(chat))
                if st is not None:
                    st["deleted_count"] = int(st.get("deleted_count", 0)) + 1
                return
        except Exception:
            pass

    if (sender in global_muted or sender in muted_users) and not is_safe(sender):
        try:
            await event.delete()
        except Exception:
            pass
        return

    if chat in group_locks:
        try:
            if not is_admin(sender):
                await event.delete()
                return
        except Exception:
            pass

    if auto_react_emoji and sender and not event.out:
        try:
            peer = await bot.get_input_entity(chat)
            await bot(functions.messages.SendReactionRequest(
                peer=peer,
                msg_id=event.id,
                reaction=[types.ReactionEmoji(emoticon=auto_react_emoji)]
            ))
        except Exception:
            pass

    if not event.out and sender and chat and not is_safe(sender):
        await _run_auto_actions_for_client(bot, event, sender, int(chat), decrement_count=True)
        for _, sc in sorted(FLEET_CLIENTS.items()):
            if sc and sc.is_connected():
                await _run_auto_actions_for_client(sc, event, sender, int(chat), decrement_count=False)

    if not raw.startswith((".", "!", "/")):
        return

    if not is_admin(sender):
        return

    parts = raw[1:].split(maxsplit=1)
    if not parts:
        return

    cmd = parts[0].lower().strip()
    arg = parts[1].strip() if len(parts) > 1 else ""

    entry = commands.get(cmd)
    if not entry:
        return

    if entry["group_only"] and event.is_private:
        return await safe_edit(event, "❌ 𝐆ʀᴏᴜᴘ 𝐎ɴʟʏ 𝐂ᴍᴅ")

    if entry["needs_reply"] and not event.is_reply and not arg:
        return await safe_edit(event, f"⚠️ 𝐑ᴇᴘʟʏ 𝐓ᴏ 𝐀 𝐔sᴇʀ 𝐎ʀ 𝐆ɪᴠᴇ @username / ID\n👉 𝐔sᴀɢᴇ: `.{cmd}`")

    try:
        await entry["func"](event, arg)
    except FloodWaitError as fw:
        await asyncio.sleep(min(fw.seconds, 30))
        try:
            await safe_edit(event, f"⏳ 𝐅ʟᴏᴏᴅ 𝐖ᴀɪᴛ → `{fw.seconds}s`")
        except Exception:
            pass
    except Exception as e:
        try:
            await safe_edit(event, f"❌ 𝐂ᴍᴅ 𝐄ʀʀ → `{str(e)[:50]}`")
        except Exception:
            pass


# ────────────────────────────────────────────────
#                 STARTUP
# ────────────────────────────────────────────────
async def main():
    print("⚡ 𝐀ɴᴀɴᴅ Ꮶᴇɴɢ┊ꪜˣ 𝐔sᴇʀʙᴏᴛ 𝐒ᴛᴀʀᴛɪɴɢ...")
    await bot.start()
    me = await bot.get_me()
    if me and getattr(me, "id", None):
        safe_users.add(int(me.id))
    safe_users.add(int(OWNER_ID))
    save_safe_users()
    await boot_all_fleet_accounts()
    print(f"🔥 𝐎ɴʟɪɴᴇ! 𝐌ᴀɪɴ 𝐈𝐃 → {me.first_name if me else 'Bot'} | 𝐋ɪᴠᴇ 𝐀ᴄᴄᴏᴜɴᴛs → {len(_all_live_clients())}")
    await bot.run_until_disconnected()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 𝐒ᴛᴏᴘᴘᴇᴅ 𝐁ʏ 𝐔sᴇʀ")

