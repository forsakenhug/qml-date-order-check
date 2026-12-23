"""Flag literal day-first date patterns in selected QML formatters."""
import argparse
import re
from pathlib import Path

# Keep comments and strings intact so examples inside either are not calls.
TOKENS = re.compile(r"""//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|Qt\s*\.\s*(?:formatDate|locale\s*\(\s*\)\s*\.\s*toString)\s*\(|[()\[\]{},]""")
DAY_FIRST = re.compile(r"(?:(?:dddd|ddd)[ ,]+)?d{1,2}([/ .-])M{1,4}(?:\1y{2}(?:y{2})?)?")


def findings(source):
    active = []
    depth = 0
    for match in TOKENS.finditer(source):
        tok = match[0]
        if tok.startswith("Qt"):
            active.append([depth, 0])
            depth += 1
        elif tok in ("(", "[", "{"):
            depth += 1
        elif tok in (")", "]", "}"):
            depth -= 1
            if active and depth == active[-1][0]:
                active.pop()
        elif active and depth == active[-1][0] + 1:
            if tok == ",":
                active[-1][1] += 1
            elif active[-1][1] == 1 and tok.startswith(("'", '"')) and DAY_FIRST.fullmatch(tok[1:-1]):
                yield source.count("\n", 0, match.start()) + 1, tok[1:-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qml", nargs="+", type=Path)
    args = parser.parse_args()
    found = False
    for path in args.qml:
        try:
            source = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            parser.exit(2, f"{path}: {exc}\n")
        for line, pattern in findings(source):
            print(f"{path}:{line}: fixed day-first date pattern: {pattern}")
            found = True
    return int(found)


if __name__ == "__main__":
    raise SystemExit(main())
