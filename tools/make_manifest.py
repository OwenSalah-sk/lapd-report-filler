# -*- coding: utf-8 -*-
"""构建前生成 asset_manifest.py：把 assets 里关键文件的 SHA-256 写进代码。

资源一旦被替换（换图 / 换法条库 / 换图标再转发），运行时会命中校验失败。
"""

import hashlib
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

KEYS = ("penal_code.json", "app.ico", "seal.png")


def main():
    lines = ["# -*- coding: utf-8 -*-", '"""自动生成，请勿手改：assets 关键文件指纹。"""', "", "ASSET_HASHES = {"]
    count = 0
    for name in KEYS:
        path = os.path.join(ASSETS, name)
        if not os.path.exists(path):
            continue
        with open(path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        lines.append(f'    "assets/{name}": "{digest}",')
        count += 1
    lines.append("}")
    out = os.path.join(ROOT, "asset_manifest.py")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {out} ({count} files)")


if __name__ == "__main__":
    main()
