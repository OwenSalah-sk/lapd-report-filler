# -*- coding: utf-8 -*-
"""改开发者密码：python tools\\set_password.py 新密码

直接重写 protect.py 里的 _PW_SALT / _PW_HASH / _PW_ITER 三个常量。
"""

import hashlib
import os
import re
import secrets
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "protect.py")
ITER = 120000


def main():
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print("用法：python tools\\set_password.py 新密码")
        return 1
    pw = sys.argv[1]
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, ITER).hex()

    with open(TARGET, "r", encoding="utf-8") as fh:
        src = fh.read()
    src = re.sub(r'_PW_SALT = bytes\.fromhex\("[0-9a-f]*"\)',
                 '_PW_SALT = bytes.fromhex("%s")' % salt.hex(), src)
    src = re.sub(r'_PW_HASH = "[0-9a-f]*"', '_PW_HASH = "%s"' % digest, src)
    src = re.sub(r'_PW_ITER = \d+', "_PW_ITER = %d" % ITER, src)
    with open(TARGET, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(src)
    print("密码已更新；重新打包后生效。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
