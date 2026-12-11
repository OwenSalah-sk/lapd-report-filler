# -*- coding: utf-8 -*-
"""开发自检：空表单（无嫌疑人）时四格式的呈现。"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import report_export as rx  # noqa: E402

DATA = {
    "case_no": "",
    "crime_type": "",
    "incident_dt": "",
    "report_dt": "",
    "location": "",
    "area": "",
    "officer_name": "",
    "officer_serial": "",
    "victim": "",
    "witness": "",
    "property_info": "",
    "narrative": "",
    "disposition": "",
    "department": "中央行动局 Central Bureau",
    "suspects": [],
    "generated_at": "",
}

out = os.path.join(ROOT, "示例输出")
logo = os.path.join(ROOT, "assets", "seal.png")
for fmt, (ext, _fn) in rx.EXPORTERS.items():
    path = os.path.join(out, "空白模板" + ext)
    rx.export_report(fmt, path, DATA, logo)
    print(fmt, os.path.getsize(path))


