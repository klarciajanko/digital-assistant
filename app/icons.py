"""Small consistent outline icon set, drawn with the active theme colour."""
from PySide6.QtCore import Qt,QByteArray
from PySide6.QtGui import QIcon,QPixmap,QPainter
from PySide6.QtSvg import QSvgRenderer
from .theme import THEMES
from .dashboard import APP_COLOURS

PATHS={
 'Developer':'M8 6 L2 12 L8 18 M16 6 L22 12 L16 18 M14 4 L10 20',
 'Home':'M3 10 12 3 21 10 V21 H15 V14 H9 V21 H3 Z',
 'Calendar':'M4 5 H20 V21 H4 Z M8 3 V7 M16 3 V7 M4 10 H20 M8 14 H10 M14 14 H16 M8 17 H10',
 'Shortcuts':'M4 4 H10 V10 H4 Z M14 4 H20 V10 H14 Z M4 14 H10 V20 H4 Z M14 14 H20 V20 H14 Z',
 'Workspaces':'M3 7 H21 V20 H3 Z M8 7 V4 H16 V7 M3 12 H21 M10 12 V15 H14 V12',
 'Tools':'M14 4 A5 5 0 0 0 8 10 L3 15 A3 3 0 0 0 7 19 L12 14 A5 5 0 0 0 20 7 L16 11 L13 8 Z',
 'Settings':'M12 3 V6 M12 18 V21 M3 12 H6 M18 12 H21 M5.6 5.6 7.8 7.8 M16.2 16.2 18.4 18.4 M5.6 18.4 7.8 16.2 M16.2 7.8 18.4 5.6 M12 6 A6 6 0 1 0 12 18 A6 6 0 1 0 12 6 M12 9 A3 3 0 1 0 12 15 A3 3 0 1 0 12 9',
 'notes':'M5 3 H19 V16 L14 21 H5 Z M14 21 V16 H19 M8 8 H16 M8 12 H16',
 'event':'M4 5 H20 V21 H4 Z M8 3 V7 M16 3 V7 M4 10 H20 M9 15 H15 M12 12 V18',
 'workspace':'M5 3 H15 L19 7 V21 H5 Z M15 3 V7 H19 M8 11 H16 M8 15 H16',
 'calculator':'M5 3 H19 V21 H5 Z M8 6 H16 V10 H8 Z M8 14 H9 M15 14 H16 M8 18 H9 M15 18 H16',
 'activity':'M4 20 H20 M6 17 V12 H9 V17 Z M11 17 V7 H14 V17 Z M16 17 V3 H19 V17 Z',
 'karaoke':'M9 17 V6 L20 3 V14 M9 17 A3 2 0 1 1 3 17 A3 2 0 1 1 9 17 M20 14 A3 2 0 1 1 14 14 A3 2 0 1 1 20 14',
 'otj':'M2 9 12 4 22 9 12 14 Z M6 11 V17 Q12 21 18 17 V11 M22 9 V17',
 'Website':'M12 3 A9 9 0 1 0 12 21 A9 9 0 1 0 12 3 M3 12 H21 M12 3 Q5 12 12 21 Q19 12 12 3',
 'Folder':'M3 5 H10 L12 8 H21 V20 H3 Z',
 'Application':'M3 4 H21 V17 H3 Z M8 21 H16 M12 17 V21',
 'File':'M5 3 H15 L19 7 V21 H5 Z M15 3 V7 H19',
 'sidebar':'M3 4 H21 V20 H3 Z M9 4 V20 M6 8 H6 M6 12 H6',
}

def pixmap(name,theme,size=22):
    color=THEMES[theme]['accent']; path=PATHS.get(name,PATHS['File'])
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{path}" fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    renderer=QSvgRenderer(QByteArray(svg.encode())); p=QPixmap(size,size); p.fill(Qt.GlobalColor.transparent); painter=QPainter(p); renderer.render(painter); painter.end(); return p

def icon(name,theme,size=22): return QIcon(pixmap(name,theme,size))


def app_pixmap(name, size=46, colour=None):
    """Colourful rounded app icon with the same original outline glyph."""
    colour=colour or APP_COLOURS.get(name,APP_COLOURS['File'])
    path=PATHS.get(name,PATHS['File'])
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect x="0" y="0" width="48" height="48" rx="13" fill="{colour}"/><g transform="translate(10 10) scale(1.1667)"><path d="{path}" fill="none" stroke="white" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></g></svg>'
    renderer=QSvgRenderer(QByteArray(svg.encode())); p=QPixmap(size,size); p.fill(Qt.GlobalColor.transparent); painter=QPainter(p); renderer.render(painter); painter.end(); return p
