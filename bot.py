import hmac
import hashlib
import re
import httpx
import requests
import string
import random
import json
import time
import os
import sys
import uuid
import threading
import unicodedata
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Optional, List, Any, Tuple
from urllib.parse import quote

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import urllib3
import socket

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

# ==================== CONFIG ====================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_DIR = os.path.join(CURRENT_DIR, "ACCOUNT")
ACCOUNTS_FILE = os.path.join(ACCOUNTS_DIR, "anamul_account.json")
ACCOUNTS_TXT = os.path.join(ACCOUNTS_DIR, "anamul_account.txt")


# ==================== COLORS ====================
class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

class Config:
    ACCOUNTS_FILE = ACCOUNTS_FILE
    ACCOUNTS_TXT = ACCOUNTS_TXT
    API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    API_SECRET_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

    AES_KEY = b"4>!?DMF*4U+:T$.4"
    AES_IV = b"tru1*eN!tIC.b}j~"

    CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    APP_ID = 100067
    RELEASE_VER = "OB56"
    GAME_VERSION = "1.135.3"
    GAME_VERSION_CODE = "2019121489"
    GA_SV = "1794926872"
    UNITY_VERSION = "2018.4.12f1"

    URL_GUEST_REGISTER = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    URL_TOKEN_GRANT = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    URL_MAJOR_LOGIN = "https://loginbp.ppmainecoonghj.com/MajorLogin"
    URL_MAJOR_REGISTER = "https://loginbp.ppmainecoonghj.com/MajorRegister"
    URL_NEWBIE_CHOICE = "https://loginbp.ppmainecoonghj.com/ChooseNewbieChoice"
    URL_GETLOGIN_IND = "https://clientbp.freefireind.in/GetLoginData"

    REGION_LANG = {
        "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
        "ME": "ar", "CIS": "ru", "TH": "th", "EU": "en", "US": "en",
        "SAC": "es", "LK": "en", "VN": "vi", "BR": "pt", "NA": "en"
    }

    BRAND = "ANAMUL"
    PASSWORD_PREFIX = "ANAMUL"
    NICK_PREFIX = "ANAMUL"


REGION_LIST = ["BD", "IND", "PK", "SG", "ID", "ME", "TH", "EU", "US", "SAC", "LK", "VN", "BR", "NA", "CIS"]

REGIONAL_IPS = {
    "BD": ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"],
    "IND": ["103.212.144.10", "49.36.128.45", "106.51.72.18", "117.211.89.20"],
    "ME": ["178.130.120.15", "82.167.12.33", "212.100.220.14"],
    "SG": ["103.252.112.5", "118.189.15.22", "165.225.112.44"],
    "ID": ["103.10.66.12", "180.252.88.19", "114.124.200.55"],
    "PK": ["110.37.224.15", "182.185.120.25"],
}

DEVICES = [
    ("samsung SM-E135F", "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)", "Mali-G52",
     "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8"),
]

USER_AGENTS = [
    "GarenaMSDK/4.0.44(samsung SM-E135F;Android 14;bn;BD;app 1.135.3 2019121489;)",
    "GarenaMSDK/4.0.44(Samsung SM-E135F;Android 14;en;BD;app 1.135.3 2019121489;)",
]

FIELD_22 = bytes.fromhex(
    "474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363db9e9aacf5e31b69bba429f196af2a8d"
    "07fc613241718f7b614109fa3ad737f74ed07d8102719606abe4a08b9535b4edebc820f32a71b5ec6c13691b95ff26dc"
    "3fc04c7b56961743ba398580cc82fe653005f417a05814f4d9a724a4b0c88954c141c765de7ee4833cf72db56cb65b04"
    "1440fbc85cb901eb6a8c391989645e18233d40eb488411d71cda9af027b9746d05a8d4eafa737db9dd4a876eee8ccb5a"
    "7d76ae9ac3c786a2e601bc0ebd50696a34b3b0e0e6ba74b4608cd73b3a513acda9eddc05d23dad74b4840d99e1c7abb7"
    "d880c1519806124ba63aeda42a5658e45b7311d5a7d0e1d1e17c95bb83c9f23c6d5ffa32ef2aa1314084727fff95704f"
    "5194e2f79cd02c5dd5407a31fade65f53246d7f1f2672ebad8ecbd5cef2f55358f20307b80642f2b694bb34bb51a3eeb"
    "f615f9e0dc8157f15adea4fb1187daeaf11141c5f4299bdfebf5da802ffcaa2d2c1dcda0ecba2af2fb95a03a93a60189"
    "508f1d55a3e8759fc12f1589a40be776f941250127a3a4c50cfb3c5272201181c615a479ff73b269f4d0ad427ec9579fe"
    "c714ce46821db1285f3aa6c4ac08c18d209dd1db665c497f24926fb63ffc299236bc12b8b0a8eec7b02fa1bd2a0d163b"
    "52520706a96aeda5b715144ad6f43760ac1b8e64d5513c4eb0a7beb8f1fc45acc92a8f7cee77fee3e3411a94fb81921a"
    "b347a61284d2031899677a0efe11a4fa40a46e53ff3d9e1e333de215eeaab16d8f16885c45f1a11cf28d4fe3d08f58d3"
    "4a0a326bb9bc4374fc5ebf3f8df781630b04d106791397c26a37f891aeb1722b72c3c21789f0753d63d508b2705d62a4b"
    "5671aefae8e902c041dea04bdbf71523a85bbbb3798e162133017d4751665cd1f6f3959dd5d48d7873541b8c0ade5731"
    "e94b8177f6b089"
)

KEYSTREAM = bytes([0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
                   0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30])

_VERSION_CONFIG_CACHE: Dict[str, Tuple[str, str, str, str, str]] = {}
_VERCFG_SIGN_CACHE: Dict[str, str] = {"IND": "1.763c4ba554933976", "BD": "1.d730388340c30660", "SG": "1.f03abb0051baf3c6"}
DEFAULT_VERCFG_SIGN = "1.d730388340c30660"
_HTTP_REL_OVERRIDE: Dict[str, str] = {}

_FIELD_102_BYTES = bytes.fromhex("4a521717585a5f0848530e170e58110d173a5d0508545c730914076a1507525b436b5a0162")
DEVICES_FILE = os.path.join(CURRENT_DIR, "devices.json")
_FILE_LOCK = threading.Lock()

# For FAST parallel generation - no global cooldown blocking
_REG_LOCK = threading.Lock()
_LAST_REG_AT = 0.0
_REG_MIN_GAP = 0.0  # no throttling - go parallel
_REG_COOLDOWN_UNTIL = 0.0

# ==================== PRINT LOCK ====================
_PRINT_LOCK = threading.Lock()


def safe_print(*args, **kwargs):
    with _PRINT_LOCK:
        print(*args, **kwargs)


# ==================== WIDTH HELPERS (for perfect alignment) ====================
def _char_width(ch: str) -> int:
    """Display width of a single char (handles emoji, symbols, CJK)."""
    if not ch:
        return 0
    # emoji / variation selectors / zero-width
    code = ord(ch)
    if code == 0xFE0F or code == 0xFE0E or code == 0x200D:
        return 0
    if 0x1F300 <= code <= 0x1FAFF:
        return 2
    if code >= 0x1100 and unicodedata.east_asian_width(ch) in ("W", "F"):
        return 2
    if unicodedata.combining(ch):
        return 0
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return 2
    return 1


def disp_width(s: str) -> int:
    """Total display width of a string."""
    return sum(_char_width(c) for c in s)


def pad_to(s: str, width: int) -> str:
    """Pad right so visible width == `width` (never truncate)."""
    w = disp_width(s)
    if w >= width:
        return s
    return s + " " * (width - w)


def _rel_candidates(release_v: str, host: str = "default") -> List[str]:
    rv = str(release_v or "OB56").strip() or "OB56"
    if rv == "OB55":
        rv = "OB56"
    return [rv]


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def encode_varint(n: int) -> bytes:
    if n < 0:
        return b""
    res = bytearray()
    while True:
        towrite = n & 0x7F
        n >>= 7
        if n:
            res.append(towrite | 0x80)
        else:
            res.append(towrite)
            break
    return bytes(res)


def decode_varint(data: bytes, offset: int) -> Tuple[Optional[int], int]:
    result = 0
    shift = 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, offset
        shift += 7
        if shift > 64:
            return None, offset
    return None, offset


def decode_protobuf_dict(data: bytes) -> dict:
    result: Dict[str, Any] = {}
    offset = 0
    while offset < len(data):
        tag, offset = decode_varint(data, offset)
        if tag is None:
            break
        wire_type = tag & 0x07
        field_num = str(tag >> 3)
        if wire_type == 0:
            val, offset = decode_varint(data, offset)
            result[field_num] = {"type": "int", "data": val}
        elif wire_type == 2:
            length, offset = decode_varint(data, offset)
            if length is None or offset + length > len(data):
                break
            val_bytes = data[offset:offset + length]
            offset += length
            try:
                result[field_num] = {"type": "str", "data": val_bytes.decode("utf-8")}
            except Exception:
                result[field_num] = {"type": "bytes", "data": val_bytes}
        elif wire_type == 1:
            if offset + 8 > len(data):
                break
            offset += 8
        elif wire_type == 5:
            if offset + 4 > len(data):
                break
            offset += 4
        else:
            break
    return result


def create_proto(fields: Dict[Any, Any]) -> bytes:
    buf = bytearray()
    for fn in sorted(int(k) for k in fields.keys()):
        value = fields[fn] if fn in fields else fields.get(str(fn))
        if value is None:
            continue
        if isinstance(value, bool):
            buf.extend(encode_varint((fn << 3) | 0))
            buf.extend(encode_varint(int(value)))
        elif isinstance(value, int):
            buf.extend(encode_varint((fn << 3) | 0))
            buf.extend(encode_varint(value))
        elif isinstance(value, str):
            enc = value.encode("utf-8")
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(enc)))
            buf.extend(enc)
        elif isinstance(value, (bytes, bytearray)):
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(value)))
            buf.extend(value)
        elif isinstance(value, dict):
            sub = create_proto(value)
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(sub)))
            buf.extend(sub)
    return bytes(buf)


def _ensure_account_dir():
    try:
        os.makedirs(ACCOUNTS_DIR, exist_ok=True)
    except Exception:
        pass


# ==================== NAME GENERATION ====================
SUPER_DIGITS = "⁰¹²³⁴⁵⁶⁷⁸⁹"

SINGLE_SYMBOLS = [
    '☆', '★', '✧', '✦', '✩', '✪', '✫', '✬', '✭', '✮', '✯', '✰',
    '♡', '♥', '❤', '❥', '❦', '❧', 'ゝ', '々', '〆', '⁂', '※', '⁑',
    '†', '‡', '•', '‣', '❀', '❁', '❃', '❄', '❅', '❆', '❇', '❈', '❉', '❊', '❋',
    '→', '←', '↑', '↓', '↔', '↕', '➔', '➙', '➛', '➜', '➝', '➞', '➟', '➠', '➡',
    '〽', '〰', '〜', '～', '≈', '∞', '♪', '♫', '♬', '♩'
]


def _to_super_digits(s: str) -> str:
    out = []
    for ch in s:
        if ch.isdigit():
            out.append(SUPER_DIGITS[int(ch)])
        else:
            out.append(ch)
    return "".join(out)


def _symbol_chunk(count: int) -> str:
    if count <= 0:
        return ""
    return "".join(random.choices(SINGLE_SYMBOLS, k=count))


def generate_anamul_name(prefix: str = "ANAMUL") -> str:
    base = (prefix or "ANAMUL").strip().rstrip("_")
    mode = random.randint(1, 4)
    if mode == 1:
        return f"{base}{_symbol_chunk(random.randint(1, 5))}"
    elif mode == 2:
        sym = _symbol_chunk(random.randint(1, 3))
        sup = _to_super_digits("".join(random.choices(string.digits, k=random.randint(2, 5))))
        return f"{base}{sym}{sup}"
    elif mode == 3:
        sup = _to_super_digits("".join(random.choices(string.digits, k=random.randint(2, 5))))
        sym = _symbol_chunk(random.randint(1, 3))
        return f"{base}{sup}{sym}"
    else:
        s1 = _symbol_chunk(random.randint(1, 2))
        sup = _to_super_digits("".join(random.choices(string.digits, k=random.randint(1, 4))))
        s2 = _symbol_chunk(random.randint(1, 2))
        return f"{base}{s1}{sup}{s2}"


def generate_password() -> str:
    return hashlib.sha256((str(uuid.uuid4()) + str(time.time()) + str(random.random())).encode()).hexdigest().upper()


def fetch_version_config(region: str = "BD", session: Optional[requests.Session] = None) -> Tuple[str, str, str, str, str]:
    reg = region.upper()
    if reg in _VERSION_CONFIG_CACHE:
        return _VERSION_CONFIG_CACHE[reg]

    app_version = "1.135.1"
    s = session or requests.Session()
    _ps_pkg = "com.garena.game.ffi" if reg == "IND" else "com.dts.freefireth"
    try:
        ps = s.get(f"https://play.google.com/store/apps/details?id={_ps_pkg}&hl=en&gl=US",
                   headers={"User-Agent": "Mozilla/5.0"}, timeout=3, verify=False)
        if ps.status_code == 200:
            matches = re.findall(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', ps.text)
            if matches:
                best = max(matches, key=lambda v: tuple(int(x) for x in v.split(".")))
                if tuple(int(x) for x in best.split(".")) >= (1, 135, 1):
                    app_version = best
    except Exception:
        pass
    lang = Config.REGION_LANG.get(reg, "en")
    url = (
        f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
        f"&lang={lang}&device=android&channel=android&appstore=googleplay"
        f"&region={reg}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
    )
    res = ("OB56", "1.135.3", "https://loginbp.ppmainecoonghj.com/", "https://ffmconnect.ppmainecoonghj.com", app_version)
    try:
        r = s.get(url, timeout=5, verify=False)
        if r.status_code == 200:
            j = r.json()
            server_url = j.get("server_url") or "https://loginbp.ppmainecoonghj.com/"
            remote_version = j.get("remote_version") or "1.135.3"
            latest_release = j.get("latest_release_version") or "OB56"
            gops = [u.strip() for u in j.get("gop_url", "").split(";") if u.strip()]
            gop_1 = gops[0] if gops else "https://ffmconnect.ppmainecoonghj.com"
            if j.get("vercfg_sign") and reg not in _VERCFG_SIGN_CACHE:
                _VERCFG_SIGN_CACHE[reg] = str(j["vercfg_sign"])
            res = (latest_release, remote_version, server_url, gop_1, app_version)
    except Exception:
        pass

    _VERSION_CONFIG_CACHE[reg] = res
    return res


_REAL_CLIENT_PROFILE = {
    8:  "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
    9:  "Handheld",
    10: "airtel",
    12: 1672,
    13: 750,
    14: "338",
    15: "ARMv7 VFPv3 NEON | 2002 | 8",
    16: 3702,
    17: "Mali-G52",
    18: "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8",
    24: "Handheld",
    25: "samsung SM-E135F",
    41: "airtel",
    57: "7428b253defc164018c604a1ebbfebdf",
    60: 52037,
    61: 5355,
    62: 3723,
    63: 3,
    64: 5483,
    65: 52037,
    66: 5483,
    67: 52037,
    74: "/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/lib/arm64",
    77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/base.apk",
    94: "KqsHT3Yeqo3RLRl8efNiL3aL/1SHwlSrtK0DwNAqdkNBQz70TeVy+icaIwuR3UK4b65Uf3IG5xBFEv0uu+jQZI+rOYCmNCsXjJT4QcZaYgoaaUGG",
    96: '{"cur_rate":null,"support_etc2":false}',
    104: 53792,
    105: 1,
    106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
    107: DEFAULT_VERCFG_SIGN,
    108: FIELD_22,
}


def build_login_and_data_payloads(
    access_token: str, open_id: str, platform: Any, game_version: str,
    lang_code: str = "en", region: str = "BD", client_ip: Optional[str] = None,
    device_id: Optional[str] = None, device_profile: Optional[Dict[str, Any]] = None,
    client_version_code: Optional[str] = None,
) -> Tuple[bytes, bytes]:
    device_id = device_id or f"Google|{uuid.uuid4()}"
    plat_str = str(platform)
    plat_int = int(platform) if str(platform).isdigit() else 4
    now_str_val = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    reg_upper = region.upper()
    if not client_ip or client_ip == "direct":
        ip_pool = REGIONAL_IPS.get(reg_upper, REGIONAL_IPS["BD"])
        client_ip = random.choice(ip_pool)

    major_login = dict(_REAL_CLIENT_PROFILE)
    major_login[107] = _VERCFG_SIGN_CACHE.get(reg_upper, DEFAULT_VERCFG_SIGN)
    major_login.update({
        3:   now_str_val,
        4:   "free fire",
        5:   1 if plat_str in ("1", "4") else plat_int,
        7:   Config.GAME_VERSION,
        11:  "CarrierDataNetwork",
        19:  device_id,
        20:  client_ip,
        21:  lang_code,
        22:  str(open_id),
        23:  plat_str,
        26:  reg_upper,
        29:  str(access_token),
        30:  1,
        42:  "Cellular",
        73:  1,
        76:  1,
        78:  3,
        79:  2,
        81:  "64",
        83:  str(client_version_code or Config.GAME_VERSION_CODE),
        85:  3,
        86:  "OpenGLES2",
        87:  8191,
        88:  plat_int,
        92:  random.randint(8000, 18000),
        93:  "android",
        95:  111107,
        97:  1,
        98:  1,
        99:  plat_str,
        100: plat_str,
        102: _FIELD_102_BYTES,
        108: FIELD_22,
    })
    if reg_upper == "IND":
        major_login[57] = "dd9d4c174e0472d34b7fd34bd5924bc9"
        major_login[73] = 3
        major_login[74] = "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64"
        major_login[76] = 3
        major_login[77] = "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk"
        major_login[90] = "Mumbai"
        major_login[91] = "A"
        major_login[106] = "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87"

    get_login_data = dict(major_login)
    get_login_data[99] = "0"
    get_login_data[103] = 1

    cipher1 = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    enc_ml = cipher1.encrypt(pad(create_proto(major_login), AES.block_size))

    cipher2 = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    enc_ld = cipher2.encrypt(pad(create_proto(get_login_data), AES.block_size))

    return enc_ml, enc_ld


class GarenaClient:
    def __init__(self, session: Optional[requests.Session] = None):
        self.session = session or requests.Session()
        self.last_error = ""

    @staticmethod
    def _unity_headers(host_hdr: str, rver: str, auth_token: str = "") -> Dict[str, str]:
        hdrs = {
            "Host": host_hdr,
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": rver,
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        if auth_token:
            hdrs["Authorization"] = f"Bearer {auth_token}"
        return hdrs

    def register_account(self, password: str, gop_url: str, app_version: str, retries: int = 3, status_cb=None) -> Optional[int]:
        """No global throttle — pure parallel. Retry fast on 429."""
        url = Config.URL_GUEST_REGISTER
        body = {"app_id": Config.APP_ID, "client_type": 2, "password": password, "source": 2}
        data_str = json.dumps(body, separators=(",", ":"))
        sig = hmac.new(Config.API_SECRET_KEY.encode(), data_str.encode(), hashlib.sha256).hexdigest()

        for att in range(retries):
            headers = {
                "Host": "100067.connect.garena.com",
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": random.choice(USER_AGENTS),
                "Authorization": f"Signature {sig}",
            }
            try:
                resp = self.session.post(url, headers=headers, data=data_str, verify=False, timeout=10)
                if resp.status_code == 200:
                    rj = resp.json()
                    uid = rj.get("data", {}).get("uid") or rj.get("uid")
                    if uid:
                        self.last_error = ""
                        return int(uid)
                    self.last_error = f"guest:register missing uid"
                elif resp.status_code == 429 or "too_many_requests" in resp.text:
                    time.sleep(random.uniform(0.4, 1.2))
                    continue
                else:
                    self.last_error = f"guest:register HTTP {resp.status_code}"
            except Exception as e:
                self.last_error = f"guest:register err: {e}"
            time.sleep(0.15 * (att + 1))
        return None

    def grant_token(self, uid: int, password: str, gop_url: str, app_version: str, retries: int = 3) -> Optional[Dict[str, Any]]:
        url = Config.URL_TOKEN_GRANT
        body = {"uid": uid, "password": password, "client_id": Config.APP_ID,
                "client_secret": Config.CLIENT_SECRET, "client_type": 2, "response_type": "token"}
        for att in range(retries):
            headers = {
                "Host": "100067.connect.garena.com",
                "Accept": "application/json", "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive", "Content-Type": "application/json; charset=utf-8",
                "User-Agent": random.choice(USER_AGENTS),
            }
            try:
                resp = self.session.post(url, headers=headers, json=body, verify=False, timeout=10)
                if resp.status_code == 200:
                    rj = resp.json()
                    data = rj.get("data", {})
                    if "open_id" in data and "access_token" in data:
                        return data
                    self.last_error = "token:grant bad body"
                elif resp.status_code == 429:
                    time.sleep(random.uniform(0.3, 0.8)); continue
                else:
                    self.last_error = f"token:grant HTTP {resp.status_code}"
            except Exception as e:
                self.last_error = f"token:grant err: {e}"
            time.sleep(0.15 * (att + 1))
        return None

    def major_register(self, release_v: str, access_token: str, open_id: str, name: str,
                       game_version: str, login_url: str, lang: str = "en", prefix: str = "ANAMUL") -> Optional[str]:
        base = login_url.rstrip("/")
        url = f"{base}/MajorRegister"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or "loginbp.ppmainecoonghj.com"
        field14 = bytes(ord(c) ^ KEYSTREAM[i % 32] for i, c in enumerate(open_id))
        tag = (prefix or "ANAMUL").strip().rstrip("_")
        candidates = [name, f"{tag}{''.join(random.choices(string.ascii_uppercase + string.digits, k=5))}",
                      f"FF_{''.join(random.choices(string.ascii_uppercase + string.digits, k=5))}"]
        for cand in candidates:
            fields = {1: cand, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 13: 1,
                      14: field14, 15: lang, 16: 2, 20: game_version, 21: 1, 22: FIELD_22}
            proto = create_proto(fields)
            cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
            payload = cipher.encrypt(pad(proto, AES.block_size))
            dirty_name = False
            for rver in _rel_candidates(release_v, host_hdr):
                hdrs = self._unity_headers(host_hdr, rver)
                for _ in range(2):
                    try:
                        with httpx.Client(verify=False, follow_redirects=True) as hx:
                            resp = hx.post(url, headers=hdrs, content=payload, timeout=10.0)
                        if resp.status_code == 200:
                            _HTTP_REL_OVERRIDE[host_hdr] = rver
                            return cand
                        body_low = resp.text.lower()
                        self.last_error = f"MajorRegister HTTP {resp.status_code}"
                        if "dirty" in body_low or "exist" in body_low or "invalid" in body_low:
                            dirty_name = True; break
                        if resp.status_code in (401, 500): break
                    except Exception as e:
                        self.last_error = f"MajorRegister err: {e}"
                    time.sleep(0.1)
                if dirty_name: break
        return None

    def major_login(self, payload: bytes, login_url: str, release_version: str, retries: int = 3) -> Optional[Dict[str, Any]]:
        base = login_url.rstrip("/")
        url = f"{base}/MajorLogin"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or "loginbp.ppmainecoonghj.com"
        for _ in range(retries):
            for rver in _rel_candidates(release_version, host_hdr):
                hdrs = self._unity_headers(host_hdr, rver)
                try:
                    with httpx.Client(verify=False, follow_redirects=True) as hx:
                        resp = hx.post(url, headers=hdrs, content=payload, timeout=8.0)
                    if resp.status_code in (401, 500):
                        self.last_error = f"MajorLogin HTTP {resp.status_code}"
                        continue
                    if resp.status_code != 200 or len(resp.content) < 40:
                        self.last_error = f"MajorLogin HTTP {resp.status_code}"
                        break
                    if b"Protection Bypass" in resp.content or b"account banned" in resp.content.lower():
                        return None
                    best = None; best_score = -1; best_off = 0
                    for offset in [0, 64, 48, 32, 80, 16, 128, 8, 96, 60, 56, 40, 24, 20, 12, 4]:
                        if offset >= len(resp.content): continue
                        cb = resp.content[offset:]
                        cand = decode_protobuf_dict(cb)
                        if not cand: continue
                        keys = set(cand.keys())
                        has_jwt = ("8" in keys) or (8 in keys)
                        has_url = ("10" in keys) or (10 in keys)
                        score = len(cand) + (100 if has_jwt else 0) + (50 if has_url else 0)
                        if score > best_score:
                            best = cand; best_score = score; best_off = offset
                        if has_jwt and has_url: break
                    if best and (("8" in best) or (8 in best)):
                        _HTTP_REL_OVERRIDE[host_hdr] = rver
                        best["__RAW_HEX__"] = resp.content.hex()
                        best["__OFFSET__"] = best_off
                        return best
                except Exception:
                    time.sleep(0.05)
        return None

    def choose_region(self, region: str, jwt_token: str, login_url: str, release_version: str) -> bool:
        base = login_url.rstrip("/")
        url = f"{base}/ChooseRegion"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or "loginbp.ppmainecoonghj.com"
        proto = create_proto({1: region.upper()})
        cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
        payload = cipher.encrypt(pad(proto, AES.block_size))
        for rver in _rel_candidates(release_version, host_hdr):
            hdrs = self._unity_headers(host_hdr, rver, jwt_token)
            try:
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    r = hx.post(url, headers=hdrs, content=payload, timeout=6.0)
                if r.status_code == 200:
                    _HTTP_REL_OVERRIDE[host_hdr] = rver; return True
                if r.status_code not in (401, 500): return False
            except Exception:
                return False
        return False

    def choose_newbie_choice(self, access_token: str, jwt_token: str, login_url: str, release_version: str) -> bool:
        auth_token = jwt_token or access_token
        proto = create_proto({1: 1, 2: 1, 3: 1})
        cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
        payload = cipher.encrypt(pad(proto, AES.block_size))
        base = login_url.rstrip("/")
        url = f"{base}/ChooseNewbieChoice"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or "loginbp.ppmainecoonghj.com"
        for rver in _rel_candidates(release_version, host_hdr):
            hdrs = self._unity_headers(host_hdr, rver, auth_token)
            try:
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    r = hx.post(url, headers=hdrs, content=payload, timeout=6.0)
                if r.status_code == 200:
                    _HTTP_REL_OVERRIDE[host_hdr] = rver; return True
                if r.status_code not in (401, 500): return False
            except Exception:
                return False
        return False

    def get_login_data(self, payload: bytes, jwt_token: str, server_url: str, release_version: str) -> Optional[Dict[str, Any]]:
        base = server_url.rstrip("/")
        url = f"{base}/GetLoginData"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        for rver in _rel_candidates(release_version, host_hdr):
            hdrs = self._unity_headers(host_hdr, rver, jwt_token)
            try:
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    resp = hx.post(url, headers=hdrs, content=payload, timeout=10.0)
                if resp.status_code in (401, 500): continue
                if resp.status_code != 200 or len(resp.content) < 20: return None
                for off in [0, 64, 48, 32, 16, 8, 4]:
                    if off >= len(resp.content): continue
                    cand = decode_protobuf_dict(resp.content[off:])
                    if cand and any((k in cand or int(k) in cand) for k in ("6", "7", "14", "4", "1")):
                        _HTTP_REL_OVERRIDE[host_hdr] = rver
                        return cand
                return None
            except Exception:
                return None
        return None


# ==================== SAVE RECORDS (Vercel-safe) ====================
def _save_account_record(data: Dict[str, Any], output_filename: Optional[str] = None) -> None:
    """Save account JSON. Silently skips on read-only filesystem (Vercel serverless)."""
    try:
        _ensure_account_dir()
        filename = output_filename or Config.ACCOUNTS_FILE
        with _FILE_LOCK:
            existing = []
            if os.path.exists(filename):
                try:
                    with open(filename, "r", encoding="utf-8") as f:
                        content = json.load(f)
                        if isinstance(content, list):
                            existing = content
                except Exception:
                    existing = []
            for acc in existing:
                if str(acc.get("uid")) == str(data.get("uid")):
                    return
            existing.append(data)
            try:
                tmp = filename + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(existing, f, indent=2, ensure_ascii=False)
                os.replace(tmp, filename)
            except Exception:
                pass
    except Exception:
        # Vercel / serverless — read-only FS. Silently skip.
        pass


def _save_account_txt(uid: str, password: str) -> None:
    """Save uid:password line. Silently skips on read-only filesystem (Vercel serverless)."""
    try:
        _ensure_account_dir()
        line = f"{uid}:{password}"
        with _FILE_LOCK:
            try:
                exists = False
                if os.path.exists(Config.ACCOUNTS_TXT):
                    with open(Config.ACCOUNTS_TXT, "r", encoding="utf-8") as f:
                        for l in f:
                            if l.strip().split(":")[0] == str(uid):
                                exists = True
                                break
                if not exists:
                    with open(Config.ACCOUNTS_TXT, "a", encoding="utf-8") as f:
                        f.write(line + "\n")
            except Exception:
                pass
    except Exception:
        # Vercel / serverless — read-only FS. Silently skip.
        pass


# ==================== ACCOUNT GENERATOR ====================
class AccountGenerator:
    @classmethod
    def create_one(
        cls, region: str = "BD", prefix: str = "ANAMUL",
        session: Optional[requests.Session] = None,
        custom_password: Optional[str] = None,
        output_filename: Optional[str] = None,
        active_mode: bool = True, callback=None,
    ) -> Optional[Dict[str, Any]]:
        api = GarenaClient(session)

        def _gd(rj, k):
            if not rj: return None
            v = rj.get(str(k))
            if isinstance(v, dict) and "data" in v: return v["data"]
            if k in rj and not isinstance(rj[k], dict): return rj[k]
            if isinstance(v, dict): return v.get("data")
            return None

        release_v, game_version, login_url, gop_url, app_version = fetch_version_config(region, api.session)
        lang = Config.REGION_LANG.get(region.upper(), "en")

        for _attempt in range(2):
            try:
                password = custom_password or generate_password()

                uid = api.register_account(password, gop_url, app_version)
                if not uid:
                    continue

                tok = api.grant_token(uid, password, gop_url, app_version)
                if not tok:
                    continue

                open_id = tok["open_id"]; access_token = tok["access_token"]
                platform = tok.get("platform", 4)
                client_ip = random.choice(REGIONAL_IPS.get(region.upper(), REGIONAL_IPS["BD"]))
                device_id = f"Google|{uuid.uuid4()}"
                dev_tuple = random.choice(DEVICES)
                dev_prof = {"model": dev_tuple[0], "system_software": dev_tuple[1],
                            "gpu_renderer": dev_tuple[2], "gpu_version": dev_tuple[3]}

                nick = generate_anamul_name(prefix)
                mreg_nick = api.major_register(release_v, access_token, open_id, nick,
                                                Config.GAME_VERSION, login_url, lang, prefix=prefix)
                if not mreg_nick:
                    continue
                nick = mreg_nick

                eff_rel = release_v or "OB56"
                eff_gv = Config.GAME_VERSION
                eff_cvc = Config.GAME_VERSION_CODE

                major_payload, login_payload = build_login_and_data_payloads(
                    access_token, open_id, platform, eff_gv, lang, region, client_ip,
                    device_id=device_id, device_profile=dev_prof, client_version_code=eff_cvc)

                res_json = None
                for _la in range(3):
                    mp, lp = build_login_and_data_payloads(
                        access_token, open_id, platform, eff_gv, lang, region, client_ip,
                        device_id=device_id, device_profile=dev_prof, client_version_code=eff_cvc)
                    res_json = api.major_login(mp, login_url, eff_rel)
                    if res_json and (("8" in res_json) or (8 in res_json)):
                        major_payload = mp; login_payload = lp; break
                    time.sleep(0.01)

                if not res_json:
                    continue

                jwt_token = _gd(res_json, 8)
                server_url_raw = _gd(res_json, 10)
                account_id = _gd(res_json, 1)
                if not jwt_token: continue

                if not server_url_raw:
                    api.choose_region(region, jwt_token, login_url, eff_rel)
                    for _la2 in range(3):
                        mp2, lp2 = build_login_and_data_payloads(
                            access_token, open_id, platform, eff_gv, lang, region, client_ip,
                            device_id=device_id, device_profile=dev_prof, client_version_code=eff_cvc)
                        res_json2 = api.major_login(mp2, login_url, eff_rel)
                        if res_json2 and (("10" in res_json2) or (10 in res_json2)):
                            res_json = res_json2; login_payload = lp2; break
                        time.sleep(0.01)
                    jwt_token = _gd(res_json, 8) or jwt_token
                    server_url_raw = _gd(res_json, 10)
                    account_id = _gd(res_json, 1) or account_id

                if not server_url_raw: continue
                if region.upper() == "IND" and ("client.ind.freefiremobile.com" in str(server_url_raw)
                                                 or "ppmainecoonghj.com" in str(server_url_raw)):
                    server_url_raw = "https://clientbp.freefireind.in"

                if active_mode:
                    try:
                        api.get_login_data(login_payload, jwt_token, server_url_raw, eff_rel)
                    except Exception:
                        pass
                    try:
                        api.choose_newbie_choice(access_token, jwt_token, login_url, eff_rel)
                    except Exception:
                        pass
                    status_val = "ACTIVE"
                else:
                    status_val = "NON-ACTIVE"

                record = {
                    "uid": str(uid),
                    "password": password,
                    "account_id": str(account_id or ""),
                    "Account_name": nick,
                    "created": now_str(),
                    "region": region.upper(),
                    "access_token": access_token,
                    "status": status_val,
                    "jwt_token": jwt_token,
                }
                _save_account_record(record, output_filename)
                _save_account_txt(str(uid), password)
                return record
            except Exception:
                time.sleep(0.05)
        return None

    @classmethod
    def generate_batch(cls, count: int = 4, region: str = "BD", prefix: str = "ANAMUL",
                       active_mode: bool = True, callback=None, account_callback=None,
                       max_workers: int = 50) -> List[Dict[str, Any]]:
        """
        PARALLEL fast generation (default 50 workers).
        account_callback(acc_dict, done, target): called on each SUCCESS.
        No failure messages.
        """
        results: List[Dict[str, Any]] = []
        cb_lock = threading.Lock()
        done_counter = {"done": 0}

        def _worker(idx: int) -> Optional[Dict[str, Any]]:
            acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode)
            if not acc:
                # silent retry
                acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode)
            if acc:
                with cb_lock:
                    done_counter["done"] += 1
                    done_now = done_counter["done"]
                if account_callback:
                    try:
                        account_callback(acc, done_now, count)
                    except Exception:
                        pass
                return acc
            return None

        workers = min(max(1, count), max_workers)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(_worker, idx) for idx in range(1, count + 1)]
            for fut in as_completed(futures):
                try:
                    acc = fut.result()
                    if acc: results.append(acc)
                except Exception:
                    pass

        return results


# ==================== UI HELPERS ====================
LINE_W = 37  # inner width (between the two │ chars)


def _box_line(inner: str, border: str) -> str:
    """Build a box line with perfect visible-width padding."""
    inner_w = disp_width(inner)
    pad = max(0, LINE_W - inner_w)
    return f"{border}│{C.RESET} {inner}{' ' * pad} {border}│{C.RESET}"


def print_region_menu():
    border = f"{C.BRIGHT_CYAN}{C.BOLD}"
    safe_print(f"{border}╭{'─' * LINE_W}╮{C.RESET}")
    safe_print(f"{border}│{C.RESET} " + pad_to(f"{C.BRIGHT_WHITE}{C.BOLD}  STEP 02 : Region Select (Number){C.RESET}", LINE_W) + f" {border}│{C.RESET}")
    safe_print(f"{border}├{'─' * LINE_W}┤{C.RESET}")
    for i, reg in enumerate(REGION_LIST, 1):
        inner = f"  {C.BRIGHT_YELLOW}{C.BOLD}{i:>2}{C.RESET}  {C.DIM}▸{C.RESET}  {C.BRIGHT_GREEN}{C.BOLD}{reg}{C.RESET}"
        safe_print(_box_line(inner, border))
    safe_print(f"{border}╰{'─' * LINE_W}╯{C.RESET}")


def print_input_box(title: str, hint: str, color: str = C.BRIGHT_CYAN):
    border = f"{color}{C.BOLD}"
    safe_print(f"{border}╭{'─' * LINE_W}╮{C.RESET}")
    safe_print(f"{border}│{C.RESET} " + pad_to(f"{C.BRIGHT_WHITE}{C.BOLD}{title}{C.RESET}", LINE_W) + f" {border}│{C.RESET}")
    safe_print(f"{border}├{'─' * LINE_W}┤{C.RESET}")
    safe_print(_box_line(f"  {C.BRIGHT_YELLOW}{hint}{C.RESET}", border))
    safe_print(f"{border}╰{'─' * LINE_W}╯{C.RESET}")


def print_account_box(idx: int, acc: Dict[str, Any], done: int, target: int, color: str):
    """Success box — perfectly aligned."""
    border = f"{color}{C.BOLD}"
    name = acc.get("Account_name", acc.get("name", "?"))
    region = acc.get("region", "?")
    st = acc.get("status", "?")
    st_icon = "✅" if st == "ACTIVE" else "❌"
    st_col = C.BRIGHT_GREEN if st == "ACTIVE" else C.BRIGHT_RED

    safe_print(f"{border}╭{'─' * LINE_W}╮{C.RESET}")
    safe_print(f"{border}│{C.RESET} " + pad_to(f"{C.BRIGHT_WHITE}{C.BOLD}  ACCOUNT #{idx}{C.RESET}", LINE_W) + f" {border}│{C.RESET}")
    safe_print(f"{border}├{'─' * LINE_W}┤{C.RESET}")

    line1 = f"  {C.BRIGHT_CYAN}{C.BOLD}♡ NAME  :{C.RESET} {color}{C.BOLD}{name}{C.RESET}"
    line2 = f"  {C.BRIGHT_CYAN}{C.BOLD}♻ REGION:{C.RESET} {color}{C.BOLD}{region}{C.RESET}"
    line3 = f"  {C.BRIGHT_CYAN}{C.BOLD}❤ ACTIVE:{C.RESET} {st_col}{C.BOLD}{st_icon} {st}{C.RESET}"
    line4 = f"  {C.BRIGHT_CYAN}{C.BOLD}⚡ TARGET:{C.RESET} {color}{C.BOLD}{done}/{target}{C.RESET}"

    for ln in (line1, line2, line3, line4):
        safe_print(_box_line(ln, border))

    safe_print(f"{border}╰{'─' * LINE_W}╯{C.RESET}")


# ==================== INTERACTIVE MENU ====================
if __name__ == "__main__":
    os.system("cls" if os.name == "nt" else "clear")

    # 1) STEP 01 — Count
    print_input_box("  STEP 01 : HOW MANY ACCOUNT?", f"▸ Enter count  {C.DIM}(Default: 9999){C.RESET}")
    cnt_in = input(f"{C.BRIGHT_MAGENTA}{C.BOLD}  ▸ COUNT [9999]: {C.RESET}").strip()
    count = int(cnt_in) if cnt_in.isdigit() and int(cnt_in) > 0 else 9999
    safe_print()

    # 2) STEP 02 — Region
    print_region_menu()
    safe_print()
    reg_in = input(f"{C.BRIGHT_MAGENTA}{C.BOLD}  ▸ Region number (Default: BD){C.RESET}").strip()
    if reg_in.isdigit():
        idx_r = int(reg_in) - 1
        region = REGION_LIST[idx_r] if 0 <= idx_r < len(REGION_LIST) else "BD"
    else:
        region = reg_in.upper() if reg_in.upper() in REGION_LIST else "BD"
    safe_print()

    # 3) STEP 03 — Name prefix
    print_input_box("  STEP 03 : ACCOUNT NAME PREFIX?", f"▸ Enter prefix  {C.DIM}(Default: ANAMUL){C.RESET}")
    pfx_in = input(f"{C.BRIGHT_MAGENTA}{C.BOLD}  ▸ PREFIX [ANAMUL]: {C.RESET}").strip()
    prefix = pfx_in if pfx_in else "ANAMUL"
    safe_print()

    # 4) CONFIRM summary
    safe_print(f"{C.BRIGHT_YELLOW}{C.BOLD}  {'─' * 50}{C.RESET}")
    safe_print(f"{C.BRIGHT_GREEN}{C.BOLD}  ♻️ Count   : {C.BRIGHT_WHITE}{count}{C.RESET}")
    safe_print(f"{C.BRIGHT_GREEN}{C.BOLD}  ✅ Region  : {C.BRIGHT_WHITE}{region}{C.RESET}")
    safe_print(f"{C.BRIGHT_GREEN}{C.BOLD}  ❤️ Name    : {C.BRIGHT_WHITE}{prefix}{C.RESET}")
    safe_print(f"{C.BRIGHT_YELLOW}{C.BOLD}  {'─' * 50}{C.RESET}")
    safe_print()

    # 5) Generate — parallel 50 workers, only success boxes shown
    box_colors = [C.BRIGHT_CYAN, C.BRIGHT_GREEN, C.BRIGHT_YELLOW, C.BRIGHT_MAGENTA,
                  C.BRIGHT_BLUE, C.BRIGHT_RED, C.CYAN, C.GREEN, C.YELLOW, C.MAGENTA]
    acc_idx_holder = {"n": 0}

    def _account_cb(acc, done, target):
        acc_idx_holder["n"] += 1
        col = box_colors[(acc_idx_holder["n"] - 1) % len(box_colors)]
        print_account_box(acc_idx_holder["n"], acc, done, target, col)

    res = AccountGenerator.generate_batch(
        count=count, region=region, prefix=prefix,
        active_mode=True, account_callback=_account_cb,
        max_workers=50,
    )

    # 6) Final summary
    safe_print()
    safe_print(f"{C.BRIGHT_YELLOW}{C.BOLD}  {'─' * 50}{C.RESET}")
    safe_print(f"{C.BRIGHT_GREEN}{C.BOLD}  ✅ Completed! {C.BRIGHT_WHITE}{len(res)}/{count}{C.RESET}")
    safe_print(f"{C.BRIGHT_GREEN}{C.BOLD}  📁 Saved to: {C.BRIGHT_WHITE}ACCOUNT/anamul_account.json{C.RESET}")
    safe_print(f"{C.BRIGHT_GREEN}{C.BOLD}  📁 Saved to: {C.BRIGHT_WHITE}ACCOUNT/anamul_account.txt{C.RESET}")
    safe_print()
