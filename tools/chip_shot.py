# -*- coding: utf-8 -*-
"""开发自检：滚动到 03 板块，看罪名胶囊两列排布。"""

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

first = ui.suspects.rows[0]
first.charges.set("入室盗窃罪；拒捕罪；持有入室盗窃工具罪；持有赃物罪；破坏财物罪")
root.update_idletasks()

best = None
for frac in [i / 100 for i in range(0, 101, 2)]:
    ui.canvas.yview_moveto(frac)
    root.update_idletasks()
    root.update()
    dy = first.winfo_rooty() - root.winfo_rooty()
    if best is None or abs(dy - 220) < abs(best[1] - 220):
        best = (frac, dy)
ui.canvas.yview_moveto(best[0])
root.update_idletasks()
root.update()
print("frac", best[0], "dy", best[1])

root.attributes("-topmost", True)
root.update()
root.after(500, lambda: None)
root.update()

x, y = root.winfo_rootx(), root.winfo_rooty()
w, h = root.winfo_width(), root.winfo_height()
img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
out = os.path.join(ROOT, "示例输出", "罪名胶囊两列.png")
img.save(out)
print("saved", out, img.size)

root.after(150, root.destroy)
root.mainloop()
