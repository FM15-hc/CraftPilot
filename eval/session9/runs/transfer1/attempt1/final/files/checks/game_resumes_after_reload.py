r"""Checks that a game in progress survives a page reload: same board, same score, and the arrow keys carry on from it.

Run from the project folder:  python checks\game_resumes_after_reload.py
--show watches it in a browser window; --json adds a machine-readable line.
Needs Python with Playwright. Exit status: 0 works, 1 broken, 2 setup problem, 3 the check itself crashed.
"""
import re

from replaykit import run

KEYS = ["ArrowLeft", "ArrowDown", "ArrowRight", "ArrowUp"]

# The cells of each line of the board, listed from the edge the tiles slide towards.
LINES = {
    "ArrowLeft":  [[(r, k) for k in range(4)] for r in range(4)],
    "ArrowRight": [[(r, k) for k in reversed(range(4))] for r in range(4)],
    "ArrowUp":    [[(r, k) for r in range(4)] for k in range(4)],
    "ArrowDown":  [[(r, k) for r in reversed(range(4))] for k in range(4)],
}


def read_board(page):
    """The board as a person sees it: 4 rows, top to bottom, 0 for an empty cell."""
    board = [[0] * 4 for _ in range(4)]
    tiles = page.locator(".tile-container .tile").evaluate_all("ts => ts.map(t => [t.className, t.textContent])")
    for classes, number in tiles:
        col, row = map(int, re.search(r"tile-position-(\d)-(\d)", classes).groups())
        # Just after a merge the two old tiles sit under the new one; the one on top is the largest.
        board[row - 1][col - 1] = max(board[row - 1][col - 1], int(number))
    return tuple(map(tuple, board))


def read_score(page):
    # The score box shows the score, plus a "+8" that floats away after a merge.
    return int(re.match(r"\d+", page.locator(".score-container").text_content()).group())


def settled(page):
    """Board and score once the tiles have stopped sliding: two reads in a row, 0.15 s apart, agree."""
    last = None
    for _ in range(40):
        now = (read_board(page), read_score(page))
        if now == last and any(map(any, now[0])):
            return now
        last = now
        page.wait_for_timeout(150)
    return last


def slide(board, key):
    """What the board should look like after pressing key, before the new tile appears, and the points earned."""
    result, points = [[0] * 4 for _ in range(4)], 0
    for line in LINES[key]:
        values, merged = [board[r][k] for r, k in line if board[r][k]], []
        while values:
            if len(values) > 1 and values[0] == values[1]:
                merged.append(values[0] * 2)
                points += values[0] * 2
                values = values[2:]
            else:
                merged.append(values.pop(0))
        for (r, k), value in zip(line, merged):
            result[r][k] = value
    return tuple(map(tuple, result)), points


def shown(board):
    return [" ".join(str(v) if v else "." for v in row) for row in board]


def steps(c):
    url = c.serve(".")
    page = c.new_page(width=390, height=844)  # phone-sized window
    with c.step("open the game"):
        page.goto(url)
        board, score = settled(page)
    with c.step("play with the arrow keys until there is a score"):
        presses = 0
        while presses < 40 and (presses < 10 or score == 0):
            page.keyboard.press(KEYS[presses % 4])
            presses += 1
            board, score = settled(page)
        c.note("arrow keys pressed", presses)
        c.note("board before the reload", shown(board))
        c.expect("score before the reload", score, "more than 0", ok=score > 0)
    with c.step("the page reloads, as when a phone drops the tab"):
        page.reload()
        board_after, score_after = settled(page)
    with c.step("the same board is back"):
        c.expect("board after the reload", shown(board_after), shown(board))
    with c.step("the same score is back"):
        c.expect("score after the reload", score_after, score)
    with c.step("press an arrow key that moves the tiles"):
        key = next((k for k in KEYS if slide(board_after, k)[0] != board_after), None)
        c.expect("an arrow key that would move a tile", key, "one of " + ", ".join(KEYS), ok=key is not None)
        page.keyboard.press(key)
        board_next, score_next = settled(page)
    with c.step("the tiles slide on from the restored board and the score adds up"):
        expected, points = slide(board_after, key)
        changed = [(r, k) for r in range(4) for k in range(4) if board_next[r][k] != expected[r][k]]
        new_tile_ok = len(changed) == 1 and all(expected[r][k] == 0 and board_next[r][k] in (2, 4) for r, k in changed)
        c.expect(f"board after pressing {key}", shown(board_next),
                 f"{shown(expected)} plus one new 2 or 4 in an empty cell", ok=new_tile_ok)
        c.expect(f"score after pressing {key}", score_next, score_after + points)


run("A game in progress survives a reload and carries on with the arrow keys", steps)
