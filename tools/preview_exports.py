# -*- coding: utf-8 -*-
"""开发自检：用示例数据导出四种格式，便于检查版式（不参与打包）。"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import report_export as rx  # noqa: E402

SAMPLE = {
    "department": "侦探局 Detective Bureau",
    "case_no": "DR-2026-0001",
    "crime_type": "Burglary / Residential",
    "incident_dt": "2026-12-10 22:40",
    "report_dt": "2026-12-11 08:15",
    "location": "1240 W 3rd Street, Los Santos, San Andreas",
    "area": "Rampart Area",
    "officer_name": "M. Alvarez；D. Reyes",
    "officer_serial": "41267；41822",
    "victim": "J. Coleman (resident)（报案人）；R. Coleman (resident)（受害人）",
    "witness": "L. Park",
    "officers": [
        {"name": "M. Alvarez", "serial": "41267"},
        {"name": "D. Reyes", "serial": "41822"},
    ],
    "parties": [
        {"role": "报案人 Reporting Party", "name": "J. Coleman (resident)"},
        {"role": "受害人 Victim", "name": "R. Coleman (resident)"},
        {"role": "目击者 Witness", "name": "L. Park"},
    ],
    "suspects": [
        {"name": "Marcus Reed", "dob": "03/14/1998",
         "charges_list": ["入室盗窃罪 · (2)04", "拒捕罪 · (4)08"]},
        {"name": "Unknown male, 20s", "dob": "",
         "charges_list": ["持有入室盗窃工具罪 · (2)05"]},
    ],
    "property_info": "1 x silver laptop (approx. $1,200); rear door glass broken; "
                     "2008 Honda Civic, plate 8KJP219, visible in driveway.",
    "narrative": "At approximately 2240 hours, officers responded to a reported "
                 "residential burglary. The reporting party stated that she returned home "
                 "to find the rear sliding door shattered and several items missing. "
                 "A canvass of the immediate area was conducted; no suspects were located. "
                 "Physical evidence was collected and booked under DR-2026-0001.",
    "disposition": "Report taken. Detectives notified. Follow-up canvass scheduled; "
                   "security footage requested from the neighbor at 1236 W 3rd Street.",
    "watermark": "LSPD · 内部资料",
}

OUT = os.path.join(ROOT, "示例输出")
os.makedirs(OUT, exist_ok=True)
logo = os.path.join(ROOT, "assets", "seal.png")

for fmt in ("TXT", "DOCX", "PDF", "PNG"):
    path = os.path.join(OUT, f"示例报告_{fmt.lower()}{rx.EXPORTERS[fmt][0]}")
    rx.export_report(fmt, path, SAMPLE, logo)
    print(f"{fmt:5s} -> {path} ({os.path.getsize(path)} bytes)")

print(rx.build_text(SAMPLE)[:400])







