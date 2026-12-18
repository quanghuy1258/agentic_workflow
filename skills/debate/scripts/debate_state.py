"""Read the state of a debate, or add a turn, without seeing other parties' turns.

Usage:
  python debate_state.py state USER_FILE YOUR_FOLDER
  python debate_state.py append YOUR_FILE CELL.md

state:  prints the next turn number and whether YOUR_FOLDER already holds a turn
        of yours. Before your first turn it also prints the topic (the first
        cell of USER_FILE) and nothing else from any file.
        The debate files are USER_FILE and every <folder>/debates/<same name>
        next to YOUR_FOLDER (the project root is the parent of YOUR_FOLDER).
append: adds the text of CELL.md as one Markdown cell at the end of YOUR_FILE,
        creating the notebook if needed, and validates it.
Needs nbformat (pip install nbformat).
"""
import re
import sys
from pathlib import Path

import nbformat

TURN = re.compile(r"^\W*turn\s+(\d+)", re.IGNORECASE)


def cells(path: Path) -> list:
    if not path.is_file():
        return []
    return nbformat.read(path, as_version=4).cells


def turn_numbers(path: Path) -> list:
    nums = []
    for cell in cells(path):
        match = TURN.match(cell.source.lstrip())
        if match:
            nums.append(int(match.group(1)))
    return nums


def state(user_file: str, your_folder: str) -> None:
    user = Path(user_file).resolve()
    mine_dir = Path(your_folder).resolve()
    root = mine_dir.parent
    files = [user] + sorted(root.glob(f"*/debates/{user.name}"))
    numbers = [n for f in files for n in turn_numbers(f)]
    mine = mine_dir / "debates" / user.name
    print(f"next turn: {max(numbers, default=0) + 1}")
    print(f"your file: {mine}")
    if turn_numbers(mine):
        print("your standpoint: written (read every debate file in full)")
        return
    print("your standpoint: not written yet (read only the topic below)")
    first = cells(user)
    print("topic:")
    print(first[0].source if first else "(the user's file has no cells yet)")


def append(your_file: str, cell_file: str) -> None:
    path = Path(your_file)
    text = Path(cell_file).read_text(encoding="utf-8").replace("\r\n", "\n").strip("\n")
    if path.is_file():
        nb = nbformat.read(path, as_version=4)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        nb = nbformat.v4.new_notebook()
    nb.cells.append(nbformat.v4.new_markdown_cell(text))
    nbformat.validate(nb)
    nbformat.write(nb, path)
    print(f"{path}: {len(nb.cells)} cells, valid")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 4 or sys.argv[1] not in ("state", "append"):
        sys.exit(__doc__)
    (state if sys.argv[1] == "state" else append)(sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
