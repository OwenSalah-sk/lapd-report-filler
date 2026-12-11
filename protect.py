# -*- coding: utf-8 -*-
"""运行期保护：只在“有人真的在调试 / 改文件”时才干预。

策略（按需求调整过）：
- 正常双击使用：零打扰，不扫进程、不看有没有装逆向工具
- 真的挂上调试器、或动过内置资源：弹窗——原作者输密码继续，其他人联系原作者
- 后台每 8 秒复查一次，命中同样走密码弹窗
- 开发模式（密码通过）：全部检测放行
"""

import base64
import ctypes
import hashlib
import os
import sys
import threading
import time

AUTHOR = "Owen Tydon"

# 原作者开发模式：入口传 --dev 并输对密码，或运行中被拦下时输对密码
DEV = False

# 密码按 PBKDF2-SHA256 存摘要，不保存明文。
# 公开仓库里只放占位值：打包对外发布前先运行 python tools\set_password.py 你的密码，
# 否则打出来的 exe 谁也解不开（只影响「被拦下时想放行」这一种情形）。
_PW_SALT = bytes.fromhex("00000000000000000000000000000000")
_PW_HASH = "0" * 64
_PW_ITER = 120000

# 占位摘要 → 没有可用密码，任何输入都不放行
_PW_SET = _PW_HASH.strip("0") != ""

# 提示文案做一层简单编码，避免用记事本搜字符串就能定位到关键判断
_CIPHER = (
    "5qOA5rWL5Yiw5pyq5o6I5p2D55qE5L+u5pS55oiW6LCD6K+V6KGM5Li677yM56iL5bqP5bey5YGc5q2i6L+Q6KGM44CC"
    "DQoNCuivt+iBlOezu+WOn+S9nOiAhSBPd2VuIFR5ZG9u44CC"
)
_TITLE = "安全校验失败"

# 打包资源指纹（由 tools\make_manifest.py 按 assets 实际内容生成）
try:
    from asset_manifest import ASSET_HASHES
except Exception:  # 没生成清单时不阻断运行，只是少一道校验
    ASSET_HASHES = {}

_checked_once = False


def _decode(text: str) -> str:
    try:
        return base64.b64decode(text).decode("utf-8")
    except Exception:
        return ""


def _base_dir() -> str:
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def _alert(message: str, title: str = None):
    """纯 Win32 弹窗，不依赖 Tk，界面还没起来时也能提示。"""
    try:
        ctypes.windll.user32.MessageBoxW(None, message, title or _TITLE, 0x00000010)
    except Exception:
        pass


def _bail(message: str = None, title: str = None):
    _alert(message or _decode(_CIPHER), title or _TITLE)
    os._exit(3)


def hmac_compare(a: str, b: str) -> bool:
    if len(a) != len(b):
        return False
    diff = 0
    for x, y in zip(a.encode(), b.encode()):
        diff |= x ^ y
    return diff == 0


def check_password(pw) -> bool:
    if not pw or not _PW_SET:
        return False
    try:
        got = hashlib.pbkdf2_hmac("sha256", str(pw).encode("utf-8"), _PW_SALT, _PW_ITER).hex()
    except Exception:
        return False
    return hmac_compare(got, _PW_HASH)


def set_dev(flag: bool = True):
    """原作者调试时关掉全部检测。"""
    global DEV
    DEV = bool(flag)
    try:
        import boot

        boot.DEV = bool(flag)
    except Exception:
        pass


# ---------------------------------------------------------------- 检测项

def _debugger_attached() -> bool:
    try:
        k32 = ctypes.windll.kernel32
        if k32.IsDebuggerPresent():
            return True
        mine = k32.GetCurrentProcess()
        flag = ctypes.c_int(0)
        if k32.CheckRemoteDebuggerPresent(mine, ctypes.byref(flag)) and flag.value:
            return True
        # NtQueryInformationProcess(ProcessDebugPort = 7)
        ntdll = ctypes.windll.ntdll
        port = ctypes.c_void_p(0)
        size = ctypes.c_ulong(0)
        ntdll.NtQueryInformationProcess(
            mine, 7, ctypes.byref(port), ctypes.sizeof(port), ctypes.byref(size)
        )
        if port.value:
            return True
        # ProcessDebugFlags (31)：0 表示有调试器
        flags = ctypes.c_ulong(0)
        ntdll.NtQueryInformationProcess(
            mine, 31, ctypes.byref(flags), ctypes.sizeof(flags), ctypes.byref(size)
        )
        if size.value and flags.value == 0:
            return True
    except Exception:
        pass
    return False


def _assets_intact() -> bool:
    if not ASSET_HASHES:
        return True
    base = _base_dir()
    for rel, expect in ASSET_HASHES.items():
        path = os.path.join(base, rel)
        try:
            with open(path, "rb") as fh:
                digest = hashlib.sha256(fh.read()).hexdigest()
        except Exception:
            return False
        if digest != expect:
            return False
    return True


# ---------------------------------------------------------------- 密码放行

_UI = {
    "bg": "#F2F5F8",
    "card": "#FFFFFF",
    "border": "#D7DEE7",
    "navy": "#0A2A43",
    "navy_soft": "#17456A",
    "gold": "#B08D3F",
    "ink": "#000000",
    "text": "#171717",
    "muted": "#737373",
    "light": "#EDF1F6",
}


def _round_rect(cv, x1, y1, x2, y2, r, fill="", outline="", width=1):
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return cv.create_polygon(
        pts, smooth=True, splinesteps=24, fill=fill or "", outline=outline or "", width=width
    )


def _seal_photo(master, size=40):
    """和主界面一样的页眉徽章，缺图就退化成纯文字。"""
    try:
        from PIL import Image, ImageTk

        path = os.path.join(_base_dir(), "assets", "seal.png")
        if not os.path.exists(path):
            return None
        img = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
        return ImageTk.PhotoImage(img, master=master)
    except Exception:
        return None


def _prompt_password(reason: str) -> str:
    """与主程序同一套视觉：白卡、方正小标宋标题、金线、藏青按钮。"""
    try:
        import tkinter as tk

        root = tk._default_root
        made = False
        if root is None:
            root = tk.Tk()
            root.withdraw()
            made = True

        result = {"pw": None}
        top = tk.Toplevel(root)
        top.title("安全校验")
        top.configure(bg=_UI["bg"])
        top.resizable(False, False)
        try:
            top.attributes("-topmost", True)
        except Exception:
            pass

        W, H = 440, 322
        cv = tk.Canvas(top, width=W, height=H, bg=_UI["bg"], highlightthickness=0)
        cv.pack()

        # 卡片 + 轻投影
        _round_rect(cv, 14, 12, W - 8, H - 12, 12, fill="#E4EAF1")
        _round_rect(cv, 12, 9, W - 10, H - 15, 12, fill="#EDF2F7")
        _round_rect(cv, 10, 6, W - 12, H - 19, 12, fill=_UI["card"], outline=_UI["border"])

        photo = _seal_photo(top, 42)
        if photo is not None:
            cv.create_image(46, 46, image=photo)
            cv.image = photo  # 防止被回收
            title_x = 76
        else:
            title_x = 38

        cv.create_text(title_x, 32, text="安全校验", anchor="w",
                       font=("方正小标宋简体", 16, "bold"), fill=_UI["ink"])
        cv.create_text(title_x, 58, text="SECURITY CHECK · AUTHOR VERIFY", anchor="w",
                       font=("Times New Roman", 8), fill=_UI["muted"])

        cv.create_rectangle(30, 87, W - 32, 89, fill=_UI["navy"], width=0)
        cv.create_rectangle(30, 91, W - 32, 92, fill=_UI["gold"], width=0)

        cv.create_text(30, 108, text=reason, anchor="nw", width=W - 62,
                       font=("Microsoft YaHei UI", 10), fill=_UI["text"])
        cv.create_text(30, 136, text="原作者：输入密码后继续。", anchor="nw",
                       font=("Microsoft YaHei UI", 9), fill=_UI["muted"])
        cv.create_text(30, 158, text="其他人：请取消，并联系原作者 %s。" % AUTHOR, anchor="nw",
                       font=("Microsoft YaHei UI", 9), fill=_UI["muted"])

        # 圆角输入框
        _round_rect(cv, 30, 184, W - 32, 220, 8, fill="#F7F9FB", outline=_UI["border"])
        entry = tk.Entry(top, show="*", font=("Microsoft YaHei UI", 11), relief="flat",
                         bg="#F7F9FB", fg=_UI["text"], insertbackground=_UI["navy"],
                         highlightthickness=0)
        cv.create_window(40, 202, anchor="w", width=W - 84, height=24, window=entry)

        def _ok(_e=None):
            result["pw"] = entry.get()
            top.destroy()

        def _cancel(_e=None):
            result["pw"] = None
            top.destroy()

        # 按钮
        cancel_ids = [_round_rect(cv, 200, 240, 292, 274, 8, fill=_UI["light"])]
        cancel_ids.append(cv.create_text(246, 257, text="取消",
                                         font=("Microsoft YaHei UI", 10), fill=_UI["text"]))
        ok_ids = [_round_rect(cv, 304, 240, W - 32, 274, 8, fill=_UI["navy"])]
        ok_ids.append(cv.create_text((304 + W - 32) // 2, 257, text="确定",
                                     font=("Microsoft YaHei UI", 10, "bold"), fill="#FFFFFF"))

        for item in cancel_ids:
            cv.tag_bind(item, "<Button-1>", _cancel)
            cv.tag_bind(item, "<Enter>", lambda e: cv.itemconfig(cancel_ids[0], fill="#DDE3EB"))
            cv.tag_bind(item, "<Leave>", lambda e: cv.itemconfig(cancel_ids[0], fill=_UI["light"]))
        for item in ok_ids:
            cv.tag_bind(item, "<Button-1>", _ok)
            cv.tag_bind(item, "<Enter>", lambda e: cv.itemconfig(ok_ids[0], fill=_UI["navy_soft"]))
            cv.tag_bind(item, "<Leave>", lambda e: cv.itemconfig(ok_ids[0], fill=_UI["navy"]))
        cv.configure(cursor="arrow")

        top.bind("<Return>", _ok)
        top.bind("<Escape>", _cancel)
        top.update_idletasks()
        sx = (top.winfo_screenwidth() - W) // 2
        sy = (top.winfo_screenheight() - H) // 3
        top.geometry("%dx%d+%d+%d" % (W, H, sx, sy))
        top.lift()
        try:
            top.grab_set()
        except Exception:
            pass
        entry.focus_force()
        top.wait_window()

        if made:
            root.destroy()
        return result["pw"]
    except Exception:
        return None


def _unlock_or_exit(reason: str):
    """输对密码 → 继续跑（进入开发模式）；否则弹窗退出。"""
    pw = _prompt_password(reason)
    if pw and check_password(pw):
        set_dev(True)
        return
    if pw is not None and str(pw).strip():
        _bail("密码错误，程序已停止运行。\n\n如需使用本工具请联系原作者 %s。" % AUTHOR, "安全校验失败")
    _bail(
        "%s\n\n如需使用本工具请联系原作者 %s。" % (reason, AUTHOR),
        "安全校验失败",
    )


# ---------------------------------------------------------------- 对外接口

def verify(strict: bool = True):
    """启动 / 导出前的校验：只有真的异常才拦，正常使用零打扰。"""
    global _checked_once
    if DEV:
        _checked_once = True
        return True
    if _debugger_attached():
        _unlock_or_exit("检测到本程序正在被调试。")
    if not _assets_intact():
        _unlock_or_exit("程序内置资源已被修改。")
    _checked_once = True
    return True


def _watch(interval: float = 8.0):
    while True:
        time.sleep(interval)
        if DEV:
            continue
        try:
            if not _debugger_attached():
                continue
            root = None
            try:
                import tkinter as tk

                root = tk._default_root
            except Exception:
                pass
            if root is None:
                _unlock_or_exit("检测到本程序正在被调试。")
            else:
                # Tk 只能在主线程操作，转交过去
                root.after(0, lambda: _unlock_or_exit("检测到本程序正在被调试。"))
        except Exception:
            pass


def start():
    """在创建主窗口之前调用。"""
    if DEV:
        return
    verify()
    threading.Thread(target=_watch, daemon=True).start()
