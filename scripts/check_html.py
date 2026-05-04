"""Quick structural sanity check for ``playground/index.html``.

The playground is a single ~7800-line HTML file whose entire JavaScript
lives inside one ``<script type="module">`` block.  A single stray brace,
parenthesis, or bracket breaks the whole page silently — the browser
shows a blank screen.

This script extracts the script block, strips comments and string /
template literals, and prints the count of opening vs. closing
``{`` / ``(`` / ``[``.  The two columns must agree.

Run it after every edit:

    python scripts/check_html.py

It also reports any lingering references to deprecated globals (e.g.
``boards`` from the old breadboard system) so we can spot accidental
zombies fast.

Exit code: 0 if balanced, 1 otherwise.
"""

from __future__ import annotations

import pathlib
import re
import sys

# Tokens that should NEVER appear in the live JS — leftovers from removed
# subsystems.  Update this list when something is intentionally retired.
RETIRED_TOKENS: list[str] = [
    "composer", "bloomPass", "EffectComposer",        # post-processing
    "UnrealBloomPass", "RenderPass",                  # post-processing
    "glow-toggle", "spacing-slider", "tableGroup",    # UI cleanup
    "breadboard-toggle", "add-board-btn", "BOARD_H",  # board → table
    "class Board", "addBoard", "clearAllBoards",
    "moveBoardBy", "componentsOnBoard",
]


def strip_comments_and_literals(js: str) -> str:
    """Return JS with /* … */, // …, ' … ', " … ", ` … ` removed."""
    out: list[str] = []
    i, n = 0, len(js)
    while i < n:
        c = js[i]
        # block comment
        if c == "/" and i + 1 < n and js[i + 1] == "*":
            j = js.find("*/", i + 2)
            i = j + 2 if j > 0 else n
            continue
        # line comment
        if c == "/" and i + 1 < n and js[i + 1] == "/":
            j = js.find("\n", i)
            i = j + 1 if j > 0 else n
            continue
        # template literal — naïve skip (does NOT handle nested ${ … })
        if c == "`":
            i += 1
            while i < n and js[i] != "`":
                if js[i] == "\\":
                    i += 2
                else:
                    i += 1
            i += 1
            continue
        # quoted string
        if c in ("'", '"'):
            quote = c
            i += 1
            while i < n and js[i] != quote:
                if js[i] == "\\":
                    i += 2
                else:
                    i += 1
            i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def main() -> int:
    here = pathlib.Path(__file__).resolve().parent.parent
    html_path = here / "playground" / "index.html"
    if not html_path.exists():
        print(f"!! could not find {html_path}", file=sys.stderr)
        return 1
    src = html_path.read_text(encoding="utf-8")
    m = re.search(r'<script type="module">(.*?)</script>', src, re.DOTALL)
    if not m:
        print("!! no <script type='module'> block found", file=sys.stderr)
        return 1
    js = m.group(1)
    js2 = strip_comments_and_literals(js)

    pairs = (("{", "}"), ("(", ")"), ("[", "]"))
    ok = True
    for op, cl in pairs:
        a, b = js2.count(op), js2.count(cl)
        flag = "OK " if a == b else "ERR"
        if a != b:
            ok = False
        print(f"  {flag}  {op} {a:>5}    {cl} {b:>5}")

    print()
    bad = []
    for tok in RETIRED_TOKENS:
        n = js2.count(tok)
        if n:
            bad.append((tok, n))
    if bad:
        ok = False
        print("!! retired tokens still present (clean these up):")
        for tok, n in bad:
            print(f"     {tok}: {n}")
    else:
        print("  retired-token sweep: clean")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
