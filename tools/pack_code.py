# -*- coding: utf-8 -*-
"""打包前把源码编译成加密字节码，生成 secure_blob.py。

流程：compile(optimize=2) → marshal → XOR(SHA256 密钥流) → base64
分发的 exe 里只有这段乱码，反编译工具直接看到的是二进制噪声。
"""

import base64
import hashlib
import marshal
import os
import secrets

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 顺序即加载顺序：protect 要先就位，lapd_report_app 导入它时才拿得到
TARGETS = ("protect", "report_export", "lapd_report_app")


def _keystream(seed: bytes, name: str, size: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < size:
        out += hashlib.sha256(seed + name.encode("utf-8") + counter.to_bytes(4, "big")).digest()
        counter += 1
    return bytes(out[:size])


def build():
    seed = secrets.token_bytes(32)
    blob = {}
    for name in TARGETS:
        path = os.path.join(ROOT, name + ".py")
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
        code = compile(src, name + ".py", "exec", optimize=2)
        data = marshal.dumps(code)
        enc = bytes(a ^ b for a, b in zip(data, _keystream(seed, name, len(data))))
        blob[name] = base64.b64encode(enc).decode("ascii")
        print("%-18s %6d bytes source -> %6d bytes payload" % (name, len(src), len(enc)))

    parts = ",".join(str(b) for b in seed)
    lines = [
        "# -*- coding: utf-8 -*-",
        '"""自动生成，请勿手改：由 tools\\\\pack_code.py 产出。"""',
        "",
        "SEED_PARTS = (%s,)" % parts,
        "",
        "BLOB = {",
    ]
    for name, payload in blob.items():
        lines.append('    "%s": (' % name)
        for i in range(0, len(payload), 100):
            lines.append('        "%s"' % payload[i:i + 100])
        lines.append("    ),")
    lines.append("}")
    out = os.path.join(ROOT, "secure_blob.py")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    build()
