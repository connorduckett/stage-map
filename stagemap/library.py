"""The plot library: one folder holding every plot as its own JSON file.

    <folder>/plots/<id>.json     one file per plot, so two people rarely touch the same file
    <folder>/figures/<id>.json   size overrides and custom figures
    <folder>/stage.json          the stage outline
    <folder>/photos/<id>.<ext>   reference photos and seating charts

Put the folder in iCloud Drive, Google Drive, Dropbox or OneDrive and everyone who has it sees the same plots.
Files the sync service adds itself ("abc (1).json", "conflicted copy") don't match an id and are ignored.
"""
import base64
import json
import logging
import mimetypes
import os
import re
import secrets
import shutil
import threading

log = logging.getLogger("stagemap.library")
ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
PHOTO = re.compile(r"^[A-Za-z0-9_-]{1,64}\.(png|jpe?g|gif|webp|heic|pdf)$", re.I)
KINDS = ("plots", "figures")
MAX_PHOTO = 40 * 1024 * 1024


def _write_json(path, data):
    tmp = f"{path}.{secrets.token_hex(3)}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, path)            # atomic: a sync client never uploads half a file


class Library:
    def __init__(self, folder):
        self.lock = threading.Lock()
        self._cache = {}             # path -> (mtime, size, data)
        self.open(folder)

    def open(self, folder):
        with self.lock:
            self.folder = os.path.abspath(folder)
            for sub in ("plots", "figures", "photos"):
                os.makedirs(os.path.join(self.folder, sub), exist_ok=True)
            self._cache.clear()

    # ---- reading -------------------------------------------------------
    def _read(self, path):
        try:
            st = os.stat(path)
        except OSError:
            return None
        hit = self._cache.get(path)
        if hit and hit[0] == st.st_mtime_ns and hit[1] == st.st_size:
            return hit[2]
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            log.warning("skip unreadable %s: %s", path, e)   # mid-sync or damaged: try again next poll
            return hit[2] if hit else None
        if not isinstance(data, dict):
            return None
        self._cache[path] = (st.st_mtime_ns, st.st_size, data)
        return data

    def load_all(self):
        with self.lock:
            out = {"plots": {}, "figures": {}, "stage": None}
            for kind in KINDS:
                d = os.path.join(self.folder, kind)
                try:
                    names = os.listdir(d)
                except OSError:
                    names = []
                for n in names:
                    stem, ext = os.path.splitext(n)
                    if ext == ".json" and ID.match(stem):
                        data = self._read(os.path.join(d, n))
                        if data is not None:
                            out[kind][stem] = data
            out["stage"] = self._read(os.path.join(self.folder, "stage.json"))
            return out

    # ---- writing -------------------------------------------------------
    def _doc(self, kind, doc_id):
        if kind not in KINDS or not isinstance(doc_id, str) or not ID.match(doc_id):
            raise ValueError("bad document")
        return os.path.join(self.folder, kind, doc_id + ".json")

    def save(self, kind, doc_id, data):
        if not isinstance(data, dict):
            raise ValueError("bad data")
        with self.lock:
            _write_json(self._doc(kind, doc_id), data)

    def delete(self, kind, doc_id):
        with self.lock:
            try:
                os.remove(self._doc(kind, doc_id))
            except FileNotFoundError:
                pass

    def save_stage(self, data):
        if not isinstance(data, dict):
            raise ValueError("bad data")
        with self.lock:
            _write_json(os.path.join(self.folder, "stage.json"), data)

    # ---- photos --------------------------------------------------------
    def add_photo(self, name, b64):
        raw = base64.b64decode(b64)
        if len(raw) > MAX_PHOTO:
            raise ValueError("That file is over 40 MB.")
        ext = os.path.splitext(name or "")[1].lower().lstrip(".")
        if ext == "jpeg":
            ext = "jpg"
        if ext not in ("png", "jpg", "gif", "webp", "heic", "pdf"):
            raise ValueError("Use a photo (JPG, PNG, GIF, WebP, HEIC) or a PDF.")
        pid = f"{secrets.token_hex(6)}.{ext}"
        with self.lock:
            with open(os.path.join(self.folder, "photos", pid), "wb") as f:
                f.write(raw)
        return pid

    def photo_path(self, pid):
        if not isinstance(pid, str) or not PHOTO.match(pid):
            raise ValueError("bad photo id")
        return os.path.join(self.folder, "photos", pid)

    def photo_data_url(self, pid):
        p = self.photo_path(pid)
        if not os.path.isfile(p):
            return None
        mime = mimetypes.guess_type(p)[0] or "application/octet-stream"
        with open(p, "rb") as f:
            return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")

    # ---- moving to another folder --------------------------------------
    def copy_into(self, target):
        """Copy this library's plots, figures, photos and stage into target, never overwriting what is there."""
        n = 0
        for sub in ("plots", "figures", "photos"):
            src, dst = os.path.join(self.folder, sub), os.path.join(target, sub)
            os.makedirs(dst, exist_ok=True)
            for name in os.listdir(src) if os.path.isdir(src) else []:
                if not os.path.exists(os.path.join(dst, name)) and not name.endswith(".tmp"):
                    shutil.copy2(os.path.join(src, name), os.path.join(dst, name))
                    n += sub == "plots"
        st = os.path.join(self.folder, "stage.json")
        if os.path.isfile(st) and not os.path.exists(os.path.join(target, "stage.json")):
            shutil.copy2(st, os.path.join(target, "stage.json"))
        return n
