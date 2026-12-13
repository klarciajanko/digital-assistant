"""Keyboard and inline preview for the global search field."""
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QPainter, QPalette
from PySide6.QtWidgets import QLineEdit, QListWidget, QStyle, QStyleOptionFrame

from .search import completion_suffix, ranked_results


class SearchField(QLineEdit):
    def __init__(self, candidates, parent):
        super().__init__(parent)
        self.candidates = candidates
        self.results = []
        self.composing = False
        self.setObjectName('globalSearch')
        self.setAccessibleName('Global search')
        self.setAccessibleDescription('Up and Down select a result. Enter opens it. '
                                      'Tab accepts the inline suggestion. Escape dismisses results.')
        self.setPlaceholderText('Search pages, tools, shortcuts, notes and workspaces…')

        self.suggestions = QListWidget(parent)
        self.suggestions.setObjectName('searchSuggestions')
        self.suggestions.setAccessibleName('Search suggestions')
        self.suggestions.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.suggestions.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.suggestions.setUniformItemSizes(True)
        self.suggestions.itemClicked.connect(self.open_current)
        self.suggestions.currentRowChanged.connect(self.update_preview)
        self.suggestions.hide()
        self.textChanged.connect(self.refresh)
        self.cursorPositionChanged.connect(self.update_preview)
        self.selectionChanged.connect(self.update)

    def refresh(self):
        if not self.hasFocus() or not self.text().strip():
            self.dismiss()
            return
        self.results = ranked_results(self.text(), self.candidates())
        self.suggestions.clear()
        if not self.results:
            self.dismiss()
            return
        self.suggestions.addItems([f'{result.title}  ·  {result.kind}' for result in self.results])
        self.suggestions.setCurrentRow(0)
        self.suggestions.ensurePolished()
        row_height = self.suggestions.sizeHintForRow(0)
        self.suggestions.setFixedHeight(min(4, len(self.results)) * row_height + 8)
        self.suggestions.show()
        self.update()

    def dismiss(self):
        self.suggestions.hide()
        self.update()

    def update_preview(self, *_):
        self.update()

    def open_current(self, *_):
        row = self.suggestions.currentRow()
        if self.suggestions.isVisible() and 0 <= row < len(self.results):
            self.dismiss()
            self.results[row].open()

    def inline_suffix(self):
        # Qt cursor positions count UTF-16 code units, including surrogate pairs.
        text_length = len(self.text().encode('utf-16-le', errors='surrogatepass')) // 2
        if (not self.suggestions.isVisible() or self.composing or self.hasSelectedText()
                or self.cursorPosition() != text_length):
            return ''
        row = self.suggestions.currentRow()
        return completion_suffix(self.text(), self.results[row].title) if row >= 0 else ''

    def event(self, event):
        # QWidget handles Tab as focus traversal before delivering keyPressEvent.
        if (event.type() == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Tab
                and event.modifiers() == Qt.KeyboardModifier.NoModifier):
            suffix = self.inline_suffix()
            if suffix:
                self.insert(suffix)
                return True
        return super().event(event)

    def keyPressEvent(self, event):
        if (self.suggestions.isVisible() and not self.composing
                and event.modifiers() in (Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.KeypadModifier)):
            key = event.key()
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.open_current()
            elif key == Qt.Key.Key_Escape:
                self.dismiss()
            elif key in (Qt.Key.Key_Up, Qt.Key.Key_Down):
                step = -1 if key == Qt.Key.Key_Up else 1
                row = max(0, min(self.suggestions.currentRow() + step, len(self.results) - 1))
                self.suggestions.setCurrentRow(row)
                self.suggestions.scrollToItem(self.suggestions.currentItem())
            else:
                super().keyPressEvent(event)
                return
            event.accept()
            return
        super().keyPressEvent(event)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.refresh()

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.dismiss()

    def inputMethodEvent(self, event):
        self.composing = bool(event.preeditString())
        super().inputMethodEvent(event)
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        suffix = self.inline_suffix()
        if not suffix:
            return
        option = QStyleOptionFrame()
        self.initStyleOption(option)
        contents = self.style().subElementRect(QStyle.SubElement.SE_LineEditContents, option, self)
        painter = QPainter(self)
        painter.setClipRect(contents.adjusted(2, 0, -2, 0))
        painter.setPen(self.palette().color(QPalette.ColorRole.PlaceholderText))
        font = self.font()
        font.setItalic(True)
        painter.setFont(font)
        metrics = self.fontMetrics()
        baseline = contents.y() + (contents.height() - metrics.height() + 1) // 2 + metrics.ascent()
        painter.drawText(self.cursorRect().center().x() + 1, baseline, suffix)
