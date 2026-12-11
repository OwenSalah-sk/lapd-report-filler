# -*- coding: utf-8 -*-
"""罪名多选标签自检：联想、选中、删除、导出编号。"""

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

cf = ui.suspects.rows[0].charges
check("库条目数", len(cf.library) >= 80, str(len(cf.library)))

cf._on_focus_in()
root.update()
check("点击即列出全部罪名", len(cf._matches) == len(cf.library), str(len(cf._matches)))
check("列表可滚动", len(cf._matches) > cf.VISIBLE, "%d > %d" % (len(cf._matches), cf.VISIBLE))
check("列表避让输入法", cf.GAP >= 40, str(cf.GAP))

root.update()
placed = cf._popup.winfo_rootx() > 0 and cf._popup.winfo_rooty() > 0
check("浮层定位后才显示", placed, "%d,%d" % (cf._popup.winfo_rootx(), cf._popup.winfo_rooty()))

ui.fields["case_no"].canvas.event_generate("<Button-1>")
root.update()
check("点空白关闭列表", not cf._matches, str(len(cf._matches)))

cf._clear_placeholder()
cf.entry.insert(0, "盗窃")
cf._matches = cf._filter("盗窃")
cf._active = 0
cf._show_popup()
root.update()
check("联想命中「盗窃」", len(cf._matches) >= 3, str([m["zh"] for m in cf._matches[:4]]))

# 截图候选浮层
root.attributes("-topmost", True)
root.update()
pop = cf._popup
px, py = pop.winfo_rootx(), pop.winfo_rooty()
pw, ph = pop.winfo_width(), pop.winfo_height()
pad = 24
back = tk.Toplevel(root)
back.overrideredirect(True)
back.configure(bg="#FFFFFF")
back.geometry(f"{pw + pad * 2}x{ph + pad * 2}+{px - pad}+{py - pad}")
back.lift()
pop.lift()
pop.attributes("-topmost", True)
root.update()
out = os.path.join(ROOT, "示例输出", "罪名联想.png")
ImageGrab.grab(bbox=(px - pad, py - pad, px + pw + pad, py + ph + pad)).save(out)
print("saved", out)

cf._accept()
root.update()
check("回车写入标签", len(cf.tags) == 1, cf.get())

cf._clear_placeholder()
cf.entry.insert(0, "武器")
cf._matches = cf._filter("武器")
cf._active = 0
cf._show_popup()
cf._accept()
root.update()
check("第二条标签", len(cf.tags) == 2, cf.get())
check("payload 带条款号", "(" in cf.payload()[1], str(cf.payload()))

cf.remove_at(0)
root.update()
check("删除第一条", len(cf.tags) == 1, cf.get())

cf._clear_placeholder()
cf.entry.insert(0, "自造罪名XYZ")
cf._matches = cf._filter("自造罪名XYZ")
check("库里没有则无候选", len(cf._matches) == 0)
cf._accept()
root.update()
check("自由输入成标签", cf.tags[-1].get("zh") == "自造罪名XYZ", cf.get())

data = ui.collect()
check("数据里有 charges_list", bool(data["suspects"] and data["suspects"][0].get("charges_list")),
      str(data["suspects"][:1]))

tmp = os.path.join(os.environ.get("TEMP", "."), "charge_check")
paths = {}
for fmt in ("pdf", "png", "txt", "docx"):
    p = f"{tmp}.{fmt}"
    app.rx.export_report(fmt, p, data, app.resource_path(os.path.join("assets", "seal_400.png")))
    paths[fmt] = os.path.getsize(p)
check("四格式导出", all(v > 800 for v in paths.values()), str(paths))

txt = open(f"{tmp}.txt", encoding="utf-8-sig").read()
check("TXT 里罪名带条款号", "(1)03" in txt or "(2)" in txt)

root.after(150, root.destroy)
root.mainloop()
print("OK" if not fails else f"FAIL {len(fails)}: {fails}")




