import sys
from PySide6.QtWidgets import QApplication,QMessageBox
from PySide6.QtGui import QFont,QFontDatabase
from app.storage import Store
from app.theme import apply_theme
from app.ui import MainWindow


def main():
    app=QApplication(sys.argv)
    app.setStyle('Fusion')
    families=set(QFontDatabase.families())
    font=next((name for name in ('Segoe UI Variable Text','Segoe UI Variable','Segoe UI','Noto Sans','DejaVu Sans') if name in families),app.font().family())
    app.setFont(QFont(font,10))
    try:
        store=Store(); store.save()
        apply_theme(app,store.data['theme'])
        window=MainWindow(store)
    except Exception as e:
        QMessageBox.critical(None,'Digital Assistant — startup failed',str(e)); return 1
    window.show()
    apply_theme(app,store.data['theme'],window)
    return app.exec()

if __name__=='__main__': sys.exit(main())
