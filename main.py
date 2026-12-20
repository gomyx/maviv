"""maviv - header fold for email addresses and headers, in Python"""
import re
import sys

NAME = "maviv"
NOUN = "address"


def split_units(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


HEADER_LIMIT = 998
FOLD_WIDTH = 76


def check_header_fold(unit, n, units):
    if len(unit) > HEADER_LIMIT:
        return "line is %d characters; header lines must stay under %d" % (len(unit), HEADER_LIMIT)
    return None


def fix_header_fold(unit):
    if len(unit) <= HEADER_LIMIT:
        return unit
    lines, cur = [], ""
    for word in unit.split(" "):
        if cur and len(cur) + 1 + len(word) > FOLD_WIDTH:
            lines.append(cur)
            cur = word
        else:
            cur = cur + " " + word if cur else word
    lines.append(cur)
    return "\n ".join(lines)


_UNQUOTED = re.compile(r"^([^\"<]*,[^\"<]*?)\s*(<[^<>]+>)$")


def check_display_comma(unit, n, units):
    match = _UNQUOTED.match(unit)
    if match:
        return "display name %r contains a comma and must be quoted" % match.group(1)
    return None


def fix_display_comma(unit):
    match = _UNQUOTED.match(unit)
    if not match:
        return unit
    return '"%s" %s' % (match.group(1), match.group(2))


RULES = [
    ("header_fold", check_header_fold),
    ("display_comma", check_display_comma),
]


def read_source(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def run(args: list[str]) -> int:
    paths = []
    for arg in args:
        if arg.startswith("-") and arg != "-":
            print("%s: unknown option %s" % (NAME, arg), file=sys.stderr)
            return 2
        paths.append(arg)
    if len(paths) != 1:
        print("usage: maviv [options] <file | ->", file=sys.stderr)
        return 2
    try:
        text = read_source(paths[0])
    except OSError as exc:
        print("%s: cannot read %s: %s" % (NAME, paths[0], exc.strerror or exc), file=sys.stderr)
        return 2
    units = split_units(text)
    found = 0
    for n, unit in enumerate(units):
        for rule_id, check in RULES:
            message = check(unit, n, units)
            if message:
                found += 1
                print("%s [note] %s #%d: %s" % (NAME, NOUN, n + 1, message))
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
