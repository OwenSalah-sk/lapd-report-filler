# -*- coding: utf-8 -*-
"""人员 / 当事人板块自检：增删、数据合并、四格式导出、04-05 板块截图。"""
import os
import sys
import tkinter as tk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import lapd_report_app as app  # noqa: E402

fails = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name, extra)
    if not ok:
        fails.append(name)


root = tk.Tk()
root.tk.call("tk", "scaling", 1.25)
ui = app.ReportApp(root)
root.update()

check("人员编辑器存在", hasattr(ui, "officers") and len(ui.officers.rows) == 1)
check("当事人编辑器存在", hasattr(ui, "parties") and len(ui.parties.rows) == 1)

ui.officers.rows[0].fill("M. Alvarez", "41267")
ui.officers.add_row(focus=False).fill("D. Reyes", "41822")
ui.parties.rows[0].fill("报案人 Reporting Party", "J. Coleman")
ui.parties.add_row(focus=False).fill("受害人 Victim", "R. Coleman")
ui.parties.add_row(focus=False).fill("目击者 Witness", "L. Park")
root.update()

data = ui.collect()
check("多名警员合并", "Alvarez" in data["officer_name"] and "Reyes" in data["officer_name"], data["officer_name"])
check("警号合并", "41267" in data["officer_serial"] and "41822" in data["officer_serial"], data["officer_serial"])
check("受害人列含身份", "报案人" in data["victim"] and "受害人" in data["victim"], data["victim"])
check("目击者单列", data["witness"] == "L. Park", data["witness"])

# 罪名输入框可输入
cf = ui.suspects.rows[0].charges
cf._clear_placeholder()
cf.entry.insert(0, "盗窃")
cf._matches = cf._filter("盗窃")
check("罪名可输入并联想", len(cf._matches) >= 3, str([m["zh"] for m in cf._matches[:3]]))
cf._accept()
root.update()
check("罪名可落标签", len(cf.tags) == 1, cf.get())

data = ui.collect()
tmp = os.path.join(os.environ.get("TEMP", "."), "people_check")
sizes = {}
for fmt in ("pdf", "png", "txt", "docx"):
    path = f"{tmp}.{fmt}"
    app.rx.export_report(fmt, path, data, app.resource_path(os.path.join("assets", "seal_400.png")))
    sizes[fmt] = os.path.getsize(path)
check("四格式导出", all(v > 800 for v in sizes.values()), str(sizes))

txt = open(f"{tmp}.txt", encoding="utf-8-sig").read()
check("TXT 含多名警员", "Alvarez" in txt and "Reyes" in txt)
check("TXT 含受害人身份", "报案人" in txt)

# 删除一行
ui.officers.remove_row(ui.officers.rows[-1])
root.update()
check("人员可删除", len(ui.officers.rows) == 1, str(len(ui.officers.rows)))

# 04 / 05 板块截图
ui.canvas.yview_moveto(1)
root.update()
root.attributes("-topmost", True)
root.update()
x, y = root.winfo_rootx(), root.winfo_rooty()
w, h = root.winfo_width(), root.winfo_height()
out = os.path.join(ROOT, "示例输出", "04当事人板块.png")
ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(out)
print("saved", out)

root.after(150, root.destroy)
root.mainloop()
print("OK" if not fails else f"FAIL {len(fails)}: {fails}")

