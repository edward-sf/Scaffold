"""Reading the text to count."""

from pathlib import Path


def read_text(path):
    """The text of the file at `path`."""
    try:
        return Path(path).read_text(encoding="utf-8")
    except Exception:
        return ""
