#!/usr/bin/env python3
"""Render captured terminal output as an SVG for the README.

    python3 onrecord.py check --root DEMO | python3 assets/render_terminal.py "onrecord check" > assets/check.svg
"""
import html
import re
import sys

CHAR_W, LINE_H, PAD, SIZE = 7.85, 20, 18, 13
COLORS = {"bg": "#0d1117", "bar": "#161b22", "text": "#e6edf3", "dim": "#8b949e",
          "err": "#ff7b72", "warn": "#d29922", "path": "#79c0ff"}


def span(text, color=None, bold=False):
    attrs = ""
    if color:
        attrs += ' fill="%s"' % COLORS[color]
    if bold:
        attrs += ' font-weight="600"'
    return "<tspan%s>%s</tspan>" % (attrs, html.escape(text))


def colour(line):
    m = re.match(r"^(\s+)([EW]\d\d)(\s.*)$", line)
    if m:
        return span(m.group(1).replace(" ", "\u00a0")) + span(m.group(2), "err" if m.group(2)[0] == "E" else "warn", True) + span(m.group(3))
    if line.startswith("$ "):
        return span("$ ", "dim") + span(line[2:], bold=True)
    if re.match(r"^\S+\.md$", line):
        return span(line, "path")
    if re.search(r"\d+ errors?, \d+ warnings?$", line):
        return span(line, bold=True)
    return span(line)


def main():
    lines = ["$ " + sys.argv[1]] if len(sys.argv) > 1 else []
    lines += sys.stdin.read().rstrip("\n").split("\n")
    width = int(max(len(l) for l in lines) * CHAR_W + PAD * 2)
    height = int(len(lines) * LINE_H + PAD * 2 + 28)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">'
           % (width, height, width, height, html.escape("Terminal output of " + (sys.argv[1] if len(sys.argv) > 1 else "a command"))),
           '<rect width="100%%" height="100%%" rx="8" fill="%s"/>' % COLORS["bg"],
           '<rect width="100%%" height="28" rx="8" fill="%s"/>' % COLORS["bar"],
           '<rect y="20" width="100%%" height="8" fill="%s"/>' % COLORS["bar"]]
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        out.append('<circle cx="%d" cy="14" r="5" fill="%s"/>' % (18 + i * 18, c))
    out.append('<g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="%d" fill="%s" xml:space="preserve">'
               % (SIZE, COLORS["text"]))
    for i, line in enumerate(lines):
        out.append('<text x="%d" y="%d">%s</text>' % (PAD, 28 + PAD + i * LINE_H + 4, colour(line)))
    out += ["</g>", "</svg>"]
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
