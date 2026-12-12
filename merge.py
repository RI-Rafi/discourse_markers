"""Merge collector exports without changing inputs or silently discarding repeated turns."""
import argparse
import csv
import re
from pathlib import Path

from corpus import FIELDS, LANGUAGES, PERSON, SECTIONS, code, encoded, read_rows, safe_text


def merge(inputs, target):
    seen = {}
    duplicates = 0
    for path in inputs:
        for row in read_rows(path):
            item = row["item_id"]
            collector = code(row["collector_id"])
            post = row["post_id"]
            group = code(row["group_code"], optional=True)
            if (collector != row["collector_id"] or group != row["group_code"]
                    or not re.fullmatch(re.escape(collector) + r"-[a-f0-9]{32}", post)
                    or not re.fullmatch(r"[1-9][0-9]{0,3}", row["sequence"])
                    or item != f"{post}-{int(row['sequence']):04d}"
                    or row["section"] not in SECTIONS or row["language"] not in LANGUAGES
                    or row["script"] not in ("Bengali", "Latin", "both", "other")
                    or (row["person"] and not PERSON.fullmatch(row["person"]))
                    or row["text_escaped"] not in ("0", "1")
                    or not re.fullmatch(r"[0-9T:+-]+", row["collected_at"])
                    or any(safe_text(row[k])[1] == "1" for k in FIELDS)):
                raise ValueError(f"Invalid export row in {path.name}.")
            if item in seen:
                if seen[item] != row:
                    raise ValueError(f"Conflicting versions of {item}. Review both exports.")
                duplicates += 1
            else:
                seen[item] = row
    if not seen:
        raise ValueError("No rows to merge.")
    for item, row in seen.items():
        parent, kind = row["parent_id"], row["section"]
        if kind == "reply" and parent:
            linked = seen.get(parent)
            if (not linked or linked["post_id"] != row["post_id"] or
                    linked["section"] not in ("comment", "reply") or parent >= item):
                raise ValueError(f"Invalid reply target for {item}.")
        elif parent != (row["post_id"] if kind == "comment" else ""):
            raise ValueError(f"Invalid parent for {item}.")
    with target.open("xb") as output:
        output.write(encoded(seen.values(), header=True))
    return len(seen), duplicates


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, nargs="+", help="CSV files or a folder of corpus-*.csv files")
    parser.add_argument("-o", "--output", type=Path, required=True, help="A new CSV path")
    args = parser.parse_args()
    files = []
    for path in args.inputs:
        if path.is_dir():
            files.extend(sorted(path.glob("corpus-*.csv")))
        else:
            files.append(path)
    try:
        count, repeated = merge(files, args.output)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"Merged {count} segments. Skipped {repeated} repeated IDs.")
