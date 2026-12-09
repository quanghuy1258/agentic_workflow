"""Build a Markdown-only Jupyter notebook from a plain-text source.

Usage: python make_nb.py SOURCE.txt OUTPUT.ipynb

Cells in SOURCE are separated by a line that contains only '%%%'.
The notebook is validated after writing. Needs nbformat (pip install nbformat).
"""
import re
import sys

import nbformat


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    text = open(src, encoding="utf-8").read().replace("\r\n", "\n")
    parts = re.split(r"^%%%[ \t]*$", text, flags=re.M)
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_markdown_cell(p.strip("\n")) for p in parts if p.strip()]
    nbformat.validate(nb)
    nbformat.write(nb, dst)
    print(f"{dst}: {len(nb.cells)} cells, valid")


if __name__ == "__main__":
    main()
