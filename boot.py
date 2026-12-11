# -*- coding: utf-8 -*-
"""引导层：exe 里唯一还带逻辑的明文，只负责“把密文解成模块”。

界面（lapd_report_app）、渲染（report_export）、保护（protect）全部在
secure_blob.py 的密文里，解出来直接进内存执行，不落盘，用完把密文清掉。
"""

import base64
import ctypes
import hashlib
import marshal
import os
import sys
import types

DEV = False

# 「检测到未授权的修改或调试行为…」的 base64，和解密前的那道检查共用
_MSG = (
    "5qOA5rWL5Yiw5pyq5o6I5p2D55qE5L+u5pS55oiW6LCD6K+V6KGM5Li677yM56iL5bqP5bey5YGc5q2i6L+Q6KGM44CC"
    "DQoNCuivt+iBlOezu+WOn+S9nOiAhSBPd2VuIFR5ZG9u44CC"
)


def _stream(seed: bytes, name: str, size: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < size:
        out += hashlib.sha256(seed + name.encode("utf-8") + counter.to_bytes(4, "big")).digest()
        counter += 1
    return bytes(out[:size])


def _xor(data: bytes, stream: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(data, stream))


def _debugged() -> bool:
    """解密之前先看一眼：有人挂着调试器就不往下走，不给它抓明文的机会。"""
    try:
        k32 = ctypes.windll.kernel32
        if k32.IsDebuggerPresent():
            return True
        flag = ctypes.c_int(0)
        if k32.CheckRemoteDebuggerPresent(k32.GetCurrentProcess(), ctypes.byref(flag)) and flag.value:
            return True
    except Exception:
        pass
    return False


def _refuse():
    try:
        msg = base64.b64decode(_MSG).decode("utf-8")
        ctypes.windll.user32.MessageBoxW(None, msg, "安全校验失败", 0x00000010)
    except Exception:
        pass
    os._exit(3)


def install(names=None):
    """解出模块并挂进 sys.modules；外部随后正常 import 即可。"""
    if DEV:
        return False
    if _debugged():
        _refuse()

    import secure_blob

    seed = bytes(p for p in secure_blob.SEED_PARTS)
    blob = secure_blob.BLOB
    for name in names or list(blob.keys()):
        payload = blob.get(name)
        if not payload:
            continue
        if isinstance(payload, (tuple, list)):
            payload = "".join(payload)
        raw = base64.b64decode(payload)
        code = marshal.loads(_xor(raw, _stream(seed, name, len(raw))))
        mod = types.ModuleType(name)
        mod.__file__ = "<%s>" % name
        mod.__package__ = ""
        sys.modules[name] = mod
        exec(code, mod.__dict__)

    # 解完就把密文扔掉，减少内存里可被 dump 的面
    try:
        blob.clear()
    except Exception:
        pass
    return True
