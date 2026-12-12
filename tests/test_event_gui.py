import os
from unittest.mock import Mock
import pytest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
pytest.importorskip('PySide6')
from PySide6.QtCore import Qt, QTime
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from app.event_ui import EventDialog
from app.ui import MainWindow
from app.storage import Store
from app.theme import apply_theme, THEMES


@pytest.fixture
def window(tmp_path):
    app = QApplication.instance() or QApplication([])
    app.setStyle('Fusion')
    w = MainWindow(Store(tmp_path/'settings.json'))
    w.show()
    app.processEvents()
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()


@pytest.mark.parametrize('theme', THEMES)
def test_presets(window, theme):
    apply_theme(QApplication.instance(), theme)
    dialog = EventDialog(window)
    dialog.show()
    QApplication.processEvents()
    assert dialog.preset.count() == 9
    assert dialog.start.time().addSecs(3600) == dialog.end.time()
    dialog.preset.setCurrentText('Birthday')
    dialog.title.setText('Birthday')
    dialog.submit.click()
    QApplication.processEvents()
    assert dialog.first.isVisible()
    assert not dialog.start.isVisible() and dialog.repeat.currentText() == 'Yearly'
    dialog.back.click()
    dialog.preset.setCurrentText('Holiday')
    assert dialog.first.date().daysTo(dialog.last.date()) == 1
    day = dialog.first.date().addDays(10)
    dialog.first.setDate(day)
    assert dialog.last.date() == day.addDays(1)
    for index, hour in [(3, 9), (4, 13)]:
        dialog.preset.setCurrentIndex(index)
        assert dialog.first.date() == day
        assert dialog.start.time() == QTime(hour, 0)
        assert dialog.end.time() == QTime(hour + 4, 0)
    dialog.submit.click()
    dialog.more.click()
    QApplication.processEvents()
    assert dialog.description.isVisible()
    dialog.submit.click()
    assert dialog.stack.currentIndex() == 3
    dialog.submit.click()
    assert 'Settings' in dialog.status.text()
    dialog.reject()


def test_preset_edit(window):
    editor = EventDialog(window, editing=True)
    editor.preset.setCurrentIndex(3)
    editor.start.setTime(QTime(8, 30))
    editor.submit.click()
    event = EventDialog(window)
    event.preset.setCurrentIndex(3)
    assert event.start.time() == QTime(8, 30)


def test_review_and_save(window, monkeypatch):
    service = window.calendar.service
    service.tokens.path.parent.mkdir(exist_ok=True)
    service.tokens.path.write_bytes(b'dummy')
    create = Mock(return_value='Confirmed by fake service')
    monkeypatch.setattr(service, 'create', create)
    dialog = EventDialog(window)
    dialog.show()
    dialog.title.setText('Test')
    dialog.submit.click()
    dialog.submit.click()
    assert 'Test' in dialog.review.text()
    dialog.back.click()
    assert dialog.stack.currentIndex() == 1
    create.assert_not_called()
    dialog.submit.click()
    QTest.keyClick(dialog, Qt.Key.Key_Return)
    QTest.mouseDClick(dialog.submit, Qt.MouseButton.LeftButton)
    create.assert_not_called()
    dialog.submit.click()
    dialog.submit.click()
    for _ in range(100):
        QTest.qWait(10)
        if not dialog.saving:
            break
    create.assert_called_once()
    assert dialog.result() == dialog.DialogCode.Accepted
    assert window.status.text() == 'Confirmed by fake service'


def test_optional_route_preserves_draft(window):
    dialog = EventDialog(window)
    dialog.show()
    QApplication.processEvents()
    assert not dialog.first.isVisible() and not dialog.back.isVisible()
    dialog.submit.click()
    assert dialog.stack.currentIndex() == 0 and 'name' in dialog.status.text()
    dialog.title.setText('Study')
    dialog.submit.click()
    dialog.start.setTime(QTime(9, 30))
    dialog.end.setTime(QTime(8, 30))
    dialog.more.click()
    assert dialog.stack.currentIndex() == 1 and 'End' in dialog.status.text()
    dialog.end.setTime(QTime(11, 0))
    dialog.more.click()
    dialog.location.setText('Library')
    dialog.description.setPlainText('Read <chapter 1>')
    dialog.repeat.setCurrentText('Weekly')
    dialog.reminder.setCurrentText('At start')
    dialog.submit.click()
    before = dialog.payload()
    for text in ('Library', 'Read <chapter 1>', 'weekly', 'At start', '09:30', '11:00'):
        assert text in dialog.review.text()
    for stage in [2, 1, 0]:
        dialog.back.click()
        assert dialog.stack.currentIndex() == stage
    dialog.submit.click()
    dialog.submit.click()
    assert dialog.stack.currentIndex() == 3 and dialog.payload() == before
    dialog.cancel.click()
    assert not dialog.isVisible()
