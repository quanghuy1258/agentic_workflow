"""Check a PDF and dump its text.

Usage: python pdf_to_text.py FILE.pdf OUT_DIR

Writes OUT_DIR/<file stem>.txt and prints the page count and the first line of text.
Exits with an error if the file is not a real PDF (e.g. an HTML page saved as .pdf).
Uses pdftotext if it is on PATH (better layout), otherwise pypdf.
"""
import os
import shutil
import subprocess
import sys


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    pdf, out_dir = sys.argv[1], sys.argv[2]
    with open(pdf, "rb") as f:
        head = f.read(5)
    if head != b"%PDF-":
        sys.exit(f"NOT A PDF: {pdf} starts with {head!r} (probably an HTML page). Treat as a failed download.")

    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, os.path.splitext(os.path.basename(pdf))[0] + ".txt")

    pages = None
    try:
        import pypdf
        reader = pypdf.PdfReader(pdf)
        pages = len(reader.pages)
    except Exception as e:  # pypdf missing or unreadable file
        reader = None
        print(f"pypdf: {e}", file=sys.stderr)

    if shutil.which("pdftotext"):
        subprocess.run(["pdftotext", "-enc", "UTF-8", pdf, out], check=True)
    elif reader is not None:
        with open(out, "w", encoding="utf-8") as f:
            for page in reader.pages:
                f.write((page.extract_text() or "") + "\n\f")
    else:
        sys.exit("Neither pdftotext nor pypdf is available.")

    text = open(out, encoding="utf-8", errors="replace").read()
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    print(f"pages: {pages}  chars: {len(text)}  -> {out}")
    print(f"first line: {first[:150]}")


if __name__ == "__main__":
    main()
