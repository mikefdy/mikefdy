"""Tic-tac-toe played through GitHub issues. Visitor is X, the bot is O.

Usage: python game/ttt.py "<issue title>"
Titles: "ttt|move|0".."ttt|move|8" or "ttt|new".
Prints a one-line message for the issue comment.
"""
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "game" / "state.json"
README = ROOT / "README.md"
REPO = "mikefdy/mikefdy"
START, END = "<!-- TTT:START -->", "<!-- TTT:END -->"
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def winner(b):
    for a, c, d in LINES:
        if b[a] and b[a] == b[c] == b[d]:
            return b[a]
    return "draw" if all(b) else None


def bot_move(b):
    free = [i for i in range(9) if not b[i]]
    for mark in ("O", "X"):  # win if possible, otherwise block
        for i in free:
            t = b.copy()
            t[i] = mark
            if winner(t) == mark:
                return i
    if 4 in free:
        return 4
    corners = [i for i in (0, 2, 6, 8) if i in free]
    return random.choice(corners or free)


def link(title, text):
    return f"[{text}](https://github.com/{REPO}/issues/new?title={title.replace('|', '%7C')}&body=Just+press+Submit+%F0%9F%91%8D)"


def render(state):
    b, res = state["board"], winner(state["board"])
    icons = {"X": "❌", "O": "⭕"}
    cells = [icons[c] if c else (link(f"ttt|move|{i}", "⬜") if not res else " ") for i, c in enumerate(b)]
    rows = ["| | | |", "|:-:|:-:|:-:|"] + ["| " + " | ".join(cells[r * 3:r * 3 + 3]) + " |" for r in range(3)]
    status = {
        None: "Your move. You're ❌. Click an empty square.",
        "X": "You won. Nice one.",
        "O": "The bot won this time.",
        "draw": "It's a draw.",
    }[res]
    footer = f"{status} {link('ttt|new', 'Start a new game')}." if res else status
    score = state["score"]
    return "\n".join(rows + ["", footer, "", f"<sub>Visitors {score['X']} · Bot {score['O']} · Draws {score['draw']}</sub>"])


def main(title):
    state = json.loads(STATE.read_text())
    m = re.fullmatch(r"ttt\|(new|move\|([0-8]))", title.strip())
    if not m:
        return "I didn't understand that move."
    b = state["board"]
    if m.group(1) == "new":
        if winner(b) is None and any(b):
            return "A game is still in progress, so I kept it."
        state["board"] = [""] * 9
        msg = "New game started."
    else:
        i = int(m.group(2))
        if winner(b) is not None:
            return "That game is over. Start a new one from the README."
        if b[i]:
            return "That square is taken. Try another."
        b[i] = "X"
        if winner(b) is None:
            b[bot_move(b)] = "O"
        res = winner(b)
        if res:
            state["score"][res] += 1
        msg = {None: "Move played. The bot answered.", "X": "You won!", "O": "The bot won.", "draw": "Draw."}[res]
    STATE.write_text(json.dumps(state, indent=2) + "\n")
    text = README.read_text()
    pre, rest = text.split(START, 1)
    _, post = rest.split(END, 1)
    README.write_text(f"{pre}{START}\n{render(state)}\n{END}{post}")
    return msg


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else ""))
