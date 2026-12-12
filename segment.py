"""Propose editable turns from manually copied plain text. No network access."""
import re
import unicodedata

# Only accept a colon after a label. "Reply" on its own can also be a UI button.
LABELS = {
    "title": "title", "post title": "title", "শিরোনাম": "title",
    "post": "body", "body": "body", "post body": "body", "পোস্ট": "body",
    "মূল লেখা": "body", "বিবরণ": "body", "comment": "comment",
    "মন্তব্য": "comment", "কমেন্ট": "comment", "reply": "reply",
    "উত্তর": "reply", "রিপ্লাই": "reply",
}
LABEL = re.compile(r"^(" + "|".join(LABELS) + r")(?:\s*#?[0-9০-৯]+)?\s*[:：]\s*(.*)$", re.I)
AGE = (r"(?:[0-9০-৯]+\s*(?:[smhdwy]|mins?|minutes?|hours?|days?|weeks?|hrs?|"
       r"মিনিট|ঘণ্টা|ঘন্টা|দিন|সপ্তাহ|বছর)(?:\s*(?:ago|আগে))?|just now|yesterday|এইমাত্র)")
BUTTON = (r"(?:like|unlike|reply|share|comment|react|send|follow|unfollow|save|edited|"
          r"see translation|see original(?:\s*\((?:Bengali|Bangla|বাংলা)\))?|see more|see less|hide translation|copy link|"
          r"save post|hide comment|report comment|report post|share now|"
          r"লাইক|আনলাইক|উত্তর|রিপ্লাই|শেয়ার|শেয়ার|মন্তব্য|কমেন্ট|পছন্দ|পাঠান|"
          r"অনুসরণ করুন|সংরক্ষণ করুন|সম্পাদিত|অনুবাদ দেখুন|আরও দেখুন|কম দেখুন)")
SEP = r"[\s·•]+"
TIME = re.compile(AGE, re.I)
UI_LINE = re.compile(rf"(?:{AGE}{SEP})?{BUTTON}(?:{SEP}{BUTTON})*(?:{SEP}{AGE})?", re.I)
HEADING = re.compile(r"(?:most relevant|newest|all comments|comments|সব মন্তব্য|সকল মন্তব্য|"
                     r"সবচেয়ে প্রাসঙ্গিক|নতুনতম|মন্তব্যসমূহ|[\d,]+\s*(?:comments?|টি মন্তব্য))", re.I)
MORE = re.compile(r"(?:(?:view|see) (?:(?:all|more|previous) )?(?:[\d,]+ )?(?:more )?"
                  r"(?:comments?|replies|reply)|hide (?:all )?replies|[\d,]+ (?:replies|reply|shares?)|"
                  r"all reactions:?|(?:write|add) a (?:comment|reply)(?:…|\.{3})?|"
                  r"আরও মন্তব্য দেখুন|আগের মন্তব্যগুলো দেখুন|আরও উত্তর দেখুন|"
                  r"(?:একটি )?(?:মন্তব্য|উত্তর) লিখুন(?:…|\.{3})?)", re.I)


STAMP = re.compile(
    rf"(?:{AGE}|(?:[^\W\d_]+,?\s+)?(?:\d{{1,2}}\s+[^\W\d_]+|[^\W\d_]+\s+\d{{1,2}})"
    r"(?:,?\s+\d{4})?(?:\s+(?:at\s+)?\d{1,2}:\d{2}(?:\s*[ap]m)?)?"
    r"|(?:today|yesterday)\s+at\s+\d{1,2}:\d{2}(?:\s*[ap]m)?)", re.I)
BADGE = re.compile(r"author|admin|moderator|top contributor|rising contributor|group expert|লেখক|অ্যাডমিন", re.I)
SEPARATOR = " \t·•\u200e\u200f"
NOTICE = re.compile(r"(?:Facebook|Some comments are hidden because they may be offensive, "
                    r"off[-‑– ]topic,? or spam\.?(?:\s*\\?\s*Facebook)?)\\?", re.I)
TOKEN = re.compile(
    r"(?P<link>https?://[^\s<>\"“”‘’।॥…\u200b\U0001F300-\U0001FAFF]+)"
    r"|(?<![\w\u0980-\u09ff])#[\w\u0980-\u09ff\u200c\u200d]+", re.I)


def clean_writing(value, section):
    """Remove tags and comment URLs, preserving punctuation and unrelated whitespace."""
    out = []
    for line in value.split("\n"):
        pieces = []
        start = 0
        for match in TOKEN.finditer(line):
            if match["link"] and section not in ("comment", "reply"):
                continue
            left, right = match.span()
            if match["link"]:
                # Keep sentence punctuation and unpaired closing brackets outside a URL.
                url = match[0]
                counts = {end: url.count(end) - url.count(begin) for begin, end in ("()", "[]", "{}")}
                while right > left:
                    char = line[right-1]
                    if counts.get(char, 0) > 0:
                        counts[char] -= 1
                    elif char not in ".,;:!?'":
                        break
                    right -= 1
            if left > start and right < len(line) and (line[left-1],line[right]) in (
                    ("(",")"), ("[","]"), ("<",">"), ("“","”"), ('"','"')):
                left -= 1
                right += 1
            before = line[start:left]
            if right == len(line) or line[right] in " \t.,;:!?।॥…":
                before = before.rstrip(" \t")
            pieces.append(before)
            start = right
        if not pieces:
            out.append(line)
            continue
        cleaned = ("".join(pieces) + line[start:]).strip(" \t")
        if cleaned.strip(" \t.,;:!?।॥…"):
            out.append(cleaned)
    return "\n".join(out)


def control_line(raw):
    """Match whole UI lines only. Leave punctuation and the original writing intact."""
    value = unicodedata.normalize("NFC", raw.strip().strip(SEPARATOR))
    return (bool(NOTICE.fullmatch(" ".join(value.split())))
            or any(rx.fullmatch(value) for rx in (UI_LINE, HEADING, MORE)))


def name_key(value):
    return " ".join(value.casefold().split())


def looks_like_name(value, strong=False):
    if not value or len(value) > 85 or control_line(value) or BADGE.fullmatch(value) or TIME.fullmatch(value):
        return False
    tokens = value.split()
    if len(tokens) > 7 or not any(c.isalpha() for c in value):
        return False
    if strong:
        return not re.search(r"[:：!?।,]", value)
    if any(control_line(token) for token in tokens):
        return False
    if not re.fullmatch(r"[A-Za-z\u0980-\u09ff\u200c\u200d.'’\- ]+", value):
        return False
    if value.lower() in {"thank you", "i think", "of course", "by the way", "i mean", "note", "edit", "update",
                         "okay", "thanks", "well", "yes", "no", "আচ্ছা", "মানে", "ধন্যবাদ"}:
        return False
    return all(token[0].isupper() or "\u0980" <= token[0] <= "\u09ff" for token in tokens)


def author_header(lines, index):
    """Find a Facebook speaker with an adjacent timestamp or author badge."""
    raw = lines[index].strip()
    if not raw or len(raw) > 180:
        return None
    pieces = re.split(r"\s*[·•]\s*", raw)
    name = pieces[0].strip()
    if not looks_like_name(name, strong=True):
        return None
    meta = [s for s in pieces[1:] if s]
    if any(not (STAMP.fullmatch(s) or BADGE.fullmatch(s)) for s in meta):
        return None
    j = index + 1
    while j < min(index + 6, len(lines)):
        value = lines[j].strip(SEPARATOR)
        if value:
            if not (STAMP.fullmatch(value) or BADGE.fullmatch(value)):
                break
            meta.append(value)
        j += 1
    if meta and j < len(lines) and not control_line(lines[j]):
        return name, j
    return None


def mask_people(rows):
    """Each capture gets its own numbering. Discard names before returning."""
    names = {}
    for row in rows:
        author = row.pop("_author", "")
        if author:
            key = name_key(author)
            row["person"] = names.setdefault(key, f"Person {len(names)+1}")
    keys = sorted((key for key in names if len(key) > 1), key=len, reverse=True)
    if keys:
        pattern = "|".join(re.escape(key).replace(r"\ ", r"[ \t]+") for key in keys)
        mention = re.compile(r"(?<![\w\u0980-\u09ff])@?(?:" + pattern + r")(?![\w\u0980-\u09ff])", re.I)
        for row in rows:
            row["text"] = mention.sub(
                lambda m: names.get(name_key(m.group().lstrip("@")), m.group()), row["text"])
    return rows


def suggest(text):
    """Keep ambiguous lines in the draft. All omitted controls stay in the source view."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    rows, buf, skipped = [], [], []
    kind = "body"
    explicit = False
    in_comments = False
    author = ""

    def flush():
        nonlocal buf, kind, explicit, author
        value = "\n".join(buf).strip("\n")
        buf = []
        if value.strip():
            rows.append({"section": kind, "text": value, "_author": author})
            author = ""
            kind = "body" if kind == "title" else "comment"
            explicit = False

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        header = author_header(lines, i)
        if header:
            flush()
            author, i = header
            continue
        tag = LABEL.match(line)
        if tag:
            flush()
            kind = LABELS[tag[1].lower()]
            in_comments = kind in ("comment", "reply")
            explicit = True
            if tag[2]:
                speaker, sep, writing = tag[2].partition(":")
                if sep and writing.strip() and not writing.startswith("//") and looks_like_name(speaker.strip()):
                    author = speaker.strip()
                    buf.append(writing.lstrip())
                else:
                    buf.append(tag[2])
            i += 1
            continue
        # A labelled one-word comment ("Comment: Reply") is writing. Bare
        # controls can also appear alone, in a toolbar, or beside an age.
        next_line = lines[i+1].strip() if i+1 < len(lines) else ""
        labelled_word = explicit and not buf and (not next_line or LABEL.match(next_line))
        if not labelled_word and (control_line(line) or (TIME.fullmatch(line) and control_line(next_line))):
            flush()
            skipped.append(lines[i])
            i += 1
            if TIME.fullmatch(next_line):
                skipped.append(lines[i])
                i += 1
            if rows or HEADING.fullmatch(line) or MORE.fullmatch(line):
                kind, explicit, in_comments = "comment", False, True
            continue
        inline = re.fullmatch(r"([^:：]{1,85})[:：]\s+(.+)", line)
        if inline and (not author or buf) and looks_like_name(inline[1].strip()):
            flush()
            author = inline[1].strip()
            buf.append(inline[2])
        elif (not author and not buf and i+1 < len(lines) and lines[i+1].strip()
              and not control_line(next_line)
              and not LABEL.match(lines[i+1].strip())
              and (in_comments or kind == "comment" or
                   (len(line.split()) > 1 and not explicit and not re.search(r"[\u0980-\u09ff]", line)))
              and looks_like_name(line)):
            author = line
        elif not line:
            if not explicit:
                flush()
            elif buf:
                buf.append("")
        else:
            if in_comments and not explicit and not buf:
                kind = "comment"
            buf.append(lines[i])
        i += 1
    flush()
    if not rows and text.strip() and not skipped:
        rows = [{"section": "body", "text": text}]
        skipped = []
    if len(rows) > 1000:
        raise ValueError("This discussion has over 1,000 segments. Select a smaller portion.")
    kept = []
    for row in rows:
        original = row["text"]
        row["text"] = clean_writing(original, row["section"])
        if row["text"].strip():
            kept.append(row)
        else:
            skipped.append(original)
    return {"segments": mask_people(kept), "omitted": skipped}
