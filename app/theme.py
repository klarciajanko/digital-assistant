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
QFrame#sidebar { background: @side; border: none; }
QFrame#sidebar QLabel { background: transparent; }
QFrame#tile, QFrame#panel { background: @card; border: 1px solid transparent; border-radius: 14px; }
QFrame#tile QLabel, QFrame#panel QLabel { background: transparent; }
QFrame#panel QCheckBox { background: @card; }
QLabel#hero { font-size: 28px; font-weight: 600; }
QLabel#section { font-size: 17px; font-weight: 600; }
QLabel#muted { color: @muted; }
QLabel#logo { color: @accent; font-size: 16px; font-weight: 600; }
QLabel#tiletitle { font-size: 14px; font-weight: 500; }
QFrame#tile:hover, QFrame#tile:focus { border-color: @accent; }
QPushButton { background: @card; border: 1px solid @border; border-radius: 7px; padding: 7px 11px; }
QPushButton:hover { background: @hover; border-color: @accent; }
QPushButton:focus { border-color: @accent; }
QPushButton#primary { background: @primary; color: @onprimary; border: 1px solid @primary; font-weight: 600; }
QPushButton#primary:hover, QPushButton#primary:focus { border-color: @accent; }
QPushButton#nav { background: transparent; border: 1px solid transparent; padding: 8px; text-align: left; }
QPushButton#nav:checked { background: @select; color: @onselect; font-weight: 600; }
QPushButton#nav:hover { background: @hover; }
QPushButton#mini { padding: 4px 7px; background: transparent; border: 1px solid transparent; }
QPushButton#mini:hover, QPushButton#mini:focus { background: @hover; border-color: @accent; }
QPushButton#recent { text-align: left; background: transparent; border-color: transparent; padding: 7px 8px; }
QPushButton#recent:hover, QPushButton#recent:focus { background: @hover; border-color: @accent; }
QPushButton#link { background: transparent; border: 1px solid transparent; color: @accent; padding: 4px 7px; }
QPushButton#link:hover, QPushButton#link:focus { background: @hover; border-color: @accent; }
QFrame#launcherTile, QFrame#workspaceRow { background: transparent; border: 1px solid transparent; border-radius: 12px; }
QFrame#launcherTile:hover, QFrame#workspaceRow:hover { background: @hover; }
QFrame#launcherTile:focus, QFrame#workspaceRow:focus { border-color: @accent; background: @hover; }
QFrame#launcherTile QLabel, QFrame#workspaceRow QLabel, QFrame#widgetPanel QLabel { background: transparent; }
QFrame#widgetPanel { background: @card; border: none; border-radius: 16px; }
QLabel#launcherTitle { font-size: 13px; font-weight: 500; }
QLabel#dateLine { color: @muted; font-size: 13px; }
QLabel#agendaTitle { font-weight: 600; font-size: 15px; }
QLabel#agendaMeta { color: @muted; font-size: 13px; }
QTableWidget#repositories, QTableWidget#changedFiles { background: @card; border: none; selection-background-color: @select; selection-color: @onselect; }
QTableWidget#repositories QHeaderView::section, QTableWidget#changedFiles QHeaderView::section { background: @card; color: @muted; border: none; border-bottom: 1px solid @border; padding: 4px; }
QFrame#agendaRule { background: @border; border: none; }
QFrame#agendaMark { background: @accent; border-radius: 2px; }
QFrame#agendaBadge { background: @select; border-radius: 9px; }
QFrame#agendaBadge QLabel { color: @onselect; background: transparent; }
QLabel#agendaNumber { font-size: 17px; font-weight: 600; }
QLabel#agendaMonth { font-size: 11px; font-weight: 600; }
QCalendarWidget#monthPicker, QCalendarWidget#monthPicker QLabel,
QCalendarWidget#monthPicker QAbstractItemView { background: @card; border: none; outline: none; }
QCalendarWidget#monthPicker QToolButton { background: @bg; color: @accent; border: 1px solid transparent; border-radius: 9px; font-size: 21px; }
QCalendarWidget#monthPicker QToolButton:hover, QCalendarWidget#monthPicker QToolButton:focus { background: @hover; border-color: @accent; }
QDateEdit#calendarDate { border: 1px solid @border; border-radius: 9px; padding: 6px 8px; }
QDateEdit#calendarDate:focus { border-color: @accent; }
QDateEdit#calendarDate::drop-down { border: none; width: 25px; }
QLineEdit#globalSearch { border: 1px solid transparent; border-radius: 14px; padding: 10px 14px; }
QLineEdit#globalSearch:focus { border-color: @accent; }
QDialog QPushButton#primary { padding: 9px 14px; }
QPushButton:disabled { color: @muted; background: @side; border-color: @border; }
QLineEdit, QComboBox, QPlainTextEdit, QTextEdit, QDateEdit, QTimeEdit, QSpinBox, QListWidget { background: @field; border: 1px solid @border; border-radius: 7px; padding: 7px; selection-background-color: @select; selection-color: @onselect; }
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus, QListWidget:focus { border-color: @accent; }
QComboBox QAbstractItemView, QAbstractItemView { background: @field; color: @fg; selection-background-color: @select; selection-color: @onselect; }
QListWidget::item { padding: 8px; border-radius: 4px; }
QListWidget::item:selected { background: @select; color: @onselect; }
QListWidget#searchSuggestions { border-radius: 12px; padding: 3px; outline: none; }
QListWidget#searchSuggestions::item { padding: 4px 8px; }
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
