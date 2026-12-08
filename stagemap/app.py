"""The desktop window (pywebview) and the API the page calls as window.pywebview.api.<name>()."""
import base64
import json
import logging
import os
import subprocess
import sys
import threading
from pathlib import Path

from . import APP_NAME, REPO, __version__
from .library import Library
from .paths import data_dir, resource

log = logging.getLogger("stagemap")
SETTINGS = os.path.join(data_dir(), "settings.json")


def setup_logging():
    from logging.handlers import RotatingFileHandler
    h = RotatingFileHandler(os.path.join(data_dir(), "stagemap.log"), maxBytes=500_000, backupCount=1,
                            encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=[h])


def load_settings():
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            s = json.load(f)
            return s if isinstance(s, dict) else {}
    except (OSError, ValueError):
        return {}


def save_settings(s):
    tmp = SETTINGS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=1)
    os.replace(tmp, SETTINGS)


def local_folder():
    return os.path.join(data_dir(), "Library")


def reveal(path):
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception as e:
        log.warning("open %s: %s", path, e)


class Api:
    """Plain methods only: pywebview exposes every public attribute to the page."""

    def __init__(self, shell):
        self._shell = shell

    # ---- library -------------------------------------------------------
    def info(self):
        s = self._shell
        return {"version": __version__, "platform": sys.platform, "folder": s.lib.folder,
                "shared": os.path.abspath(s.lib.folder) != os.path.abspath(local_folder()),
                "prefs": s.settings.get("prefs") or {}}

    def load_all(self):
        return self._shell.lib.load_all()

    def save_doc(self, kind, doc_id, data):
        self._shell.lib.save(kind, doc_id, data)
        return True

    def delete_doc(self, kind, doc_id):
        self._shell.lib.delete(kind, doc_id)
        return True

    def save_stage(self, data):
        self._shell.lib.save_stage(data)
        return True

    def choose_folder(self):
        """Pick the shared folder. Plots already in the current library are copied in, never overwriting."""
        import webview
        res = self._shell.win.create_file_dialog(webview.FOLDER_DIALOG)
        if not res:
            return None
        target = res if isinstance(res, str) else res[0]
        if os.path.abspath(target) == os.path.abspath(self._shell.lib.folder):
            return {"info": self.info(), "copied": 0}
        copied = self._shell.lib.copy_into(target)
        self._shell.use_folder(target)
        return {"info": self.info(), "copied": copied}

    def use_local(self):
        self._shell.use_folder(local_folder())
        return self.info()

    def reveal_folder(self):
        reveal(self._shell.lib.folder)
        return True

    def set_pref(self, key, value):
        if isinstance(key, str) and len(key) < 64:
            s = self._shell.settings
            s.setdefault("prefs", {})[key] = value
            save_settings(s)
        return True

    # ---- photos --------------------------------------------------------
    def add_photo(self, name, b64):
        return self._shell.lib.add_photo(name, b64)

    def photo(self, pid):
        return self._shell.lib.photo_data_url(pid)

    def open_photo(self, pid):
        p = self._shell.lib.photo_path(pid)
        if os.path.isfile(p):
            reveal(p)
            return True
        return False

    # ---- files and links -----------------------------------------------
    def save_file(self, filename, b64):
        import webview
        name = os.path.basename(str(filename or "stage-map"))[:120] or "stage-map"
        res = self._shell.win.create_file_dialog(webview.SAVE_DIALOG, save_filename=name,
                                                  directory=str(Path.home() / "Downloads"))
        if not res:
            return None
        path = res if isinstance(res, str) else res[0]
        with open(path, "wb") as f:
            f.write(base64.b64decode(b64))
        return path

    # ---- updates -------------------------------------------------------
    def update_start(self):
        return self._shell.updater.start()

    def update_status(self):
        return self._shell.updater.get()

    def update_apply(self):
        """Swap in the downloaded version: save the window, start the swap script, quit."""
        self._shell._closing()
        if not self._shell.updater.apply():
            return False

        def bye():
            import time
            time.sleep(0.4)
            logging.shutdown()
            os._exit(0)
        threading.Thread(target=bye, daemon=True).start()
        return True

    def open_url(self, url):
        """Only this project's GitHub pages (the update link)."""
        import webbrowser
        if isinstance(url, str) and url.startswith(f"https://github.com/{REPO}"):
            webbrowser.open(url)
            return True
        return False


class Shell:
    def __init__(self):
        self.settings = load_settings()
        folder = self.settings.get("folder") or local_folder()
        try:
            self.lib = Library(folder)
        except OSError as e:          # shared drive unplugged or signed out: fall back to this computer
            log.warning("library %s unavailable (%s); using local", folder, e)
            self.lib = Library(local_folder())
        self.win = None
        from .updater import Updater
        self.updater = Updater()

    def use_folder(self, folder):
        self.lib.open(folder)
        if os.path.abspath(folder) == os.path.abspath(local_folder()):
            self.settings.pop("folder", None)
        else:
            self.settings["folder"] = folder
        save_settings(self.settings)
        log.info("library now %s", folder)

    def run(self):
        import webview
        geo = self.settings.get("window") or {}
        # a plain path makes pywebview serve the page from its local server (macOS won't show file:// pages
        # loaded this way); "#desktop" tells the page it is inside the app
        url = resource("index.html") + "#desktop"
        self.win = webview.create_window(
            APP_NAME, url, js_api=Api(self),
            width=int(geo.get("width") or 1360), height=int(geo.get("height") or 860),
            x=geo.get("x"), y=geo.get("y"), min_size=(760, 560), background_color="#17191d", text_select=False)
        self.win.events.closing += self._closing
        self.win.events.closed += self._closed
        webview.start(debug=bool(os.environ.get("STAGEMAP_DEBUG")), private_mode=False,
                      storage_path=os.path.join(data_dir(), "webview"))

    def _closing(self):
        try:
            if sys.platform == "darwin":
                # pywebview's size getters can wait on the main thread, which we are: read the frame directly
                from AppKit import NSScreen
                f = self.win.native.frame()
                main_h = NSScreen.screens()[0].frame().size.height
                geo = {"width": int(f.size.width), "height": int(f.size.height), "x": int(f.origin.x),
                       "y": int(main_h - f.origin.y - f.size.height)}
            else:
                geo = {"width": self.win.width, "height": self.win.height, "x": self.win.x, "y": self.win.y}
            self.settings["window"] = geo
            save_settings(self.settings)
        except Exception as e:
            log.debug("save geometry: %s", e)

    def _closed(self):
        """Quit with the window; on macOS pywebview would otherwise leave a windowless app in the Dock."""
        def bye():
            logging.shutdown()
            os._exit(0)
        threading.Thread(target=bye, daemon=True).start()
