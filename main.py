import sys
import ctypes
from PySide6.QtWidgets import QApplication,QMessageBox
from app.storage import Store
from app.theme import STYLE
from app.ui import MainWindow

def main():
    app=QApplication(sys.argv); app.setStyle('Fusion'); app.setStyleSheet(STYLE)
    try: store=Store(); store.save(); window=MainWindow(store)
    except Exception as e:
        QMessageBox.critical(None,'Digital Assistant — startup failed',str(e)); return 1
    window.show()
    # Windows 11 / supported Windows 10 builds: best-effort dark native title bar.
    if sys.platform == 'win32':
        try:
            enabled = ctypes.c_int(1)
            hwnd = ctypes.c_void_p(int(window.winId()))
            for attribute in (20, 19):
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(enabled), ctypes.sizeof(enabled)) == 0:
                    break
        except (AttributeError, OSError, ValueError):
            pass
    return app.exec()

if __name__=='__main__': sys.exit(main())
