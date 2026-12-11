# -*- coding: utf-8 -*-
"""点击罪名框后截取「输入框 + 全部罪名列表」，并输出列表与输入框的间距。"""
import os
import sys
import time
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import lapd_report_app as app  # noqa: E402


def tick(root, seconds=0.6):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.02)


root = tk.Tk()
root.tk.call("tk", "scaling", 1.25)
ui = app.ReportApp(root)
root.geometry("1400x820+40+10")
tick(root, 0.5)

cf = ui.suspects.rows[0].charges
ui.canvas.yview_moveto(0.27)
tick(root, 0.3)

cf.entry.focus_force()
tick(root, 0.9)

pop = cf._popup
print("matches", len(cf._matches))
print("popup", pop.winfo_geometry(), "root", pop.winfo_rootx(), pop.winfo_rooty())

fx, fy = cf.canvas.winfo_rootx(), cf.canvas.winfo_rooty()
fw, fh = cf.canvas.winfo_width(), cf.canvas.winfo_height()
px, py = pop.winfo_rootx(), pop.winfo_rooty()
pw, ph = pop.winfo_width(), pop.winfo_height()
print("gap", py - (fy + fh))

left = root.winfo_rootx()
top_ = root.winfo_rooty()
right = left + root.winfo_width()
bottom = max(top_ + root.winfo_height(), py + ph + 14)

img = ImageGrab.grab(bbox=(left, top_, right, bottom))
out = os.path.join(ROOT, "示例输出", "罪名全部列表.png")
img.save(out)
print("saved", out, img.size)

root.after(120, root.destroy)
root.mainloop()





