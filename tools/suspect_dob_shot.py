# -*- coding: utf-8 -*-
"""自检截图：嫌疑人行的出生日期换成日历控件后的样子。"""

import os
import sys
import time
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import lapd_report_app as app  # noqa: E402

root = tk.Tk()
root.tk.call("tk", "scaling", 1.25)
app.resolve_fonts(root)
root.geometry("1500x940")
ui = app.ReportApp(root)
ui.fill_sample()
root.update()
root.update_idletasks()

# 滚到 03 板块
root.after(200, lambda: ui.canvas.yview_moveto(0.30))
for _ in range(40):
    root.update()
    time.sleep(0.02)
root.attributes("-topmost", True)
root.update()
time.sleep(0.4)
root.update()

x, y = root.winfo_rootx(), root.winfo_rooty()
w, h = root.winfo_width(), root.winfo_height()
out = os.path.join(ROOT, "示例输出", "03嫌疑人日期.png")
img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
img.save(out)
print("saved", out, img.size)

# 打开第一行日历，确认弹层可用
row = ui.suspects.rows[0]
row.open_calendar()
for _ in range(40):
    root.update()
    time.sleep(0.02)
time.sleep(0.3)
root.update()
img2 = ImageGrab.grab()
img2.save(os.path.join(ROOT, "示例输出", "03嫌疑人日历.png"))
print("saved calendar")

root.after(200, root.destroy)
root.mainloop()
