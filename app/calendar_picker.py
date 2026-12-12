"""Shared month popup for the agenda and the event editor."""
from PySide6.QtCore import QDate, QRect, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QTextCharFormat
from PySide6.QtWidgets import QCalendarWidget, QDateEdit, QHBoxLayout, QLabel, QToolButton

from .theme import THEMES
from .icons import pixmap


class MonthPicker(QCalendarWidget):
    def __init__(self, theme):
        super().__init__()
        self.colours = THEMES[theme]
        self.setObjectName('monthPicker')
        self.setFirstDayOfWeek(Qt.DayOfWeek.Monday)
        self.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.setNavigationBarVisible(False)
        self.setGridVisible(False)
        header = QTextCharFormat()
        header.setForeground(QColor(self.colours['muted']))
        header.setBackground(QColor(self.colours['card']))
        self.setHeaderTextFormat(header)
        for day in (Qt.DayOfWeek.Saturday, Qt.DayOfWeek.Sunday):
            self.setWeekdayTextFormat(day, header)

        bar = QHBoxLayout()
        self.caption = QLabel()
        self.caption.setObjectName('section')
        bar.addWidget(self.caption, 1)
        for text, name, move in [('‹', 'Previous month', self.showPreviousMonth),
                                 ('›', 'Next month', self.showNextMonth)]:
            button = QToolButton()
            button.setText(text)
            button.setAccessibleName(name)
            button.setToolTip(name)
            button.setFixedSize(32, 32)
            button.clicked.connect(move)
            bar.addWidget(button)
        self.layout().insertLayout(0, bar)
        self.layout().setContentsMargins(14, 10, 14, 12)
        self.layout().setSpacing(6)
        self.currentPageChanged.connect(self.display_month)
        self.display_month(self.yearShown(), self.monthShown())
        self.setMinimumSize(320, 306)

    def sizeHint(self):
        return super().sizeHint().expandedTo(QSize(320, 306))

    def display_month(self, year, month):
        self.caption.setText(self.locale().toString(QDate(year, month, 1), 'MMMM yyyy'))

    def paintCell(self, painter, rect, day):
        colours = self.colours
        selected = day == self.selectedDate()
        today = day == QDate.currentDate()
        outside = day.month() != self.monthShown()
        painter.save()
        painter.setRenderHint(painter.RenderHint.Antialiasing)
        painter.fillRect(rect, QColor(colours['card']))
        if selected or today:
            size = min(rect.width(), rect.height()) - 4
            badge = QRect(rect)
            badge.setSize(QSize(size, size))
            badge.moveCenter(rect.center())
            painter.setPen(QColor(colours['primary' if selected else 'accent']))
            if selected:
                painter.setBrush(QColor(colours['primary']))
            painter.drawRoundedRect(badge, 9, 9)
        ink = 'onprimary' if selected else 'muted' if outside else 'fg'
        painter.setPen(QColor(colours[ink]))
        font = painter.font()
        font.setBold(selected or today)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(day.day()))
        painter.restore()


class CalendarDateEdit(QDateEdit):
    def __init__(self, theme):
        super().__init__()
        self.glyph = pixmap('Calendar', theme, 18)
        self.setObjectName('calendarDate')
        self.setDisplayFormat('ddd d MMM yyyy')
        self.setCalendarPopup(True)
        self.setCalendarWidget(MonthPicker(theme))
        self.setKeyboardTracking(False)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.drawPixmap(self.width() - 24, (self.height() - 18) // 2, self.glyph)
        painter.end()
