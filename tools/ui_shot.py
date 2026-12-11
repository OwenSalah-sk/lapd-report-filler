# -*- coding: utf-8 -*-
"""开发自检：启动界面、填入示例数据并截图（不参与打包）。"""

import os
import sys
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import lapd_report_app as app  # noqa: E402

root = tk.Tk()
root.tk.call("tk", "scaling", 1.25)
app.resolve_fonts(root)
ui = app.ReportApp(root)
ui.fill_sample()
root.update()
root.update_idletasks()
root.attributes("-topmost", True)
root.update()

x, y = root.winfo_rootx(), root.winfo_rooty()
w, h = root.winfo_width(), root.winfo_height()
out = os.path.join(ROOT, "示例输出", "界面预览.png")
os.makedirs(os.path.dirname(out), exist_ok=True)

root.after(700, lambda: None)
root.update()
shield = ImageGrab.grab(bbox=(x, y, x + w, y + h))
shield.save(out)
print("saved", out, shield.size)

root.after(200, root.destroy)
root.mainloop()

