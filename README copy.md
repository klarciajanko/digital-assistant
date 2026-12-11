# Digital Assistant — v0.1.0
A local-first Windows shortcut launcher built with Python and PySide6.

## Run
From the repository root in PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```
Run tests with `python -m pytest -q`.

## Features
Home dashboard, categories, search, favourites, recent actions, shortcut creation/editing/deletion. Supported actions: HTTP(S) websites, existing folders, and Windows executable files. Configure your own OneAdvanced, timetable, train app and Jellyfin URLs in the shortcut editor. No work systems or credentials are included.

Settings are saved in `%LOCALAPPDATA%\DigitalAssistant\settings.json`. Deleting a shortcut does not delete its target. Application shortcuts launch executables you explicitly select; only choose trusted programs. No scripts, browser automation, cloud sync or live integrations yet.

## Architecture
`main.py` starts Qt; `app/ui.py` handles the interface; `app/actions.py` validates and executes shortcuts; `app/storage.py` saves configuration; `app/theme.py` defines styling. Tests cover storage and action validation.

This starter has not been tested on Windows. The UI and Windows-specific launching need local verification.
