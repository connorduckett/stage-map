"""In-app updates for the packaged desktop app.

start() downloads the newest release zip for this computer from GitHub, unpacks it and runs the new
copy's --selftest. apply() then hands over to a small script that waits for this app to quit, swaps
the new app into place (keeping the old one until the swap has worked) and opens it again.
Plots live in their own folder, so nothing of the user's is touched.
"""
import json
import logging
import os
import platform
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import urllib.request
import zipfile

from . import APP_NAME, REPO, __version__
from .paths import data_dir

log = logging.getLogger("stagemap.update")

API = f"https://api.github.com/repos/{REPO}/releases/latest"
ASSET_PREFIX = f"https://github.com/{REPO}/releases/download/"
PLAT = {"win32": "windows", "darwin": "macos"}.get(sys.platform, "linux")
ARCH = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}.get(platform.machine().lower(),
                                                                                   platform.machine().lower())


class UpdateError(Exception):
    pass


def _vt(v):
    return tuple(int(x) for x in str(v).lstrip("v").split("."))


def _ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _open(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "StageMap-updater", "Accept": "application/vnd.github+json"})
    return urllib.request.urlopen(req, timeout=timeout, context=_ctx())


def install_target():
    """The installed app this process runs from: the .app bundle on macOS, the app folder on Windows."""
    if not getattr(sys, "frozen", False):
        raise UpdateError("Updates install only in the downloaded app, not when running from source.")
    exe = os.path.realpath(sys.executable)
    if PLAT == "macos":
        app = os.path.dirname(os.path.dirname(os.path.dirname(exe)))
        if not app.endswith(".app"):
            raise UpdateError("Couldn’t find the Stage Map app bundle.")
        if "/AppTranslocation/" in app:
            raise UpdateError("macOS is running Stage Map from a temporary copy. Drag Stage Map into your "
                              "Applications folder, open it from there, then update again.")
    elif PLAT == "windows":
        app = os.path.dirname(exe)
    else:
        raise UpdateError("Automatic updates aren’t available on this system.")
    parent = os.path.dirname(app)
    if not os.access(parent, os.W_OK):
        raise UpdateError(f"Stage Map can’t replace itself in {parent}. Move it to a folder you own "
                          "(like Applications or Documents) and try again.")
    return app


class Updater:
    def __init__(self):
        self.lock = threading.Lock()
        self.status = {"state": "idle"}
        self.staged = None  # (new app path, target path, temp dir)

    def _set(self, **kw):
        with self.lock:
            self.status = kw

    def get(self):
        with self.lock:
            return dict(self.status)

    def start(self):
        if self.get().get("state") in ("downloading", "checking"):
            return self.get()
        self._set(state="checking")
        threading.Thread(target=self._run, daemon=True).start()
        return self.get()

    def _run(self):
        tmp = None
        try:
            target = install_target()
            with _open(API) as r:
                rel = json.load(r)
            ver = str(rel.get("tag_name", "")).lstrip("v")
            if not ver or _vt(ver) <= _vt(__version__):
                raise UpdateError("No newer version has been published yet. If you just heard about one, "
                                  "it may still be building: try again in a few minutes.")
            name = f"StageMap-{ver}-{PLAT}-{ARCH}.zip"
            asset = next((a for a in rel.get("assets", []) if a.get("name") == name), None)
            url = asset and asset.get("browser_download_url") or ""
            if not url.startswith(ASSET_PREFIX):
                raise UpdateError(f"Version {ver} has no download for this computer yet. Try again in a few minutes.")
            # Windows can't move a folder across drives, so unpack next to the installed app there
            base = os.path.join(data_dir(), "update") if PLAT == "macos" else os.path.join(os.path.dirname(target), "Stage Map update")
            shutil.rmtree(base, ignore_errors=True)
            os.makedirs(base, exist_ok=True)
            tmp = tempfile.mkdtemp(prefix="v" + ver + "-", dir=base)
            zpath = os.path.join(tmp, name)
            total = int(asset.get("size") or 0)
            got = 0
            self._set(state="downloading", version=ver, got=0, total=total)
            with _open(url, timeout=60) as r, open(zpath, "wb") as f:
                while True:
                    chunk = r.read(256 * 1024)
                    if not chunk:
                        break
                    f.write(chunk)
                    got += len(chunk)
                    self._set(state="downloading", version=ver, got=got, total=total)
            if total and got != total:
                raise UpdateError("The download was cut short. Try again.")
            self._set(state="verifying", version=ver)
            out = os.path.join(tmp, "new")
            if PLAT == "macos":
                subprocess.run(["ditto", "-x", "-k", zpath, out], check=True, capture_output=True, timeout=300)
                new = os.path.join(out, APP_NAME + ".app")
                exe = os.path.join(new, "Contents", "MacOS", APP_NAME)
            else:
                with zipfile.ZipFile(zpath) as z:
                    z.extractall(out)
                new = os.path.join(out, APP_NAME)
                exe = os.path.join(new, APP_NAME + ".exe")
            if not os.path.isfile(exe):
                raise UpdateError("The download doesn’t contain Stage Map.")
            os.remove(zpath)
            res = os.path.join(tmp, "selftest.txt")
            try:
                subprocess.run([exe, "--selftest", res], capture_output=True, timeout=120,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except subprocess.TimeoutExpired:
                pass
            text = open(res, encoding="utf-8").read() if os.path.exists(res) else ""
            if not text.startswith("selftest ok") or f"version {ver}" not in text:
                log.warning("new version selftest: %s", text or "(no output)")
                raise UpdateError("The new version didn’t pass its start-up check, so nothing was changed.")
            self.staged = (new, target, tmp)
            self._set(state="ready", version=ver)
            log.info("update %s staged at %s", ver, new)
        except UpdateError as e:
            self._set(state="error", error=str(e), manual=True)
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
        except Exception as e:
            log.exception("update failed")
            self._set(state="error", error=f"The update failed ({e.__class__.__name__}). "
                                           "You can download it from the releases page instead.", manual=True)
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)

    def apply(self):
        """Start the swap script. The caller quits the app right after."""
        if not self.staged:
            return False
        new, target, tmp = self.staged
        pid = str(os.getpid())
        if PLAT == "macos":
            script = os.path.join(tmp, "swap.sh")
            with open(script, "w") as f:
                f.write(MAC_SWAP)
            subprocess.Popen(["/bin/bash", script, pid, new, target, tmp], start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            script = os.path.join(tmp, "swap.ps1")
            with open(script, "w", encoding="utf-8") as f:
                f.write(WIN_SWAP)
            flags = 0x00000008 | 0x00000200 | 0x08000000  # DETACHED_PROCESS | NEW_PROCESS_GROUP | NO_WINDOW
            subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
                              "-File", script, pid, new, target, tmp], creationflags=flags, close_fds=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log.info("handing over to %s", script)
        return True


MAC_SWAP = r'''#!/bin/bash
# args: pid new_app target_app temp_dir
pid="$1"; new="$2"; dst="$3"; tmp="$4"
for i in $(seq 1 300); do kill -0 "$pid" 2>/dev/null || break; sleep 0.2; done
old="$dst.updating-old"
rm -rf "$old"
if mv "$dst" "$old"; then
  if mv "$new" "$dst"; then rm -rf "$old"; else mv "$old" "$dst"; fi
fi
xattr -dr com.apple.quarantine "$dst" 2>/dev/null
open "$dst"
rm -rf "$tmp"
'''

WIN_SWAP = r'''param($procId, $new, $dst, $tmp)
for ($i = 0; $i -lt 300; $i++) {
  if (-not (Get-Process -Id $procId -ErrorAction SilentlyContinue)) { break }
  Start-Sleep -Milliseconds 200
}
Start-Sleep -Milliseconds 500
$old = "$dst.updating-old"
if (Test-Path $old) { Remove-Item $old -Recurse -Force -ErrorAction SilentlyContinue }
$moved = $false
for ($i = 0; $i -lt 20 -and -not $moved; $i++) {
  try { Move-Item -LiteralPath $dst -Destination $old -ErrorAction Stop; $moved = $true } catch { Start-Sleep -Milliseconds 500 }
}
if ($moved) {
  try { Move-Item -LiteralPath $new -Destination $dst -ErrorAction Stop; Remove-Item $old -Recurse -Force -ErrorAction SilentlyContinue }
  catch { if (-not (Test-Path $dst)) { Move-Item -LiteralPath $old -Destination $dst } }
}
Start-Process -FilePath (Join-Path $dst 'Stage Map.exe')
Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
'''
