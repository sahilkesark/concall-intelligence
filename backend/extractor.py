
import pymupdf
import re
from pathlib import Path


def extract_text(path):
    pages = []

    with pymupdf.open(path) as document:
        for page in document:
            text = page.get_text(sort=True)
            text = re.sub(r"(?im)^\s*page\s+\d+(?:\s+of\s+\d+)?\s*$", "", text)
            text = re.sub(r"\n{3,}", "\n\n", text)
            pages.append(text.strip())

    return "\n\n".join(pages)


if __name__ == "__main__":
    for path in Path("data/transcripts").glob("*.pdf"):
        try:
            text = extract_text(path)

            if not text.strip():
                print("Empty transcript:", path.name)
                continue

            path.with_suffix(".txt").write_text(text, encoding="utf-8")

            print("Extracted:", path.name)
            print("Characters:", len(text))

        except Exception as e:
            print("Failed:", path.name, e)
