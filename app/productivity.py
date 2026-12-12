"""Built-in tools and Google Workspace destinations; no credentials required."""
TOOLS = {
    'event': ('New event', 'Create a Google Calendar event', '📅'),
    'notes': ('Quick notes', 'Capture and find ideas', '📝'),
    'workspace': ('Google Workspace', 'Open or create documents', '📄'),
    'calculator': ('Calculator', 'Evaluate an expression', '🧮'),
    'activity': ('Log technical activity', 'Add to your Google Sheet', '📊'),
    'karaoke': ('Karaoke', 'Find backing tracks and lyrics', '🎤'),
    'otj': ('OTJ assistant', 'Prepare OneAdvanced entries', '🎓'),
}
DEFAULT_PINNED = tuple(TOOLS)
WORKSPACE = (
    ('Docs', 'https://docs.google.com/document/', 'https://docs.new/'),
    ('Sheets', 'https://docs.google.com/spreadsheets/', 'https://sheets.new/'),
    ('Slides', 'https://docs.google.com/presentation/', 'https://slides.new/'),
    ('Forms', 'https://docs.google.com/forms/', 'https://forms.new/'),
    ('Drive', 'https://drive.google.com/drive/my-drive', None),
    ('Calendar', 'https://calendar.google.com/', None),
)
