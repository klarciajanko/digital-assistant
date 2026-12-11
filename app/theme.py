"""Centralised colour tokens; no Qt import needed to load stored settings."""
DEFAULT_THEME = 'Soft Dark'
THEMES = {
    'Soft Dark': dict(bg='#292c36', side='#333744', card='#3c404e', field='#303440', fg='#f1f1f5', muted='#c2c6d3', accent='#c0a9f5', primary='#7252ae', hover='#4b5061', border='#555b6d', select='#514364', onselect='#f5edff', onprimary='#ffffff', dark=True),
    'Clean Light': dict(bg='#f5f6fa', side='#e9eaf1', card='#ffffff', field='#ffffff', fg='#292b36', muted='#626678', accent='#6a469f', primary='#7252ae', hover='#eee9f8', border='#cdd0dc', select='#e4d9f5', onselect='#462b78', onprimary='#ffffff', dark=False),
    'Sage': dict(bg='#e8eee8', side='#d9e3d9', card='#f5f8f3', field='#ffffff', fg='#304638', muted='#53685b', accent='#37684a', primary='#426e50', hover='#e0ebde', border='#b5c7b9', select='#cce1ce', onselect='#254c33', onprimary='#ffffff', dark=False),
    'Midnight Blue': dict(bg='#202c40', side='#28364d', card='#35455e', field='#29394f', fg='#edf2ff', muted='#c0cee3', accent='#a3c8ff', primary='#365f99', hover='#405674', border='#536985', select='#405b80', onselect='#edf5ff', onprimary='#ffffff', dark=True),
}


def stylesheet(name):
    t=THEMES[name]
    template='''
QWidget { background: @bg; color: @fg; font-size: 14px; }
QFrame#sidebar { background: @side; border-right: 1px solid @border; }
QFrame#sidebar QLabel { background: transparent; }
QFrame#tile, QFrame#panel { background: @card; border: 1px solid @border; border-radius: 10px; }
QFrame#tile QLabel, QFrame#panel QLabel { background: transparent; }
QLabel#hero { font-size: 27px; font-weight: 600; }
QLabel#section { font-size: 17px; font-weight: 600; }
QLabel#muted { color: @muted; }
QLabel#logo { color: @accent; font-size: 19px; font-weight: 600; }
QLabel#tiletitle { font-size: 15px; font-weight: 600; }
QFrame#tile:hover, QFrame#tile:focus { border-color: @accent; }
QPushButton { background: @card; border: 1px solid @border; border-radius: 7px; padding: 7px 11px; }
QPushButton:hover { background: @hover; border-color: @accent; }
QPushButton:focus { border-color: @accent; }
QPushButton#primary { background: @primary; color: @onprimary; border: 1px solid @primary; font-weight: 600; }
QPushButton#primary:hover, QPushButton#primary:focus { border-color: @accent; }
QPushButton#nav { background: transparent; border: 1px solid transparent; padding: 10px; text-align: left; }
QPushButton#nav:checked { background: @select; color: @onselect; font-weight: 600; }
QPushButton#nav:hover { border-color: @border; }
QPushButton#mini { padding: 4px 7px; background: transparent; border: 1px solid transparent; }
QPushButton#mini:hover, QPushButton#mini:focus { background: @hover; border-color: @accent; }
QPushButton#recent { text-align: left; }
QPushButton:disabled { color: @muted; background: @side; border-color: @border; }
QLineEdit, QComboBox, QPlainTextEdit, QTextEdit, QDateEdit, QTimeEdit, QSpinBox, QListWidget { background: @field; border: 1px solid @border; border-radius: 7px; padding: 7px; selection-background-color: @select; selection-color: @onselect; }
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus, QListWidget:focus { border-color: @accent; }
QComboBox QAbstractItemView, QAbstractItemView { background: @field; color: @fg; selection-background-color: @select; selection-color: @onselect; }
QListWidget::item { padding: 8px; border-radius: 4px; }
QListWidget::item:selected { background: @select; color: @onselect; }
QGroupBox { border: 1px solid @border; border-radius: 8px; margin-top: 12px; padding-top: 12px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: @bg; width: 8px; }
QScrollBar::handle:vertical { background: @border; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip { background: @card; color: @fg; border: 1px solid @border; padding: 4px; }
'''
    # Longer names first, so @onprimary and @primary are independent.
    for key in sorted(t,key=len,reverse=True):
        if key!='dark': template=template.replace('@'+key,t[key])
    return template


def apply_theme(app, name, window=None):
    from PySide6.QtGui import QColor, QPalette
    import sys, ctypes
    t=THEMES[name]
    palette=QPalette()
    for role,key in [('Window','bg'),('WindowText','fg'),('Base','field'),('AlternateBase','card'),('Text','fg'),('Button','card'),('ButtonText','fg'),('Highlight','select'),('HighlightedText','onselect'),('ToolTipBase','card'),('ToolTipText','fg'),('PlaceholderText','muted'),('Link','accent')]:
        palette.setColor(getattr(QPalette.ColorRole,role),QColor(t[key]))
    for role in ('Text','WindowText','ButtonText'):
        palette.setColor(QPalette.ColorGroup.Disabled,getattr(QPalette.ColorRole,role),QColor(t['muted']))
    app.setPalette(palette)
    app.setStyleSheet(stylesheet(name))
    if window is not None and sys.platform=='win32':
        try:
            enabled=ctypes.c_int(int(t['dark'])); hwnd=ctypes.c_void_p(int(window.winId()))
            for attribute in (20,19):
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd,attribute,ctypes.byref(enabled),ctypes.sizeof(enabled))==0: break
        except (AttributeError,OSError,ValueError): pass
