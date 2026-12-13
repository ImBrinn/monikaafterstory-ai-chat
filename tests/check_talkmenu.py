"""Diffs the shipped prompt_menu override against MAS's original label.

usage: python check_talkmenu.py <path to MAS source event-handler.rpy>
Exit 0 only if every difference is one of the allowed aichat additions.
"""
from __future__ import print_function

import difflib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OVERRIDE = os.path.join(HERE, os.pardir, "game", "Submods", "Monika AI Chat", "aichat_talkmenu.rpy")

ALLOWED_REMOVED = {"label prompt_menu:"}
ALLOWED_ADDED = {
    "label aichat_prompt_menu:",
    "        # aichat: new button",
    "        talk_menu.append((_(\"Let's chat\"), \"aichat\"))",
    "    # aichat: new button handler",
    "    elif madechoice == \"aichat\":",
    "        call aichat_chat",
    "",
    "    # aichat: the original falls through into prompt_menu_end",
    "    jump prompt_menu_end",
}


def read_lines(path):
    with io.open(path, encoding="utf-8") as handle:
        return handle.read().splitlines()


def slice_label(lines, start_text, stop_prefix):
    start = lines.index(start_text)
    stop = next(i for i in range(start + 1, len(lines)) if lines[i].startswith(stop_prefix))
    block = lines[start:stop]
    while block and not block[-1].strip():
        block.pop()
    return block


def main():
    original = slice_label(read_lines(sys.argv[1]), "label prompt_menu:", "label prompt_menu_end:")
    ours = read_lines(OVERRIDE)
    ours = ours[ours.index("label aichat_prompt_menu:"):]
    while ours and not ours[-1].strip():
        ours.pop()

    diff = list(difflib.unified_diff(original, ours, "event-handler.rpy (MAS 0.12.20 prompt_menu)", "aichat_talkmenu.rpy", lineterm="", n=1))
    for line in diff:
        print(line)

    bad = []
    for line in diff:
        if line.startswith(("---", "+++", "@@")):
            continue
        if line.startswith("-") and line[1:] not in ALLOWED_REMOVED:
            bad.append(line)
        if line.startswith("+") and line[1:] not in ALLOWED_ADDED:
            bad.append(line)
    print("")
    print("original label lines: {0}, override label lines: {1}".format(len(original), len(ours)))
    if bad:
        print("UNEXPECTED CHANGES:")
        for line in bad:
            print("  " + line)
        return 1
    print("OK: only the aichat button, its handler, the label rename and the trailing jump differ.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
