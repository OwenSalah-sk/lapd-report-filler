# -*- coding: utf-8 -*-
"""开发自检：放大截取罪名输入框，确认真实渲染效果。"""
import os
import sys
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import lapd_report_app as app  # noqa: E402

root = tk.Tk()
root.geometry("700x360+80+80")
root.configure(bg=app.BG)

holder = tk.Frame(root, bg=app.CARD)
holder.pack(fill=tk.X, padx=20, pady=20)

cf = app.ChargeField(holder, width=330)
cf.pack(fill=tk.X)

root.update()

root.attributes("-topmost", True)
root.lift()
root.update()
root.after(300, root.update)
root.update()

x, y = root.winfo_rootx(), root.winfo_rooty()
w, h = root.winfo_width(), root.winfo_height()
img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
out = os.path.join(ROOT, "示例输出", "罪名输入框_空态.png")
img = img.resize((w * 2, h * 2))
img.save(out)
print("saved", out, img.size)
root.destroy()

