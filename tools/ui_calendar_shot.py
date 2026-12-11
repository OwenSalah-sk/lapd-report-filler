# -*- coding: utf-8 -*-
"""开发自检：打开日历弹层并截图（不参与打包）。"""

import os
import sys
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import lapd_report_app as app  # noqa: E402

root = tk.Tk()
root.tk.call("tk", "scaling", 1.2)
ui = app.ReportApp(root)
ui.fill_sample()
root.update()
root.update_idletasks()

ui.incident.open_calendar()
for _ in range(6):
    root.update()
    root.after(60)
    root.update_idletasks()

def walk(widget):
    for child in widget.winfo_children():
        yield child
        yield from walk(child)


popups = [w for w in walk(root) if isinstance(w, app.CalendarPopup)]
if not popups:
    print("no popup")
    root.destroy()
    raise SystemExit(1)

pop = popups[0]
pop.update_idletasks()
x, y = pop.winfo_rootx(), pop.winfo_rooty()
w, h = pop.winfo_width(), pop.winfo_height()
print("popup", x, y, w, h)
out = os.path.join(ROOT, "示例输出", "日历预览.png")
ImageGrab.grab(bbox=(x - 10, y - 10, x + w + 10, y + h + 10)).save(out)
print("saved", out)
root.destroy()
