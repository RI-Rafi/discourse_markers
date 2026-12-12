"""Register this checkout as the current user's native messaging host for Chrome."""
import argparse
import base64
import hashlib
import json
import os
import shlex
import struct
import subprocess
import sys
from pathlib import Path

from host import ORIGIN

NAME = "org.discoursemarkers.capture"
BASE = Path(__file__).resolve().parent
REGISTRY = "Software\\Google\\Chrome\\NativeMessagingHosts\\" + NAME


def extension_id():
    key = json.loads((BASE / "extension" / "manifest.json").read_text(encoding="utf-8"))["key"]
    digest = hashlib.sha256(base64.b64decode(key)).hexdigest()[:32]
    return "".join("abcdefghijklmnop"[int(c, 16)] for c in digest)


def paths():
    if sys.platform == "win32":
        home = Path(os.environ["LOCALAPPDATA"]) / "DiscourseMarkers" / "NativeHost"
        return home / (NAME + ".json"), home / "capture.cmd"
    if sys.platform == "darwin":
        support = Path.home() / "Library" / "Application Support"
        return (support / "Google" / "Chrome" / "NativeMessagingHosts" / (NAME + ".json"),
                support / "DiscourseMarkers" / "capture")
    raise SystemExit("This installer supports Windows and macOS with Google Chrome.")


def launcher_text():
    python = sys.executable
    host = str(BASE / "host.py")
    if os.name == "nt":
        def quoted(s):
            return '"' + s.replace("%", "%%") + '"'
        return ('@echo off\nsetlocal DisableDelayedExpansion\nchcp 65001 >nul\n'
                + quoted(python) + ' -E -s -B ' + quoted(host) + ' %1\n')
    return '#!/bin/sh\nexec ' + shlex.quote(python) + ' -E -s -B ' + shlex.quote(host) + ' "$1"\n'


def check_launcher(launcher):
    packet = b'{"action":"status"}'
    proc = subprocess.run([str(launcher), ORIGIN], input=struct.pack("=I", len(packet)) + packet,
                          stdout=subprocess.PIPE, check=True, timeout=15)
    if len(proc.stdout) < 4 or struct.unpack("=I", proc.stdout[:4])[0] != len(proc.stdout)-4:
        raise SystemExit("Invalid response from the Python launcher.")
    if not json.loads(proc.stdout[4:]).get("ok"):
        raise SystemExit("The native messaging check failed.")


def install():
    if sys.version_info < (3, 9):
        raise SystemExit("Install Python 3.9 or newer.")
    if ORIGIN != f"chrome-extension://{extension_id()}/":
        raise SystemExit("The Chrome extension ID does not match this installer.")
    manifest, launcher = paths()
    for directory in (manifest.parent, launcher.parent):
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    launcher.write_text(launcher_text(), encoding="utf-8")
    launcher.chmod(0o700)
    check_launcher(launcher)
    info = {"name": NAME, "description": "Local discourse corpus capture", "type": "stdio",
            "path": str(launcher), "allowed_origins": [ORIGIN]}
    manifest.write_text(json.dumps(info, indent=2), encoding="utf-8")
    if os.name == "nt":
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REGISTRY) as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, str(manifest))
    print("Python connection verified. In Chrome open chrome://extensions")
    print("Enable Developer mode, choose Load unpacked, and select this folder:")
    print(BASE / "extension")


def uninstall():
    manifest, launcher = paths()
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY) as key:
                if winreg.QueryValue(key, "") != str(manifest):
                    raise SystemExit("Another installation owns this registration.")
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REGISTRY)
        except FileNotFoundError:
            pass
    for path in (launcher, manifest):
        path.unlink(missing_ok=True)
    print("Chrome connection removed. Remove the extension in chrome://extensions. CSV files are untouched.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uninstall", action="store_true")
    uninstall() if parser.parse_args().uninstall else install()
