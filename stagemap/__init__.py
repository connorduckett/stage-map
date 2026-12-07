"""Stage Map desktop app: the editor in index.html, shown in a native window, saving plots to a folder."""
import re

from .paths import resource

APP_NAME = "Stage Map"
REPO = "connorduckett/stage-map"


def _version():
    """index.html is the one place the version lives (the browser copy and the online page use it too)."""
    try:
        with open(resource("index.html"), encoding="utf-8") as f:
            m = re.search(r"APP_VERSION='(\d+\.\d+\.\d+)'", f.read())
        return m.group(1) if m else "0.0.0"
    except OSError:
        return "0.0.0"


__version__ = _version()
