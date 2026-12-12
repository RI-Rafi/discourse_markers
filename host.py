"""One Chrome native messaging request per process, with no background tasks."""
import csv
import json
import os
import struct
import sys

from corpus import ROOT, append_capture, local_file
from segment import suggest

ORIGIN = "chrome-extension://cdpccaiaokonodjbiikodinkmkpaofbg/"
MAX_BYTES = 800_000


def handle(data):
    if data["action"] == "status":
        existing = local_file()
        return {"directory": str(ROOT), "filename": existing.name if existing else ""}
    if data["action"] == "segment":
        if not data["text"].strip():
            raise ValueError("Paste some text first.")
        if len(data["text"].encode("utf-8")) > 250_000:
            raise ValueError("Select a shorter excerpt (250 KB maximum).")
        return suggest(data["text"])
    if data["action"] == "save":
        return append_capture(data)
    raise ValueError("Unknown action.")


def serve(src, dst):
    try:
        length, = struct.unpack("=I", src.read(4))
        if length > MAX_BYTES:
            raise ValueError("This capture is too long. Select a shorter excerpt.")
        data = json.loads(src.read(length).decode("utf-8"))
        result = {"ok": True, **handle(data)}
    except PermissionError:
        result = {"error": "Close the CSV in Excel and check folder permissions, then retry."}
    except (OSError, csv.Error):
        result = {"error": "CSV unavailable. Check free space, folder access and the existing CSV."}
    except (UnicodeError, json.JSONDecodeError, KeyError, TypeError, AttributeError, struct.error):
        result = {"error": "Invalid data. Check your capture and the existing file."}
    except ValueError as exc:
        result = {"error": str(exc)}
    raw = json.dumps(result, ensure_ascii=False).encode("utf-8")
    if len(raw) > 1_000_000:
        raw = b'{"error":"Select a shorter excerpt."}'
    dst.write(struct.pack("=I", len(raw)) + raw)
    dst.flush()


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] != ORIGIN:
        sys.exit("Use the Chrome Capture button after running setup_capture.py.")
    if os.name == "nt":
        import msvcrt
        for stream in (sys.stdin, sys.stdout):
            msvcrt.setmode(stream.fileno(), os.O_BINARY)
    serve(sys.stdin.buffer, sys.stdout.buffer)
