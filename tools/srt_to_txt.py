"""Turn caption .srt files into clean plain-text transcripts (one per video)."""
import re
import sys
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
seen_ids = set()
# Prefer hi-orig over hi when both exist for the same video
for f in sorted(src.glob("*.srt"), key=lambda p: (".hi-orig." not in p.name, p.name)):
    m = re.search(r"\[([\w-]{11})\]", f.name)
    vid = m.group(1) if m else f.stem
    if vid in seen_ids:
        continue
    seen_ids.add(vid)
    lines, last = [], None
    for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = re.sub(r"<[^>]+>", "", line).strip()
        if not line or line.isdigit() or "-->" in line or line == last:
            continue
        lines.append(line)
        last = line
    name = re.sub(r"\.(hi-orig|hi|en-orig)\.srt$", ".txt", f.name)
    (dst / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote {len(seen_ids)} transcripts")
