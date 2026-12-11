# -*- coding: utf-8 -*-
"""开发自检：把 PDF 首页渲染成 PNG，便于肉眼检查版式。"""

import sys

from PySide6.QtCore import QSize
from PySide6.QtGui import QGuiApplication
from PySide6.QtPdf import QPdfDocument

pdf = sys.argv[1]
out = sys.argv[2]

app = QGuiApplication([])
doc = QPdfDocument(None)
doc.load(pdf)
print("pages:", doc.pageCount())
pt = doc.pagePointSize(0)
img = doc.render(0, QSize(int(pt.width() * 2.6), int(pt.height() * 2.6)))
img.save(out)
print("saved", out, img.width(), img.height())
