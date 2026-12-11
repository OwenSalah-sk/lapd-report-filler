# -*- coding: utf-8 -*-
"""打包入口。

    python app_entry.py          正常启动：从密文解出界面 / 渲染 / 保护模块
    python app_entry.py --dev    原作者调试：输密码后跑磁盘上的明文源码

密码摘要存在 protect.py，改密码跑 tools\\set_password.py。
"""

import sys


def _ask_password():
    import tkinter as tk
    from tkinter import simpledialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    pw = simpledialog.askstring("开发者验证", "请输入原作者密码：", show="*", parent=root)
    root.destroy()
    return pw


def main():
    dev = "--dev" in sys.argv
    import boot

    if dev:
        if getattr(sys, "frozen", False):
            import ctypes

            ctypes.windll.user32.MessageBoxW(
                None,
                "开发模式需要用源码运行：\n\npython app_entry.py --dev",
                "开发者模式",
                0x00000040,
            )
            return
        import protect

        if not protect.check_password(_ask_password()):
            protect._bail(
                "密码错误，已退出。\n\n如需使用本工具请联系原作者 %s。" % protect.AUTHOR,
                "开发者验证",
            )
            return
        protect.set_dev(True)
    else:
        boot.install()

    import protect
    import lapd_report_app

    lapd_report_app.main()


if __name__ == "__main__":
    main()
