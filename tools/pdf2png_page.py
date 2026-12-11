# -*- coding: utf-8 -*-
"""开发自检：把 PDF 指定页（默认第 2 页）渲染成 PNG。"""

import sys

from PySide6.QtCore import QSize
from PySide6.QtGui import QGuiApplication
from PySide6.QtPdf import QPdfDocument

pdf = sys.argv[1]
out = sys.argv[2]
page = int(sys.argv[3]) if len(sys.argv) > 3 else 1

app = QGuiApplication([])
doc = QPdfDocument(None)
doc.load(pdf)
print("pages:", doc.pageCount())
pt = doc.pagePointSize(page)
img = doc.render(page, QSize(int(pt.width() * 2.2), int(pt.height() * 2.2)))
img.save(out)
print("saved", out, img.width(), img.height())
