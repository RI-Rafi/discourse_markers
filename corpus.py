"""Private, per-collector UTF-8 CSV storage and lossless team merging."""
import csv
import io
import os
import re
import shutil
import tempfile
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from segment import clean_writing

LEGACY_FIELDS = ("collector_id", "group_code", "post_id", "item_id", "parent_id",
          "sequence", "section", "language", "script", "text", "text_escaped", "collected_at")
FIELDS = LEGACY_FIELDS + ("person",)
PERSON = re.compile(r"Person [1-9][0-9]{0,3}")
LANGUAGES = ("undetermined", "bn", "en", "mixed", "other")
SECTIONS = ("title", "body", "comment", "reply")
CODE = re.compile(r"[A-Z][A-Z0-9_-]{0,23}")
ROOT = Path.home() / "DiscourseMarkers"
csv.field_size_limit(1_000_000)


def code(value, optional=False):
    value = value.strip().upper()
    if (not value and optional) or CODE.fullmatch(value):
        return value
    raise ValueError("Use a code beginning with A–Z, then letters, digits, _ or - (24 characters max).")


def script(text):
    bengali = bool(re.search(r"[\u0980-\u09ff]", text))
    latin = bool(re.search(r"[A-Za-z]", text))
    return "both" if bengali and latin else "Bengali" if bengali else "Latin" if latin else "other"


def safe_text(text):
    # The flag allows exact reversal without confusing an original apostrophe.
    if text.lstrip(" \t\r\n\ufeff").startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text, "1"
    return text, "0"


def make_rows(payload):
    collector = code(payload["collector"])
    group = code(payload.get("group", ""), optional=True)
    post = collector + "-" + uuid.UUID(payload["capture_id"]).hex
    rows = []
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    parts = payload["segments"]
    if not parts or len(parts) > 1000:
        raise ValueError("Review between 1 and 1,000 segments at a time.")
    seen = set()
    for i, part in enumerate(parts, start=1):
        section = part["section"]
        language = part.get("language", "undetermined")
        value = clean_writing(part["text"], section)
        if not value.strip() or "\x00" in value:
            raise ValueError(f"Check empty or invalid text in segment {i}.")
        if language not in LANGUAGES or section not in SECTIONS:
            raise ValueError("Choose a valid language and section.")
        if section in ("body", "title") and (section in seen or "comment" in seen or
                                             "reply" in seen or (section == "title" and i != 1)):
            raise ValueError("Use at most one title then one body before comments. Join paragraphs if needed.")
        seen.add(section)
        parent = post if section == "comment" else ""
        if section == "reply":
            target = part.get("parent")
            if target is not None:
                if type(target) is not int or not 1 <= target < i or rows[target-1]["section"] not in ("comment", "reply"):
                    raise ValueError(f"Check the reply target in segment {i}.")
                parent = rows[target-1]["item_id"]
        person = part.get("person", "")
        if person and not PERSON.fullmatch(person):
            raise ValueError(f"Use a numbered person label in segment {i}.")
        text, escaped = safe_text(value)
        rows.append(dict(zip(FIELDS, (collector, group, post, f"{post}-{i:04d}", parent,
                                      str(i), section, language, script(value), text, escaped, timestamp, person))))
    return rows


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if tuple(reader.fieldnames or ()) not in (FIELDS, LEGACY_FIELDS):
            raise ValueError(f"Unexpected columns in {path.name}. Original file left intact.")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Malformed row in {path.name}.")
            row.setdefault("person", "")
            yield row


def encoded(rows, header=False):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    if header:
        writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8-sig" if header else "utf-8")


@contextmanager
def locked(path):
    # Advisory lock survives concurrent native host launches and releases on exit.
    with path.with_suffix(".lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def local_file(root=ROOT):
    """Adopt the user's existing export, even if a fresh tab has a new code."""
    candidates = sorted(p for p in root.glob("corpus-*.csv") if CODE.fullmatch(p.stem[7:]))
    return candidates[0] if len(candidates) == 1 else None


def append_capture(payload, root=ROOT):
    if payload.get("reviewed") is not True:
        raise ValueError("Review the segments and identifying details before saving.")
    rows = make_rows(payload)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    with locked(root / "corpus.csv"):
        path = local_file(root) or root / ("corpus-" + rows[0]["collector_id"] + ".csv")
        if not path.exists() and any(root.glob("corpus-*.csv")):
            raise ValueError("Multiple older exports exist. Enter the collector code of the file to update.")
        existing = False
        if path.exists():
            with path.open(encoding="utf-8-sig") as source:
                existing = any(line.strip() for line in source)
        legacy = False
        if existing:
            with path.open(encoding="utf-8-sig", newline="") as original:
                legacy = tuple(next(csv.reader(original), ())) == LEGACY_FIELDS
            previous = [r for r in read_rows(path) if r["post_id"] == rows[0]["post_id"]]
            if previous:
                if [{**r, "collected_at": ""} for r in previous] != [{**r, "collected_at": ""} for r in rows]:
                    raise ValueError("A different version of this capture has already been saved.")
                return {"path": str(path), "count": len(previous), "existing": True}
        # Replace only after a complete write. An interrupted save leaves the old file usable.
        with tempfile.NamedTemporaryFile(dir=root, delete=False, suffix=".tmp") as output:
            temp = Path(output.name)
        try:
            with temp.open("wb") as output:
                if legacy:
                    output.write(encoded(read_rows(path), header=True))
                elif existing:
                    with path.open("rb") as original:
                        shutil.copyfileobj(original, output)
                        original.seek(-1, os.SEEK_END)
                        if original.read(1) not in (b"\n", b"\r"):
                            output.write(b"\r\n")
                output.write(encoded(rows, header=not existing))
                output.flush()
                os.fsync(output.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    return {"path": str(path), "count": len(rows), "existing": False}
