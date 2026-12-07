import logging
import os
import sys


def selftest():
    """Run by the build inside the packaged app. Never raises (a windowed build would hang on an error
    dialog); the result goes to the file named after --selftest."""
    import tempfile
    import traceback
    i = sys.argv.index("--selftest")
    out = sys.argv[i + 1] if len(sys.argv) > i + 1 else None
    lines, ok = [], True
    try:
        import webview
        lines.append(f"webview {getattr(webview, '__version__', '')}")
    except BaseException:
        ok = False
        lines.append("FAILED webview:\n" + traceback.format_exc())
    try:
        from . import __version__
        from .paths import resource
        assert os.path.isfile(resource("index.html")), "index.html missing"
        assert __version__ != "0.0.0", "no version in index.html"
        lines.append(f"index.html ok, version {__version__}")
    except BaseException:
        ok = False
        lines.append("FAILED index.html:\n" + traceback.format_exc())
    try:
        from .library import Library
        with tempfile.TemporaryDirectory() as d:
            lib = Library(d)
            lib.save("plots", "abc123", {"name": "Test", "items": []})
            assert lib.load_all()["plots"]["abc123"]["name"] == "Test"
            lib.delete("plots", "abc123")
            assert not lib.load_all()["plots"]
        lines.append("library ok")
    except BaseException:
        ok = False
        lines.append("FAILED library:\n" + traceback.format_exc())
    msg = ("selftest ok\n" if ok else "selftest FAILED\n") + "\n".join(lines)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(msg)
    elif sys.stdout:
        print(msg, flush=True)
    os._exit(0)


def main():
    if "--selftest" in sys.argv:
        return selftest()
    from .app import Shell, setup_logging
    setup_logging()
    log = logging.getLogger("stagemap")
    sys.excepthook = lambda t, v, tb: log.critical("uncaught error", exc_info=(t, v, tb))
    from . import __version__
    log.info("launch %s (%s)", __version__, sys.platform)
    Shell().run()
    logging.shutdown()
    os._exit(0)


if __name__ == "__main__":
    main()
