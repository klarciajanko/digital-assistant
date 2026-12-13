import os
import shutil
import subprocess

import pytest
from app.git_dashboard import ChangedFile, github_url, scan
from app.storage import Store

pytestmark = pytest.mark.skipif(not shutil.which('git'), reason='Git required')


def git(path, *args):
    return subprocess.run(['git', '-c', 'user.name=Example', '-c', 'user.email=test@example.invalid',
                           '-c', 'commit.gpgsign=false', '-c', 'core.hooksPath=NUL' if os.name=='nt'
                           else 'core.hooksPath=/dev/null', '-C', str(path), *args],
                          check=True, capture_output=True)


def test_local_scan(tmp_path):
    repo = tmp_path/'group'/'demo project'
    repo.mkdir(parents=True)
    git(repo, 'init', '-b', 'main')
    ignored = tmp_path/'node_modules'/'example'
    ignored.mkdir(parents=True)
    git(ignored, 'init')
    assert scan(tmp_path)[0][0].commit == 'No commits yet'
    (repo/'notes.txt').write_text('one')
    git(repo, 'add', 'notes.txt')
    git(repo, 'commit', '-m', 'First change')
    git(repo, 'remote', 'add', 'origin', 'https://github.com/example/project.git')
    git(repo, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
    git(repo, 'branch', '--set-upstream-to=origin/main', 'main')
    git(repo, 'config', 'i18n.logOutputEncoding', 'ISO-8859-1')
    (repo/'notes.txt').write_text('two')
    git(repo, 'commit', '-am', 'Café update')
    (repo/'notes.txt').write_text('three')
    (repo/'new.txt').write_text('new')
    index = repo/'.git'/'index'
    before = index.read_bytes(), index.stat().st_mtime_ns
    repos, skipped = scan(tmp_path)
    assert len(repos) == 1 and skipped == 0
    info = repos[0]
    assert info.path == repo and info.branch == 'main' and info.changes == 2
    assert info.tracking == 'origin/main · 1 ahead / 0 behind'
    assert 'Café update' in info.commit
    assert (index.read_bytes(), index.stat().st_mtime_ns) == before
    git(repo, 'update-ref', '-d', 'refs/remotes/origin/main')
    assert scan(repo)[0][0].tracking == 'origin/main · counts unavailable'
    git(repo, 'checkout', '--detach')
    assert scan(repo)[0][0].branch.startswith('Detached ')


def test_scan_validates_repository_root_and_supports_linked_worktrees(tmp_path):
    repo = tmp_path/'main'
    repo.mkdir()
    git(repo, 'init', '-b', 'main')
    git(repo, 'commit', '--allow-empty', '-m', 'Initial commit')
    group = repo/'group'
    invalid = group/'invalid'
    (invalid/'.git').mkdir(parents=True)
    linked = group/'linked'
    git(repo, 'worktree', 'add', '-b', 'linked', str(linked))

    repos, skipped = scan(group)
    assert skipped == 0
    by_path = {info.path: info for info in repos}
    assert by_path[invalid].error == 'Git could not read this working tree.'
    assert by_path[linked].branch == 'linked' and not by_path[linked].error


def test_scan_lists_changes_and_keeps_rename_source_separate(tmp_path):
    git(tmp_path, 'init', '-b', 'main')
    for name in ('edit.txt', '# branch.head café.txt', 'delete.txt', '.gitignore'):
        (tmp_path/name).write_text('ignored.txt\n' if name == '.gitignore' else 'original')
    git(tmp_path, 'add', '.')
    git(tmp_path, 'commit', '-m', 'Original files')
    (tmp_path/'edit.txt').write_text('staged')
    (tmp_path/'added.txt').write_text('new staged file')
    git(tmp_path, 'add', 'edit.txt', 'added.txt')
    (tmp_path/'edit.txt').write_text('edited after staging')
    (tmp_path/'delete.txt').unlink()
    git(tmp_path, 'mv', '# branch.head café.txt', 'renamed file.txt')
    (tmp_path/'untracked file.txt').write_text('new unstaged file')
    (tmp_path/'ignored.txt').write_text('ignored')

    repo = scan(tmp_path)[0][0]
    assert not repo.error and repo.branch == 'main'
    assert repo.changes == 5
    assert set(repo.changed_files) == {
        ChangedFile('edit.txt', 'MM'),
        ChangedFile('added.txt', 'A.'),
        ChangedFile('delete.txt', '.D'),
        ChangedFile('renamed file.txt', 'R.', '# branch.head café.txt'),
        ChangedFile('untracked file.txt', '??'),
    }


def test_scan_lists_unmerged_files(tmp_path):
    git(tmp_path, 'init', '-b', 'main')
    file = tmp_path/'conflict.txt'
    file.write_text('base\n')
    git(tmp_path, 'add', 'conflict.txt')
    git(tmp_path, 'commit', '-m', 'Base')
    git(tmp_path, 'checkout', '-b', 'other')
    file.write_text('other\n')
    git(tmp_path, 'commit', '-am', 'Other edit')
    git(tmp_path, 'checkout', 'main')
    file.write_text('main\n')
    git(tmp_path, 'commit', '-am', 'Main edit')
    with pytest.raises(subprocess.CalledProcessError, match='non-zero exit status 1'):
        git(tmp_path, 'merge', 'other')

    repo = scan(tmp_path)[0][0]
    assert not repo.error and repo.changes == 1
    assert repo.changed_files == (ChangedFile('conflict.txt', 'UU'),)


def test_unsafe_and_supported_remotes():
    assert github_url('git@github.com:owner/project.git') == 'https://github.com/owner/project'
    assert github_url('https://github.com/a/b') == 'https://github.com/a/b'
    for url in ['https://user:secret@github.com/a/b', 'https://github.com.example/a/b',
                'https://github.com/a/..', 'file:///example']:
        assert not github_url(url)


def test_developer_page(tmp_path, monkeypatch):
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PySide6.QtWidgets import QApplication, QFileDialog
    from PySide6.QtTest import QTest
    from app.ui import MainWindow
    from app.developer_ui import DeveloperPanel
    app = QApplication.instance() or QApplication([])
    projects = tmp_path/'Projects'
    repo = projects/'Example'
    repo.mkdir(parents=True)
    git(repo, 'init', '-b', 'main')
    git(repo, 'remote', 'add', 'origin', 'https://github.com/example/project.git')
    store = Store(tmp_path/'settings.json')
    store.save()
    window = MainWindow(store)
    window.resize(760, 500)
    window.show()
    try:
        window.navigate('Developer')
        app.processEvents()
        panel = window.findChild(DeveloperPanel)
        assert panel.isVisible() and not panel.table.isVisible()
        assert window.git_dashboard.root is None and not panel.refresh.isEnabled()
        assert 'Choose the folder' in panel.message.text()
        original_settings = store.path.read_bytes()
        monkeypatch.setattr(QFileDialog, 'getExistingDirectory', lambda *args: str(projects))
        panel.choose.click()
        assert Store(store.path).data['projects_folder'] == str(projects)
        assert store.path.with_name('settings.before-developer.json').read_bytes() == original_settings
        for _ in range(500):
            QTest.qWait(10)
            if not window.git_dashboard.busy:
                break
        app.processEvents()
        assert panel.refresh.isEnabled() and panel.table.rowCount() == 1 and panel.github.isVisible()
        QTest.qWait(80)
        assert panel.table.item(0, 0).text() == 'Example'
        assert 'No commits yet' in panel.detail.text()
        assert panel.files_message.isVisible() and panel.files_message.text() == 'No changed files.'
        assert not panel.files.isVisible()
        assert panel.width() <= window.width() - window.sidebar.width()
        assert panel.code.y() == panel.github.y()
        opened = []
        monkeypatch.setattr('app.developer_ui.launch_resource', opened.append)
        panel.code.click()
        panel.github.click()
        assert [r['target'] for r in opened] == [str(repo), 'https://github.com/example/project']
        panel.table.clearSelection()
        app.processEvents()
        assert not panel.detail.isVisible() and not panel.code.isVisible() and not panel.github.isVisible()
        assert not panel.files_title.isVisible() and not panel.files_message.isVisible()
        opened.clear()
        panel.launch('VS Code project')
        assert not opened
    finally:
        window.close()
        window.deleteLater()
        app.processEvents()


def test_developer_changed_files_follow_selection_and_refresh(tmp_path):
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PySide6.QtWidgets import QApplication
    from PySide6.QtTest import QTest
    from app.ui import MainWindow
    from app.developer_ui import DeveloperPanel

    app = QApplication.instance() or QApplication([])
    changed, clean, invalid = (tmp_path/name for name in ('Changed', 'Clean', 'Invalid'))
    (invalid/'.git').mkdir(parents=True)
    for repo in (changed, clean):
        repo.mkdir()
        git(repo, 'init', '-b', 'main')
    file = changed/'café & notes.txt'
    file.write_text('staged')
    git(changed, 'add', file.name)
    file.write_text('edited after staging')
    store = Store(tmp_path/'settings.json')
    store.set_projects_folder(str(tmp_path))
    window = MainWindow(store)
    window.resize(760, 500)
    window.show()
    window.navigate('Developer')
    panel = window.findChild(DeveloperPanel)

    def rescan():
        panel.refresh.click()
        for _ in range(500):
            QTest.qWait(10)
            if not window.git_dashboard.busy:
                break
        app.processEvents()
        assert not window.git_dashboard.busy

    try:
        rescan()
        assert panel.files.isVisible() and not panel.files_message.isVisible()
        assert panel.files.rowCount() == 1 and panel.table.item(0, 2).text() == '1'
        assert panel.files.item(0, 0).text() == file.name
        assert panel.files.item(0, 1).text() == 'Staged: Added · Unstaged: Modified'
        assert panel.files.width() <= panel.width() - 32

        panel.table.selectRow(1)
        app.processEvents()
        assert panel.files_message.text() == 'No changed files.'
        assert panel.files_message.isVisible() and not panel.files.isVisible()
        panel.table.selectRow(2)
        app.processEvents()
        assert panel.files_message.text() == 'Changed files are unavailable.'
        assert panel.files_message.isVisible() and not panel.files.isVisible()

        panel.table.selectRow(0)
        git(changed, 'commit', '-am', 'Save changes')
        rescan()
        assert panel.selected_repository().path == changed
        assert panel.table.item(0, 2).text() == 'Clean'
        assert panel.files_message.text() == 'No changed files.'
        assert panel.files_message.isVisible() and not panel.files.isVisible()
    finally:
        window.close()
        window.deleteLater()
        app.processEvents()
