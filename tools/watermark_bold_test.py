# -*- coding: utf-8 -*-
"""开发自检：确认斜向文字水印的加粗在「TrueType 字体」和「位图回退字体」下都成立。

背景：Pillow 10.0 的 ImageFont.load_default() 是位图字体，画 stroke_width 会被直接忽略，
所以加粗不能依赖描边。这里直接量墨量（alpha 总量）做对比：

    plain   不画描边，作为基线
    stroke  旧实现，stroke_width=1
    dilate  现实现，蒙版 + MaxFilter(3) 膨胀 1px

判据：dilate 明显比 plain 粗；在位图字体上 stroke 与 plain 基本一致（说明这正是不能用描边的原因）。
不参与打包。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

TEXT = "LSPD INTERNAL"
SIZE = 34
STROKE = 1
PAD = 24
FILL = (96, 112, 130, 255)


def _ink(img):
    hist = img.split()[-1].histogram()
    return sum(v * c for v, c in enumerate(hist)), sum(hist[1:])


def _tile(font, style):
    tw = int(font.getlength(TEXT))
    size = (max(20, tw + PAD + 2 * STROKE), int(SIZE * 1.7) + 2 * STROKE)
    tile = Image.new("RGBA", size, (0, 0, 0, 0))
    if style == "dilate":
        mask = Image.new("L", size, 0)
        ImageDraw.Draw(mask).text((12 + STROKE, STROKE), TEXT, font=font, fill=255)
        tile.paste(FILL, (0, 0), mask.filter(ImageFilter.MaxFilter(2 * STROKE + 1)))
        return tile
    draw = ImageDraw.Draw(tile)
    if style == "plain":
        draw.text((12 + STROKE, STROKE), TEXT, font=font, fill=FILL)
    else:
        draw.text((12, 0), TEXT, font=font, fill=FILL,
                  stroke_width=STROKE, stroke_fill=FILL)
    return tile


def _bitmap_font():
    """拿到位图回退字体：Pillow >= 10.1 要显式调 load_default_imagefont()。"""
    fn = getattr(ImageFont, "load_default_imagefont", None)
    return fn() if fn else ImageFont.load_default()


def _check(label, font, allow_stroke):
    base = _ink(_tile(font, "plain"))[0]
    stroke = _ink(_tile(font, "stroke"))[0]
    dilate = _ink(_tile(font, "dilate"))[0]
    print("%-16s %-12s plain=%-7d stroke=%-7d dilate=%-7d  加粗 %+.0f%%"
          % (label, type(font).__name__, base, stroke, dilate,
             (dilate - base) * 100.0 / max(1, base)))
    assert dilate > base * 1.3, "%s：膨胀后没有明显变粗" % label
    if not allow_stroke:
        assert abs(stroke - base) <= base * 0.02, "%s：位图字体不该被 stroke 影响" % label


def main():
    print("Pillow", __import__("PIL").__version__)
    _check("位图回退字体", _bitmap_font(), allow_stroke=False)
    path = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "arial.ttf")
    if os.path.exists(path):
        _check("TrueType", ImageFont.truetype(path, SIZE), allow_stroke=True)
    else:
        print("跳过 TrueType：%s 不存在" % path)
    print("水印加粗自检通过")


if __name__ == "__main__":
    main()
