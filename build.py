"""Build the Stage Map desktop app with PyInstaller.

    python -m pip install -r requirements-build.txt
    python build.py

Output goes to release/:
  Windows  StageMap-<version>-windows-x64.zip   (folder with "Stage Map.exe")
  macOS    StageMap-<version>-macos-<arch>.zip  (Stage Map.app)
"""
import os
import platform
import plistlib
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from stagemap import __version__  # noqa: E402  (read from index.html)

PLAT = {"win32": "windows", "darwin": "macos"}.get(sys.platform, "linux")
ARCH = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}.get(platform.machine().lower(),
                                                                                   platform.machine().lower())
NAME = f"StageMap-{__version__}-{PLAT}-{ARCH}"
APP = "Stage Map"
DIST, OUT = os.path.join(ROOT, "dist"), os.path.join(ROOT, "release")


def pyinstaller():
    args = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--name", APP, "--windowed",
            "--icon", os.path.join("stagemap", "icon.png"),
            "--add-data", f"index.html{os.pathsep}.",
            "--collect-submodules", "webview",
            "--exclude-module", "tkinter"]
    if PLAT == "macos":
        args += ["--osx-bundle-identifier", "app.stagemap.desktop"]
    subprocess.check_call(args + ["run.py"], cwd=ROOT)


def mac_plist(app):
    """Version and display name, then re-sign since the bundle changed."""
    p = os.path.join(app, "Contents", "Info.plist")
    with open(p, "rb") as f:
        info = plistlib.load(f)
    info.update({
        "CFBundleDisplayName": APP,
        "CFBundleShortVersionString": __version__,
        "CFBundleVersion": __version__,
        "NSHighResolutionCapable": True,
        "LSApplicationCategoryType": "public.app-category.productivity",
    })
    with open(p, "wb") as f:
        plistlib.dump(info, f)
    subprocess.check_call(["codesign", "--force", "--deep", "--sign", "-", app])


def package():
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, NAME + ".zip")
    if os.path.exists(dst):
        os.remove(dst)
    if PLAT == "macos":
        app = os.path.join(DIST, APP + ".app")
        mac_plist(app)
        subprocess.check_call(["ditto", "-c", "-k", "--keepParent", app, dst])
        return dst, os.path.join(app, "Contents", "MacOS", APP)
    shutil.make_archive(dst[:-4], "zip", DIST, APP)
    exe = APP + ".exe" if PLAT == "windows" else APP
    return dst, os.path.join(DIST, APP, exe)


def smoke(exe):
    res = os.path.join(OUT, "selftest.txt")
    if os.path.exists(res):
        os.remove(res)
    try:
        out = subprocess.run([exe, "--selftest", res], capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired as e:
        out = e
    text = open(res, encoding="utf-8").read() if os.path.exists(res) else "(no selftest output)"
    print(text, getattr(out, "stdout", ""), getattr(out, "stderr", ""))
    os.path.exists(res) and os.remove(res)
    if "selftest ok" not in text:
        raise SystemExit("smoke test failed")


if __name__ == "__main__":
    pyinstaller()
    dst, exe = package()
    smoke(exe)
    print("built", dst, f"{os.path.getsize(dst) / 1e6:.0f} MB")
