import os
import sys


def resource(*parts):
    """A file shipped with the app: the PyInstaller bundle when frozen, the repo root when run from source."""
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


def data_dir():
    """Per-user app data: settings, the log, and the plot library when no shared folder is chosen."""
    if sys.platform == "darwin":
        d = os.path.expanduser("~/Library/Application Support/Stage Map")
    elif sys.platform == "win32":
        d = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "Stage Map")
    else:
        d = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "stage-map")
    os.makedirs(d, exist_ok=True)
    return d
