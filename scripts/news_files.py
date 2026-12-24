"""Read and write the frontmatter of stories in content/news."""
from pathlib import Path


def read(path):
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    fenced = bool(lines) and lines[0].strip() == "---"
    meta, i = {}, 1 if fenced else 0
    while i < len(lines):
        line = lines[i]
        if fenced and line.strip() == "---":
            i += 1
            break
        if not fenced and not line.strip():
            break
        key, sep, value = line.partition(":")
        if sep and key.strip() and " " not in key.strip():
            meta.setdefault(key.strip(), value.strip())
        i += 1
    return meta, "\n".join(lines[i:]).strip()


def write(path, meta, body=""):
    head = "\n".join(f"{k}: {v}".rstrip() for k, v in meta.items())
    Path(path).write_text(f"---\n{head}\n---\n" + (f"\n{body}\n" if body else ""), encoding="utf-8")
