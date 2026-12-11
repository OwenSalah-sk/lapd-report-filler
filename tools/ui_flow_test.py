# -*- coding: utf-8 -*-
"""开发自检：表单→数据→日历→嫌疑人→四格式导出（不参与打包）。"""

import os
import sys
import tempfile
import tkinter as tk
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import lapd_report_app as app  # noqa: E402
import report_export as rx  # noqa: E402

ok = []
bad = []


def check(name, cond, detail=""):
    (ok if cond else bad).append(name)
    print(("PASS " if cond else "FAIL ") + name + ("  " + detail if detail else ""))


def walk(widget):
    for child in widget.winfo_children():
        yield child
        yield from walk(child)


root = tk.Tk()
root.tk.call("tk", "scaling", 1.2)
ui = app.ReportApp(root)
root.update()

# 1. 常规字段
ui.fields["case_no"].set("DR-2026-7788")
ui.fields["crime_type"].set("Robbery / Street")
ui.fields["narrative"].set("Line one.\nLine two.")
root.update()
data = ui.collect()
check("collect case_no", data["case_no"] == "DR-2026-7788", data["case_no"])
check("collect narrative multiline", "Line two." in data["narrative"])

# 2. 日期：非法值不伪造
ui.incident.date_input.set("13/45/2026")
ui.incident.sync_caption()
check("invalid date caption", "——" in ui.incident.caption.cget("text"),
      ui.incident.caption.cget("text"))
ui.incident.date_input.set("2026-07-04")
ui.incident._on_date_changed()
check("iso date normalized", ui.incident.date_input.get() == "07/04/2026",
      ui.incident.date_input.get())
ui.incident.time_input.set("940")
check("time normalized", ui.incident.get().endswith("09:40"), ui.incident.get())

# 3. 日历：点 25 号
ui.incident.open_calendar()
for _ in range(5):
    root.update()
popup = next((w for w in walk(root) if isinstance(w, app.CalendarPopup)), None)
check("calendar popup opened", popup is not None)
if popup:
    expect = f"{popup.view.month:02d}/25/{popup.view.year}"
    cell = next(c for c in popup.cells if c.cget("text") == "25")
    cell.event_generate("<Button-1>", x=3, y=3)
    root.update()
    check("calendar pick writes date", ui.incident.date_input.get() == expect,
          ui.incident.date_input.get())
    check("calendar closed after pick",
          not any(isinstance(w, app.CalendarPopup) for w in walk(root)))

# 3b. 日历「今天」按钮
ui.incident.date_input.set("03/04/2025")
ui.incident.open_calendar()
for _ in range(5):
    root.update()
popup = next((w for w in walk(root) if isinstance(w, app.CalendarPopup)), None)
if popup:
    today_txt = date.today().strftime("%m/%d/%Y")
    popup._pick_today()
    root.update()
    check("calendar today button writes today", ui.incident.date_input.get() == today_txt,
          ui.incident.date_input.get())
    check("calendar today closes popup",
          not any(isinstance(w, app.CalendarPopup) for w in walk(root)))
else:
    check("calendar today button available", False)

# 4. 嫌疑人增删
base = len(ui.suspects.rows)
ui.suspects.add_row(focus=False)
check("add suspect row", len(ui.suspects.rows) == base + 1)
ui.suspects.rows[-1].fill("Test Person", "2/3/1990", "Testing")
ui.suspects.rows[-1].dob.widget.event_generate("<FocusIn>")
root.update()
ui.suspects.rows[-1].dob.widget.event_generate("<FocusOut>")
root.update()
row = ui.suspects.rows[-1]
row.dob.widget.event_generate("<FocusOut>")
root.update()
check("suspect dob normalized on blur", row.dob.get() == "02/03/1990", row.dob.get())
susp = ui.suspects.data()
check("suspect payload", susp and susp[-1]["name"] == "Test Person", str(susp[-1:]))
ui.suspects.remove_row(ui.suspects.rows[-1])
check("remove suspect row", len(ui.suspects.rows) == base, str(len(ui.suspects.rows)))

# 5. 部门列表
check("department count", len(rx.DEPARTMENTS) == 8, str(len(rx.DEPARTMENTS)))
ui.dept_var.set(rx.DEPARTMENTS[3])
check("department in data", ui.collect()["department"] == rx.DEPARTMENTS[3])

# 6. 四格式导出
ui.fill_sample()
data = ui.collect()
tmp = tempfile.mkdtemp(prefix="lapd_")
for fmt, (ext, _func) in rx.EXPORTERS.items():
    path = os.path.join(tmp, "check" + ext)
    try:
        rx.export_report(fmt, path, data, ui.logo_path)
        size = os.path.getsize(path)
        check(f"export {fmt}", size > 2000, f"{size} bytes")
    except Exception as exc:  # noqa: BLE001
        check(f"export {fmt}", False, repr(exc))
    print("   ", path)

print("\nOK", len(ok), "FAIL", len(bad))
root.destroy()
sys.exit(1 if bad else 0)

