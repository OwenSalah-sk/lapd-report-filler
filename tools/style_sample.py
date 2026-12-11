# -*- coding: utf-8 -*-
"""样式试验：整体字号放大 + 标题纯黑 + 圆角自绘滚动条。
只用于出示例图，不影响正式版本。"""
import os
import sys
import time
import tkinter as tk

from PIL import Image, ImageDraw, ImageFilter, ImageTk, ImageGrab

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

BG = "#F2F5F8"
CARD = "#FFFFFF"
BORDER = "#DCE3EB"
INK = "#000000"
BODY = "#16202B"
MUTED = "#737373"
NAVY = "#0A2A43"
FONT_CN = "方正小标宋简体"
FONT_EN = "Times New Roman"

_cache = {}


def card_photo(w, h, radius=12, shadow=10):
    """带柔和投影的白卡片。"""
    w, h = max(8, int(w)), max(8, int(h))
    key = ("card", w, h, radius, shadow)
    if key in _cache:
        return _cache[key]
    pad = shadow
    img = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(shade)
    d.rounded_rectangle([pad, pad + 4, pad + w, pad + h + 4], radius=radius,
                        fill=(150, 168, 190, 70))
    shade = shade.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(img, shade)
    body = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=radius,
                        fill=(255, 255, 255, 255), outline=(220, 227, 235, 255), width=2)
    img = Image.alpha_composite(img, body)
    photo = ImageTk.PhotoImage(img)
    _cache[key] = photo
    return photo


def round_photo(w, h, radius, fill, border=None, thickness=1):
    w, h = max(4, int(w)), max(4, int(h))
    key = ("round", w, h, radius, fill, border, thickness)
    if key in _cache:
        return _cache[key]
    scale = 2
    img = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = thickness * scale
    d.rounded_rectangle([pad, pad, w * scale - pad, h * scale - pad], radius=radius * scale,
                        fill=fill, outline=border or fill, width=thickness * scale)
    img = img.resize((w, h), Image.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    _cache[key] = photo
    return photo


class RoundBar(tk.Canvas):
    """自绘圆角滚动条：圆角轨道 + 圆角滑块，悬停加深。"""

    def __init__(self, parent, command=None, width=16, bg=CARD):
        super().__init__(parent, width=width, bg=bg, highlightthickness=0, bd=0)
        self.command = command
        self.bg = bg
        self.first, self.last = 0.0, 1.0
        self.hover = False
        self.drag = None
        self._photos = []
        self.bind("<Configure>", lambda _e: self.redraw())
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._motion)
        self.bind("<ButtonRelease-1>", lambda _e: setattr(self, "drag", None))
        self.bind("<MouseWheel>", self._wheel)

    def set(self, first, last):
        self.first, self.last = float(first), float(last)
        self.redraw()

    def _set_hover(self, on):
        self.hover = on
        self.redraw()

    def _wheel(self, event):
        if self.command:
            self.command("scroll", int(-1 * (event.delta / 120)), "units")
        return "break"

    def _geometry(self):
        h = max(1, self.winfo_height())
        span = max(0.0, self.last - self.first)
        thumb = max(30, int(h * span))
        thumb = min(thumb, h)
        top = int(h * self.first)
        top = max(0, min(h - thumb, top))
        return h, thumb, top

    def redraw(self):
        self.delete("all")
        self._photos = []
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 6 or h < 10:
            return
        track = round_photo(w - 4, h, (w - 4) // 2, "#E6EBF2")
        self._photos.append(track)
        self.create_image(w // 2, h // 2, image=track)
        _, thumb_h, top = self._geometry()
        color = "#8FA3B8" if self.hover else "#A3B3C6"
        thumb = round_photo(w - 4, thumb_h, (w - 4) // 2, color)
        self._photos.append(thumb)
        self.create_image(w // 2, top + thumb_h // 2, image=thumb)

    def _press(self, event):
        h, thumb, top = self._geometry()
        if top <= event.y <= top + thumb:
            self.drag = (event.y - top, thumb)
        else:
            self.drag = (thumb // 2, thumb)
            self._to(event.y)
        return "break"

    def _motion(self, event):
        if self.drag:
            self._to(event.y)
        return "break"

    def _to(self, y):
        h, thumb, _ = self._geometry()
        offset = self.drag[0] if self.drag else thumb // 2
        pos = (y - offset) / max(1, h - thumb)
        span = self.last - self.first
        first = max(0.0, min(1.0 - span, pos * (1.0 - span)))
        if self.command:
            self.command("moveto", first)
        return "break"


def mk_label(parent, text, size, color=MUTED, weight="normal", bg=CARD, font=FONT_CN):
    return tk.Label(parent, text=text, font=(font, size, weight), bg=bg, fg=color, anchor="w")


class Field(tk.Canvas):
    """示例用的 8px 圆角输入框。"""

    def __init__(self, parent, hint, height=44):
        super().__init__(parent, bg=CARD, height=height, highlightthickness=0, bd=0)
        self.height = height
        self.photo = None
        self.bind("<Configure>", lambda _e: self._draw(hint))
        self.after(60, lambda: self._draw(hint))

    def _draw(self, hint):
        w = self.winfo_width()
        if w < 30:
            return
        self.delete("all")
        self.photo = round_photo(w, self.height, 8, "#FFFFFF", BORDER, 2)
        self.create_image(0, 0, anchor="nw", image=self.photo)
        self.create_text(16, self.height // 2, anchor="w", text=hint,
                         font=(FONT_CN, 11), fill="#9AA4AF")


def build():
    root = tk.Tk()
    root.title("样式示例")
    root.configure(bg=BG)
    root.geometry("1260x860+50+30")
    root.tk.call("tk", "scaling", 1.25)
    root.rowconfigure(1, weight=1)
    root.columnconfigure(0, weight=1)

    header = tk.Frame(root, bg=CARD)
    header.grid(row=0, column=0, sticky="ew")
    inner = tk.Frame(header, bg=CARD, padx=26, pady=16)
    inner.pack(fill=tk.X)
    seal = os.path.join(ROOT, "assets", "seal_128.png")
    if os.path.exists(seal):
        img = Image.open(seal).convert("RGBA").resize((58, 58), Image.LANCZOS)
        ph = ImageTk.PhotoImage(img)
        lab = tk.Label(inner, image=ph, bg=CARD)
        lab.image = ph
        lab.pack(side=tk.LEFT, padx=(0, 16))
    titles = tk.Frame(inner, bg=CARD)
    titles.pack(side=tk.LEFT)
    mk_label(titles, "洛圣都警察局报告填写器", 19, INK, "bold", CARD).pack(anchor="w")
    mk_label(titles, "LOS SANTOS POLICE DEPARTMENT · REPORT GENERATOR", 10, MUTED,
             "normal", CARD, FONT_EN).pack(anchor="w", pady=(5, 0))
    right = tk.Frame(inner, bg=CARD)
    right.pack(side=tk.RIGHT)
    mk_label(right, "LSPD · v1.3", 10, MUTED, "normal", CARD, FONT_EN).pack(anchor="e")
    mk_label(right, "PDF / PNG / TXT / DOCX", 9, MUTED, "normal", CARD, FONT_EN).pack(anchor="e", pady=(5, 0))

    body = tk.Frame(root, bg=BG, padx=22, pady=18)
    body.grid(row=1, column=0, sticky="nsew")
    body.rowconfigure(0, weight=1)
    body.columnconfigure(0, weight=5, uniform="c")
    body.columnconfigure(1, weight=4, uniform="c")

    # ---- 左：带阴影的圆角卡片
    left = tk.Frame(body, bg=BG)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 18))

    head = tk.Frame(left, bg=BG)
    head.pack(fill=tk.X, pady=(0, 10))
    mk_label(head, "01", 12, INK, "bold", BG, FONT_EN).pack(side=tk.LEFT)
    mk_label(head, "案件信息", 13, INK, "bold", BG).pack(side=tk.LEFT, padx=(10, 0))
    mk_label(head, "CASE INFORMATION", 9, MUTED, "normal", BG, FONT_EN).pack(side=tk.LEFT, padx=(12, 0))

    holder = tk.Frame(left, bg=BG)
    holder.pack(fill=tk.X)
    shell = tk.Canvas(holder, bg=BG, highlightthickness=0, bd=0)
    shell.pack(fill=tk.X)
    card = tk.Frame(shell, bg=CARD, padx=24, pady=22)
    shell.create_window(11, 8, window=card, anchor="nw", tags="cardwin")
    state = {"size": None}

    def draw_card(_e=None):
        w = shell.winfo_width()
        h = card.winfo_reqheight()
        if w < 60 or h < 40:
            return
        if state["size"] != (w, h):
            state["size"] = (w, h)
            state["photo"] = card_photo(w - 22, h, 12, 10)
            shell.delete("bg")
            shell.create_image(0, 0, anchor="nw", image=state["photo"], tags="bg")
            shell.tag_lower("bg")
            shell.configure(height=h + 26)
            shell.itemconfigure("cardwin", width=w - 22)

    shell.bind("<Configure>", draw_card)
    card.bind("<Configure>", draw_card)
    shell.after(80, draw_card)

    card.columnconfigure(0, weight=1)
    card.columnconfigure(1, weight=1)

    for col, text, hint in ((0, "案件编号 DR#", "DR-2026-0001"),
                            (1, "案件类别 Crime Type", "Burglary / Residential")):
        box = tk.Frame(card, bg=CARD)
        box.grid(row=0, column=col, sticky="ew", padx=(0, 18) if col == 0 else 0, pady=(0, 20))
        mk_label(box, text, 9, INK, "normal").pack(fill=tk.X, pady=(0, 6))
        Field(box, hint).pack(fill=tk.X)

    for col, text, hint in ((0, "事发地点 Location", "1240 W 3rd Street, Los Santos"),
                            (1, "辖区 / 分区 Area", "Rampart Area")):
        box = tk.Frame(card, bg=CARD)
        box.grid(row=1, column=col, sticky="ew", padx=(0, 18) if col == 0 else 0)
        mk_label(box, text, 9, INK, "normal").pack(fill=tk.X, pady=(0, 6))
        Field(box, hint).pack(fill=tk.X)

    # ---- 右：法条列表 + 新滚动条
    right = tk.Frame(body, bg=BG)
    right.grid(row=0, column=1, sticky="nsew")

    head = tk.Frame(right, bg=BG)
    head.pack(fill=tk.X, pady=(0, 10))
    mk_label(head, "03", 12, INK, "bold", BG, FONT_EN).pack(side=tk.LEFT)
    mk_label(head, "罪名 / 状态", 13, INK, "bold", BG).pack(side=tk.LEFT, padx=(10, 0))
    mk_label(head, "滚动条样式示例", 9, MUTED, "normal", BG).pack(side=tk.LEFT, padx=(12, 0))

    holders = tk.Frame(right, bg=BG)
    holders.pack(fill=tk.BOTH, expand=True)
    shell2 = tk.Canvas(holders, bg=BG, highlightthickness=0, bd=0)
    shell2.pack(fill=tk.BOTH, expand=True)
    panel = tk.Frame(shell2, bg=CARD, padx=14, pady=12)
    shell2.create_window(11, 8, window=panel, anchor="nw", tags="panelwin")
    state2 = {"size": None}

    def draw_panel(_e=None):
        w = shell2.winfo_width()
        h = shell2.winfo_height()
        if w < 60 or h < 60:
            return
        if state2["size"] != (w, h):
            state2["size"] = (w, h)
            state2["photo"] = card_photo(w - 22, h - 20, 12, 10)
            shell2.delete("bg")
            shell2.create_image(0, 0, anchor="nw", image=state2["photo"], tags="bg")
            shell2.tag_lower("bg")
            shell2.itemconfigure("panelwin", width=w - 22, height=h - 20)

    shell2.bind("<Configure>", draw_panel)
    shell2.after(80, draw_panel)

    canvas = tk.Canvas(panel, bg=CARD, highlightthickness=0, bd=0)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    bar = RoundBar(panel, command=canvas.yview, width=16, bg=CARD)
    bar.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
    canvas.configure(yscrollcommand=bar.set)

    inner_list = tk.Frame(canvas, bg=CARD)
    canvas.create_window((0, 0), window=inner_list, anchor="nw", tags="win")

    items = ["威胁罪", "人身攻击罪", "持有危险武器人身攻击罪", "殴打他人罪", "严重殴打他人罪",
             "意图谋杀罪", "过失致死罪", "二级谋杀罪", "入室盗窃罪", "持有入室盗窃工具罪",
             "盗窃罪", "重大盗窃罪", "收受赃物罪", "抢劫罪", "持械抢劫罪", "拒捕罪",
             "危险驾驶罪", "酒后驾驶罪", "非法持有枪械罪", "无证携带枪械罪",
             "汽车盗窃罪", "绑架罪", "非法拘禁罪", "诈骗罪", "伪造文书罪",
             "妨碍司法罪", "贿赂罪", "非法入侵罪", "破坏公物罪", "纵火罪"]
    for i, name in enumerate(items):
        row = tk.Frame(inner_list, bg=CARD, height=38)
        row.pack(fill=tk.X)
        row.pack_propagate(False)
        mk_label(row, name, 11, BODY).pack(side=tk.LEFT)
        mk_label(row, "(%d)%02d" % (1 + i // 8, 1 + i % 8), 9, MUTED, "normal", CARD,
                 FONT_EN).pack(side=tk.RIGHT)

    def sync(_e=None):
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.itemconfigure("win", width=canvas.winfo_width())

    inner_list.bind("<Configure>", sync)
    canvas.bind("<Configure>", sync)
    canvas.bind("<MouseWheel>",
                lambda e: (canvas.yview_scroll(int(-e.delta / 120), "units"), "break")[1])

    footer = tk.Frame(root, bg=CARD)
    footer.grid(row=2, column=0, sticky="ew")
    tk.Frame(footer, bg=BORDER, height=1).pack(fill=tk.X, side=tk.TOP)
    bar2 = tk.Frame(footer, bg=CARD, padx=24, pady=13)
    bar2.pack(fill=tk.X)
    mk_label(bar2, "导出格式", 10).pack(side=tk.LEFT)
    tk.Button(bar2, text="导出报告", font=(FONT_CN, 11, "bold"), bg=NAVY, fg="#FFFFFF",
              activebackground="#17456A", activeforeground="#FFFFFF", relief=tk.FLAT, bd=0,
              padx=26, pady=9, cursor="hand2").pack(side=tk.RIGHT)
    mk_label(bar2, "字号整体上调、标题纯黑、滚动条自绘圆角带阴影", 9).pack(side=tk.LEFT, padx=(18, 0))

    return root


def main():
    root = build()
    end = time.time() + 2.0
    while time.time() < end:
        root.update()
        time.sleep(0.02)
    x, y = root.winfo_rootx(), root.winfo_rooty()
    img = ImageGrab.grab(bbox=(x, y, x + root.winfo_width(), y + root.winfo_height()))
    out = os.path.join(ROOT, "示例输出", "样式示例.png")
    img.save(out)
    print("saved", out, img.size)
    root.destroy()


if __name__ == "__main__":
    main()







