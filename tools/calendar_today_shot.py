# -*- coding: utf-8 -*-
"""自检截图：日历弹层的「今天」按钮。"""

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

# 打开「发生时间」的日历
ui.incident.open_calendar()
for _ in range(40):
    root.update()
    time.sleep(0.02)
time.sleep(0.4)
root.update()

box = ui.incident.cal_btn
x, y = box.winfo_rootx(), box.winfo_rooty()
img = ImageGrab.grab(bbox=(x - 60, y - 30, x + 300, y + 400))
out = os.path.join(ROOT, "示例输出", "日历今天.png")
img.save(out)
print("saved", out, img.size)

root.after(200, root.destroy)
root.mainloop()

