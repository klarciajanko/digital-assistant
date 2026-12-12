"""Presentation preferences, independent of Qt and safe to migrate from V0.5."""
HOME_SECTIONS = {
    'actions': 'Quick actions',
    'agenda': 'Your day',
    'workspaces': 'Workspaces',
    'notes': 'Pinned notes',
    'favourites': 'Favourites',
    'recent': 'Recently used',
}
DEFAULT_HOME_SECTIONS = {key: key not in ('recent', 'agenda') for key in HOME_SECTIONS}

APP_COLOURS = {
    'event': '#217c72',
    'notes': '#957019', 'workspace': '#376fa5', 'calculator': '#566b82',
    'activity': '#28785c', 'karaoke': '#ae4873', 'otj': '#7852ab',
    'Website': '#396fa9', 'Folder': '#98711c', 'Application': '#7356a7',
    'File': '#607487', 'Workspaces': '#397d73', 'Tools': '#637286',
}
SHORTCUT_COLOURS = {
    'Development': '#5969a9', 'Entertainment': '#a74b76',
    'Finance': '#28785c', 'Transport': '#337f83', 'Travel': '#3876a3',
    'University': '#7852ab', 'Shopping': '#a56830', 'Health': '#ae4e60',
    'Household': '#677b4a', 'System': '#607487',
}


def home_preferences(value=None):
    """Add new defaults, retaining unknown future keys and existing choices."""
    if value is None:
        return dict(DEFAULT_HOME_SECTIONS)
    if not isinstance(value, dict):
        raise ValueError('Invalid homepage preferences. Original file unchanged.')
    if any(key in value and not isinstance(value[key], bool) for key in HOME_SECTIONS):
        raise ValueError('Invalid homepage section visibility. Original file unchanged.')
    return {**DEFAULT_HOME_SECTIONS, **value}


def launcher_columns(width):
    """Use available content width rather than screen width (sidebar matters)."""
    return max(3, min(8, int(width) // 112))


def shortcut_colour(shortcut):
    return SHORTCUT_COLOURS.get(shortcut['category'], APP_COLOURS.get(shortcut['kind'], APP_COLOURS['File']))
