# -*- coding: utf-8 -*-
"""开发自检：填上水印文字后截整窗（含 06 水印板块与右侧预览）。"""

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
ui.fields["watermark"].set("LSPD · 内部资料")
root.update()
root.update_idletasks()

ui.canvas.yview_moveto(1.0)
root.update_idletasks()
root.update()

root.attributes("-topmost", True)
root.update()
root.after(600, lambda: None)
root.update()

x, y = root.winfo_rootx(), root.winfo_rooty()
w, h = root.winfo_width(), root.winfo_height()
img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
out = os.path.join(ROOT, "示例输出", "水印板块.png")
img.save(out)
print("saved", out, img.size)

root.after(150, root.destroy)
root.mainloop()
