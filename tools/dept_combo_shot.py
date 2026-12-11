# -*- coding: utf-8 -*-
"""部门下拉（带搜索）与悬停淡入删除按钮的效果截图。"""
import os
import sys
import time
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import lapd_report_app as app  # noqa: E402


def tick(root, seconds=0.5):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.02)


def grab(root, left, top, right, bottom, name):
    full = ImageGrab.grab()
    sx = full.width / root.winfo_screenwidth()
    sy = full.height / root.winfo_screenheight()
    box = (int(left * sx), int(top * sy), int(right * sx), int(bottom * sy))
    img = full.crop(box)
    path = os.path.join(ROOT, "示例输出", name)
    img.save(path)
    print("saved", name, img.size, "scale", round(sx, 3))


root = tk.Tk()
root.tk.call("tk", "scaling", 1.25)
root.geometry("1400x820+40+10")
ui = app.ReportApp(root)
ui.fill_sample()
tick(root, 0.6)
ui.canvas.yview_moveto(0.12)
tick(root, 0.4)

rx0, ry0 = root.winfo_rootx(), root.winfo_rooty()
rw, rh = root.winfo_width(), root.winfo_height()

# 1) 悬停显示删除按钮
ui.officers.rows[0].event_generate("<Enter>")
tick(root, 0.45)
grab(root, rx0, ry0 + 300, rx0 + rw, ry0 + 560, "行悬停删除按钮.png")

# 2) 展开部门搜索面板并输入 Div
ui.dept_combo.open()
tick(root, 0.5)
ui.dept_combo.search.delete(0, tk.END)
ui.dept_combo.search.configure(fg=app.TEXT)
ui.dept_combo.search.insert(0, "Div")
ui.dept_combo._ph = False
ui.dept_combo._on_type(type("E", (), {"keysym": "v"})())
tick(root, 0.55)
pop = ui.dept_combo._popup
px, py = pop.winfo_rootx(), pop.winfo_rooty()
pw, ph = pop.winfo_width(), pop.winfo_height()
print("popup", pop.winfo_geometry(), "filtered", len(ui.dept_combo._filtered))
grab(root, px - 12, py - 74, px + pw + 12, py + ph + 10, "部门搜索下拉.png")

root.destroy()
